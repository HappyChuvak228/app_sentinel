import httpx
import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


@pytest.fixture
def app(tmp_path):
    settings = Settings(
        secret_key="test-signing-key-that-is-long-enough",
        admin_username="admin",
        admin_password="admin123",
        second_admin_username="admin2",
        second_admin_password="admin123",
        superadmin_username="superadmin",
        superadmin_password="super123",
        database_path=str(tmp_path / "test.sqlite3"),
        token_expire_minutes=60,
        check_timeout_seconds=1,
        scheduler_poll_seconds=1,
        enable_scheduler=False,
    )
    transport = httpx.MockTransport(lambda request: httpx.Response(200, request=request))
    return create_app(app_settings=settings, check_transport=transport)


@pytest.fixture
def client(app):
    with TestClient(app) as test_client:
        yield test_client


def login(client, username="admin", password="admin123"):
    response = client.post("/auth/login", data={"username": username, "password": password})
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


@pytest.fixture
def admin_token(client):
    return login(client)


@pytest.fixture
def superadmin_token(client):
    return login(client, "superadmin", "super123")


@pytest.fixture
def second_admin_token(client):
    return login(client, "admin2", "admin123")


@pytest.fixture
def monitor_payload():
    return {
        "name": "Тестовый сервис",
        "description": "Описание должно сохраниться в базе данных",
        "url": "https://example.com/health",
        "method": "GET",
        "expected_status": 200,
        "check_interval_seconds": 60,
        "is_enabled": True,
    }
