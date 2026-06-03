from __future__ import annotations

from dataclasses import replace

import httpx
from fastapi.testclient import TestClient

from app.main import create_app


def test_deepseek_proxy_forwards_openai_payload_and_tool_metadata(client):
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["json"] = httpx.Response(200, request=request).request.read()
        body = request.read()
        captured["body"] = body.decode()
        return httpx.Response(
            200,
            json={
                "id": "chatcmpl-test",
                "choices": [{"message": {"role": "assistant", "content": "Hello"}}],
            },
        )

    client.app.state.deepseek_transport = httpx.MockTransport(handler)
    response = client.post(
        "/api/llm/chat/completions",
        json={
            "model": "gpt-4o",
            "messages": [{"role": "user", "content": "Do you do business taxes?"}],
            "tools": [
                {
                    "type": "function",
                    "function": {"name": "create_booking", "parameters": {"type": "object"}},
                }
            ],
            "tool_choice": "auto",
            "stream": False,
            "vapi_only": "removed",
        },
    )

    assert response.status_code == 200
    forwarded = httpx.Response(200, content=captured["body"]).json()
    assert forwarded["model"] == "deepseek-v4-flash"
    assert forwarded["messages"][0]["role"] == "system"
    assert forwarded["messages"][1]["content"] == "Do you do business taxes?"
    assert forwarded["tools"][0]["function"]["name"] == "create_booking"
    assert forwarded["tool_choice"] == "auto"
    assert "vapi_only" not in forwarded


def test_deepseek_proxy_streams_sse_chunks(client):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            content=b"data: one\n\ndata: [DONE]\n\n",
            headers={"content-type": "text/event-stream"},
        )

    client.app.state.deepseek_transport = httpx.MockTransport(handler)
    response = client.post(
        "/api/llm/chat/completions",
        json={
            "messages": [{"role": "user", "content": "Hello"}],
            "stream": True,
        },
    )

    assert response.status_code == 200
    assert "data: one" in response.text


def test_deepseek_proxy_reports_missing_api_key(settings):
    app = create_app(replace(settings, deepseek_api_key=None))
    with TestClient(app) as client:
        response = client.post(
            "/api/llm/chat/completions",
            json={"messages": [{"role": "user", "content": "Hello"}]},
        )

    assert response.status_code == 503
    assert response.json()["detail"]["error"] == "deepseek_api_key_missing"


def test_deepseek_proxy_returns_clear_error_on_deepseek_failure(client):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"error": "bad key"})

    client.app.state.deepseek_transport = httpx.MockTransport(handler)
    response = client.post(
        "/api/llm/chat/completions",
        json={"messages": [{"role": "user", "content": "Hello"}]},
    )

    assert response.status_code == 502
    assert response.json()["detail"]["status_code"] == 401
