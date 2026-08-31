import logging
from decimal import Decimal
from typing import Dict, Any, Optional
from uuid import UUID
from app.ai.factory import get_ai_provider
from app.ai.base import AICompletionRequest, AIProvider
from app.schemas.agent_schemas import (
    StrategyRequest, StrategyResponse, StrategyLLMOutput
)

logger = logging.getLogger("razorrecover.agents.strategist")

VALID_ACTIONS = {"retry", "payment_link", "reminder", "wait", "escalate", "stop"}

class RecoveryStrategistAgent:
    """
    Autonomous Recovery Strategy Agent.
    Synthesizes root cause diagnostics, empirical ML recovery probabilities, customer history,
    and merchant policy constraints into an optimal, policy-compliant recovery action.
    
    TRANSPARENT CALCULATION RULE:
    expected_recovery = round(amount * recovery_probability, 2)
    The LLM helps reason about strategic context, but expected recovery is calculated deterministically.
    
    SAFETY CONSTRAINT: Never executes financial actions or payment retries.
    """

    def __init__(self, ai_provider: AIProvider = None):
        self._ai_provider = ai_provider

    def _get_provider(self) -> AIProvider:
        return self._ai_provider or get_ai_provider()

    def strategize(self, payload: StrategyRequest) -> StrategyResponse:
        logger.info(f"Synthesizing recovery strategy for payment_id={payload.payment_id}")

        # 1. Enforce inactive policy constraint
        if not payload.policy_is_active:
            logger.info(f"Policy inactive for payment_id={payload.payment_id}. Enforcing STOP action.")
            return StrategyResponse(
                case_id=payload.case_id,
                payment_id=payload.payment_id,
                action="stop",
                confidence=1.00,
                expected_recovery=Decimal("0.00"),
                recovery_probability_used=0.00,
                reasoning_summary="Merchant dunning policy is inactive. Recovery operations halted.",
                is_fallback=False,
                policy_applied=True
            )

        provider = self._get_provider()
        prompt = self._build_strategy_prompt(payload)
        req = AICompletionRequest(
            prompt=prompt,
            system_prompt=(
                "You are an expert Strategic Dunning AI for RazorRecover AI. "
                "Analyze payment failure diagnostic, ML recovery probabilities, and policy constraints. "
                "Output ONLY valid JSON matching this schema: "
                "{\"action\": \"<one of: retry, payment_link, reminder, wait, escalate, stop>\", "
                "\"confidence\": 0.85, "
                "\"reasoning_summary\": \"<strategic justification>\"}"
            ),
            temperature=0.1,
            response_format_json=True
        )

        try:
            res = provider.generate_completion(req)
            data = res.parse_json()
            llm_output = StrategyLLMOutput(**data)

            chosen_action = llm_output.action.lower().strip()
            if chosen_action not in VALID_ACTIONS:
                logger.warning(f"AI returned invalid action '{chosen_action}'. Defaulting to 'retry'.")
                chosen_action = "retry"

            confidence = round(llm_output.confidence, 2)
            reasoning = llm_output.reasoning_summary

            # 2. Enforce merchant max retries policy constraint
            policy_overridden = False
            if chosen_action == "retry" and payload.attempt_count >= payload.merchant_max_retries:
                logger.info(f"Retry limit ({payload.merchant_max_retries}) reached. Pivoting action from retry to payment_link.")
                chosen_action = "payment_link"
                reasoning = f"Merchant policy retry threshold of {payload.merchant_max_retries} attempts reached. Pivoted action to payment_link."
                policy_overridden = True

            # 3. Transparently calculate expected recovery (LLM CANNOT fabricate numbers)
            prob_used = float(payload.ml_probabilities.get(chosen_action, 0.0))
            expected_rec = round(Decimal(str(payload.amount)) * Decimal(str(prob_used)), 2)

            return StrategyResponse(
                case_id=payload.case_id,
                payment_id=payload.payment_id,
                action=chosen_action,
                confidence=confidence,
                expected_recovery=expected_rec,
                recovery_probability_used=prob_used,
                reasoning_summary=reasoning,
                is_fallback=False,
                policy_applied=True
            )

        except Exception as e:
            logger.warning(f"AI Strategy formulation failed: {e}. Executing rule-based fallback strategy.")
            return self._rule_based_fallback(payload)

    def _build_strategy_prompt(self, payload: StrategyRequest) -> str:
        return f"""
Synthesize optimal recovery strategy decision for:
- Payment ID: {payload.payment_id}
- Transaction Amount: ₹{payload.amount}
- Root Cause Diagnostic: {payload.diagnosis_root_cause} (Confidence: {payload.diagnosis_confidence})
- ML Candidate Recovery Probabilities: {payload.ml_probabilities}
- Current Attempt Count: {payload.attempt_count} / Merchant Max Retries: {payload.merchant_max_retries}
- Customer Risk Segment: {payload.customer_risk_segment}

Select best action (retry, payment_link, reminder, wait, escalate, stop) and strategic reasoning summary.
"""

    def _rule_based_fallback(self, payload: StrategyRequest) -> StrategyResponse:
        probs = payload.ml_probabilities or {}
        
        # Filter candidate options based on retry policy
        valid_probs = dict(probs)
        if payload.attempt_count >= payload.merchant_max_retries:
            valid_probs.pop("retry", None)

        if valid_probs:
            best_action = max(valid_probs, key=valid_probs.get)
            prob_used = float(valid_probs[best_action])
        else:
            best_action = "payment_link"
            prob_used = 0.50

        expected_rec = round(Decimal(str(payload.amount)) * Decimal(str(prob_used)), 2)

        return StrategyResponse(
            case_id=payload.case_id,
            payment_id=payload.payment_id,
            action=best_action,
            confidence=0.80,
            expected_recovery=expected_rec,
            recovery_probability_used=prob_used,
            reasoning_summary=f"Rule fallback selected '{best_action}' with highest policy-compliant ML probability ({prob_used:.2f}).",
            is_fallback=True,
            policy_applied=True
        )

strategist_agent = RecoveryStrategistAgent()
