import base64
import binascii
import hashlib
import hmac
import json
import secrets
import time

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer

from app.database import get_db

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")
PBKDF2_ITERATIONS = 310_000


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, PBKDF2_ITERATIONS)
    return "pbkdf2_sha256${}${}${}".format(
        PBKDF2_ITERATIONS,
        base64.urlsafe_b64encode(salt).decode(),
        base64.urlsafe_b64encode(digest).decode(),
    )


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        algorithm, rounds, salt_text, digest_text = stored_hash.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False
        salt = base64.urlsafe_b64decode(salt_text.encode())
        expected = base64.urlsafe_b64decode(digest_text.encode())
        actual = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, int(rounds))
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False


def ensure_bootstrap_users(database_path: str, settings) -> None:
    users = (
        (settings.admin_username, settings.admin_password, "admin"),
        (settings.second_admin_username, settings.second_admin_password, "admin"),
        (settings.superadmin_username, settings.superadmin_password, "super_admin"),
    )
    from app.database import connection_scope

    with connection_scope(database_path) as connection:
        for username, password, role in users:
            existing = connection.execute(
                "SELECT id, password_hash, role FROM users WHERE username = ?", (username,)
            ).fetchone()
            if existing is None:
                connection.execute(
                    "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                    (username, hash_password(password), role),
                )
            elif existing["role"] != role or not verify_password(password, existing["password_hash"]):
                connection.execute(
                    "UPDATE users SET password_hash = ?, role = ? WHERE id = ?",
                    (hash_password(password), role, existing["id"]),
                )


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def create_access_token(user, settings) -> str:
    now = int(time.time())
    header = _b64url(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode())
    payload = _b64url(json.dumps({
        "sub": str(user["id"]),
        "username": user["username"],
        "role": user["role"],
        "iat": now,
        "exp": now + settings.token_expire_minutes * 60,
    }, separators=(",", ":")).encode())
    signing_input = f"{header}.{payload}".encode()
    signature = hmac.new(settings.secret_key.encode(), signing_input, hashlib.sha256).digest()
    return f"{header}.{payload}.{_b64url(signature)}"


def decode_access_token(token: str, settings) -> dict:
    try:
        header, payload, signature = token.split(".")
        signing_input = f"{header}.{payload}".encode()
        expected = hmac.new(settings.secret_key.encode(), signing_input, hashlib.sha256).digest()
        padded_signature = signature + "=" * (-len(signature) % 4)
        if not hmac.compare_digest(expected, base64.urlsafe_b64decode(padded_signature)):
            raise ValueError("signature")
        payload += "=" * (-len(payload) % 4)
        claims = json.loads(base64.urlsafe_b64decode(payload))
        if int(claims.get("exp", 0)) <= int(time.time()):
            raise ValueError("expired")
        if claims.get("role") not in ("admin", "super_admin"):
            raise ValueError("role")
        return claims
    except (ValueError, TypeError, json.JSONDecodeError, binascii.Error):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Недействительный или истёкший токен")


def get_current_user(
    request: Request,
    token: str = Depends(oauth2_scheme),
    connection=Depends(get_db),
):
    claims = decode_access_token(token, request.app.state.settings)
    user = connection.execute("SELECT id, username, role FROM users WHERE id = ?", (claims["sub"],)).fetchone()
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Пользователь не найден")
    return dict(user)
