from fastapi import FastAPI

from app.config import Settings
from app.db import make_sessionmaker
from app.routers import appointments, health, patients


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()
    app = FastAPI(title="Clinic Appointments API")
    app.state.sessionmaker = make_sessionmaker(settings.database_url)
    app.include_router(health.router)
    app.include_router(patients.router)
    app.include_router(appointments.router)
    return app
