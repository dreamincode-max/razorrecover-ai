from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, Field

class SimulationRunRequest(BaseModel):
    case_count: int = Field(default=1000, ge=1, le=10000, description="Number of synthetic cases to simulate (1 to 10,000)")
    random_seed: Optional[int] = Field(default=42, description="Random seed for reproducible deterministic simulation")
    include_policy_blocks: bool = Field(default=True, description="Include policy block scenarios in simulation")
    include_failures: bool = Field(default=True, description="Include payment action failure scenarios in simulation")

class SimulationRunResponse(BaseModel):
    is_simulation: bool = Field(default=True, description="MANDATORY: Always True to clearly distinguish simulated results")
    simulation_tag: str = Field(default="SIMULATION", description="MANDATORY: SIMULATION label")
    total_transactions: int = Field(description="Total transactions evaluated")
    revenue_at_risk: Decimal = Field(description="Total revenue amount at risk in INR")
    cases_detected: int = Field(description="Number of revenue recovery cases detected")
    actions_planned: int = Field(description="Number of recovery actions planned")
    actions_executed: int = Field(description="Number of recovery actions executed")
    recovered_revenue: Decimal = Field(description="Total revenue amount recovered in INR")
    failed_actions: int = Field(description="Number of executed actions that failed")
    escalations: int = Field(description="Number of cases escalated to human ops")
    policy_blocks: int = Field(description="Number of actions blocked by financial policy engine")
    recovery_rate: float = Field(ge=0.0, le=1.0, description="Recovery rate ratio (recovered_revenue / revenue_at_risk)")
    summary_message: str = Field(description="Summary message describing simulation outcome")

class SimulationResetResponse(BaseModel):
    is_simulation: bool = Field(default=True, description="MANDATORY: Always True")
    status: str = Field(default="RESET_SUCCESS", description="Reset operation status")
    message: str = Field(description="Confirmation message")
