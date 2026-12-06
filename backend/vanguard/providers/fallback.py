"""A chain of providers for runs: the chosen one first, then the fallbacks.

A model call goes to the first provider that can answer now. A provider whose keys and
models are all resting (rate limits, daily quotas, Google's "high demand") raises
ProviderBusy at once (its `wait` is off), and the next one is tried. When every
provider is busy, the chain waits for the first to come back and tries again, up to
`max_wait` seconds per call; then it raises ProviderUnavailable naming what was tried
and why each one failed, so the run ends with a reason a person can act on.

Each step records the model that answered, so a fallback is visible in the replay,
the metrics and the observability page; it is never a silent change of model.
While it waits or falls back, the chain reports why (`report`) for the run page.
"""

import asyncio
import time

from .base import (
    JsonReply,
    ModelReply,
    ModelRequest,
    Provider,
    ProviderBusy,
    ProviderUnavailable,
    StatusReport,
)

DEFAULT_MAX_WAIT_SECONDS = 180


def label(provider: Provider) -> str:
    named = getattr(provider, "label", None)
    if callable(named):
        return named()
    return provider.name.capitalize()


class FallbackProvider:
    def __init__(self, providers: list[Provider], max_wait: float = DEFAULT_MAX_WAIT_SECONDS):
        if not providers:
            raise ProviderUnavailable("No model provider is configured.")
        self.providers = providers
        self.name = providers[0].name
        self.max_wait = max_wait
        self._report: StatusReport | None = None

    @property
    def report(self) -> StatusReport | None:
        return self._report

    @report.setter
    def report(self, value: StatusReport | None) -> None:
        """The chain's members report through it too (e.g. Gemini moving to its next model)."""
        self._report = value
        for provider in self.providers:
            if hasattr(provider, "report"):
                provider.report = value

    def _say(self, message: str | None, until: float | None = None) -> None:
        if self._report is not None:
            self._report(message, until)

    async def next_action(self, request: ModelRequest) -> ModelReply:
        return await self._call("next_action", request)

    async def generate_json(self, system: str, user: str, schema: dict) -> JsonReply:
        return await self._call("generate_json", system, user, schema)

    async def _call(self, method: str, *args):
        deadline = time.time() + self.max_wait
        reasons: dict[str, str] = {}
        waited = False
        while True:
            soonest: float | None = None
            for position, provider in enumerate(self.providers):
                try:
                    result = await getattr(provider, method)(*args)
                except ProviderBusy as busy:
                    reasons[label(provider)] = busy.reason
                    soonest = busy.retry_at if soonest is None else min(soonest, busy.retry_at)
                    if position + 1 < len(self.providers):
                        waited = True
                        self._say(
                            f"{label(provider)} is busy ({busy.reason}); "
                            f"trying {label(self.providers[position + 1])}",
                            deadline,
                        )
                    continue
                except ProviderUnavailable as error:  # no key, refused, a hard error
                    reasons[label(provider)] = str(error)
                    continue
                if waited:
                    self._say(None)
                return result
            summary = "; ".join(f"{name}: {why}" for name, why in reasons.items())
            if soonest is None or soonest > deadline:
                minutes = round(self.max_wait / 60, 1)
                raise ProviderUnavailable(
                    f"no model answered within {minutes:g} minutes ({summary})"
                    if soonest is not None
                    else summary or "no model answered"
                )
            waited = True
            self._say(
                f"Every model is busy ({summary}); trying again in "
                f"{max(1, round(soonest - time.time()))} s",
                deadline,
            )
            await asyncio.sleep(max(1.0, soonest - time.time()))
