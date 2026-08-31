from decimal import Decimal
from uuid import uuid4
from app.tools.database_tools import (
    get_payment, get_customer_history, get_subscription,
    record_agent_action, record_agent_outcome
)
from app.tools.razorpay_tools import (
    create_payment_link_tool, retry_payment_tool, get_payment_status_tool,
    MockPaymentProvider, RazorpayTestProvider
)
from app.tools.notification_tools import send_payment_reminder
from app.tools.analytics_tools import get_recovery_analytics_summary


def test_database_read_tools():
    pid = uuid4()
    cid = uuid4()
    sid = uuid4()

    payment = get_payment(pid)
    assert payment is not None
    assert "amount" in payment

    customer = get_customer_history(cid)
    assert customer is not None
    assert "historical_success_rate" in customer

    sub = get_subscription(sid)
    assert sub is not None
    assert "plan_name" in sub


def test_policy_gated_create_payment_link_allowed_and_blocked():
    pid = uuid4()
    cid = uuid4()

    # Allowed call
    res_allow = create_payment_link_tool(
        payment_id=pid,
        amount=Decimal("2999.00"),
        customer_id=cid,
        contact_count=1
    )
    assert res_allow["success"] is True
    assert res_allow["policy_decision"] == "ALLOW"
    assert res_allow["action_executed"] is True
    assert res_allow["is_mock"] is True
    assert "payment_link_url" in res_allow

    # Blocked call: contact_count = 3 >= maximum allowed (3)
    res_block = create_payment_link_tool(
        payment_id=pid,
        amount=Decimal("2999.00"),
        customer_id=cid,
        contact_count=3
    )
    assert res_block["success"] is False
    assert res_block["policy_decision"] == "BLOCK"
    assert res_block["action_executed"] is False


def test_policy_gated_retry_payment_allowed_and_blocked():
    pid = uuid4()
    cid = uuid4()

    # Allowed retry: retry_count = 1 < 2
    res_allow = retry_payment_tool(
        payment_id=pid,
        amount=Decimal("1999.00"),
        customer_id=cid,
        retry_count=1
    )
    assert res_allow["success"] is True
    assert res_allow["policy_decision"] == "ALLOW"
    assert res_allow["action_executed"] is True
    assert res_allow["is_mock"] is True

    # Blocked retry: retry_count = 2 >= maximum limit of 2 retries -> Policy Engine returns ESCALATE
    res_block = retry_payment_tool(
        payment_id=pid,
        amount=Decimal("1999.00"),
        customer_id=cid,
        retry_count=2
    )
    assert res_block["success"] is False
    assert res_block["policy_decision"] == "ESCALATE"
    assert res_block["action_executed"] is False


def test_policy_gated_send_payment_reminder_optout_and_cap():
    pid = uuid4()
    cid = uuid4()

    # Allowed reminder dispatch
    res_allow = send_payment_reminder(
        customer_id=cid,
        payment_id=pid,
        channel="WHATSAPP",
        message_body="Hi Rohan, please click to complete your payment.",
        contact_count=1,
        customer_opted_out=False
    )
    assert res_allow["success"] is True
    assert res_allow["policy_decision"] == "ALLOW"
    assert res_allow["action_executed"] is True
    assert "dispatch_id" in res_allow

    # Blocked reminder: customer opted out
    res_optout = send_payment_reminder(
        customer_id=cid,
        payment_id=pid,
        channel="SMS",
        message_body="Reminder text",
        customer_opted_out=True
    )
    assert res_optout["success"] is False
    assert res_optout["policy_decision"] == "BLOCK"
    assert res_optout["policy_name"] == "CUSTOMER_OPT_OUT_POLICY"


def test_payment_provider_adapters_and_transparency():
    pid = uuid4()
    cid = uuid4()
    amount = Decimal("2999.00")

    mock_p = MockPaymentProvider()
    res1 = mock_p.create_payment_link(pid, amount, cid, "Test Link")
    assert res1["is_mock"] is True
    assert res1["provider_name"] == "mock"

    test_p = RazorpayTestProvider()
    res2 = test_p.create_payment_link(pid, amount, cid, "Test Link")
    assert "is_mock" in res2


def test_record_agent_action_and_outcome_tools():
    case_id = uuid4()
    payment_id = uuid4()
    action_id = uuid4()

    act_res = record_agent_action(
        case_id=case_id,
        payment_id=payment_id,
        agent_name="strategist",
        action_type="payment_link",
        action_details={"amount": 2999.00},
        policy_decision="ALLOW",
        policy_name="STANDARD_POLICY_PASSED"
    )
    assert act_res is not None
    assert act_res["agent_name"] == "strategist"

    out_res = record_agent_outcome(
        action_id=action_id,
        recovery_status="RECOVERED",
        amount_recovered=Decimal("2999.00"),
        recovery_time_seconds=120
    )
    assert out_res is not None
    assert out_res["recovery_status"] == "RECOVERED"


def test_analytics_summary_tool():
    analytics = get_recovery_analytics_summary()
    assert analytics is not None
    assert "total_cases" in analytics
    assert "overall_recovery_rate" in analytics
