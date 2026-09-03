import uuid
import logging
from decimal import Decimal
from typing import Dict, Any, Union
from uuid import UUID

from app.policies.recovery_policy import policy_engine
from app.schemas.policy_schemas import PolicyEvaluationRequest

logger = logging.getLogger("razorrecover.tools.notification")

SUPPORTED_CHANNELS = {"WHATSAPP", "SMS", "EMAIL"}

def send_payment_reminder(
    customer_id: Union[UUID, str],
    payment_id: Union[UUID, str],
    channel: str,
    message_body: str,
    contact_count: int = 0,
    customer_opted_out: bool = False,
    amount: Decimal = Decimal("2999.00")
) -> Dict[str, Any]:
    """
    Policy-Gated Tool: Dispatches a payment reminder notification via WHATSAPP, SMS, or EMAIL.
    MUST pass financial policy engine validation before dispatching.
    """
    normalized_channel = channel.strip().upper()
    if normalized_channel not in SUPPORTED_CHANNELS:
        normalized_channel = "WHATSAPP"

    # Evaluate against Policy Engine
    policy_req = PolicyEvaluationRequest(
        payment_id=payment_id,
        customer_id=customer_id,
        proposed_action="reminder",
        amount=amount,
        contact_count=contact_count,
        customer_opted_out=customer_opted_out
    )

    policy_res = policy_engine.evaluate(policy_req)
    if policy_res.decision != "ALLOW":
        logger.warning(f"Policy GATE BLOCKED send_payment_reminder: {policy_res.decision} - {policy_res.reason}")
        return {
            "success": False,
            "policy_decision": policy_res.decision,
            "policy_name": policy_res.policy,
            "reason": policy_res.reason,
            "action_executed": False,
            "is_mock": True
        }

    dispatch_id = f"notif_{normalized_channel.lower()}_{str(uuid.uuid4())[:8]}"
    logger.info(f"Notification dispatched successfully via {normalized_channel} (dispatch_id={dispatch_id})")

    return {
        "success": True,
        "policy_decision": "ALLOW",
        "policy_name": "STANDARD_POLICY_PASSED",
        "action_executed": True,
        "dispatch_id": dispatch_id,
        "channel": normalized_channel,
        "customer_id": str(customer_id),
        "payment_id": str(payment_id),
        "message_body": message_body,
        "status": "DELIVERED",
        "is_mock": True
    }
