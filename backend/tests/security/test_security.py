def test_monitor_routes_require_authentication(client):
    response = client.get("/monitors/")

    assert response.status_code == 401


def test_invalid_bearer_token_is_rejected(client):
    response = client.get("/monitors/", headers={"Authorization": "Bearer invalid.token.value"})

    assert response.status_code == 401


def test_admin_cannot_read_another_admins_monitor(client, admin_token, superadmin_token, monitor_payload):
    super_headers = {"Authorization": f"Bearer {superadmin_token}"}
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    created = client.post("/monitors/", headers=super_headers, json=monitor_payload)
    monitor_id = created.json()["id"]

    assert client.get("/monitors/", headers=admin_headers).json() == []
    assert client.get(f"/monitors/{monitor_id}", headers=admin_headers).status_code == 404


def test_superadmin_can_see_another_admins_monitor(client, admin_token, superadmin_token, monitor_payload):
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    super_headers = {"Authorization": f"Bearer {superadmin_token}"}
    created = client.post("/monitors/", headers=admin_headers, json=monitor_payload)
    assert created.status_code == 201

    visible = client.get("/monitors/", headers=super_headers)

    assert visible.status_code == 200
    assert visible.json()[0]["id"] == created.json()["id"]


def test_second_admin_can_sign_in_and_superadmin_can_see_their_monitor(
    client, second_admin_token, superadmin_token, monitor_payload
):
    second_admin_headers = {"Authorization": f"Bearer {second_admin_token}"}
    super_headers = {"Authorization": f"Bearer {superadmin_token}"}
    created = client.post("/monitors/", headers=second_admin_headers, json=monitor_payload)
    assert created.status_code == 201

    visible = client.get("/monitors/", headers=super_headers)

    assert visible.status_code == 200
    assert any(item["id"] == created.json()["id"] for item in visible.json())


def test_private_network_targets_are_rejected(client, admin_token):
    response = client.post(
        "/monitors/",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"name": "Local", "url": "http://127.0.0.1:8000"},
    )

    assert response.status_code == 422


def test_passwords_are_stored_as_hashes(client, admin_token):
    connection = client.app.state.database_path
    import sqlite3

    with sqlite3.connect(connection) as database:
        password_hash = database.execute("SELECT password_hash FROM users WHERE username = 'admin'").fetchone()[0]

    assert password_hash.startswith("pbkdf2_sha256$")
    assert "admin123" not in password_hash
