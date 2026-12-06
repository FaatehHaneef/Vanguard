"""Model providers behind one interface (see base.py).

The deployed app enables Gemini only. Local runs may enable others through
VANGUARD_ENABLED_PROVIDERS: any OpenAI-compatible API (Ollama, LM Studio, Groq, OpenAI)
is configured by name in VANGUARD_OPENAI_COMPATIBLE.

Runs use make_run_provider: the chosen provider, then VANGUARD_FALLBACK_PROVIDERS, in a
FallbackProvider that waits out busy models for at most VANGUARD_MODEL_WAIT_SECONDS.
"""

from vanguard.settings import Settings

from .base import (
    JsonReply,
    ModelReply,
    ModelRequest,
    Provider,
    ProviderBusy,
    ProviderUnavailable,
)
from .fake import ScriptedProvider
from .fallback import FallbackProvider


def _api_key(config: dict) -> str | list[str]:
    """The provider's key or keys: given directly ("api_key"), or named by "api_key_env"
    (one name, or a list of names for several keys) and read from the environment or the
    repository's .env file, so keys need no JSON quoting."""
    if config.get("api_key"):
        return config["api_key"]
    names = config.get("api_key_env")
    if not names:
        return ""
    import os

    from dotenv import dotenv_values

    from vanguard.settings import REPO_ROOT

    found = dotenv_values(REPO_ROOT / ".env")

    def read(name: str) -> str:
        return os.environ.get(name) or found.get(name) or ""

    if isinstance(names, str):
        return read(names)
    return [key for key in (read(name) for name in names) if key]


def make_provider(name: str, settings: Settings, wait: bool = True) -> Provider:
    """One provider. With wait=False it raises ProviderBusy instead of waiting out a
    rate limit, for use in a fallback chain."""
    if name not in settings.enabled_providers:
        raise ProviderUnavailable(f"Provider {name!r} is not enabled in this deployment.")
    if name == "gemini":
        from .gemini import GeminiProvider

        return GeminiProvider(settings.gemini_api_keys, settings.gemini_models, wait=wait)
    if name == "fake":
        return ScriptedProvider()
    if name in settings.openai_compatible:
        from .openai_compatible import OpenAICompatibleProvider

        config = settings.openai_compatible[name]
        return OpenAICompatibleProvider(
            name,
            base_url=config["base_url"],
            model=config["model"],
            api_key=_api_key(config),
            wait=wait,
        )
    raise ProviderUnavailable(f"Provider {name!r} is not implemented yet.")


def make_run_provider(name: str, settings: Settings) -> FallbackProvider:
    """The provider a run uses: `name` first, then each enabled fallback that can be
    built (a fallback with no key is left out). Busy members are passed over, and the
    chain waits at most settings.model_wait_seconds per model call."""
    chain = [make_provider(name, settings, wait=False)]
    for other in settings.fallback_providers:
        if other == name or other not in settings.enabled_providers:
            continue
        try:
            chain.append(make_provider(other, settings, wait=False))
        except ProviderUnavailable:
            continue
    return FallbackProvider(chain, max_wait=settings.model_wait_seconds)


__all__ = [
    "JsonReply",
    "ModelReply",
    "ModelRequest",
    "Provider",
    "FallbackProvider",
    "ProviderBusy",
    "ProviderUnavailable",
    "ScriptedProvider",
    "make_provider",
    "make_run_provider",
]
