from __future__ import annotations


def test_call_ended_webhook_persists_final_call_idempotently(client):
    payload = {
        "call_id": "call-ended-1",
        "caller_name": "Nino K.",
        "caller_phone": "CALLER_PHONE_PLACEHOLDER",
        "transcript": "assistant: Thank you for calling.\nuser: I need tax help.",
        "summary": "Caller asked for tax preparation help.",
        "primary_intent": "service_question",
        "extracted_details": {"service": "tax preparation"},
        "ended_at": "2026-06-02T20:00:00Z",
    }

    first = client.post("/api/vapi/events/call-ended", json=payload)
    second = client.post("/api/vapi/events/call-ended", json={**payload, "summary": "Updated summary."})

    assert first.status_code == 200
    assert second.status_code == 200
    calls = client.get("/api/calls").json()["calls"]
    assert len(calls) == 1
    assert calls[0]["summary"] == "Updated summary."
    assert calls[0]["extracted_details"] == {"service": "tax preparation"}


def test_call_lifecycle_booking_then_final_report_updates_one_call(client):
    client.post(
        "/api/vapi/tools/create-booking",
        json={
            "call_id": "call-life-1",
            "caller_name": "Nino K.",
            "caller_phone": "CALLER_PHONE_PLACEHOLDER",
            "service_reason": "Personal filing",
            "preferred_time": "Friday",
        },
    )

    response = client.post(
        "/api/vapi/events/call-ended",
        json={
            "call_id": "call-life-1",
            "transcript": "final transcript",
            "summary": "Booking requested.",
            "primary_intent": "booking",
        },
    )

    assert response.status_code == 200
    calls = client.get("/api/calls").json()["calls"]
    assert len(calls) == 1
    assert calls[0]["has_booking"] == 1
    detail = client.get(f"/api/calls/{calls[0]['id']}").json()
    assert detail["call"]["summary"] == "Booking requested."
    assert detail["bookings"][0]["service_reason"] == "Personal filing"
    assert detail["tool_events"][0]["tool_name"] == "create-booking"


def test_invalid_call_ended_payload_does_not_create_records(client):
    response = client.post(
        "/api/vapi/events/call-ended",
        json={"summary": "No call id"},
    )

    assert response.status_code == 422
    assert client.get("/api/calls").json()["calls"] == []
