from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_v1_router
from app.core.config import settings
from app.core.database import Base, SessionLocal, engine
import app.models  # noqa: F401
from app.seed.demo_data import ensure_demo_seed
from app.utils.exceptions import AppException, to_error_payload


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Ensure schema exists in local/dev SQLite fallback; PostgreSQL uses Alembic migrations
    if settings.database_url.startswith("sqlite"):
        Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        ensure_demo_seed(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description=(
        "MSME Pulse — AI-Powered MSME Financial Intelligence & Credit Readiness Platform. "
        "Prototype readiness indicators are indicative only and are not official credit scores."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppException)
async def handle_app_exception(request: Request, exc: AppException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content=to_error_payload(exc, str(request.url.path)),
    )


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "msme-pulse-fastapi"}


app.include_router(api_v1_router)
