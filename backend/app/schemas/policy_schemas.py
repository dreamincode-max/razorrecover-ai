from datetime import datetime
from decimal import Decimal
from typing import Optional, Union
from uuid import UUID
from pydantic import BaseModel, Field

class PolicyEvaluationRequest(BaseModel):
    case_id: Optional[Union[UUID, str]] = Field(default=None, description="Optional recovery case UUID")
    payment_id: Union[UUID, str] = Field(description="Payment transaction identifier")
    customer_id: Union[UUID, str] = Field(description="Customer identifier")
    proposed_action: str = Field(description="Action to evaluate: retry, payment_link, reminder, wait, escalate, stop, verify")
    amount: Decimal = Field(gt=0, description="Payment or action transaction amount in INR")
    currency: str = Field(default="INR", description="Currency code")
    payment_status: str = Field(default="FAILED", description="Payment status: SUCCESS, FAILED, PENDING, UNCERTAIN, AUTHORIZED")
    customer_opted_out: bool = Field(default=False, description="True if customer opted out of dunning")
    retry_count: int = Field(default=0, ge=0, description="Executed retry count so far")
    contact_count: int = Field(default=0, ge=0, description="Executed customer contact count so far")
    last_action_timestamp: Optional[datetime] = Field(default=None, description="Timestamp of most recent executed action")
    last_action_type: Optional[str] = Field(default=None, description="Type of most recent executed action")
    high_value_threshold: Decimal = Field(default=Decimal("50000.00"), ge=0, description="Threshold for human approval requirement")
    cooldown_minutes: int = Field(default=60, ge=0, description="Minimum cooldown window between actions in minutes")

class PolicyEvaluationResponse(BaseModel):
    decision: str = Field(description="Policy outcome: ALLOW, BLOCK, APPROVAL_REQUIRED, VERIFY, ESCALATE")
    reason: str = Field(description="Human-readable deterministic policy justification")
    policy: str = Field(description="Name of the specific policy rule triggered")
