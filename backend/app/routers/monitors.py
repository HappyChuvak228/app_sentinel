from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.database import get_db
from app.schemas import MonitorInput, MonitorOutput
from app.services.auth import get_current_user

router = APIRouter()


def _visible_monitor(connection, monitor_id: int, user: dict):
    if user["role"] == "super_admin":
        row = connection.execute("SELECT * FROM monitors WHERE id = ?", (monitor_id,)).fetchone()
    else:
        row = connection.execute(
            "SELECT * FROM monitors WHERE id = ? AND owner_id = ?", (monitor_id, user["id"])
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Монитор не найден")
    return dict(row)


def _output(row):
    return {**row, "is_enabled": bool(row["is_enabled"]),
            "is_up": None if row["is_up"] is None else bool(row["is_up"])}


@router.get("/", response_model=list[MonitorOutput])
def list_monitors(connection=Depends(get_db), user=Depends(get_current_user)):
    if user["role"] == "super_admin":
        rows = connection.execute("SELECT * FROM monitors ORDER BY id DESC").fetchall()
    else:
        rows = connection.execute(
            "SELECT * FROM monitors WHERE owner_id = ? ORDER BY id DESC", (user["id"],)
        ).fetchall()
    return [_output(dict(row)) for row in rows]


@router.get("/{monitor_id}", response_model=MonitorOutput)
def get_monitor(monitor_id: int, connection=Depends(get_db), user=Depends(get_current_user)):
    return _output(_visible_monitor(connection, monitor_id, user))


@router.post("/", response_model=MonitorOutput, status_code=status.HTTP_201_CREATED)
def create_monitor(payload: MonitorInput, connection=Depends(get_db), user=Depends(get_current_user)):
    data = payload.model_dump()
    data["url"] = str(data["url"])
    cursor = connection.execute(
        """INSERT INTO monitors
           (owner_id, name, description, url, method, expected_status, check_interval_seconds, is_enabled)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (user["id"], data["name"], data["description"], data["url"], data["method"],
         data["expected_status"], data["check_interval_seconds"], int(data["is_enabled"])),
    )
    row = connection.execute("SELECT * FROM monitors WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return _output(dict(row))


@router.put("/{monitor_id}", response_model=MonitorOutput)
def update_monitor(
    monitor_id: int,
    payload: MonitorInput,
    connection=Depends(get_db),
    user=Depends(get_current_user),
):
    _visible_monitor(connection, monitor_id, user)
    data = payload.model_dump()
    data["url"] = str(data["url"])
    connection.execute(
        """UPDATE monitors SET name = ?, description = ?, url = ?, method = ?, expected_status = ?,
           check_interval_seconds = ?, is_enabled = ?, updated_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
           WHERE id = ?""",
        (data["name"], data["description"], data["url"], data["method"], data["expected_status"],
         data["check_interval_seconds"], int(data["is_enabled"]), monitor_id),
    )
    row = connection.execute("SELECT * FROM monitors WHERE id = ?", (monitor_id,)).fetchone()
    return _output(dict(row))


@router.delete("/{monitor_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_monitor(monitor_id: int, connection=Depends(get_db), user=Depends(get_current_user)):
    _visible_monitor(connection, monitor_id, user)
    connection.execute("DELETE FROM monitors WHERE id = ?", (monitor_id,))
    return Response(status_code=status.HTTP_204_NO_CONTENT)


