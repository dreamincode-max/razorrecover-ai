import logging
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional
from app.schemas.policy_schemas import PolicyEvaluationRequest, PolicyEvaluationResponse

logger = logging.getLogger("razorrecover.policies.recovery")

SUPPORTED_ACTIONS = {"retry", "payment_link", "reminder", "wait", "escalate", "stop", "verify"}

class RecoveryPolicyEngine:
    """
    Deterministic Financial Policy Engine.
    Enforces 10 strict financial safety rules, threshold constraints, and boundary controls.
    
    GUARANTEE: Pure deterministic Python execution. Never calls LLMs.
    """

    def evaluate(self, request: PolicyEvaluationRequest) -> PolicyEvaluationResponse:
        action = request.proposed_action.strip().lower()
        status = request.payment_status.strip().upper()
        amount = request.amount
        now = datetime.now(timezone.utc)

        # ---------------------------------------------------------------------
        # Rule 10: Supported Actions Policy
        # ---------------------------------------------------------------------
        if action not in SUPPORTED_ACTIONS:
            return PolicyEvaluationResponse(
                decision="BLOCK",
                policy="SUPPORTED_ACTIONS_POLICY",
                reason=f"Proposed action '{request.proposed_action}' is not supported by system policies."
            )

        # ---------------------------------------------------------------------
        # Rule 3: Successful Payment Policy (Successful payment -> STOP)
        # ---------------------------------------------------------------------
        if status == "SUCCESS":
            return PolicyEvaluationResponse(
                decision="BLOCK",
                policy="SUCCESSFUL_PAYMENT_POLICY",
                reason="Payment transaction is already successful. Dunning actions blocked."
            )

        # ---------------------------------------------------------------------
        # Rule 4: Customer Opt-Out Policy (Opt-out -> STOP)
        # ---------------------------------------------------------------------
        if request.customer_opted_out:
            return PolicyEvaluationResponse(
                decision="BLOCK",
                policy="CUSTOMER_OPT_OUT_POLICY",
                reason="Customer has opted out of communications. Dunning actions blocked."
            )

        # ---------------------------------------------------------------------
        # Rule 5: Uncertain Payment State Policy (Uncertain -> VERIFY)
        # ---------------------------------------------------------------------
        if status in ["PENDING", "PROCESSING", "UNCERTAIN", "AUTHORIZED"]:
            return PolicyEvaluationResponse(
                decision="VERIFY",
                policy="UNCERTAIN_PAYMENT_STATE_POLICY",
                reason=f"Payment status '{status}' is uncertain. Gateway verification required before action."
            )

        # ---------------------------------------------------------------------
        # Rule 6: High-Value Action Policy (High-value -> HUMAN_APPROVAL)
        # ---------------------------------------------------------------------
        if amount >= request.high_value_threshold:
            return PolicyEvaluationResponse(
                decision="APPROVAL_REQUIRED",
                policy="HIGH_VALUE_ACTION_POLICY",
                reason=f"Action amount ₹{amount:.2f} meets or exceeds high-value threshold ₹{request.high_value_threshold:.2f}. Human approval required."
            )

        # ---------------------------------------------------------------------
        # Rule 7 & Rule 1: Exceeded Retry Limit Policy (Max retries = 2 -> ESCALATE)
        # ---------------------------------------------------------------------
        if action == "retry" and request.retry_count >= 2:
            return PolicyEvaluationResponse(
                decision="ESCALATE",
                policy="EXCEEDED_RETRY_LIMIT_POLICY",
                reason=f"Retry count ({request.retry_count}) reached maximum limit of 2 retries. Escalation required."
            )

        # ---------------------------------------------------------------------
        # Rule 2: Maximum Customer Contacts Policy (Max contacts = 3 -> BLOCK)
        # ---------------------------------------------------------------------
        if action in ["payment_link", "reminder"] and request.contact_count >= 3:
            return PolicyEvaluationResponse(
                decision="BLOCK",
                policy="MAXIMUM_CUSTOMER_CONTACTS_POLICY",
                reason=f"Customer contact count ({request.contact_count}) reached maximum limit of 3 communications."
            )

        # ---------------------------------------------------------------------
        # Rule 8 & 9: Cooldown and Duplicate Action Checks
        # ---------------------------------------------------------------------
        if request.last_action_timestamp:
            last_ts = request.last_action_timestamp
            if last_ts.tzinfo is None:
                last_ts = last_ts.replace(tzinfo=timezone.utc)
            
            elapsed_seconds = (now - last_ts).total_seconds()
            elapsed_minutes = max(0.0, elapsed_seconds / 60.0)

            # Rule 8: Prevent Duplicate Actions
            if request.last_action_type and request.last_action_type.lower() == action:
                if elapsed_minutes < request.cooldown_minutes:
                    return PolicyEvaluationResponse(
                        decision="BLOCK",
                        policy="PREVENT_DUPLICATE_ACTIONS_POLICY",
                        reason=f"Duplicate action '{action}' requested within cooldown window ({request.cooldown_minutes} mins)."
                    )

            # Rule 9: Enforce Cooldown Periods
            if action in ["retry", "payment_link", "reminder"] and elapsed_minutes < request.cooldown_minutes:
                remaining = request.cooldown_minutes - elapsed_minutes
                return PolicyEvaluationResponse(
                    decision="BLOCK",
                    policy="ENFORCE_COOLDOWN_PERIOD_POLICY",
                    reason=f"Cooldown period of {request.cooldown_minutes} minutes has not elapsed. Time remaining: {remaining:.1f} minutes."
                )

        # ---------------------------------------------------------------------
        # Default Outcome: Allow
        # ---------------------------------------------------------------------
        return PolicyEvaluationResponse(
            decision="ALLOW",
            policy="STANDARD_POLICY_PASSED",
            reason="Proposed action complies with all deterministic financial safety policies."
        )

policy_engine = RecoveryPolicyEngine()
