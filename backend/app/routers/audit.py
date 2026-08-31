from uuid import UUID
from fastapi import APIRouter, Path
from app.schemas.api_schemas import AuditLogListResponse
from app.services.audit_service import audit_service

router = APIRouter(prefix="/audit", tags=["Audit"])

@router.get("/{case_id}", response_model=AuditLogListResponse, summary="Get Audit Trail for Case")
def get_audit_logs(
    case_id: UUID = Path(..., description="Unique UUID of the revenue recovery case")
):
    """Retrieve full audit log trail for a specific recovery case."""
    return audit_service.get_audit_logs_for_case(case_id)
