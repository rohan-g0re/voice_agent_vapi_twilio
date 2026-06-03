from __future__ import annotations

from typing import Any

import httpx
from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse, StreamingResponse

from app.config import Settings
from app.content_loader import build_system_prompt


ALLOWED_PAYLOAD_FIELDS = {
    "messages",
    "model",
    "stream",
    "temperature",
    "top_p",
    "max_tokens",
    "stop",
    "tools",
    "tool_choice",
    "response_format",
    "user_id",
    "thinking",
    "reasoning_effort",
}
DEPRECATED_MODELS = {"deepseek-chat", "deepseek-reasoner"}


def prepare_deepseek_payload(raw_payload: dict[str, Any], settings: Settings) -> dict[str, Any]:
    payload = {key: value for key, value in raw_payload.items() if key in ALLOWED_PAYLOAD_FIELDS}
    requested_model = str(payload.get("model") or "")
    if not requested_model.startswith("deepseek-") or requested_model in DEPRECATED_MODELS:
        payload["model"] = settings.deepseek_model

    messages = list(payload.get("messages") or [])
    system_prompt = build_system_prompt(settings)
    if messages and messages[0].get("role") == "system":
        messages[0] = {
            **messages[0],
            "content": f"{system_prompt}\n\n{messages[0].get('content', '')}".strip(),
        }
    else:
        messages.insert(0, {"role": "system", "content": system_prompt})
    payload["messages"] = messages
    payload.setdefault("thinking", {"type": "disabled"})
    return payload


def deepseek_headers(settings: Settings) -> dict[str, str]:
    if not settings.deepseek_api_key:
        raise HTTPException(
            status_code=503,
            detail={
                "error": "deepseek_api_key_missing",
                "message": "Set DEEPSEEK_API_KEY before using the Custom LLM proxy.",
            },
        )
    return {
        "Authorization": f"Bearer {settings.deepseek_api_key}",
        "Content-Type": "application/json",
    }


def make_http_client(request: Request, settings: Settings) -> httpx.AsyncClient:
    transport = getattr(request.app.state, "deepseek_transport", None)
    return httpx.AsyncClient(
        timeout=settings.deepseek_timeout_seconds,
        transport=transport,
    )


async def proxy_chat_completion(request: Request, raw_payload: dict[str, Any]) -> JSONResponse | StreamingResponse:
    settings: Settings = request.app.state.settings
    payload = prepare_deepseek_payload(raw_payload, settings)
    headers = deepseek_headers(settings)
    url = f"{settings.deepseek_base_url.rstrip('/')}/chat/completions"

    if payload.get("stream"):
        client = make_http_client(request, settings)
        stream_context = client.stream("POST", url, json=payload, headers=headers)
        response = await stream_context.__aenter__()
        if response.status_code >= 400:
            body = await response.aread()
            await stream_context.__aexit__(None, None, None)
            await client.aclose()
            raise HTTPException(
                status_code=502,
                detail={
                    "error": "deepseek_request_failed",
                    "status_code": response.status_code,
                    "body": body.decode("utf-8", errors="replace"),
                },
            )

        async def stream_deepseek_bytes():
            try:
                async for chunk in response.aiter_bytes():
                    yield chunk
            finally:
                await stream_context.__aexit__(None, None, None)
                await client.aclose()

        return StreamingResponse(
            stream_deepseek_bytes(),
            media_type=response.headers.get("content-type", "text/event-stream"),
        )

    async with make_http_client(request, settings) as client:
        response = await client.post(url, json=payload, headers=headers)
    if response.status_code >= 400:
        raise HTTPException(
            status_code=502,
            detail={
                "error": "deepseek_request_failed",
                "status_code": response.status_code,
                "body": response.text,
            },
        )
    return JSONResponse(response.json())
