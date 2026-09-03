from decimal import Decimal
from typing import Dict, List, Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field
from app.schemas.db_schemas import RevenueCaseResponse, AuditLogResponse

class DashboardSummaryResponse(BaseModel):
    total_cases: int = Field(description="Total revenue recovery cases")
    total_amount_at_risk: Decimal = Field(description="Total monetary amount at risk in INR")
    total_recovered_amount: Decimal = Field(description="Total monetary amount successfully recovered in INR")
    recovery_rate_percentage: float = Field(description="Overall recovery rate percentage (0.0 to 100.0)")
    open_cases_count: int = Field(description="Cases currently open or in active recovery")
    recovered_cases_count: int = Field(description="Cases successfully recovered")
    written_off_cases_count: int = Field(description="Cases written off")
    active_cases: Optional[int] = Field(default=None, description="Active cases in agent workflow")
    pending_approvals: Optional[int] = Field(default=0, description="Cases pending human approval")
    actions_executed: Optional[int] = Field(default=None, description="Autonomous actions executed")
    policy_blocks: Optional[int] = Field(default=0, description="Actions blocked by policy")

class CaseListResponse(BaseModel):
    items: List[RevenueCaseResponse]
    total_count: int
    limit: int
    offset: int

class AuditLogListResponse(BaseModel):
    case_id: UUID
    items: List[AuditLogResponse]
    total_count: int

class AnalyticsResponse(BaseModel):
    total_cases: int
    recovered_cases: int
    written_off_cases: int
    recovery_rate_by_risk_segment: Dict[str, float]
    recovery_by_failure_reason: Dict[str, float]
    monthly_recovery_trends: List[Dict[str, Any]]

class SimulationRunRequest(BaseModel):
    num_cases: int = Field(default=100, ge=1, le=5000, description="Number of synthetic cases to simulate")
    simulation_speed: str = Field(default="NORMAL", description="NORMAL, FAST, REALTIME")

class SimulationRunResponse(BaseModel):
    simulation_id: UUID
    status: str = "COMPLETED"
    cases_processed: int
    cases_recovered: int
    total_amount_recovered: Decimal
    message: str

class SimulationResetResponse(BaseModel):
    status: str = "SUCCESS"
    message: str
    reset_timestamp: str
