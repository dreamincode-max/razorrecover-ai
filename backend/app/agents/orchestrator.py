import logging
from datetime import datetime, timezone
from decimal import Decimal
from typing import Dict, Any, List, Optional, Union
from uuid import UUID

from app.schemas.agent_schemas import (
    OrchestrationRunRequest, OrchestrationRunResponse,
    DetectionRequest, DiagnosisRequest, StrategyRequest
)
from app.agents.detector import detector_agent
from app.agents.diagnostician import diagnostician_agent, RevenueDiagnosticianAgent
from app.ml.predictor import predictor_service
from app.agents.strategist import strategist_agent, RecoveryStrategistAgent
from app.policies.recovery_policy import policy_engine
from app.schemas.policy_schemas import PolicyEvaluationRequest
from app.tools.razorpay_tools import create_payment_link_tool, retry_payment_tool
from app.tools.notification_tools import send_payment_reminder
from app.tools.database_tools import record_agent_action, record_agent_outcome
from app.services.verifier_service import verifier_service
from app.ai.base import AIProvider, AICompletionRequest, AICompletionResponse

logger = logging.getLogger("razorrecover.agents.orchestrator")

class FailingAIProvider(AIProvider):
    def generate_completion(self, request: AICompletionRequest) -> AICompletionResponse:
        raise RuntimeError("AI Provider connection timeout.")
    async def generate_completion_async(self, request: AICompletionRequest) -> AICompletionResponse:
        raise RuntimeError("AI Provider connection timeout.")

class OrchestratorAgent:
    """
    Autonomous Agentic Orchestrator for RazorRecover AI (Phase 12 & Phase 13).
    Combines Detector, Diagnostician, ML Predictor, Strategist, Financial Policy Engine,
    Controlled Tools, and Post-Action Verification into a fault-tolerant recovery pipeline.
    
    ZERO BLIND RETRY GUARANTEE:
    If a payment action times out or returns an uncertain state, the orchestrator queries
    gateway payment state and halts duplicate retries immediately.
    """

    def run_workflow(self, request: OrchestrationRunRequest) -> OrchestrationRunResponse:
        timeline: List[Dict[str, Any]] = []
        payment_id = request.payment_id
        customer_id = request.customer_id
        subscription_id = request.subscription_id
        amount = request.amount
        scenario = request.simulate_scenario

        logger.info(f"Starting orchestration workflow for payment_id={payment_id} (scenario={scenario})")
        self._log_timeline(timeline, "START", f"Workflow initialized for payment ₹{amount} (scenario={scenario or 'standard'})")

        case_id: Optional[Union[UUID, str]] = None
        iteration = 1
        max_iterations = min(request.max_iterations, 5)

        current_attempt = request.attempt_count
        current_contacts = request.contact_count
        customer_opted_out = request.customer_opted_out
        if scenario in ["policy_blocked", "customer_opted_out"]:
            customer_opted_out = True
        elif scenario in ["duplicate_retry", "max_retries"]:
            current_attempt = 3
        payment_status = "SUCCESS" if scenario == "already_succeeded" else request.status

        # Handle AI provider unavailability scenario
        if scenario == "ai_unavailable":
            diag_agent = RevenueDiagnosticianAgent(ai_provider=FailingAIProvider())
            strat_agent = RecoveryStrategistAgent(ai_provider=FailingAIProvider())
        else:
            diag_agent = diagnostician_agent
            strat_agent = strategist_agent

        final_status = "FAILED"
        selected_action = "stop"
        policy_result: Dict[str, Any] = {"decision": "ALLOW", "policy": "NONE", "reason": "Workflow started"}
        outcome: Dict[str, Any] = {"recovery_status": "UNRESOLVED", "amount_recovered": 0.00}

        while iteration <= max_iterations:
            logger.info(f"Orchestration Iteration {iteration}/{max_iterations}")

            # -----------------------------------------------------------------
            # 1. DETECT
            # -----------------------------------------------------------------
            detect_req = DetectionRequest(
                payment_id=payment_id,
                customer_id=customer_id,
                subscription_id=subscription_id,
                amount=amount,
                currency=request.currency,
                status=payment_status,
                payment_method=request.payment_method,
                error_code=request.error_code,
                error_description=request.error_description,
                customer_risk_segment=request.customer_risk_segment
            )
            detect_res = detector_agent.detect(detect_req)
            case_id = detect_res.case_id or case_id

            self._log_timeline(timeline, "DETECT", {
                "risk_type": detect_res.risk_type,
                "risk_score": detect_res.risk_score,
                "priority": detect_res.priority,
                "case_id": str(case_id) if case_id else None
            })

            if payment_status.upper() == "SUCCESS" or scenario == "already_succeeded":
                final_status = "COMPLETED"
                outcome = {"recovery_status": "RECOVERED", "amount_recovered": float(amount)}
                self._log_timeline(timeline, "RECORD_OUTCOME", "Payment is marked SUCCESS. Recovery completed. Workflow stopped.")
                break

            # -----------------------------------------------------------------
            # 2. DIAGNOSE
            # -----------------------------------------------------------------
            diag_req = DiagnosisRequest(
                case_id=case_id,
                payment_id=payment_id,
                customer_id=customer_id,
                subscription_id=subscription_id,
                amount=amount,
                error_code=request.error_code,
                error_description=request.error_description,
                attempt_count=current_attempt,
                customer_risk_segment=request.customer_risk_segment
            )
            diag_res = diag_agent.diagnose(diag_req)
            self._log_timeline(timeline, "DIAGNOSE", {
                "root_cause": diag_res.root_cause,
                "confidence": diag_res.confidence,
                "is_fallback": diag_res.is_fallback,
                "explanation": diag_res.explanation
            })

            # -----------------------------------------------------------------
            # 3. PREDICT (ML Component)
            # -----------------------------------------------------------------
            ml_input = {
                "payment_amount": float(amount),
                "customer_success_rate": 0.85,
                "previous_failures": current_attempt - 1,
                "failure_reason": diag_res.root_cause,
                "candidate_interventions": ["retry", "payment_link", "reminder", "wait"]
            }
            predict_res = predictor_service.predict_intervention_probabilities(ml_input)
            ml_probs = predict_res["probabilities"]
            self._log_timeline(timeline, "PREDICT", {
                "ml_probabilities": ml_probs,
                "recommended_intervention": predict_res["recommended_intervention"]
            })

            # -----------------------------------------------------------------
            # 4. STRATEGY
            # -----------------------------------------------------------------
            strat_req = StrategyRequest(
                case_id=case_id,
                payment_id=payment_id,
                customer_id=customer_id,
                amount=amount,
                diagnosis_root_cause=diag_res.root_cause,
                diagnosis_confidence=diag_res.confidence,
                ml_probabilities=ml_probs,
                attempt_count=current_attempt,
                customer_risk_segment=request.customer_risk_segment
            )
            strat_res = strat_agent.strategize(strat_req)
            selected_action = strat_res.action
            self._log_timeline(timeline, "STRATEGY", {
                "selected_action": selected_action,
                "confidence": strat_res.confidence,
                "expected_recovery": float(strat_res.expected_recovery),
                "reasoning": strat_res.reasoning_summary
            })

            # -----------------------------------------------------------------
            # 5. POLICY_CHECK (Financial Policy Engine)
            # -----------------------------------------------------------------
            policy_req = PolicyEvaluationRequest(
                case_id=case_id,
                payment_id=payment_id,
                customer_id=customer_id,
                proposed_action=selected_action,
                amount=amount,
                payment_status=payment_status,
                customer_opted_out=customer_opted_out,
                retry_count=current_attempt - 1,
                contact_count=current_contacts
            )
            pol_eval = policy_engine.evaluate(policy_req)
            policy_result = {
                "decision": pol_eval.decision,
                "policy": pol_eval.policy,
                "reason": pol_eval.reason
            }
            self._log_timeline(timeline, "POLICY_CHECK", policy_result)

            # Record action attempt
            record_agent_action(
                case_id=case_id,
                payment_id=payment_id,
                agent_name="orchestrator",
                action_type=selected_action,
                action_details={"amount": float(amount), "iteration": iteration},
                policy_decision=pol_eval.decision,
                policy_name=pol_eval.policy
            )

            # Policy Immunity Gate
            if pol_eval.decision == "BLOCK":
                final_status = "BLOCKED"
                outcome = {"recovery_status": "BLOCKED_BY_POLICY", "amount_recovered": 0.00}
                self._log_timeline(timeline, "STOP", f"Action '{selected_action}' BLOCKED by policy '{pol_eval.policy}'.")
                break
            elif pol_eval.decision == "APPROVAL_REQUIRED":
                final_status = "PENDING_APPROVAL"
                outcome = {"recovery_status": "AWAITING_HUMAN_APPROVAL", "amount_recovered": 0.00}
                self._log_timeline(timeline, "STOP", f"Action '{selected_action}' requires human approval.")
                break
            elif pol_eval.decision == "ESCALATE":
                final_status = "ESCALATED"
                outcome = {"recovery_status": "ESCALATED_TO_HUMAN_OPS", "amount_recovered": 0.00}
                self._log_timeline(timeline, "STOP", f"Action '{selected_action}' ESCALATED by policy engine.")
                break

            # -----------------------------------------------------------------
            # 6. EXECUTE
            # -----------------------------------------------------------------
            exec_res = {}
            if selected_action == "retry":
                exec_res = retry_payment_tool(
                    payment_id=payment_id,
                    amount=amount,
                    customer_id=customer_id,
                    retry_count=current_attempt - 1,
                    payment_status=payment_status
                )
                current_attempt += 1
            elif selected_action == "payment_link":
                exec_res = create_payment_link_tool(
                    payment_id=payment_id,
                    amount=amount,
                    customer_id=customer_id,
                    contact_count=current_contacts,
                    customer_opted_out=request.customer_opted_out
                )
                current_contacts += 1
            elif selected_action == "reminder":
                exec_res = send_payment_reminder(
                    customer_id=customer_id,
                    payment_id=payment_id,
                    channel="WHATSAPP",
                    message_body="Hi Rohan, your payment is pending. Please complete it here.",
                    contact_count=current_contacts,
                    customer_opted_out=request.customer_opted_out,
                    amount=amount
                )
                current_contacts += 1
            else:
                exec_res = {"success": True, "action_executed": False, "status": "WAITING_OR_STOPPED"}

            self._log_timeline(timeline, "EXECUTE", {
                "action": selected_action,
                "execution_result": exec_res
            })

            # -----------------------------------------------------------------
            # 7. VERIFY (Zero Blind Retry Verification)
            # -----------------------------------------------------------------
            verification = verifier_service.verify_action_and_payment_state(
                payment_id=payment_id,
                action_type=selected_action,
                execution_result=exec_res,
                simulate_scenario=scenario
            )
            
            ver_status = verification.get("verified_status")
            self._log_timeline(timeline, "VERIFY", verification)

            if ver_status == "UNCERTAIN":
                # TIMEOUT / UNCERTAIN STATE HANDLING: DO NOT BLINDLY RETRY! HALT DUPLICATE RETRY & ESCALATE
                final_status = "ESCALATED"
                outcome = {
                    "recovery_status": "UNCERTAIN_GATEWAY_STATE",
                    "amount_recovered": 0.00,
                    "blind_retry_prevented": True,
                    "stop_duplicate_action": True
                }
                self._log_timeline(timeline, "STOP_DUPLICATE_ACTION", "Gateway state UNCERTAIN after timeout. Blind duplicate retry HALTED. Case ESCALATED.")
                break

            elif ver_status == "SUCCESS":
                final_status = "COMPLETED"
                outcome = {
                    "recovery_status": "RECOVERED",
                    "amount_recovered": float(amount),
                    "action_type": selected_action
                }
                record_agent_outcome(
                    action_id=UUID(int=iteration),
                    recovery_status="RECOVERED",
                    amount_recovered=amount,
                    recovery_time_seconds=60
                )
                break

            elif ver_status == "REMINDER_DISPATCHED":
                final_status = "COMPLETED"
                outcome = {
                    "recovery_status": "REMINDER_DISPATCHED",
                    "amount_recovered": 0.00
                }
                break
            else:
                iteration += 1

        if final_status == "FAILED":
            final_status = "ESCALATED"
            outcome = {"recovery_status": "MAX_ITERATIONS_EXCEEDED", "amount_recovered": 0.00}
            self._log_timeline(timeline, "ESCALATE", "Workflow terminated. Case escalated for human operations review.")

        return OrchestrationRunResponse(
            case_id=case_id,
            payment_id=payment_id,
            final_status=final_status,
            selected_action=selected_action,
            policy_result=policy_result,
            outcome=outcome,
            timeline=timeline
        )

    def _log_timeline(self, timeline: List[Dict[str, Any]], step: str, details: Any):
        now_str = datetime.now(timezone.utc).isoformat()
        entry = {
            "step": step,
            "timestamp": now_str,
            "details": details
        }
        timeline.append(entry)
        logger.info(f"Timeline Step [{step}]: {details}")

orchestrator_agent = OrchestratorAgent()
