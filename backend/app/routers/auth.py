from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm

from app.database import get_db
from app.schemas import UserOutput
from app.schemas_auth import TokenOutput
from app.services.auth import create_access_token, get_current_user, verify_password

router = APIRouter()


@router.post("/login", response_model=TokenOutput)
def login(
    request: Request,
    form: OAuth2PasswordRequestForm = Depends(),
    connection=Depends(get_db),
):
    user = connection.execute("SELECT * FROM users WHERE username = ?", (form.username,)).fetchone()
    if user is None or not verify_password(form.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный логин или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return {
        "access_token": create_access_token(user, request.app.state.settings),
        "username": user["username"],
        "role": user["role"],
    }


@router.get("/me", response_model=UserOutput)
def me(user=Depends(get_current_user)):
    return user
