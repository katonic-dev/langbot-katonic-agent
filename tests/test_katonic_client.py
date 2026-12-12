"""Tests for the Katonic client, with the HTTP layer replaced by a stand-in."""

import json
import sys
from pathlib import Path

import httpx
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "components" / "runner"))
import katonic_client as kc  # noqa: E402


def _patch(monkeypatch, handler):
    real = httpx.AsyncClient

    def factory(*args, **kwargs):
        kwargs["transport"] = httpx.MockTransport(handler)
        return real(*args, **kwargs)

    monkeypatch.setattr(kc.httpx, "AsyncClient", factory)


async def _chat(**over):
    args = dict(base_url="https://katonic.test/", api_key="kapi_test", agent_id="a1", text="hi")
    args.update(over)
    return await kc.chat(**args)


@pytest.mark.asyncio
async def test_sends_the_documented_request(monkeypatch):
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["url"] = str(request.url)
        seen["auth"] = request.headers["Authorization"]
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, json={
            "message": {"role": "assistant", "content": "hello"},
            "session_id": "s1", "agent_id": "a1", "blocked": False,
        })

    _patch(monkeypatch, handler)
    reply = await _chat(session_id="s0")

    assert seen["url"] == "https://katonic.test/public/v1/chat"
    assert seen["auth"] == "Bearer kapi_test"
    assert seen["body"] == {
        "agent_id": "a1",
        "messages": [{"role": "user", "content": "hi"}],
        "session_id": "s0",
    }
    assert (reply.text, reply.session_id, reply.blocked) == ("hello", "s1", False)


@pytest.mark.asyncio
async def test_first_turn_sends_no_session(monkeypatch):
    seen = {}

    def handler(request):
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, json={"message": {"content": "x"}, "session_id": "new"})

    _patch(monkeypatch, handler)
    reply = await _chat()
    assert "session_id" not in seen["body"]
    assert reply.session_id == "new"


@pytest.mark.asyncio
async def test_guardrail_refusal_is_flagged(monkeypatch):
    _patch(monkeypatch, lambda r: httpx.Response(200, json={
        "message": {"content": "I cannot help with that."},
        "session_id": "s1", "blocked": True, "guardrail": {"rail": "input", "code": "x"},
    }))
    reply = await _chat()
    assert reply.blocked is True
    assert reply.guardrail == {"rail": "input", "code": "x"}


@pytest.mark.asyncio
@pytest.mark.parametrize("status,retryable", [(401, False), (403, False), (404, False), (429, True), (502, True)])
async def test_refusals_carry_status_and_reason(monkeypatch, status, retryable):
    _patch(monkeypatch, lambda r: httpx.Response(status, json={"detail": "the reason"}))
    with pytest.raises(kc.KatonicError) as err:
        await _chat()
    assert err.value.status == status
    assert err.value.retryable is retryable
    assert "the reason" in str(err.value)
    assert "kapi_test" not in str(err.value)


@pytest.mark.asyncio
async def test_timeout_is_retryable(monkeypatch):
    def handler(request):
        raise httpx.ReadTimeout("slow", request=request)

    _patch(monkeypatch, handler)
    with pytest.raises(kc.KatonicError) as err:
        await _chat()
    assert err.value.retryable is True


@pytest.mark.asyncio
@pytest.mark.parametrize("over", [{"base_url": "katonic.test"}, {"api_key": ""}, {"agent_id": ""}])
async def test_missing_settings_fail_before_any_call(monkeypatch, over):
    def handler(request):  # pragma: no cover - must not be reached
        raise AssertionError("no call expected")

    _patch(monkeypatch, handler)
    with pytest.raises(kc.KatonicError):
        await _chat(**over)
