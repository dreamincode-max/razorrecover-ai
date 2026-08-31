from datetime import datetime, timedelta, timezone
from decimal import Decimal
from uuid import uuid4
from fastapi.testclient import TestClient
from app.main import app
from app.policies.recovery_policy import RecoveryPolicyEngine, policy_engine
from app.schemas.policy_schemas import PolicyEvaluationRequest

client = TestClient(app)

def test_rule1_and_7_retry_limit_boundary():
    # Retry count = 1 -> ALLOW
    req_allow = PolicyEvaluationRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        proposed_action="retry",
        amount=Decimal("2999.00"),
        retry_count=1
    )
    res_allow = policy_engine.evaluate(req_allow)
    assert res_allow.decision == "ALLOW"

    # Retry count = 2 -> ESCALATE (Exceeded Retry Limit Policy)
    req_escalate = PolicyEvaluationRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        proposed_action="retry",
        amount=Decimal("2999.00"),
        retry_count=2
    )
    res_escalate = policy_engine.evaluate(req_escalate)
    assert res_escalate.decision == "ESCALATE"
    assert res_escalate.policy == "EXCEEDED_RETRY_LIMIT_POLICY"


def test_rule2_customer_contact_cap_boundary():
    # Contact count = 2 -> ALLOW for payment_link
    req_allow = PolicyEvaluationRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        proposed_action="payment_link",
        amount=Decimal("1999.00"),
        contact_count=2
    )
    res_allow = policy_engine.evaluate(req_allow)
    assert res_allow.decision == "ALLOW"

    # Contact count = 3 -> BLOCK (Maximum Customer Contacts Policy)
    req_block = PolicyEvaluationRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        proposed_action="payment_link",
        amount=Decimal("1999.00"),
        contact_count=3
    )
    res_block = policy_engine.evaluate(req_block)
    assert res_block.decision == "BLOCK"
    assert res_block.policy == "MAXIMUM_CUSTOMER_CONTACTS_POLICY"


def test_rule3_successful_payment_stops():
    req = PolicyEvaluationRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        proposed_action="retry",
        amount=Decimal("4999.00"),
        payment_status="SUCCESS"
    )
    res = policy_engine.evaluate(req)
    assert res.decision == "BLOCK"
    assert res.policy == "SUCCESSFUL_PAYMENT_POLICY"


def test_rule4_customer_opt_out_stops():
    req = PolicyEvaluationRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        proposed_action="reminder",
        amount=Decimal("1500.00"),
        customer_opted_out=True
    )
    res = policy_engine.evaluate(req)
    assert res.decision == "BLOCK"
    assert res.policy == "CUSTOMER_OPT_OUT_POLICY"


def test_rule5_uncertain_payment_state_verifies():
    for state in ["PENDING", "PROCESSING", "UNCERTAIN", "AUTHORIZED"]:
        req = PolicyEvaluationRequest(
            payment_id=uuid4(),
            customer_id=uuid4(),
            proposed_action="retry",
            amount=Decimal("2999.00"),
            payment_status=state
        )
        res = policy_engine.evaluate(req)
        assert res.decision == "VERIFY"
        assert res.policy == "UNCERTAIN_PAYMENT_STATE_POLICY"


def test_rule6_high_value_action_boundary():
    # Amount = 49999.99 -> ALLOW
    req_allow = PolicyEvaluationRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        proposed_action="retry",
        amount=Decimal("49999.99"),
        high_value_threshold=Decimal("50000.00")
    )
    res_allow = policy_engine.evaluate(req_allow)
    assert res_allow.decision == "ALLOW"

    # Amount = 50000.00 -> APPROVAL_REQUIRED
    req_approval = PolicyEvaluationRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        proposed_action="retry",
        amount=Decimal("50000.00"),
        high_value_threshold=Decimal("50000.00")
    )
    res_approval = policy_engine.evaluate(req_approval)
    assert res_approval.decision == "APPROVAL_REQUIRED"
    assert res_approval.policy == "HIGH_VALUE_ACTION_POLICY"


def test_rule8_and_9_duplicate_and_cooldown_enforcement():
    now = datetime.now(timezone.utc)
    recent_ts = now - timedelta(minutes=30)  # 30 mins ago < 60 min cooldown

    # Duplicate action within 30 mins -> BLOCK
    req_dup = PolicyEvaluationRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        proposed_action="payment_link",
        amount=Decimal("2999.00"),
        last_action_timestamp=recent_ts,
        last_action_type="payment_link",
        cooldown_minutes=60
    )
    res_dup = policy_engine.evaluate(req_dup)
    assert res_dup.decision == "BLOCK"
    assert res_dup.policy == "PREVENT_DUPLICATE_ACTIONS_POLICY"

    # Cooldown active for retry within 30 mins -> BLOCK
    req_cooldown = PolicyEvaluationRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        proposed_action="retry",
        amount=Decimal("2999.00"),
        last_action_timestamp=recent_ts,
        last_action_type="reminder",
        cooldown_minutes=60
    )
    res_cooldown = policy_engine.evaluate(req_cooldown)
    assert res_cooldown.decision == "BLOCK"
    assert res_cooldown.policy == "ENFORCE_COOLDOWN_PERIOD_POLICY"

    # Action after 61 mins > 60 min cooldown -> ALLOW
    old_ts = now - timedelta(minutes=61)
    req_expired = PolicyEvaluationRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        proposed_action="payment_link",
        amount=Decimal("2999.00"),
        last_action_timestamp=old_ts,
        last_action_type="payment_link",
        cooldown_minutes=60
    )
    res_expired = policy_engine.evaluate(req_expired)
    assert res_expired.decision == "ALLOW"


def test_rule10_unsupported_action_type():
    req = PolicyEvaluationRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        proposed_action="unsupported_custom_action",
        amount=Decimal("2999.00")
    )
    res = policy_engine.evaluate(req)
    assert res.decision == "BLOCK"
    assert res.policy == "SUPPORTED_ACTIONS_POLICY"


def test_post_policy_evaluate_api_endpoint():
    payload = {
        "payment_id": str(uuid4()),
        "customer_id": str(uuid4()),
        "proposed_action": "retry",
        "amount": 2999.00,
        "payment_status": "FAILED",
        "retry_count": 0
    }
    res = client.post("/policy/evaluate", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["decision"] == "ALLOW"
    assert "policy" in data
    assert "reason" in data
