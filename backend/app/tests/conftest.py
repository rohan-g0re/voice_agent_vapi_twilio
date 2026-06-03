from __future__ import annotations

from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from app.config import load_settings
from app.main import create_app


@pytest.fixture
def settings(tmp_path):
    return replace(
        load_settings(),
        database_path=str(tmp_path / "test.db"),
        deepseek_api_key="test-deepseek-key",
        staff_alert_phone=None,
        twilio_account_sid=None,
        twilio_auth_token=None,
        twilio_from_phone=None,
    )


@pytest.fixture
def client(settings):
    app = create_app(settings)
    with TestClient(app) as test_client:
        yield test_client
