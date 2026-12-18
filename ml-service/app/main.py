from fastapi import FastAPI

from app.api.routes import forecasting, health, prediction
from app.core.config import settings
from app.core.logging import configure_logging

configure_logging(settings.log_level)

app = FastAPI(
    title="MSME Pulse ML Service",
    version="0.1.0",
    description="Stateless Python FastAPI analytics & forecasting service for MSME Pulse.",
)

app.include_router(health.router)
app.include_router(forecasting.router)
app.include_router(prediction.router)
