from __future__ import annotations

import json
from typing import Any

from fastapi import APIRouter, HTTPException, Request

from app import database


router = APIRouter(prefix="/api", tags=["dashboard"])


def load_json(raw: str | None, fallback: Any) -> Any:
    if not raw:
        return fallback
    return json.loads(raw)


def query_one(request: Request, sql: str, params: tuple[Any, ...]) -> dict[str, Any] | None:
    with database.connect(request.app.state.settings.database_path) as connection:
        row = connection.execute(sql, params).fetchone()
    return database.row_to_dict(row)


@router.get("/calls")
async def list_calls(request: Request) -> dict[str, Any]:
    with database.connect(request.app.state.settings.database_path) as connection:
        rows = connection.execute(
            """
            SELECT
                calls.*,
                EXISTS(SELECT 1 FROM bookings WHERE bookings.call_id = calls.id) AS has_booking,
                EXISTS(SELECT 1 FROM escalations WHERE escalations.call_id = calls.id) AS has_escalation
            FROM calls
            ORDER BY has_escalation DESC, COALESCE(ended_at, updated_at, created_at) DESC
            LIMIT 100
            """
        ).fetchall()
    return {"calls": database.rows_to_dicts(rows)}


@router.get("/calls/{call_id}")
async def get_call(request: Request, call_id: int) -> dict[str, Any]:
    with database.connect(request.app.state.settings.database_path) as connection:
        call = database.row_to_dict(
            connection.execute("SELECT * FROM calls WHERE id = ?", (call_id,)).fetchone()
        )
        if call is None:
            raise HTTPException(status_code=404, detail={"error": "call_not_found"})
        bookings = database.rows_to_dicts(
            connection.execute(
                "SELECT * FROM bookings WHERE call_id = ? ORDER BY created_at DESC",
                (call_id,),
            ).fetchall()
        )
        escalations = database.rows_to_dicts(
            connection.execute(
                "SELECT * FROM escalations WHERE call_id = ? ORDER BY created_at DESC",
                (call_id,),
            ).fetchall()
        )
        tool_events = [
            {
                **dict(row),
                "request_payload": load_json(row["request_payload_json"], {}),
                "result": load_json(row["result_json"], None),
            }
            for row in connection.execute(
                """
                SELECT id, tool_name, vapi_tool_call_id, request_payload_json,
                    result_json, error, created_at
                FROM tool_events
                WHERE call_id = ?
                ORDER BY created_at DESC
                """,
                (call_id,),
            ).fetchall()
        ]
        for event in tool_events:
            event.pop("request_payload_json", None)
            event.pop("result_json", None)
    return {
        "call": call,
        "bookings": bookings,
        "escalations": escalations,
        "tool_events": tool_events,
    }


@router.get("/bookings")
async def list_bookings(request: Request) -> dict[str, Any]:
    with database.connect(request.app.state.settings.database_path) as connection:
        rows = connection.execute(
            """
            SELECT bookings.*, calls.vapi_call_id, calls.summary, calls.primary_intent
            FROM bookings
            JOIN calls ON calls.id = bookings.call_id
            ORDER BY bookings.created_at DESC
            LIMIT 100
            """
        ).fetchall()
    return {"bookings": database.rows_to_dicts(rows)}


@router.get("/escalations")
async def list_escalations(request: Request) -> dict[str, Any]:
    with database.connect(request.app.state.settings.database_path) as connection:
        rows = connection.execute(
            """
            SELECT escalations.*, calls.vapi_call_id, calls.summary, calls.primary_intent
            FROM escalations
            JOIN calls ON calls.id = escalations.call_id
            ORDER BY escalations.created_at DESC
            LIMIT 100
            """
        ).fetchall()
    return {"escalations": database.rows_to_dicts(rows)}
