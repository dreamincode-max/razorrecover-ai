from typing import Dict, List, Optional
from pydantic import BaseModel, Field

class RecoveryPredictionRequest(BaseModel):
    payment_amount: Optional[float] = Field(default=2999.00, ge=0)
    customer_success_rate: Optional[float] = Field(default=0.85, ge=0.0, le=1.0)
    previous_failures: Optional[int] = Field(default=0, ge=0)
    previous_successes: Optional[int] = Field(default=5, ge=0)
    customer_tenure_days: Optional[int] = Field(default=90, ge=0)
    subscription_value: Optional[float] = Field(default=2999.00, ge=0)
    time_since_failure_hours: Optional[float] = Field(default=2.0, ge=0)
    previous_intervention_outcomes: Optional[float] = Field(default=0.70, ge=0.0, le=1.0)
    failure_reason: Optional[str] = Field(default="network_error", description="insufficient_funds, bank_declined, network_error, timeout, authentication_failed, temporary_bank_issue")
    candidate_interventions: List[str] = Field(default_factory=lambda: ["retry", "payment_link", "reminder", "wait"])

class RecoveryPredictionResponse(BaseModel):
    probabilities: Dict[str, float] = Field(description="Recovery success probability for each candidate intervention")
    recommended_intervention: str = Field(description="Intervention option with highest predicted recovery probability")
    highest_probability: float = Field(ge=0.0, le=1.0, description="Highest predicted recovery probability")
