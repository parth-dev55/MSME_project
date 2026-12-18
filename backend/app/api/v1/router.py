from fastapi import APIRouter

from app.api.v1 import (
    alerts,
    analytics,
    assessment,
    auth,
    business,
    dashboard,
    forecast,
    imports,
    inventory,
    invoices,
    ml,
    recommendations,
    reports,
    simulation,
    transactions,
)

api_v1_router = APIRouter(prefix="/api/v1")

api_v1_router.include_router(auth.router)
api_v1_router.include_router(business.router)
api_v1_router.include_router(imports.router)
api_v1_router.include_router(transactions.router)
api_v1_router.include_router(invoices.router)
api_v1_router.include_router(inventory.router)
api_v1_router.include_router(dashboard.router)
api_v1_router.include_router(analytics.router)
api_v1_router.include_router(assessment.router)
api_v1_router.include_router(alerts.router)
api_v1_router.include_router(forecast.router)
api_v1_router.include_router(ml.router)
api_v1_router.include_router(simulation.router)
api_v1_router.include_router(recommendations.router)
api_v1_router.include_router(reports.router)
