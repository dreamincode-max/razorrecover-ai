import logging
from typing import List, Dict, Any
from app.ai.factory import get_ai_provider
from app.ai.base import AICompletionRequest, AIProvider
from app.schemas.agent_schemas import (
    DiagnosisRequest, DiagnosisResponse, DiagnosisLLMOutput
)

logger = logging.getLogger("razorrecover.agents.diagnostician")

VALID_ROOT_CAUSES = {
    "temporary_bank_issue",
    "insufficient_funds",
    "authentication_issue",
    "network_issue",
    "repeated_customer_failure",
    "checkout_abandonment",
    "overdue_receivable",
    "unknown"
}

INTERVENTIONS_MAP = {
    "temporary_bank_issue": ["SCHEDULE_SMART_RETRY", "WAIT_OFF_PEAK_WINDOW"],
    "network_issue": ["SCHEDULE_IMMEDIATE_RETRY", "VERIFY_PAYMENT_GATEWAY_HEALTH"],
    "insufficient_funds": ["SCHEDULE_PAYDAY_RETRY", "SEND_EMAIL_REMINDER", "OFFER_DOWNGRADE"],
    "repeated_customer_failure": ["SEND_URGENT_WHATSAPP", "OFFER_ALTERNATIVE_PAYMENT_METHOD", "PAUSE_SUBSCRIPTION"],
    "authentication_issue": ["SEND_ONE_CLICK_PAYMENT_LINK", "SEND_SMS_ALERT"],
    "checkout_abandonment": ["SEND_ABANDONED_CHECKOUT_EMAIL", "OFFER_LIMITED_DISCOUNT"],
    "overdue_receivable": ["SEND_DUNNING_NOTICE", "SCHEDULE_DIRECT_DEBIT"],
    "unknown": ["SCHEDULE_STANDARD_RETRY", "LOG_FOR_MANUAL_REVIEW"]
}

class RevenueDiagnosticianAgent:
    """
    Autonomous Revenue Diagnosis Agent.
    Evaluates failed payment signals, customer risk history, error codes, and subscription context.
    Uses Phase 6 AIProvider layer for structured root cause diagnosis with guaranteed zero-downtime fallback.
    
    SAFETY CONSTRAINT: Never executes financial actions or payment retries.
    """

    def __init__(self, ai_provider: AIProvider = None):
        self._ai_provider = ai_provider

    def _get_provider(self) -> AIProvider:
        return self._ai_provider or get_ai_provider()

    def diagnose(self, payload: DiagnosisRequest) -> DiagnosisResponse:
        logger.info(f"Diagnosing payment failure for payment_id={payload.payment_id}")
        provider = self._get_provider()

        prompt = self._build_diagnostic_prompt(payload)
        req = AICompletionRequest(
            prompt=prompt,
            system_prompt=(
                "You are an expert Fintech Payment Failure Diagnostic AI for RazorRecover AI. "
                "Analyze payment failure context and output ONLY valid JSON matching this exact schema: "
                "{\"root_cause\": \"<one of: temporary_bank_issue, insufficient_funds, authentication_issue, network_issue, repeated_customer_failure, checkout_abandonment, overdue_receivable, unknown>\", "
                "\"confidence\": 0.85, "
                "\"explanation\": \"<brief reason>\", "
                "\"candidate_interventions\": [\"<action_1>\", \"<action_2>\"]}"
            ),
            temperature=0.1,
            response_format_json=True
        )

        try:
            res = provider.generate_completion(req)
            data = res.parse_json()
            llm_output = DiagnosisLLMOutput(**data)

            # Validate root cause taxonomy
            root_cause = llm_output.root_cause.lower().strip()
            if root_cause not in VALID_ROOT_CAUSES:
                logger.warning(f"AI returned invalid root cause '{root_cause}'. Normalizing to 'unknown'.")
                root_cause = "unknown"

            # Filter or supply candidate interventions if missing
            interventions = llm_output.candidate_interventions
            if not interventions:
                interventions = INTERVENTIONS_MAP.get(root_cause, INTERVENTIONS_MAP["unknown"])

            return DiagnosisResponse(
                case_id=payload.case_id,
                payment_id=payload.payment_id,
                customer_id=payload.customer_id,
                root_cause=root_cause,
                confidence=round(llm_output.confidence, 2),
                explanation=llm_output.explanation,
                candidate_interventions=interventions,
                is_fallback=False,
                provider_used=res.provider_name
            )

        except Exception as e:
            logger.warning(f"AI Provider diagnostic failed or returned malformed output: {e}. Executing rule-based fallback.")
            return self._rule_based_fallback(payload)

    def _build_diagnostic_prompt(self, payload: DiagnosisRequest) -> str:
        return f"""
Analyze the following payment failure context:
- Payment ID: {payload.payment_id}
- Customer ID: {payload.customer_id}
- Transaction Amount: ₹{payload.amount}
- Error Code: {payload.error_code or 'UNKNOWN'}
- Error Description: {payload.error_description or 'None'}
- Payment Method: {payload.payment_method or 'CARD'}
- Attempt Count: {payload.attempt_count}
- Days Overdue: {payload.days_overdue}
- Customer Risk Segment: {payload.customer_risk_segment}
- Historical Success Rate: {payload.historical_success_rate or 0.85}
- Total Past Failures: {payload.total_past_failures}

Determine the primary root cause, diagnostic confidence, explanation, and candidate interventions.
"""

    def _rule_based_fallback(self, payload: DiagnosisRequest) -> DiagnosisResponse:
        err = (payload.error_code or "").lower()
        method = (payload.payment_method or "").upper()
        attempts = payload.attempt_count
        risk_seg = (payload.customer_risk_segment or "MEDIUM").upper()

        if method == "CHECKOUT_ABANDONED" or err == "checkout_abandoned":
            root_cause = "checkout_abandonment"
            conf = 0.90
            exp = "Customer closed or abandoned payment checkout screen before completing authorization."
        elif payload.days_overdue > 0:
            root_cause = "overdue_receivable"
            conf = 0.90
            exp = f"Payment invoice is overdue by {payload.days_overdue} days without settlement."
        elif err in ["network_error", "timeout"]:
            root_cause = "network_issue"
            conf = 0.85
            exp = "Network connectivity timeout occurred between payment gateway and issuing bank."
        elif err == "temporary_bank_issue":
            root_cause = "temporary_bank_issue"
            conf = 0.85
            exp = "Core bank processing servers encountered intermittent maintenance or overload."
        elif err == "insufficient_funds":
            if attempts > 2 or risk_seg in ["HIGH", "CRITICAL"]:
                root_cause = "repeated_customer_failure"
                conf = 0.80
                exp = f"Customer account has insufficient funds after {attempts} repeated retry attempts."
            else:
                root_cause = "insufficient_funds"
                conf = 0.85
                exp = "Customer bank account lacked sufficient funds at time of billing attempt."
        elif err in ["authentication_failed", "otp_timeout"]:
            root_cause = "authentication_issue"
            conf = 0.80
            exp = "Customer failed 2FA / OTP authentication check or session timed out."
        else:
            root_cause = "unknown"
            conf = 0.50
            exp = f"Unclassified payment failure pattern with error code: '{payload.error_code or 'NONE'}'."

        interventions = INTERVENTIONS_MAP.get(root_cause, INTERVENTIONS_MAP["unknown"])

        return DiagnosisResponse(
            case_id=payload.case_id,
            payment_id=payload.payment_id,
            customer_id=payload.customer_id,
            root_cause=root_cause,
            confidence=conf,
            explanation=exp,
            candidate_interventions=interventions,
            is_fallback=True,
            provider_used="rule_based_fallback"
        )

diagnostician_agent = RevenueDiagnosticianAgent()
