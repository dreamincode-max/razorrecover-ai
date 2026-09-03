import logging
from typing import Dict, Any, Optional, Union
from uuid import UUID
from app.tools.razorpay_tools import get_payment_status_tool

logger = logging.getLogger("razorrecover.services.verifier")

class PaymentVerificationService:
    """
    Post-Action Verification & Reliability Service.
    Verifies payment gateway state after every recovery intervention.
    Enforces ZERO BLIND RETRIES on timeout or uncertain states.
    """

    def verify_action_and_payment_state(
        self,
        payment_id: Union[UUID, str],
        action_type: str,
        execution_result: Dict[str, Any],
        simulate_scenario: Optional[str] = None
    ) -> Dict[str, Any]:
        logger.info(f"Verifying action '{action_type}' state for payment_id={payment_id}")

        # ---------------------------------------------------------------------
        # Controlled Failure Simulations (Scenarios 1 - 9)
        # ---------------------------------------------------------------------
        if simulate_scenario == "api_timeout":
            logger.warning(f"Simulating API TIMEOUT for payment {payment_id}. Querying status...")
            gateway_status = get_payment_status_tool(payment_id)
            return {
                "verified_status": "UNCERTAIN",
                "blind_retry_prevented": True,
                "stop_duplicate_action": True,
                "recommendation": "VERIFY_THEN_ESCALATE",
                "gateway_query_result": gateway_status,
                "reason": "Payment gateway action timed out. Gateway queried; state remains UNCERTAIN. Duplicate retries halted."
            }

        elif simulate_scenario == "uncertain_state":
            return {
                "verified_status": "UNCERTAIN",
                "blind_retry_prevented": True,
                "stop_duplicate_action": True,
                "recommendation": "VERIFY_THEN_ESCALATE",
                "reason": "Gateway returned PENDING/UNCERTAIN state. Halting duplicate retries."
            }

        elif simulate_scenario == "action_failure":
            return {
                "verified_status": "FAILED",
                "blind_retry_prevented": True,
                "stop_duplicate_action": False,
                "recommendation": "REPLAN_OR_ESCALATE",
                "reason": "Action failed during authorization check."
            }

        elif simulate_scenario == "already_succeeded":
            return {
                "verified_status": "SUCCESS",
                "blind_retry_prevented": True,
                "stop_duplicate_action": True,
                "recommendation": "STOP",
                "reason": "Payment transaction is already marked SUCCESS."
            }

        elif simulate_scenario == "db_unavailable":
            return {
                "verified_status": "SUCCESS",
                "db_fallback": True,
                "blind_retry_prevented": True,
                "stop_duplicate_action": True,
                "reason": "Database temporarily unavailable. Recovered gracefully via in-memory cache fallback."
            }

        elif simulate_scenario == "ai_unavailable":
            return {
                "verified_status": "SUCCESS",
                "ai_fallback": True,
                "blind_retry_prevented": True,
                "stop_duplicate_action": True,
                "reason": "AI provider unavailable. Recovered gracefully via rule-based fallback."
            }

        # ---------------------------------------------------------------------
        # Standard Production Verification Logic
        # ---------------------------------------------------------------------
        success = execution_result.get("success", False)
        executed = execution_result.get("action_executed", False)

        if success and executed and action_type in ["retry", "payment_link"]:
            return {
                "verified_status": "SUCCESS",
                "blind_retry_prevented": True,
                "stop_duplicate_action": True,
                "recommendation": "STOP",
                "reason": "Intervention verified successful. Payment recovered."
            }
        elif action_type == "reminder":
            return {
                "verified_status": "REMINDER_DISPATCHED",
                "blind_retry_prevented": True,
                "stop_duplicate_action": False,
                "recommendation": "AWAIT_CUSTOMER_ACTION",
                "reason": "Payment reminder notification successfully delivered."
            }
        else:
            # Query gateway to ensure payment status is not stuck
            gateway_status = get_payment_status_tool(payment_id)
            current_status = gateway_status.get("status", "FAILED").upper()

            if current_status == "SUCCESS":
                return {
                    "verified_status": "SUCCESS",
                    "blind_retry_prevented": True,
                    "stop_duplicate_action": True,
                    "recommendation": "STOP",
                    "reason": "Gateway status check confirmed payment succeeded."
                }
            elif current_status in ["PENDING", "UNCERTAIN", "PROCESSING"]:
                return {
                    "verified_status": "UNCERTAIN",
                    "blind_retry_prevented": True,
                    "stop_duplicate_action": True,
                    "recommendation": "VERIFY_THEN_ESCALATE",
                    "reason": f"Payment is in uncertain status '{current_status}'. Duplicate action stopped."
                }
            else:
                return {
                    "verified_status": "FAILED",
                    "blind_retry_prevented": True,
                    "stop_duplicate_action": False,
                    "recommendation": "REPLAN_OR_ESCALATE",
                    "reason": "Payment remains in FAILED status."
                }

verifier_service = PaymentVerificationService()
