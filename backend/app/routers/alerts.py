from fastapi import APIRouter, Depends

from app.database import get_db
from app.schemas import AlertOutput
from app.services.auth import get_current_user

router = APIRouter()


@router.get("/", response_model=list[AlertOutput])
def list_alerts(connection=Depends(get_db), user=Depends(get_current_user)):
    if user["role"] == "super_admin":
        rows = connection.execute("SELECT * FROM alerts ORDER BY id DESC LIMIT 200").fetchall()
    else:
        rows = connection.execute(
            "SELECT * FROM alerts WHERE owner_id = ? ORDER BY id DESC LIMIT 200", (user["id"],)
        ).fetchall()
    return [{**dict(row), "is_resolved": bool(row["is_resolved"])} for row in rows]
