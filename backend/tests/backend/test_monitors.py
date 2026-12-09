def test_monitor_crud_persists_description(client, admin_token, monitor_payload):
    headers = {"Authorization": f"Bearer {admin_token}"}
    created = client.post("/monitors/", headers=headers, json=monitor_payload)
    assert created.status_code == 201, created.text
    monitor = created.json()
    assert monitor["description"] == monitor_payload["description"]

    listed = client.get("/monitors/", headers=headers)
    assert listed.status_code == 200
    assert listed.json()[0]["description"] == monitor_payload["description"]

    updated_payload = {**monitor_payload, "description": "Обновлённое описание"}
    updated = client.put(f"/monitors/{monitor['id']}", headers=headers, json=updated_payload)
    assert updated.status_code == 200
    assert updated.json()["description"] == "Обновлённое описание"

    deleted = client.delete(f"/monitors/{monitor['id']}", headers=headers)
    assert deleted.status_code == 204
    assert client.get("/monitors/", headers=headers).json() == []


def test_manual_check_saves_result(client, admin_token, monitor_payload):
    headers = {"Authorization": f"Bearer {admin_token}"}
    monitor = client.post("/monitors/", headers=headers, json=monitor_payload).json()

    checked = client.post(f"/monitors/{monitor['id']}/check", headers=headers)

    assert checked.status_code == 200, checked.text
    assert checked.json()["is_up"] is True
    assert checked.json()["last_status_code"] == 200
    assert checked.json()["last_checked_at"]


def test_failed_check_creates_alert(client, admin_token, monitor_payload):
    import httpx

    client.app.state.check_transport = httpx.MockTransport(
        lambda request: httpx.Response(503, request=request)
    )
    headers = {"Authorization": f"Bearer {admin_token}"}
    monitor = client.post("/monitors/", headers=headers, json=monitor_payload).json()

    checked = client.post(f"/monitors/{monitor['id']}/check", headers=headers)

    assert checked.status_code == 200
    assert checked.json()["is_up"] is False
    assert checked.json()["last_status_code"] == 503
    alerts = client.get("/alerts/", headers=headers)
    assert len(alerts.json()) == 1
    assert alerts.json()[0]["monitor_id"] == monitor["id"]
