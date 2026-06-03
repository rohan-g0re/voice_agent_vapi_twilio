from __future__ import annotations


class RecordingSmsService:
    def __init__(self):
        self.sent = []

    async def send_staff_alert(self, *, caller_name: str, caller_phone: str, urgency_reason: str) -> str:
        self.sent.append(
            {
                "caller_name": caller_name,
                "caller_phone": caller_phone,
                "urgency_reason": urgency_reason,
            }
        )
        return "sent"


def test_booking_tool_persists_booking_visible_in_queue(client):
    response = client.post(
        "/api/vapi/tools/create-booking",
        json={
            "call_id": "call-booking-1",
            "caller_name": "Nino K.",
            "caller_phone": "CALLER_PHONE_PLACEHOLDER",
            "service_reason": "Business tax planning",
            "preferred_time": "next Tuesday afternoon",
            "notes": "Owns a small restaurant",
        },
    )

    assert response.status_code == 200
    assert response.json()["ok"] is True

    queue = client.get("/api/bookings").json()["bookings"]
    assert len(queue) == 1
    assert queue[0]["caller_name"] == "Nino K."
    assert queue[0]["service_reason"] == "Business tax planning"


def test_booking_tool_rejects_missing_contact_without_partial_records(client):
    response = client.post(
        "/api/vapi/tools/create-booking",
        json={
            "call_id": "call-missing-contact",
            "caller_name": "Nino K.",
            "service_reason": "Personal filing",
            "preferred_time": "Friday",
        },
    )

    assert response.status_code == 422
    assert response.json()["detail"]["missing"] == ["caller_phone"]
    assert client.get("/api/bookings").json()["bookings"] == []
    assert client.get("/api/calls").json()["calls"] == []


def test_escalation_tool_creates_record_and_sends_sms_when_configured(client):
    sms = RecordingSmsService()
    client.app.state.sms_service = sms

    response = client.post(
        "/api/vapi/tools/create-escalation",
        json={
            "call_id": "call-escalation-1",
            "caller_name": "George M.",
            "caller_phone": "CALLER_PHONE_PLACEHOLDER",
            "urgency_reason": "IRS deadline notice due tomorrow",
            "raw_trigger_text": "The IRS says I have until tomorrow.",
        },
    )

    assert response.status_code == 200
    assert response.json()["sms_status"] == "sent"
    assert sms.sent == [
            {
                "caller_name": "George M.",
                "caller_phone": "CALLER_PHONE_PLACEHOLDER",
                "urgency_reason": "IRS deadline notice due tomorrow",
            }
    ]

    escalations = client.get("/api/escalations").json()["escalations"]
    assert len(escalations) == 1
    assert escalations[0]["sms_status"] == "sent"


def test_escalation_tool_records_not_configured_sms_without_credentials(client):
    response = client.post(
        "/api/vapi/tools/create-escalation",
        json={
            "call_id": "call-escalation-2",
            "caller_name": "Mariam",
            "caller_phone": "CALLER_PHONE_PLACEHOLDER",
            "urgency_reason": "Refund frozen",
        },
    )

    assert response.status_code == 200
    assert response.json()["sms_status"] == "not_configured"


def test_vapi_tool_payload_shape_returns_results_list(client):
    response = client.post(
        "/api/vapi/tools/create-booking",
        json={
            "message": {
                "call": {"id": "call-vapi-tool", "customer": {"number": "CALLER_PHONE_PLACEHOLDER"}},
                "toolCallList": [
                    {
                        "id": "tool-123",
                        "function": {
                            "name": "create_booking",
                            "arguments": {
                                "caller_name": "Tamar",
                                "service_reason": "Audit help",
                                "preferred_time": "Monday morning",
                            },
                        },
                    }
                ],
            }
        },
    )

    assert response.status_code == 200
    assert response.json()["results"][0]["toolCallId"] == "tool-123"
    assert response.json()["results"][0]["result"]["ok"] is True
