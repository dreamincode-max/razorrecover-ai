from datetime import datetime, timezone
from decimal import Decimal
from typing import Dict, List, Optional, Any
from uuid import UUID, uuid4
from app.db import db_client
from app.schemas.db_schemas import (
    CustomerCreate, CustomerResponse,
    SubscriptionCreate, SubscriptionResponse,
    PaymentCreate, PaymentResponse,
    RevenueCaseCreate, RevenueCaseResponse,
    PolicyCreate, PolicyResponse,
    AgentDecisionCreate, AgentDecisionResponse,
    AgentActionCreate, AgentActionResponse,
    AgentOutcomeCreate, AgentOutcomeResponse,
    AuditLogCreate, AuditLogResponse
)

class DatabaseService:
    """
    Centralized Database Service Layer.
    Provides standard data access methods for all 9 core RazorRecover AI entities.
    Automatically uses Supabase client when connected or fallback in-memory store for dev/testing.
    """
    def __init__(self):
        # Fallback in-memory stores for dev/offline mode
        self._store: Dict[str, Dict[str, Any]] = {
            "customers": {},
            "subscriptions": {},
            "payments": {},
            "revenue_cases": {},
            "policies": {},
            "agent_decisions": {},
            "agent_actions": {},
            "agent_outcomes": {},
            "audit_logs": {}
        }

    # =========================================================================
    # 1. CUSTOMER OPERATIONS
    # =========================================================================
    def create_customer(self, customer: CustomerCreate) -> CustomerResponse:
        now = datetime.now(timezone.utc)
        record = {
            "id": uuid4(),
            **customer.model_dump(),
            "created_at": now,
            "updated_at": now
        }
        if db_client.is_connected:
            # Supabase insert logic
            data = customer.model_dump()
            res = db_client.client.table("customers").insert(data).execute()
            if res.data:
                item = res.data[0]
                record.update(item)
        
        self._store["customers"][str(record["id"])] = record
        return CustomerResponse(**record)

    def get_customer(self, customer_id: UUID) -> Optional[CustomerResponse]:
        cid_str = str(customer_id)
        if db_client.is_connected:
            res = db_client.client.table("customers").select("*").eq("id", cid_str).execute()
            if res.data:
                return CustomerResponse(**res.data[0])
        
        data = self._store["customers"].get(cid_str)
        return CustomerResponse(**data) if data else None

    # =========================================================================
    # 2. SUBSCRIPTION OPERATIONS
    # =========================================================================
    def create_subscription(self, sub: SubscriptionCreate) -> SubscriptionResponse:
        now = datetime.now(timezone.utc)
        record = {
            "id": uuid4(),
            **sub.model_dump(),
            "created_at": now,
            "updated_at": now
        }
        if db_client.is_connected:
            data = sub.model_dump(mode="json")
            res = db_client.client.table("subscriptions").insert(data).execute()
            if res.data:
                record.update(res.data[0])
        
        self._store["subscriptions"][str(record["id"])] = record
        return SubscriptionResponse(**record)

    def get_subscription(self, sub_id: UUID) -> Optional[SubscriptionResponse]:
        sid_str = str(sub_id)
        if db_client.is_connected:
            res = db_client.client.table("subscriptions").select("*").eq("id", sid_str).execute()
            if res.data:
                return SubscriptionResponse(**res.data[0])
        
        data = self._store["subscriptions"].get(sid_str)
        return SubscriptionResponse(**data) if data else None

    # =========================================================================
    # 3. PAYMENT OPERATIONS
    # =========================================================================
    def create_payment(self, payment: PaymentCreate) -> PaymentResponse:
        now = datetime.now(timezone.utc)
        record = {
            "id": uuid4(),
            **payment.model_dump(),
            "created_at": now,
            "updated_at": now
        }
        if db_client.is_connected:
            data = payment.model_dump(mode="json")
            res = db_client.client.table("payments").insert(data).execute()
            if res.data:
                record.update(res.data[0])
        
        self._store["payments"][str(record["id"])] = record
        return PaymentResponse(**record)

    def get_payment(self, payment_id: UUID) -> Optional[PaymentResponse]:
        pid_str = str(payment_id)
        if db_client.is_connected:
            res = db_client.client.table("payments").select("*").eq("id", pid_str).execute()
            if res.data:
                return PaymentResponse(**res.data[0])
        
        data = self._store["payments"].get(pid_str)
        return PaymentResponse(**data) if data else None

    # =========================================================================
    # 4. REVENUE CASE OPERATIONS
    # =========================================================================
    def create_revenue_case(self, rcase: RevenueCaseCreate) -> RevenueCaseResponse:
        now = datetime.now(timezone.utc)
        record = {
            "id": uuid4(),
            **rcase.model_dump(),
            "created_at": now,
            "updated_at": now
        }
        if db_client.is_connected:
            data = rcase.model_dump(mode="json")
            res = db_client.client.table("revenue_cases").insert(data).execute()
            if res.data:
                record.update(res.data[0])
        
        self._store["revenue_cases"][str(record["id"])] = record
        return RevenueCaseResponse(**record)

    def get_revenue_case(self, case_id: UUID) -> Optional[RevenueCaseResponse]:
        cid_str = str(case_id)
        if db_client.is_connected:
            res = db_client.client.table("revenue_cases").select("*").eq("id", cid_str).execute()
            if res.data:
                return RevenueCaseResponse(**res.data[0])
        
        data = self._store["revenue_cases"].get(cid_str)
        return RevenueCaseResponse(**data) if data else None

    def list_revenue_cases(self, status: Optional[str] = None) -> List[RevenueCaseResponse]:
        if db_client.is_connected:
            query = db_client.client.table("revenue_cases").select("*")
            if status:
                query = query.eq("status", status)
            res = query.execute()
            return [RevenueCaseResponse(**item) for item in res.data]
        
        results = list(self._store["revenue_cases"].values())
        if status:
            results = [r for r in results if r.get("status") == status]
        return [RevenueCaseResponse(**r) for r in results]

    # =========================================================================
    # 5. POLICY OPERATIONS
    # =========================================================================
    def create_policy(self, policy: PolicyCreate) -> PolicyResponse:
        now = datetime.now(timezone.utc)
        record = {
            "id": uuid4(),
            **policy.model_dump(),
            "created_at": now,
            "updated_at": now
        }
        if db_client.is_connected:
            data = policy.model_dump(mode="json")
            res = db_client.client.table("policies").insert(data).execute()
            if res.data:
                record.update(res.data[0])
        
        self._store["policies"][str(record["id"])] = record
        return PolicyResponse(**record)

    def get_policy(self, policy_id: UUID) -> Optional[PolicyResponse]:
        pid_str = str(policy_id)
        if db_client.is_connected:
            res = db_client.client.table("policies").select("*").eq("id", pid_str).execute()
            if res.data:
                return PolicyResponse(**res.data[0])
        
        data = self._store["policies"].get(pid_str)
        return PolicyResponse(**data) if data else None

    # =========================================================================
    # 6. AGENT DECISION OPERATIONS
    # =========================================================================
    def create_agent_decision(self, decision: AgentDecisionCreate) -> AgentDecisionResponse:
        now = datetime.now(timezone.utc)
        record = {
            "id": uuid4(),
            **decision.model_dump(),
            "created_at": now
        }
        if db_client.is_connected:
            data = decision.model_dump(mode="json")
            res = db_client.client.table("agent_decisions").insert(data).execute()
            if res.data:
                record.update(res.data[0])
        
        self._store["agent_decisions"][str(record["id"])] = record
        return AgentDecisionResponse(**record)

    # =========================================================================
    # 7. AGENT ACTION OPERATIONS
    # =========================================================================
    def create_agent_action(self, action: AgentActionCreate) -> AgentActionResponse:
        now = datetime.now(timezone.utc)
        record = {
            "id": uuid4(),
            **action.model_dump(),
            "executed_at": now
        }
        if db_client.is_connected:
            data = action.model_dump(mode="json")
            res = db_client.client.table("agent_actions").insert(data).execute()
            if res.data:
                record.update(res.data[0])
        
        self._store["agent_actions"][str(record["id"])] = record
        return AgentActionResponse(**record)

    # =========================================================================
    # 8. AGENT OUTCOME OPERATIONS
    # =========================================================================
    def create_agent_outcome(self, outcome: AgentOutcomeCreate) -> AgentOutcomeResponse:
        now = datetime.now(timezone.utc)
        record = {
            "id": uuid4(),
            **outcome.model_dump(),
            "evaluated_at": now
        }
        if db_client.is_connected:
            data = outcome.model_dump(mode="json")
            res = db_client.client.table("agent_outcomes").insert(data).execute()
            if res.data:
                record.update(res.data[0])
        
        self._store["agent_outcomes"][str(record["id"])] = record
        return AgentOutcomeResponse(**record)

    # =========================================================================
    # 9. AUDIT LOG OPERATIONS
    # =========================================================================
    def create_audit_log(self, log: AuditLogCreate) -> AuditLogResponse:
        now = datetime.now(timezone.utc)
        record = {
            "id": uuid4(),
            **log.model_dump(),
            "created_at": now
        }
        if db_client.is_connected:
            data = log.model_dump(mode="json")
            res = db_client.client.table("audit_logs").insert(data).execute()
            if res.data:
                record.update(res.data[0])
        
        self._store["audit_logs"][str(record["id"])] = record
        return AuditLogResponse(**record)

db_service = DatabaseService()
