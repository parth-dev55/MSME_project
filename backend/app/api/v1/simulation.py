from datetime import date
import uuid
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_business_member
from app.schemas.simulation import SimulationRequest, SimulationResponse
from app.services.simulation_service import SimulationService

router = APIRouter(tags=["simulation"])


@router.post("/businesses/{business_id}/scenarios", response_model=SimulationResponse, status_code=status.HTTP_201_CREATED)
def run_scenario(
    payload: SimulationRequest,
    from_date: date | None = Query(default=None, alias="from"),
    to_date: date | None = Query(default=None, alias="to"),
    ctx=Depends(require_business_member),
    db: Session = Depends(get_db),
) -> SimulationResponse:
    business, _, _ = ctx
    return SimulationService(db).run_simulation(business, payload, from_date, to_date)


@router.get("/businesses/{business_id}/scenarios/{scenario_id}", response_model=SimulationResponse)
def get_scenario(
    scenario_id: uuid.UUID,
    ctx=Depends(require_business_member),
    db: Session = Depends(get_db),
) -> SimulationResponse:
    business, _, _ = ctx
    return SimulationService(db).get_scenario(business, scenario_id)
