from fastapi import APIRouter
from app.schemas.api_schemas import AnalyticsResponse
from app.services.analytics_service import analytics_service

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("", response_model=AnalyticsResponse, summary="Get Recovery Analytics & Cohorts")
def get_analytics():
    """Retrieve detailed analytics breakdown across risk segments, failure types, and recovery timelines."""
    return analytics_service.get_analytics()
