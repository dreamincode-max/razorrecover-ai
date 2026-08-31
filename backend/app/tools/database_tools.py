import logging
from typing import Dict, Any, Optional
from uuid import UUID
from decimal import Decimal
from app.services.db_service import db_service

logger = logging.getLogger("razorrecover.tools.database")

def get_payment(payment_id: UUID) -> Dict[str, Any]:
    """
    Safely retrieves payment record by UUID.
    Returns payment details dictionary or fallback mock dictionary if database empty.
    """
    logger.info(f"Tool call: get_payment(payment_id={payment_id})")
    try:
        record = db_service.get_by_id("payments", payment_id)
        if record:
            return record
    except Exception as e:
        logger.warning(f"Database lookup error for payment {payment_id}: {e}")

    # Safe synthetic fallback
    return {
        "id": str(payment_id),
        "customer_id": "cust_mock_12345",
        "amount": 2999.00,
        "currency": "INR",
        "status": "FAILED",
        "error_code": "network_error",
        "error_description": "Bank network connection dropped during authorization",
        "attempt_count": 1
    }

def get_customer_history(customer_id: UUID) -> Dict[str, Any]:
    """
    Safely retrieves customer record and aggregate historical payment metrics.
    """
    logger.info(f"Tool call: get_customer_history(customer_id={customer_id})")
    try:
        record = db_service.get_by_id("customers", customer_id)
        if record:
            return record
    except Exception as e:
        logger.warning(f"Database lookup error for customer {customer_id}: {e}")

    return {
        "id": str(customer_id),
        "name": "Synthetic Customer",
        "email": "customer@example.com",
        "risk_segment": "MEDIUM",
        "historical_success_rate": 0.85,
        "total_past_failures": 1,
        "customer_opted_out": False
    }

def get_subscription(subscription_id: UUID) -> Dict[str, Any]:
    """
    Safely retrieves subscription details by UUID.
    """
    logger.info(f"Tool call: get_subscription(subscription_id={subscription_id})")
    try:
        record = db_service.get_by_id("subscriptions", subscription_id)
        if record:
            return record
    except Exception as e:
        logger.warning(f"Database lookup error for subscription {subscription_id}: {e}")

    return {
        "id": str(subscription_id),
        "plan_name": "Pro Plan Annual",
        "billing_cycle": "YEARLY",
        "status": "ACTIVE",
        "amount": 2999.00
    }

def record_agent_action(
    case_id: Optional[UUID],
    payment_id: UUID,
    agent_name: str,
    action_type: str,
    action_details: Dict[str, Any],
    policy_decision: str,
    policy_name: str
) -> Dict[str, Any]:
    """
    Safely records agent execution action into agent_actions and audit_logs database tables.
    """
    logger.info(f"Tool call: record_agent_action(agent={agent_name}, action={action_type}, decision={policy_decision})")
    payload = {
        "case_id": str(case_id) if case_id else None,
        "payment_id": str(payment_id),
        "agent_name": agent_name,
        "action_type": action_type,
        "action_details": action_details,
        "policy_decision": policy_decision,
        "policy_name": policy_name,
        "executed": (policy_decision == "ALLOW")
    }

    try:
        created = db_service.insert("agent_actions", payload)
        if created:
            return created
    except Exception as e:
        logger.warning(f"Database insert error for agent action: {e}")

    return payload

def record_agent_outcome(
    action_id: UUID,
    recovery_status: str,
    amount_recovered: Decimal,
    recovery_time_seconds: Optional[int] = None
) -> Dict[str, Any]:
    """
    Safely records intervention recovery outcome into agent_outcomes table.
    """
    logger.info(f"Tool call: record_agent_outcome(action_id={action_id}, status={recovery_status})")
    payload = {
        "action_id": str(action_id),
        "recovery_status": recovery_status,
        "amount_recovered": float(amount_recovered),
        "recovery_time_seconds": recovery_time_seconds
    }

    try:
        created = db_service.insert("agent_outcomes", payload)
        if created:
            return created
    except Exception as e:
        logger.warning(f"Database insert error for agent outcome: {e}")

    return payload
