import asyncio
from datetime import datetime, timezone
import ipaddress
import socket
from urllib.parse import urlsplit

import httpx

from app.database import connection_scope


def _resolve_public_target(url: str) -> None:
    parsed = urlsplit(url)
    hostname = parsed.hostname
    if parsed.scheme not in {"http", "https"} or not hostname:
        raise ValueError("Разрешены только HTTP и HTTPS адреса")
    if hostname == "localhost" or hostname.endswith((".localhost", ".local")):
        raise ValueError("Проверка локальных адресов запрещена")

    try:
        addresses = [ipaddress.ip_address(hostname)]
    except ValueError:
        try:
            addresses = [ipaddress.ip_address(info[4][0]) for info in socket.getaddrinfo(hostname, None, type=socket.SOCK_STREAM)]
        except OSError as exc:
            raise ValueError("Не удалось определить адрес сайта") from exc

    if not addresses or any(not address.is_global for address in addresses):
        raise ValueError("Проверка частных и локальных IP-адресов запрещена")


async def check_monitor(app, monitor: dict) -> dict:
    started = asyncio.get_running_loop().time()
    status_code = None
    error = None
    try:
        # Unit tests can inject a MockTransport. Real requests always pass the SSRF guard.
        if app.state.check_transport is None:
            await asyncio.to_thread(_resolve_public_target, monitor["url"])
        async with httpx.AsyncClient(
            transport=app.state.check_transport,
            timeout=app.state.settings.check_timeout_seconds,
            follow_redirects=False,
        ) as client:
            response = await client.request(monitor["method"], monitor["url"])
        status_code = response.status_code
        is_up = status_code == monitor["expected_status"]
        if not is_up:
            error = f"Ожидался HTTP {monitor['expected_status']}, получен {status_code}"
    except (httpx.HTTPError, ValueError) as exc:
        is_up = False
        error = str(exc)[:500]

    elapsed_ms = round((asyncio.get_running_loop().time() - started) * 1000, 2)
    checked_at = datetime.now(timezone.utc).isoformat()
    with connection_scope(app.state.database_path) as connection:
        connection.execute(
            """UPDATE monitors SET is_up = ?, last_status_code = ?, last_response_time_ms = ?,
               last_checked_at = ?, last_error = ?, updated_at = ? WHERE id = ?""",
            (int(is_up), status_code, elapsed_ms, checked_at, error, checked_at, monitor["id"]),
        )
        if not is_up:
            connection.execute(
                "INSERT INTO alerts (monitor_id, owner_id, message, status_code) VALUES (?, ?, ?, ?)",
                (monitor["id"], monitor["owner_id"], error or "Сайт недоступен", status_code),
            )
    return {"is_up": is_up, "last_status_code": status_code, "last_response_time_ms": elapsed_ms,
            "last_checked_at": checked_at, "last_error": error}


async def scheduler_loop(app) -> None:
    while True:
        now = datetime.now(timezone.utc)
        with connection_scope(app.state.database_path) as connection:
            rows = connection.execute("SELECT * FROM monitors WHERE is_enabled = 1").fetchall()
        for row in rows:
            monitor = dict(row)
            last_checked = monitor["last_checked_at"]
            due = last_checked is None
            if last_checked:
                try:
                    due = (now - datetime.fromisoformat(last_checked)).total_seconds() >= monitor["check_interval_seconds"]
                except ValueError:
                    due = True
            if due:
                await check_monitor(app, monitor)
        await asyncio.sleep(app.state.settings.scheduler_poll_seconds)
