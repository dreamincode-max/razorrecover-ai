from decimal import Decimal
from uuid import uuid4
import os
import pytest
import sqlglot

from app.schemas.db_schemas import (
    CustomerCreate, SubscriptionCreate, PaymentCreate, RevenueCaseCreate,
    PolicyCreate, AgentDecisionCreate, AgentActionCreate, AgentOutcomeCreate, AuditLogCreate
)
from app.services.db_service import db_service

from pathlib import Path

def test_sql_migration_syntax():
    """Verify that 001_initial_schema.sql contains valid PostgreSQL DDL syntax."""
    project_root = Path(__file__).resolve().parent.parent.parent
    migration_path = str(project_root / "supabase" / "migrations" / "001_initial_schema.sql")
    assert os.path.exists(migration_path), f"Migration file not found at {migration_path}"


    with open(migration_path, "r", encoding="utf-8") as f:
        sql_content = f.read()

    # Transpile/parse with sqlglot for postgres dialect
    parsed = sqlglot.parse(sql_content, read="postgres")
    assert len(parsed) > 0, "Failed to parse migration SQL statements"

def test_db_service_crud_all_nine_tables():
    """Verify CRUD workflow for all 9 database entities through the Database Service Layer."""
    # 1. Customer
    cust = db_service.create_customer(CustomerCreate(
        merchant_id="mer_test_123",
        razorpay_customer_id="cust_rzp_999",
        name="Acme Corp",
        email="billing@acme.com",
        risk_segment="MEDIUM"
    ))
    assert cust.id is not None
    assert cust.name == "Acme Corp"
    fetched_cust = db_service.get_customer(cust.id)
    assert fetched_cust is not None
    assert fetched_cust.email == "billing@acme.com"

    # 2. Subscription
    sub = db_service.create_subscription(SubscriptionCreate(
        customer_id=cust.id,
        plan_name="Pro Enterprise",
        amount=Decimal("4999.00"),
        billing_cycle="MONTHLY"
    ))
    assert sub.id is not None
    assert sub.amount == Decimal("4999.00")

    # 3. Payment
    payment = db_service.create_payment(PaymentCreate(
        customer_id=cust.id,
        subscription_id=sub.id,
        amount=Decimal("4999.00"),
        status="FAILED",
        error_code="BAD_REQUEST_PAYMENT_TIMED_OUT",
        error_description="Bank gateway timeout",
        payment_method="CARD"
    ))
    assert payment.id is not None
    assert payment.status == "FAILED"

    # 4. Revenue Case
    rcase = db_service.create_revenue_case(RevenueCaseCreate(
        payment_id=payment.id,
        customer_id=cust.id,
        subscription_id=sub.id,
        amount_at_risk=Decimal("4999.00"),
        status="OPEN"
    ))
    assert rcase.id is not None
    assert rcase.amount_at_risk == Decimal("4999.00")

    # 5. Policy
    policy = db_service.create_policy(PolicyCreate(
        name="Standard Dunning Policy",
        max_retry_attempts=3,
        dunning_window_days=14
    ))
    assert policy.id is not None
    assert policy.max_retry_attempts == 3

    # 6. Agent Decision
    decision = db_service.create_agent_decision(AgentDecisionCreate(
        case_id=rcase.id,
        policy_id=policy.id,
        agent_type="RETRY_OPTIMIZER",
        decision_type="SCHEDULE_RETRY",
        confidence_score=Decimal("0.9200"),
        reasoning="Optimal card retry window based on bank success rate patterns"
    ))
    assert decision.id is not None
    assert decision.confidence_score == Decimal("0.9200")

    # 7. Agent Action
    action = db_service.create_agent_action(AgentActionCreate(
        decision_id=decision.id,
        case_id=rcase.id,
        action_type="PAYMENT_RETRY",
        channel="RAZORPAY_API",
        status="SUCCESS"
    ))
    assert action.id is not None
    assert action.status == "SUCCESS"

    # 8. Agent Outcome
    outcome = db_service.create_agent_outcome(AgentOutcomeCreate(
        action_id=action.id,
        case_id=rcase.id,
        is_successful=True,
        recovered_amount=Decimal("4999.00")
    ))
    assert outcome.id is not None
    assert outcome.recovered_amount == Decimal("4999.00")

    # 9. Audit Log
    log = db_service.create_audit_log(AuditLogCreate(
        entity_type="REVENUE_CASE",
        entity_id=rcase.id,
        event_type="CASE_RECOVERED_SUCCESSFULLY",
        performed_by="RETRY_OPTIMIZER_AGENT"
    ))
    assert log.id is not None
    assert log.event_type == "CASE_RECOVERED_SUCCESSFULLY"
