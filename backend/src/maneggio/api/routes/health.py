from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Response, status
from pydantic import BaseModel

from maneggio.api.dependencies import get_health_use_case
from maneggio.application.health.get_health import GetHealth

router = APIRouter(tags=["health"])


class HealthResponse(BaseModel):
    status: Literal["ok", "error"]
    database: Literal["ok", "error"]


@router.get("/health", response_model=HealthResponse)
def health(
    response: Response,
    use_case: Annotated[GetHealth, Depends(get_health_use_case)],
) -> HealthResponse:
    result = use_case.execute()
    if not result.is_healthy:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return HealthResponse(
        status="ok" if result.is_healthy else "error",
        database="ok" if result.database_ok else "error",
    )
