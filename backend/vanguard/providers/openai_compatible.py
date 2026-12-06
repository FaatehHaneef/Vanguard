"""Any OpenAI-compatible chat API: Ollama, LM Studio, Groq, OpenAI, and others.

One forced tool call per step, as with Gemini (tool_choice "required"). Local runs use
this to compare models (alternative a); the deployed app enables Gemini only.

Configured in Settings.openai_compatible, by name, for example:
    {"ollama": {"base_url": "http://localhost:11434/v1", "model": "qwen2.5:7b"},
     "groq":   {"base_url": "https://api.groq.com/openai/v1", "model": "...",
                "api_key": "..."}}
"""

import asyncio
import json
import time

import httpx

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

TIMEOUT_SECONDS = 120


MAX_WAIT_SECONDS = 90  # how long to wait out a rate limit before the run records it
DEFAULT_RETRY_SECONDS = 10


def _retry_after(response: httpx.Response) -> float:
    """Seconds to wait, from the Retry-After header when the provider sends one."""
    try:
        return max(1.0, min(60.0, float(response.headers.get("retry-after", ""))))
    except ValueError:
        return DEFAULT_RETRY_SECONDS


class _InvalidToolCall(Exception):
    """The server rejected the model's own tool call (for example an argument out of range).
    That is an invalid model output, recorded on the step, not an outage."""


def _is_invalid_tool_call(text: str) -> bool:
    return "tool_use_failed" in text or "Tool call validation failed" in text


def _error_message(text: str) -> str:
    try:
        return str(json.loads(text)["error"]["message"])[:300]
    except (ValueError, KeyError, TypeError):
        return text[:300]


def _schema_to_json_schema(schema: dict) -> dict:
    """Gemini's OpenAPI-style schema (types in capitals) as plain JSON Schema."""
    out = {}
    for key, value in schema.items():
        if key == "type" and isinstance(value, str):
            out[key] = value.lower()
        elif isinstance(value, dict):
            out[key] = (
                _schema_to_json_schema(value)
                if key != "properties"
                else {name: _schema_to_json_schema(sub) for name, sub in value.items()}
            )
        else:
            out[key] = value
    return out


class OpenAICompatibleProvider:
    def __init__(
        self,
        name: str,
        base_url: str,
        model: str,
        api_key: str | list[str] = "",
        temperature: float = 0.7,
        transport: httpx.AsyncBaseTransport | None = None,
        wait: bool = True,
    ):
        self.name = name
        self.model = model
        self.temperature = temperature
        # One or more keys (for example from different accounts). A key that is rate
        # limited is passed over for the next one before any waiting.
        self.keys = [key for key in ([api_key] if isinstance(api_key, str) else api_key) if key]
        self._next = 0
        self.wait = wait  # False in a fallback chain: raise ProviderBusy instead of waiting
        self.report: StatusReport | None = None
        self._client = httpx.AsyncClient(
            base_url=base_url.rstrip("/"),
            timeout=TIMEOUT_SECONDS,
            transport=transport,
        )

    def label(self) -> str:
        """For messages to people, e.g. 'Groq (openai/gpt-oss-120b)'."""
        return f"{self.name.capitalize()} ({self.model})"

    def _headers(self) -> dict:
        if not self.keys:
            return {}
        return {"Authorization": f"Bearer {self.keys[self._next % len(self.keys)]}"}

    async def _post(self, body: dict) -> tuple[dict, float]:
        """POST a chat completion. A rate limit (429) or a busy server (503) is waited
        out, honouring Retry-After, for up to MAX_WAIT_SECONDS before giving up."""
        started = time.perf_counter()
        deadline = time.time() + MAX_WAIT_SECONDS
        tried = 0
        while True:
            try:
                response = await self._client.post(
                    "/chat/completions", json=body, headers=self._headers()
                )
            except httpx.HTTPError as error:
                raise ProviderUnavailable(f"{self.name}: {type(error).__name__}") from None
            if response.status_code not in (429, 503) or time.time() >= deadline:
                break
            self._next += 1  # try the next key first
            tried += 1
            if tried < len(self.keys):
                continue
            tried = 0
            why = "rate limited" if response.status_code == 429 else "busy"
            pause = _retry_after(response)
            if not self.wait:
                raise ProviderBusy(f"{why} (HTTP {response.status_code})", time.time() + pause)
            if self.report is not None:
                self.report(f"{self.label()} {why}; trying again in {round(pause)} s", deadline)
            await asyncio.sleep(min(pause, max(0.0, deadline - time.time())))
        if response.status_code in (401, 403, 429) or response.status_code >= 500:
            raise ProviderUnavailable(f"{self.name}: HTTP {response.status_code}")
        if response.status_code == 400 and _is_invalid_tool_call(response.text):
            raise _InvalidToolCall(_error_message(response.text))
        if response.status_code >= 400:
            raise ProviderUnavailable(
                f"{self.name}: HTTP {response.status_code} {response.text[:200]}"
            )
        return response.json(), (time.perf_counter() - started) * 1000

    async def next_action(self, request: ModelRequest) -> ModelReply:
        tools = [
            {
                "type": "function",
                "function": {
                    "name": name,
                    "description": description(Tool(name)),
                    "parameters": json_schema(Tool(name)),
                },
            }
            for name in request.tool_names
        ]
        body = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": request.system},
                {"role": "user", "content": request.user},
            ],
            "tools": tools,
            "tool_choice": "required",
            "parallel_tool_calls": request.max_actions > 1,
            "temperature": self.temperature,
            "seed": request.seed,
        }
        started = time.perf_counter()
        try:
            data, latency = await self._post(body)
        except _InvalidToolCall as rejected:
            return ModelReply(
                action=None,
                model=self.model,
                error=f"invalid tool call: {rejected}",
                latency_ms=(time.perf_counter() - started) * 1000,
            )
        usage = data.get("usage") or {}
        tokens_in, tokens_out = usage.get("prompt_tokens", 0), usage.get("completion_tokens", 0)
        message = ((data.get("choices") or [{}])[0]).get("message") or {}
        calls = message.get("tool_calls") or []
        if not calls:
            return ModelReply(
                action=None,
                model=self.model,
                error="no tool call in reply",
                latency_ms=latency,
                input_tokens=tokens_in,
                output_tokens=tokens_out,
            )
        parsed: list[tuple[str, dict]] = []
        problem = None
        for call in calls:
            function = call.get("function") or {}
            try:
                args = json.loads(function.get("arguments") or "{}")
            except json.JSONDecodeError:
                if not parsed:
                    problem = "tool arguments are not JSON"
                break
            parsed.append((function.get("name", ""), args if isinstance(args, dict) else {}))
        actions, invalid = parse_calls(parsed, request.max_actions)
        return ModelReply(
            action=actions[0] if actions else None,
            actions=actions,
            model=self.model,
            raw={"calls": [{"name": name, "args": args} for name, args in parsed]},
            error=problem or invalid,
            latency_ms=latency,
            input_tokens=tokens_in,
            output_tokens=tokens_out,
        )

    async def generate_json(self, system: str, user: str, schema: dict) -> JsonReply:
        instructions = (
            f"{system}\n\nAnswer with one JSON object that matches this JSON Schema:\n"
            f"{json.dumps(_schema_to_json_schema(schema))}"
        )
        body = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": instructions},
                {"role": "user", "content": user},
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.4,
        }
        data, latency = await self._post(body)
        usage = data.get("usage") or {}
        content = (((data.get("choices") or [{}])[0]).get("message") or {}).get("content") or ""
        try:
            value = json.loads(content)
            problem = None if isinstance(value, dict) else "reply is not an object"
        except json.JSONDecodeError as error:
            value, problem = None, f"reply is not JSON: {error.msg}"
        return JsonReply(
            value=value if problem is None else None,
            model=self.model,
            error=problem,
            latency_ms=latency,
            input_tokens=usage.get("prompt_tokens", 0),
            output_tokens=usage.get("completion_tokens", 0),
        )
