from fastapi import APIRouter, Depends, HTTPException, Request

from app.database import get_db
from app.routers.monitors import _output, _visible_monitor
from app.schemas import MonitorOutput
from app.services.auth import get_current_user
from app.services.monitoring import check_monitor

router = APIRouter()


@router.post("/monitors/{monitor_id}/check", response_model=MonitorOutput)
async def run_monitor_check(
    monitor_id: int,
    request: Request,
    connection=Depends(get_db),
    user=Depends(get_current_user),
):
    monitor = _visible_monitor(connection, monitor_id, user)
    await check_monitor(request.app, monitor)
    updated = connection.execute("SELECT * FROM monitors WHERE id = ?", (monitor_id,)).fetchone()
    if updated is None:
        raise HTTPException(status_code=404, detail="Монитор не найден")
    return _output(dict(updated))
