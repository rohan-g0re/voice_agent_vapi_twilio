from __future__ import annotations

import json
from typing import Any

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse

from app import database
from app.services.twilio_sms import TwilioSmsService


router = APIRouter(prefix="/api/vapi", tags=["vapi"])


def first_present(data: dict[str, Any], *keys: str) -> Any:
    for key in keys:
        value = data.get(key)
        if value not in (None, ""):
            return value
    return None


def call_id_from_payload(payload: dict[str, Any], args: dict[str, Any] | None = None) -> str | None:
    args = args or {}
    call = payload.get("call") or payload.get("message", {}).get("call") or {}
    customer = call.get("customer") or {}
    return first_present(
        args,
        "call_id",
        "vapi_call_id",
        "callId",
    ) or first_present(
        payload,
        "call_id",
        "vapi_call_id",
        "callId",
    ) or first_present(call, "id", "callId") or first_present(customer, "call_id")


def caller_phone_from_payload(payload: dict[str, Any], args: dict[str, Any] | None = None) -> str | None:
    args = args or {}
    call = payload.get("call") or payload.get("message", {}).get("call") or {}
    customer = call.get("customer") or {}
    return first_present(
        args,
        "caller_phone",
        "phone",
        "phone_number",
        "callback_phone",
        "best_callback_phone",
    ) or first_present(
        payload,
        "caller_phone",
        "phone",
        "phone_number",
    ) or first_present(customer, "number", "phoneNumber")


def caller_name_from_payload(payload: dict[str, Any], args: dict[str, Any] | None = None) -> str | None:
    args = args or {}
    call = payload.get("call") or payload.get("message", {}).get("call") or {}
    customer = call.get("customer") or {}
    return first_present(args, "caller_name", "name", "full_name") or first_present(
        payload,
        "caller_name",
        "name",
        "full_name",
    ) or first_present(customer, "name")


def extract_tool_call(payload: dict[str, Any]) -> tuple[str | None, dict[str, Any]]:
    message = payload.get("message") or {}
    tool_calls = message.get("toolCallList") or message.get("toolCalls") or payload.get("toolCallList")
    if isinstance(tool_calls, list) and tool_calls:
        tool_call = tool_calls[0]
        function = tool_call.get("function") or {}
        args = tool_call.get("arguments") or function.get("arguments") or {}
        if isinstance(args, str):
            try:
                args = json.loads(args)
            except json.JSONDecodeError as exc:
                raise HTTPException(
                    status_code=422,
                    detail={
                        "error": "invalid_tool_arguments",
                        "message": "Tool arguments must be valid JSON.",
                    },
                ) from exc
        if not isinstance(args, dict):
            raise HTTPException(
                status_code=422,
                detail={
                    "error": "invalid_tool_arguments",
                    "message": "Tool arguments must be an object.",
                },
            )
        return tool_call.get("id"), args
    return payload.get("tool_call_id") or payload.get("toolCallId"), payload


def vapi_tool_response(tool_call_id: str | None, result: dict[str, Any]) -> JSONResponse:
    if tool_call_id:
        return JSONResponse({"results": [{"toolCallId": tool_call_id, "result": result}]})
    return JSONResponse(result)


def require_fields(data: dict[str, Any], fields: list[str]) -> None:
    missing = [field for field in fields if data.get(field) in (None, "")]
    if missing:
        raise HTTPException(
            status_code=422,
            detail={
                "error": "missing_required_fields",
                "missing": missing,
            },
        )


@router.post("/tools/create-booking")
async def create_booking(request: Request, payload: dict[str, Any]) -> JSONResponse:
    tool_call_id, args = extract_tool_call(payload)
    normalized = {
        "call_id": call_id_from_payload(payload, args),
        "caller_name": caller_name_from_payload(payload, args),
        "caller_phone": caller_phone_from_payload(payload, args),
        "service_reason": first_present(args, "service_reason", "reason", "service", "appointment_reason"),
        "preferred_time": first_present(
            args,
            "preferred_time",
            "preferred_datetime",
            "preferred_date_time",
            "preferred_day_time",
            "preferred_date",
        ),
        "notes": first_present(args, "notes", "message", "additional_notes"),
    }
    require_fields(
        normalized,
        ["call_id", "caller_name", "caller_phone", "service_reason", "preferred_time"],
    )

    with database.transaction(request.app.state.settings.database_path) as connection:
        call_id = database.upsert_call(
            connection,
            vapi_call_id=normalized["call_id"],
            caller_name=normalized["caller_name"],
            caller_phone=normalized["caller_phone"],
            primary_intent="booking",
        )
        now = database.utc_now()
        cursor = connection.execute(
            """
            INSERT INTO bookings (
                call_id, caller_name, caller_phone, service_reason, preferred_time,
                notes, status, created_at, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, 'new', ?, ?)
            """,
            (
                call_id,
                normalized["caller_name"],
                normalized["caller_phone"],
                normalized["service_reason"],
                normalized["preferred_time"],
                normalized["notes"],
                now,
                now,
            ),
        )
        booking_id = int(cursor.lastrowid)
        result = {
            "ok": True,
            "booking_id": booking_id,
            "message": "Booking request captured. Staff will confirm availability.",
        }
        database.add_tool_event(
            connection,
            call_id=call_id,
            tool_name="create-booking",
            vapi_tool_call_id=tool_call_id,
            request_payload=payload,
            result=result,
        )
    return vapi_tool_response(tool_call_id, result)


@router.post("/tools/create-escalation")
async def create_escalation(request: Request, payload: dict[str, Any]) -> JSONResponse:
    tool_call_id, args = extract_tool_call(payload)
    normalized = {
        "call_id": call_id_from_payload(payload, args),
        "caller_name": caller_name_from_payload(payload, args),
        "caller_phone": caller_phone_from_payload(payload, args),
        "urgency_reason": first_present(args, "urgency_reason", "reason", "issue", "escalation_reason"),
        "raw_trigger_text": first_present(args, "raw_trigger_text", "trigger_text", "caller_words"),
    }
    require_fields(
        normalized,
        ["call_id", "caller_name", "caller_phone", "urgency_reason"],
    )

    sms_service = getattr(request.app.state, "sms_service", TwilioSmsService(request.app.state.settings))
    sms_status = await sms_service.send_staff_alert(
        caller_name=normalized["caller_name"],
        caller_phone=normalized["caller_phone"],
        urgency_reason=normalized["urgency_reason"],
    )

    with database.transaction(request.app.state.settings.database_path) as connection:
        call_id = database.upsert_call(
            connection,
            vapi_call_id=normalized["call_id"],
            caller_name=normalized["caller_name"],
            caller_phone=normalized["caller_phone"],
            primary_intent="urgent_escalation",
        )
        now = database.utc_now()
        cursor = connection.execute(
            """
            INSERT INTO escalations (
                call_id, caller_name, caller_phone, urgency_reason, raw_trigger_text,
                sms_status, status, created_at, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, 'new', ?, ?)
            """,
            (
                call_id,
                normalized["caller_name"],
                normalized["caller_phone"],
                normalized["urgency_reason"],
                normalized["raw_trigger_text"],
                sms_status,
                now,
                now,
            ),
        )
        escalation_id = int(cursor.lastrowid)
        result = {
            "ok": True,
            "escalation_id": escalation_id,
            "sms_status": sms_status,
            "message": "Urgent message captured for staff review.",
        }
        database.add_tool_event(
            connection,
            call_id=call_id,
            tool_name="create-escalation",
            vapi_tool_call_id=tool_call_id,
            request_payload=payload,
            result=result,
        )
    return vapi_tool_response(tool_call_id, result)


def transcript_from_event(message: dict[str, Any], payload: dict[str, Any]) -> str | None:
    transcript = first_present(payload, "transcript") or first_present(message, "transcript")
    if transcript:
        return transcript

    artifacts = message.get("artifact") or message.get("artifacts") or {}
    if isinstance(artifacts, dict) and artifacts.get("transcript"):
        return artifacts["transcript"]

    messages = artifacts.get("messages") if isinstance(artifacts, dict) else None
    if isinstance(messages, list):
        lines = []
        for item in messages:
            role = item.get("role", "speaker")
            content = item.get("message") or item.get("content")
            if content:
                lines.append(f"{role}: {content}")
        return "\n".join(lines) if lines else None
    return None


@router.post("/events/call-ended")
async def call_ended(request: Request, payload: dict[str, Any]) -> dict[str, Any]:
    message = payload.get("message") or {}
    call = payload.get("call") or message.get("call") or {}
    customer = call.get("customer") or {}
    analysis = message.get("analysis") or payload.get("analysis") or {}
    extracted_details = first_present(payload, "extracted_details", "metadata") or analysis.get("structuredData") or {}
    vapi_call_id = (
        first_present(payload, "call_id", "vapi_call_id", "callId")
        or first_present(call, "id", "callId")
    )
    if not vapi_call_id:
        raise HTTPException(
            status_code=422,
            detail={"error": "missing_required_fields", "missing": ["call_id"]},
        )

    with database.transaction(request.app.state.settings.database_path) as connection:
        call_id = database.upsert_call(
            connection,
            vapi_call_id=vapi_call_id,
            caller_phone=first_present(payload, "caller_phone", "phone") or first_present(customer, "number"),
            caller_name=first_present(payload, "caller_name", "name") or first_present(customer, "name"),
            status=first_present(payload, "status") or "ended",
            transcript=transcript_from_event(message, payload),
            summary=first_present(payload, "summary") or message.get("summary") or analysis.get("summary"),
            started_at=first_present(payload, "started_at") or call.get("startedAt"),
            ended_at=first_present(payload, "ended_at") or call.get("endedAt") or database.utc_now(),
            primary_intent=first_present(payload, "primary_intent", "intent") or analysis.get("primaryIntent"),
            extracted_details=extracted_details if isinstance(extracted_details, dict) else {},
        )
    return {"ok": True, "call_id": call_id}
