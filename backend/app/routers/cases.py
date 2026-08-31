from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Query, Path
from app.schemas.db_schemas import RevenueCaseResponse
from app.schemas.api_schemas import CaseListResponse
from app.services.cases_service import cases_service

router = APIRouter(prefix="/cases", tags=["Cases"])

@router.get("", response_model=CaseListResponse, summary="List Revenue Cases")
def list_cases(
    status: Optional[str] = Query(default=None, description="Filter by case status: OPEN, IN_RECOVERY, RECOVERED, WRITTEN_OFF"),
    limit: int = Query(default=50, ge=1, le=500, description="Pagination limit"),
    offset: int = Query(default=0, ge=0, description="Pagination offset")
):
    """Retrieve list of revenue recovery cases with optional status filtering and pagination."""
    return cases_service.list_cases(status=status, limit=limit, offset=offset)

@router.get("/{case_id}", response_model=RevenueCaseResponse, summary="Get Case Details")
def get_case(
    case_id: UUID = Path(..., description="Unique UUID of the revenue recovery case")
):
    """Retrieve detailed information for a specific recovery case by UUID."""
    return cases_service.get_case_by_id(case_id)
