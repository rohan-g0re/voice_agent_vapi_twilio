from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app import database
from app.api.dashboard import router as dashboard_router
from app.api.vapi import router as vapi_router
from app.config import Settings, load_settings
from app.services.deepseek_proxy import proxy_chat_completion
from app.services.twilio_sms import TwilioSmsService


def create_app(settings: Settings | None = None) -> FastAPI:
    resolved_settings = settings or load_settings()
    database.init_db(resolved_settings.database_path)

    app = FastAPI(title="RamGrows Voice Front Desk API", version="0.1.0")
    app.state.settings = resolved_settings
    app.state.sms_service = TwilioSmsService(resolved_settings)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[resolved_settings.frontend_origin, "http://localhost:3000"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/api/llm/chat/completions")
    async def chat_completions(request: Request, payload: dict):
        return await proxy_chat_completion(request, payload)

    app.include_router(vapi_router)
    app.include_router(dashboard_router)
    return app


app = create_app()
