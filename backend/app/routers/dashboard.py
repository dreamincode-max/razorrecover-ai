from fastapi import APIRouter
from app.schemas.api_schemas import DashboardSummaryResponse
from app.services.dashboard_service import dashboard_service

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/summary", response_model=DashboardSummaryResponse, summary="Get Dashboard KPI Metrics")
def get_dashboard_summary():
    """Retrieve high-level dunning & recovery KPIs."""
    return dashboard_service.get_summary()
