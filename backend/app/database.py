from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Iterator


SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS calls (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vapi_call_id TEXT UNIQUE,
    caller_phone TEXT,
    caller_name TEXT,
    status TEXT NOT NULL DEFAULT 'in_progress',
    transcript TEXT,
    summary TEXT,
    started_at TEXT,
    ended_at TEXT,
    primary_intent TEXT,
    extracted_details_json TEXT NOT NULL DEFAULT '{}',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    call_id INTEGER NOT NULL REFERENCES calls(id) ON DELETE CASCADE,
    caller_name TEXT NOT NULL,
    caller_phone TEXT NOT NULL,
    service_reason TEXT NOT NULL,
    preferred_time TEXT NOT NULL,
    notes TEXT,
    status TEXT NOT NULL DEFAULT 'new',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS escalations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    call_id INTEGER NOT NULL REFERENCES calls(id) ON DELETE CASCADE,
    caller_name TEXT NOT NULL,
    caller_phone TEXT NOT NULL,
    urgency_reason TEXT NOT NULL,
    raw_trigger_text TEXT,
    sms_status TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'new',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS tool_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    call_id INTEGER REFERENCES calls(id) ON DELETE SET NULL,
    tool_name TEXT NOT NULL,
    vapi_tool_call_id TEXT,
    request_payload_json TEXT NOT NULL,
    result_json TEXT,
    error TEXT,
    created_at TEXT NOT NULL
);
"""


def utc_now() -> str:
    return datetime.now(UTC).isoformat()


def connect(database_path: str) -> sqlite3.Connection:
    db_file = Path(database_path)
    if database_path != ":memory:":
        db_file.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db(database_path: str) -> None:
    with connect(database_path) as connection:
        connection.executescript(SCHEMA)


@contextmanager
def transaction(database_path: str) -> Iterator[sqlite3.Connection]:
    connection = connect(database_path)
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    if row is None:
        return None
    data = dict(row)
    if "extracted_details_json" in data:
        raw_details = data.pop("extracted_details_json") or "{}"
        data["extracted_details"] = json.loads(raw_details)
    return data


def rows_to_dicts(rows: list[sqlite3.Row]) -> list[dict[str, Any]]:
    return [row_to_dict(row) for row in rows if row is not None]


def json_dump(data: Any) -> str:
    return json.dumps(data, ensure_ascii=True, sort_keys=True)


def upsert_call(
    connection: sqlite3.Connection,
    *,
    vapi_call_id: str,
    caller_phone: str | None = None,
    caller_name: str | None = None,
    status: str = "in_progress",
    transcript: str | None = None,
    summary: str | None = None,
    started_at: str | None = None,
    ended_at: str | None = None,
    primary_intent: str | None = None,
    extracted_details: dict[str, Any] | None = None,
) -> int:
    now = utc_now()
    connection.execute(
        """
        INSERT INTO calls (
            vapi_call_id, caller_phone, caller_name, status, transcript, summary,
            started_at, ended_at, primary_intent, extracted_details_json, created_at, updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(vapi_call_id) DO UPDATE SET
            caller_phone = COALESCE(excluded.caller_phone, calls.caller_phone),
            caller_name = COALESCE(excluded.caller_name, calls.caller_name),
            status = excluded.status,
            transcript = COALESCE(excluded.transcript, calls.transcript),
            summary = COALESCE(excluded.summary, calls.summary),
            started_at = COALESCE(excluded.started_at, calls.started_at),
            ended_at = COALESCE(excluded.ended_at, calls.ended_at),
            primary_intent = COALESCE(excluded.primary_intent, calls.primary_intent),
            extracted_details_json = CASE
                WHEN excluded.extracted_details_json = '{}' THEN calls.extracted_details_json
                ELSE excluded.extracted_details_json
            END,
            updated_at = excluded.updated_at
        """,
        (
            vapi_call_id,
            caller_phone,
            caller_name,
            status,
            transcript,
            summary,
            started_at,
            ended_at,
            primary_intent,
            json_dump(extracted_details or {}),
            now,
            now,
        ),
    )
    row = connection.execute(
        "SELECT id FROM calls WHERE vapi_call_id = ?",
        (vapi_call_id,),
    ).fetchone()
    if row is None:
        raise RuntimeError("Failed to upsert call")
    return int(row["id"])


def add_tool_event(
    connection: sqlite3.Connection,
    *,
    call_id: int | None,
    tool_name: str,
    vapi_tool_call_id: str | None,
    request_payload: dict[str, Any],
    result: dict[str, Any] | None = None,
    error: str | None = None,
) -> int:
    cursor = connection.execute(
        """
        INSERT INTO tool_events (
            call_id, tool_name, vapi_tool_call_id, request_payload_json,
            result_json, error, created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            call_id,
            tool_name,
            vapi_tool_call_id,
            json_dump(request_payload),
            json_dump(result) if result is not None else None,
            error,
            utc_now(),
        ),
    )
    return int(cursor.lastrowid)
