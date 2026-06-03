from __future__ import annotations

import httpx

from app.config import Settings


class TwilioSmsService:
    def __init__(self, settings: Settings):
        self.settings = settings

    async def send_staff_alert(
        self,
        *,
        caller_name: str,
        caller_phone: str,
        urgency_reason: str,
    ) -> str:
        if not self.settings.twilio_configured:
            return "not_configured"

        url = (
            "https://api.twilio.com/2010-04-01/Accounts/"
            f"{self.settings.twilio_account_sid}/Messages.json"
        )
        body = (
            "Urgent RamGrows call: "
            f"{caller_name} ({caller_phone}) - {urgency_reason}"
        )
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                response = await client.post(
                    url,
                    data={
                        "To": self.settings.staff_alert_phone,
                        "From": self.settings.twilio_from_phone,
                        "Body": body,
                    },
                    auth=(self.settings.twilio_account_sid, self.settings.twilio_auth_token),
                )
                response.raise_for_status()
            return "sent"
        except httpx.HTTPError as exc:
            return f"failed:{exc.__class__.__name__}"
