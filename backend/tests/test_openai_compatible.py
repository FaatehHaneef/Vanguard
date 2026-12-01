import asyncio
import json

import httpx
import pytest

from vanguard.providers import ModelRequest, ProviderUnavailable, make_provider
from vanguard.providers.openai_compatible import OpenAICompatibleProvider
from vanguard.settings import Settings


def provider(handler):
    return OpenAICompatibleProvider(
        "local", "http://model.test/v1", "tiny", transport=httpx.MockTransport(handler)
    )


REQUEST = ModelRequest(system="s", user="u", tool_names=["press", "click"], seed=3)


def test_tool_call_becomes_an_action():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen.update(json.loads(request.content))
        call = {"name": "press", "arguments": json.dumps({"key": "Tab", "rationale": "next"})}
        return httpx.Response(
            200,
            json={
                "choices": [{"message": {"tool_calls": [{"function": call}]}}],
                "usage": {"prompt_tokens": 12, "completion_tokens": 3},
            },
        )

    reply = asyncio.run(provider(handler).next_action(REQUEST))
    assert reply.action.tool == "press" and reply.action.key == "Tab"
    assert (reply.input_tokens, reply.output_tokens) == (12, 3)
    assert seen["tool_choice"] == "required" and seen["seed"] == 3
    assert [t["function"]["name"] for t in seen["tools"]] == ["press", "click"]


def test_bad_replies_and_outages(monkeypatch):
    from vanguard.providers import openai_compatible

    monkeypatch.setattr(openai_compatible, "MAX_WAIT_SECONDS", 0)

    def no_call(request):
        return httpx.Response(200, json={"choices": [{"message": {"content": "hi"}}]})

    assert asyncio.run(provider(no_call).next_action(REQUEST)).error == "no tool call in reply"

    def broken_args(request):
        call = {"name": "press", "arguments": "{not json"}
        return httpx.Response(
            200, json={"choices": [{"message": {"tool_calls": [{"function": call}]}}]}
        )

    reply = asyncio.run(provider(broken_args).next_action(REQUEST))
    assert reply.action is None and "not JSON" in reply.error

    def limited(request):
        return httpx.Response(429)

    with pytest.raises(ProviderUnavailable):
        asyncio.run(provider(limited).next_action(REQUEST))

    def other_400(request):
        return httpx.Response(400, json={"error": {"message": "unknown model"}})

    with pytest.raises(ProviderUnavailable):
        asyncio.run(provider(other_400).next_action(REQUEST))


def test_a_tool_call_the_server_rejects_is_an_invalid_output():
    """Groq checks tool arguments itself and answers 400; that is the model's fault."""

    def rejected(request):
        message = "tool call validation failed: `/repeat`: maximum: got 20, want 10"
        return httpx.Response(400, json={"error": {"message": message, "code": "tool_use_failed"}})

    reply = asyncio.run(provider(rejected).next_action(REQUEST))
    assert reply.action is None and reply.error.startswith("invalid tool call:")
    assert "/repeat" in reply.error


def test_json_generation():
    def handler(request):
        body = json.loads(request.content)
        assert body["response_format"] == {"type": "json_object"}
        assert '"type": "object"' in body["messages"][0]["content"]
        return httpx.Response(
            200, json={"choices": [{"message": {"content": '{"allowed": true}'}}]}
        )

    schema = {"type": "OBJECT", "properties": {"allowed": {"type": "BOOLEAN"}}}
    reply = asyncio.run(provider(handler).generate_json("sys", "user", schema))
    assert reply.value == {"allowed": True}


def test_configured_by_name():
    settings = Settings(
        enabled_providers=["ollama"],
        openai_compatible={"ollama": {"base_url": "http://localhost:11434/v1", "model": "m"}},
    )
    made = make_provider("ollama", settings)
    assert made.name == "ollama" and made.model == "m"


def test_several_tool_calls_become_several_actions():
    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        assert body["parallel_tool_calls"] is True
        calls = [
            {"function": {"name": "press", "arguments": json.dumps({"key": key})}}
            for key in ["Tab", "Tab", "Enter"]
        ]
        return httpx.Response(200, json={"choices": [{"message": {"tool_calls": calls}}]})

    request = ModelRequest(system="s", user="u", tool_names=["press"], max_actions=2)
    reply = asyncio.run(provider(handler).next_action(request))
    assert [action.key for action in reply.actions] == ["Tab", "Tab"]
    assert reply.action.key == "Tab"


def test_the_key_can_come_from_a_named_variable(monkeypatch):
    from vanguard.providers import _api_key

    monkeypatch.setenv("TEST_PROVIDER_KEY", "abc123")
    assert _api_key({"api_key_env": "TEST_PROVIDER_KEY"}) == "abc123"
    assert _api_key({"api_key": "direct"}) == "direct"
    assert _api_key({}) == ""


def test_a_rate_limit_is_waited_out(monkeypatch):
    from vanguard.providers import openai_compatible

    monkeypatch.setattr(openai_compatible, "DEFAULT_RETRY_SECONDS", 0.01)
    replies = iter([httpx.Response(429, headers={"retry-after": "bad"}), None])

    def handler(request):
        reply = next(replies)
        if reply is not None:
            return reply
        call = {"name": "press", "arguments": json.dumps({"key": "Tab"})}
        return httpx.Response(
            200, json={"choices": [{"message": {"tool_calls": [{"function": call}]}}]}
        )

    reply = asyncio.run(provider(handler).next_action(REQUEST))
    assert reply.action is not None and reply.action.key == "Tab"


def test_a_rate_limited_key_is_passed_over(monkeypatch):
    seen = []

    def handler(request):
        seen.append(request.headers.get("authorization"))
        if request.headers.get("authorization") == "Bearer first":
            return httpx.Response(429)
        call = {"name": "press", "arguments": json.dumps({"key": "Tab"})}
        return httpx.Response(
            200, json={"choices": [{"message": {"tool_calls": [{"function": call}]}}]}
        )

    keys = ["first", "second"]
    transport = httpx.MockTransport(handler)
    p = OpenAICompatibleProvider(
        "local", "http://x.test/v1", "m", api_key=keys, transport=transport
    )
    reply = asyncio.run(p.next_action(REQUEST))
    assert reply.action.key == "Tab" and seen == ["Bearer first", "Bearer second"]


def test_several_key_names(monkeypatch):
    from vanguard.providers import _api_key

    monkeypatch.setenv("K_ONE", "a")
    monkeypatch.setenv("K_TWO", "b")
    assert _api_key({"api_key_env": ["K_ONE", "K_TWO", "K_MISSING"]}) == ["a", "b"]
