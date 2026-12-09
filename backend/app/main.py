import asyncio
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI

from app.config import Settings, settings as default_settings
from app.database import initialize_database
from app.routers import alerts, auth, checks, monitors
from app.services.auth import ensure_bootstrap_users
from app.services.monitoring import scheduler_loop


def create_app(
    database_path: str | Path | None = None,
    app_settings: Settings | None = None,
    check_transport=None,
) -> FastAPI:
    resolved_settings = app_settings or default_settings
    resolved_database_path = str(database_path or resolved_settings.database_path)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        initialize_database(app.state.database_path)
        ensure_bootstrap_users(app.state.database_path, app.state.settings)
        scheduler_task = None
        if app.state.settings.enable_scheduler:
            scheduler_task = asyncio.create_task(scheduler_loop(app))
        try:
            yield
        finally:
            if scheduler_task:
                scheduler_task.cancel()
                try:
                    await scheduler_task
                except asyncio.CancelledError:
                    pass

    app = FastAPI(title="AppMonitor API", version="1.0.0", lifespan=lifespan)
    app.state.settings = resolved_settings
    app.state.database_path = resolved_database_path
    app.state.check_transport = check_transport
    app.include_router(auth.router, prefix="/auth", tags=["auth"])
    app.include_router(monitors.router, prefix="/monitors", tags=["monitors"])
    app.include_router(checks.router, tags=["checks"])
    app.include_router(alerts.router, prefix="/alerts", tags=["alerts"])

    @app.get("/health", tags=["health"])
    def health_check():
        return {"status": "ok", "service": "AppMonitor API"}

    return app


app = create_app()
