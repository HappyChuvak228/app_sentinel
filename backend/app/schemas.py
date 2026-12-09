from typing import Literal
from urllib.parse import urlsplit
import ipaddress

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field, field_validator


def validate_monitor_url(value: AnyHttpUrl) -> AnyHttpUrl:
    parsed = urlsplit(str(value))
    hostname = (parsed.hostname or "").lower().rstrip(".")
    if not hostname or parsed.username or parsed.password:
        raise ValueError("Укажи корректный публичный HTTP или HTTPS адрес")
    if hostname == "localhost" or hostname.endswith(".localhost") or hostname.endswith(".local"):
        raise ValueError("Локальные адреса нельзя добавлять в мониторинг")
    try:
        ip = ipaddress.ip_address(hostname)
        if not ip.is_global:
            raise ValueError("Частные и локальные IP-адреса нельзя добавлять в мониторинг")
    except ValueError as exc:
        if "нельзя добавлять" in str(exc):
            raise
    return value


class MonitorInput(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str = Field(default="", max_length=1000)
    url: AnyHttpUrl
    method: Literal["GET", "HEAD", "POST"] = "GET"
    expected_status: int = Field(default=200, ge=100, le=599)
    check_interval_seconds: int = Field(default=60, ge=10, le=86400)
    is_enabled: bool = True

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Название не может быть пустым")
        return value

    @field_validator("url")
    @classmethod
    def public_url_only(cls, value: AnyHttpUrl) -> AnyHttpUrl:
        return validate_monitor_url(value)


class MonitorOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
    url: str
    method: str
    expected_status: int
    check_interval_seconds: int
    is_enabled: bool
    is_up: bool | None
    last_status_code: int | None
    last_response_time_ms: float | None
    last_checked_at: str | None
    last_error: str | None = None


class UserOutput(BaseModel):
    id: int
    username: str
    role: Literal["admin", "super_admin"]


class AlertOutput(BaseModel):
    id: int
    monitor_id: int
    message: str
    status_code: int | None
    created_at: str
    is_resolved: bool
