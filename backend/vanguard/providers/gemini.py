"""Gemini provider: a forced function call per step (several, in order, when allowed).

Works through the configured models and keys in turn. A key refused for quota (429)
rests for a minute; a key that meets Google's "high demand" (503) or does not answer
rests briefly, since another key or a moment later usually works. Moving to the next
model, or waiting, is reported (`report`) so the run page can say why a run is slow.
Every step records the model that answered, so a fallback model is never hidden.

Alone, the provider waits up to MAX_WAIT_SECONDS for a key to come back, then raises
ProviderUnavailable with the reason per model. In a fallback chain (wait=False) it
raises ProviderBusy at once instead, so the chain can try another provider.
"""

import asyncio
import json
import time

from google import genai
from google.genai import errors, types

from vanguard.contracts import Tool

from .base import (
    JsonReply,
    ModelReply,
    ModelRequest,
    ProviderBusy,
    ProviderUnavailable,
    StatusReport,
    parse_calls,
)
from .tools import description, json_schema

AUTH_REST_SECONDS = 600  # a key refused outright (401/403) is left alone for a while
RATE_REST_SECONDS = 65  # a key over its quota (429) is tried again after a minute
BUSY_REST_SECONDS = 15  # Google's "high demand" (503) or no answer: try the key again soon
MAX_WAIT_SECONDS = 180  # how long to wait for a key to come back before giving up
REQUEST_TIMEOUT_SECONDS = 60  # one request; then the next key is tried


def model_label(model: str) -> str:
    """gemini-3.5-flash-lite -> Gemini 3.5 Flash-Lite, for messages to people."""
    words = model.removeprefix("gemini-").split("-")
    text = " ".join(word.capitalize() for word in words).replace("Flash Lite", "Flash-Lite")
    return f"Gemini {text}"


def reason_for(error: errors.APIError | None) -> str:
    """Why a key was refused, in words: Google's 429 covers several different limits."""
    if error is None:
        return "did not answer in time"
    message = (getattr(error, "message", None) or str(error)).lower().replace(" ", "")
    if error.code == 503:
        return "busy (Google reports high demand)"
    if error.code == 429:
        if "perday" in message or "daily" in message:
            return "daily quota used up"
        if "perminute" in message:
            return "per-minute limit reached"
        return "over its quota (429)"
    return f"error {error.code}"


class GeminiProvider:
    name = "gemini"

    def __init__(self, api_keys: list[str], models: list[str], wait: bool = True):
        if not api_keys:
            raise ProviderUnavailable("No Gemini API key is configured (VANGUARD_GEMINI_API_KEYS).")
        self.keys = list(api_keys)
        self.models = list(models)
        # (model, key) -> time it may be used again. Quotas are per model and project.
        self.resting: dict[tuple[str, str], float] = {}
        self._next = 0  # round-robin position, so load spreads over all keys
        self.wait = wait  # False in a fallback chain: raise ProviderBusy instead of waiting
        self.report: StatusReport | None = None
        self.reasons: dict[str, str] = {}  # model -> why its last key was refused

    def _declarations(self, names: list[str]) -> list[types.FunctionDeclaration]:
        return [
            types.FunctionDeclaration(
                name=name,
                description=description(Tool(name)),
                parameters_json_schema=json_schema(Tool(name)),
            )
            for name in names
        ]

    async def next_action(self, request: ModelRequest) -> ModelReply:
        config = types.GenerateContentConfig(
            system_instruction=request.system,
            tools=[types.Tool(function_declarations=self._declarations(request.tool_names))],
            tool_config=types.ToolConfig(
                function_calling_config=types.FunctionCallingConfig(mode="ANY")
            ),
            temperature=0.7,
            seed=request.seed,
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        )
        response, model, latency = await self._generate(request.user, config)
        return self._reply(response, model, latency, request.max_actions)

    async def generate_json(self, system: str, user: str, schema: dict) -> JsonReply:
        """One JSON answer matching `schema` (Gemini's OpenAPI-style schema)."""
        config = types.GenerateContentConfig(
            system_instruction=system,
            response_mime_type="application/json",
            response_schema=schema,
            temperature=0.4,
        )
        response, model, latency = await self._generate(user, config)
        usage = response.usage_metadata
        try:
            value = json.loads(response.text or "")
            problem = None if isinstance(value, dict) else "reply is not an object"
        except json.JSONDecodeError as error:
            value, problem = None, f"reply is not JSON: {error.msg}"
        return JsonReply(
            value=value if problem is None else None,
            model=model,
            error=problem,
            latency_ms=latency,
            input_tokens=(usage.prompt_token_count or 0) if usage else 0,
            output_tokens=(usage.candidates_token_count or 0) if usage else 0,
        )

    def _say(self, message: str | None, until: float | None = None) -> None:
        if self.report is not None:
            self.report(message, until)

    def summary(self) -> str:
        """Why each model is not answering, e.g. 'Gemini 3.5 Flash-Lite: daily quota used up'."""
        return "; ".join(
            f"{model_label(model)}: {self.reasons[model]}"
            for model in self.models
            if model in self.reasons
        )

    async def _generate(self, contents: str, config: types.GenerateContentConfig):
        """Try each model with the keys in round-robin order; return (response, model, ms).

        A model whose keys are all resting is passed over for the next one. If every key
        of every model is resting, wait for the first to come back (up to
        MAX_WAIT_SECONDS), saying so, rather than failing the run on a short burst.
        """
        deadline = time.time() + MAX_WAIT_SECONDS
        reported = False
        while True:
            hard_error = None
            for position, model in enumerate(self.models):
                for offset in range(len(self.keys)):
                    key = self.keys[(self._next + offset) % len(self.keys)]
                    if self.resting.get((model, key), 0) > time.time():
                        continue
                    started = time.perf_counter()
                    try:
                        client = genai.Client(api_key=key)
                        response = await asyncio.wait_for(
                            client.aio.models.generate_content(
                                model=model, contents=contents, config=config
                            ),
                            REQUEST_TIMEOUT_SECONDS,
                        )
                    except TimeoutError:  # a request that never returns counts as busy
                        self.resting[(model, key)] = time.time() + BUSY_REST_SECONDS
                        self.reasons[model] = reason_for(None)
                        continue
                    except errors.APIError as error:
                        if error.code in (429, 503):  # a quota, or the model is overloaded
                            rest = RATE_REST_SECONDS if error.code == 429 else BUSY_REST_SECONDS
                            self.resting[(model, key)] = time.time() + rest
                            self.reasons[model] = reason_for(error)
                            continue
                        if error.code in (401, 403):
                            self.resting[(model, key)] = time.time() + AUTH_REST_SECONDS
                            self.reasons[model] = f"key refused ({error.code})"
                            continue
                        self.reasons[model] = reason_for(error)
                        hard_error = f"{model_label(model)} error {error.code}"
                        break  # try the next model
                    self._next = (self.keys.index(key) + 1) % len(self.keys)
                    self.reasons.pop(model, None)
                    if reported:
                        self._say(None)
                    return response, model, (time.perf_counter() - started) * 1000
                if position + 1 < len(self.models) and model in self.reasons:
                    reported = True
                    following = model_label(self.models[position + 1])
                    self._say(f"{model_label(model)} {self.reasons[model]}; trying {following}")
            waiting = [until for until in self.resting.values() if until > time.time()]
            if not waiting:
                raise ProviderUnavailable(hard_error or self.summary() or "no model answered")
            soonest = min(waiting)
            if not self.wait:
                raise ProviderBusy(self.summary() or "every key is resting", soonest)
            if soonest > deadline:
                raise ProviderUnavailable(
                    f"no Gemini model answered within {MAX_WAIT_SECONDS // 60} minutes "
                    f"({self.summary()})"
                )
            reported = True
            self._say(
                f"Every Gemini model is busy ({self.summary()}); trying again in "
                f"{max(1, round(soonest - time.time()))} s",
                deadline,
            )
            await asyncio.sleep(max(1.0, soonest - time.time()))

    @staticmethod
    def _reply(
        response: types.GenerateContentResponse, model: str, latency: float, max_actions: int = 1
    ) -> ModelReply:
        usage = response.usage_metadata
        tokens_in = (usage.prompt_token_count or 0) if usage else 0
        tokens_out = (usage.candidates_token_count or 0) if usage else 0
        calls = response.function_calls or []
        if not calls:
            return ModelReply(
                action=None,
                model=model,
                error="no tool call in reply",
                latency_ms=latency,
                input_tokens=tokens_in,
                output_tokens=tokens_out,
            )
        parsed = [(call.name or "", dict(call.args or {})) for call in calls]
        actions, problem = parse_calls(parsed, max_actions)
        return ModelReply(
            action=actions[0] if actions else None,
            actions=actions,
            model=model,
            raw={"calls": [{"name": name, "args": args} for name, args in parsed]},
            error=problem,
            latency_ms=latency,
            input_tokens=tokens_in,
            output_tokens=tokens_out,
        )
