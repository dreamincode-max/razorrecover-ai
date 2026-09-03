from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional, Dict, Any, List, Union
from uuid import UUID, uuid4
from pydantic import BaseModel, Field, EmailStr

# ============================================================================
# 1. CUSTOMER SCHEMAS
# ============================================================================
class CustomerBase(BaseModel):
    merchant_id: str
    razorpay_customer_id: Optional[str] = None
    name: str
    email: str
    phone: Optional[str] = None
    risk_segment: str = Field(default="LOW", description="LOW, MEDIUM, HIGH, CRITICAL")
    status: str = Field(default="ACTIVE", description="ACTIVE, DUNNING, CHURNED")
    metadata: Dict[str, Any] = Field(default_factory=dict)

class CustomerCreate(CustomerBase):
    pass

class CustomerResponse(CustomerBase):
    id: Union[UUID, str]
    created_at: datetime
    updated_at: datetime

# ============================================================================
# 2. SUBSCRIPTION SCHEMAS
# ============================================================================
class SubscriptionBase(BaseModel):
    customer_id: Union[UUID, str]
    razorpay_subscription_id: Optional[str] = None
    plan_name: str
    amount: Decimal = Field(ge=0)
    currency: str = "INR"
    status: str = Field(default="ACTIVE", description="ACTIVE, HALTED, CANCELLED, PAUSED, COMPLETED")
    billing_cycle: str = Field(default="MONTHLY", description="WEEKLY, MONTHLY, QUARTERLY, YEARLY")
    current_period_start: Optional[datetime] = None
    current_period_end: Optional[datetime] = None

class SubscriptionCreate(SubscriptionBase):
    pass

class SubscriptionResponse(SubscriptionBase):
    id: Union[UUID, str]
    created_at: datetime
    updated_at: datetime

# ============================================================================
# 3. PAYMENT SCHEMAS
# ============================================================================
class PaymentBase(BaseModel):
    customer_id: Union[UUID, str]
    subscription_id: Optional[Union[UUID, str]] = None
    razorpay_payment_id: Optional[str] = None
    razorpay_invoice_id: Optional[str] = None
    amount: Decimal = Field(ge=0)
    currency: str = "INR"
    status: str = Field(default="PENDING", description="SUCCESS, FAILED, PENDING, REFUNDED, AUTHORIZED")
    error_code: Optional[str] = None
    error_description: Optional[str] = None
    payment_method: str = Field(default="CARD", description="CARD, UPI, NETBANKING, NACH, WALLET")
    attempt_count: int = Field(default=1, ge=1)

class PaymentCreate(PaymentBase):
    pass

class PaymentResponse(PaymentBase):
    id: Union[UUID, str]
    created_at: datetime
    updated_at: datetime

# ============================================================================
# 4. REVENUE CASE SCHEMAS
# ============================================================================
class RevenueCaseBase(BaseModel):
    payment_id: Union[UUID, str]
    customer_id: Union[UUID, str]
    subscription_id: Optional[Union[UUID, str]] = None
    amount_at_risk: Decimal = Field(ge=0)
    recovered_amount: Decimal = Field(default=Decimal("0.00"), ge=0)
    status: str = Field(default="OPEN", description="OPEN, IN_RECOVERY, RECOVERED, WRITTEN_OFF, PAUSED")
    recovery_health_score: Optional[Decimal] = Field(default=None, ge=0, le=100)
    current_stage: str = "INITIAL_RETRY"
    next_action_due_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None

class RevenueCaseCreate(RevenueCaseBase):
    pass

class RevenueCaseResponse(RevenueCaseBase):
    id: Union[UUID, str]
    created_at: datetime
    updated_at: datetime

# ============================================================================
# 5. POLICY SCHEMAS
# ============================================================================
class PolicyBase(BaseModel):
    name: str
    description: Optional[str] = None
    max_retry_attempts: int = Field(default=3, ge=0)
    dunning_window_days: int = Field(default=14, gt=0)
    grace_period_days: int = Field(default=3, ge=0)
    discount_offer_allowed: bool = False
    max_discount_percentage: Decimal = Field(default=Decimal("0.00"), ge=0, le=100)
    is_active: bool = True
    rules: Dict[str, Any] = Field(default_factory=dict)

class PolicyCreate(PolicyBase):
    pass

class PolicyResponse(PolicyBase):
    id: Union[UUID, str]
    created_at: datetime
    updated_at: datetime

# ============================================================================
# 6. AGENT DECISION SCHEMAS
# ============================================================================
class AgentDecisionBase(BaseModel):
    case_id: Union[UUID, str]
    policy_id: Optional[Union[UUID, str]] = None
    agent_type: str
    decision_type: str
    confidence_score: Decimal = Field(ge=0, le=1)
    reasoning: str
    parameters: Dict[str, Any] = Field(default_factory=dict)
    status: str = Field(default="PENDING", description="PENDING, APPROVED, EXECUTED, REJECTED, FAILED")

class AgentDecisionCreate(AgentDecisionBase):
    pass

class AgentDecisionResponse(AgentDecisionBase):
    id: Union[UUID, str]
    created_at: datetime

# ============================================================================
# 7. AGENT ACTION SCHEMAS
# ============================================================================
class AgentActionBase(BaseModel):
    decision_id: Optional[Union[UUID, str]] = None
    case_id: Optional[Union[UUID, str]] = None
    action_type: str
    channel: Optional[str] = Field(default=None, description="EMAIL, WHATSAPP, SMS, RAZORPAY_API, WEBHOOK, SYSTEM")
    status: str = Field(default="IN_PROGRESS", description="SUCCESS, FAILED, IN_PROGRESS, SKIPPED")
    result: Dict[str, Any] = Field(default_factory=dict)

class AgentActionCreate(AgentActionBase):
    pass

class AgentActionResponse(AgentActionBase):
    id: Union[UUID, str]
    executed_at: datetime

# ============================================================================
# 8. AGENT OUTCOME SCHEMAS
# ============================================================================
class AgentOutcomeBase(BaseModel):
    action_id: Union[UUID, str]
    case_id: Optional[Union[UUID, str]] = None
    is_successful: bool
    recovered_amount: Decimal = Field(default=Decimal("0.00"), ge=0)
    feedback_metrics: Dict[str, Any] = Field(default_factory=dict)

class AgentOutcomeCreate(AgentOutcomeBase):
    pass

class AgentOutcomeResponse(AgentOutcomeBase):
    id: Union[UUID, str]
    evaluated_at: datetime

# ============================================================================
# 9. AUDIT LOG SCHEMAS
# ============================================================================
class AuditLogBase(BaseModel):
    entity_type: str
    entity_id: Optional[Union[UUID, str]] = None
    event_type: str
    performed_by: str = "SYSTEM"
    payload: Dict[str, Any] = Field(default_factory=dict)

class AuditLogCreate(AuditLogBase):
    pass

class AuditLogResponse(AuditLogBase):
    id: Union[UUID, str]
    created_at: datetime
