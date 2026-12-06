import asyncio

import pytest

from vanguard.contracts import Tool
from vanguard.providers import ModelRequest, ProviderUnavailable, ScriptedProvider, make_provider
from vanguard.providers.tools import all_tool_names, json_schema, to_action
from vanguard.settings import Settings


def test_every_tool_has_a_schema_with_rationale():
    assert set(all_tool_names()) == {tool.value for tool in Tool}
    for tool in Tool:
        assert "rationale" in json_schema(tool)["required"]


def test_to_action_accepts_valid_and_explains_invalid():
    action, problem = to_action("press", {"key": "Tab", "rationale": "next"})
    assert action is not None and problem is None
    action, problem = to_action("click", {"rationale": "oops"})
    assert action is None and "invalid tool call click" in problem


def test_scripted_provider_gives_up_when_script_ends():
    provider = ScriptedProvider()
    reply = asyncio.run(provider.next_action(ModelRequest("s", "u", all_tool_names())))
    assert reply.action.tool is Tool.GIVE_UP


def test_disabled_provider_is_refused():
    settings = Settings(enabled_providers=["gemini"], gemini_api_keys=["k"])
    with pytest.raises(ProviderUnavailable):
        make_provider("fake", settings)


def test_gemini_without_keys_is_unavailable():
    with pytest.raises(ProviderUnavailable):
        make_provider("gemini", Settings(enabled_providers=["gemini"], gemini_api_keys=[]))


def test_gemini_rotates_keys_rests_on_429_and_waits(monkeypatch):
    from google.genai import errors

    from vanguard.providers import gemini

    calls = []

    class FakeModels:
        def __init__(self, key):
            self.key = key

        async def generate_content(self, model, contents, config):
            calls.append((model, self.key))
            if self.key == "k1" and len(calls) == 1:
                raise errors.APIError(429, {"error": {"message": "slow down"}})
            return "response"

    class FakeClient:
        def __init__(self, api_key):
            self.aio = type("Aio", (), {"models": FakeModels(api_key)})()

    monkeypatch.setattr(gemini.genai, "Client", FakeClient)
    provider = gemini.GeminiProvider(["k1", "k2"], ["m"])
    response, model, _ = asyncio.run(provider._generate("hi", None))
    assert response == "response" and calls == [("m", "k1"), ("m", "k2")]
    assert provider.resting[("m", "k1")] > 0
    # Round robin: the next request starts at k1 again, which is resting, so k2 answers.
    asyncio.run(provider._generate("hi", None))
    assert calls[-1] == ("m", "k2") and len(calls) == 3

    # When every key is resting beyond the wait limit, the provider gives up.
    monkeypatch.setattr(gemini, "MAX_WAIT_SECONDS", 0)
    provider.resting = {("m", "k1"): 1e12, ("m", "k2"): 1e12}
    try:
        asyncio.run(provider._generate("hi", None))
    except gemini.ProviderUnavailable:
        pass
    else:
        raise AssertionError("expected ProviderUnavailable")


def _fake_gemini(monkeypatch, answer):
    """Patch the Gemini client: answer(model, key) returns a response or raises."""
    from vanguard.providers import gemini

    class FakeModels:
        def __init__(self, key):
            self.key = key

        async def generate_content(self, model, contents, config):
            return answer(model, self.key)

    class FakeClient:
        def __init__(self, api_key):
            self.aio = type("Aio", (), {"models": FakeModels(api_key)})()

    monkeypatch.setattr(gemini.genai, "Client", FakeClient)
    return gemini


def test_gemini_moves_to_the_next_model_on_high_demand_and_says_so(monkeypatch):
    import time

    from google.genai import errors

    def answer(model, key):
        if model == "gemini-3.5-flash-lite":
            raise errors.APIError(503, {"error": {"message": "high demand"}})
        return "response"

    gemini = _fake_gemini(monkeypatch, answer)
    provider = gemini.GeminiProvider(["k1"], ["gemini-3.5-flash-lite", "gemini-3.5-flash"])
    said = []
    provider.report = lambda message, until=None: said.append(message)
    response, model, _ = asyncio.run(provider._generate("hi", None))
    assert (response, model) == ("response", "gemini-3.5-flash")
    # High demand rests the key briefly, not for a whole minute.
    rest = provider.resting[("gemini-3.5-flash-lite", "k1")] - time.time()
    assert 0 < rest <= gemini.BUSY_REST_SECONDS
    assert said == [
        "Gemini 3.5 Flash-Lite busy (Google reports high demand); trying Gemini 3.5 Flash",
        None,
    ]


def test_gemini_in_a_chain_raises_busy_with_the_reason(monkeypatch):
    from google.genai import errors

    from vanguard.providers import ProviderBusy

    def answer(model, key):
        message = "Quota exceeded for metric generate_content_free_tier_requests per day"
        raise errors.APIError(429, {"error": {"message": message}})

    gemini = _fake_gemini(monkeypatch, answer)
    provider = gemini.GeminiProvider(["k1", "k2"], ["gemini-3.5-flash-lite"], wait=False)
    with pytest.raises(ProviderBusy) as busy:
        asyncio.run(provider._generate("hi", None))
    assert busy.value.reason == "Gemini 3.5 Flash-Lite: daily quota used up"
    assert busy.value.retry_at > 0


class _Member:
    """A provider that is busy for its first `busy` calls, then answers."""

    def __init__(self, name, busy, retry_in=0.0):
        self.name, self.busy, self.retry_in, self.calls = name, busy, retry_in, 0
        self.report = None

    async def next_action(self, request):
        import time

        from vanguard.providers import ProviderBusy

        self.calls += 1
        if self.calls <= self.busy:
            raise ProviderBusy("rate limited (HTTP 429)", time.time() + self.retry_in)
        return f"{self.name} answered"

    async def generate_json(self, system, user, schema):
        return await self.next_action(None)


def test_the_chain_falls_back_to_the_next_provider_and_says_why():
    from vanguard.providers import FallbackProvider

    chain = FallbackProvider([_Member("gemini", busy=1, retry_in=60), _Member("groq", busy=0)])
    said = []
    chain.report = lambda message, until=None: said.append(message)
    reply = asyncio.run(chain.next_action(ModelRequest("s", "u", all_tool_names())))
    assert reply == "groq answered" and chain.name == "gemini"
    assert said == ["Gemini is busy (rate limited (HTTP 429)); trying Groq", None]


def test_the_chain_waits_when_everything_is_busy_then_answers(monkeypatch):
    from vanguard.providers import FallbackProvider, fallback

    async def no_sleep(seconds):
        return None

    monkeypatch.setattr(fallback.asyncio, "sleep", no_sleep)
    chain = FallbackProvider([_Member("gemini", busy=1, retry_in=5), _Member("groq", busy=1)])
    said = []
    chain.report = lambda message, until=None: said.append(message)
    reply = asyncio.run(chain.next_action(ModelRequest("s", "u", all_tool_names())))
    assert reply == "gemini answered"
    assert any(message and message.startswith("Every model is busy") for message in said)
    assert said[-1] is None


def test_the_chain_gives_up_after_its_time_limit_with_every_reason():
    from vanguard.providers import FallbackProvider

    members = [_Member("gemini", busy=99, retry_in=600), _Member("groq", busy=99, retry_in=600)]
    chain = FallbackProvider(members, max_wait=180)
    with pytest.raises(ProviderUnavailable) as error:
        asyncio.run(chain.next_action(ModelRequest("s", "u", all_tool_names())))
    message = str(error.value)
    assert message.startswith("no model answered within 3 minutes")
    assert "Gemini: rate limited" in message and "Groq: rate limited" in message


def test_a_run_provider_leaves_out_fallbacks_without_keys():
    from vanguard.providers import make_run_provider

    settings = Settings(
        enabled_providers=["fake", "gemini"],
        gemini_api_keys=[],
        fallback_providers=["gemini"],
        model_wait_seconds=60,
    )
    chain = make_run_provider("fake", settings)
    assert [member.name for member in chain.providers] == ["fake"] and chain.max_wait == 60
