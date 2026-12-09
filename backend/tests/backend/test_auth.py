from dataclasses import replace

from app.services.auth import ensure_bootstrap_users


def test_login_returns_bearer_token(client):
    response = client.post("/auth/login", data={"username": "admin", "password": "admin123"})

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["username"] == "admin"
    assert response.json()["role"] == "admin"
    assert response.json()["access_token"]


def test_current_user_endpoint_returns_logged_in_user(client, admin_token):
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {admin_token}"})

    assert response.status_code == 200
    assert response.json() == {"id": 1, "username": "admin", "role": "admin"}


def test_wrong_password_is_rejected(client):
    response = client.post("/auth/login", data={"username": "admin", "password": "wrong"})

    assert response.status_code == 401


def test_bootstrap_password_change_preserves_monitor_data(client, admin_token, monitor_payload):
    headers = {"Authorization": f"Bearer {admin_token}"}
    created = client.post("/monitors/", headers=headers, json=monitor_payload)
    assert created.status_code == 201

    updated_settings = replace(client.app.state.settings, admin_password="updated123")
    ensure_bootstrap_users(client.app.state.database_path, updated_settings)

    old_login = client.post("/auth/login", data={"username": "admin", "password": "admin123"})
    new_login = client.post("/auth/login", data={"username": "admin", "password": "updated123"})

    assert old_login.status_code == 401
    assert new_login.status_code == 200
    monitor_headers = {"Authorization": f"Bearer {new_login.json()['access_token']}"}
    assert client.get("/monitors/", headers=monitor_headers).json()[0]["id"] == created.json()["id"]
