import logging
from decimal import Decimal
from typing import Optional
from uuid import UUID, uuid4
from app.schemas.agent_schemas import DetectionRequest, DetectionResponse
from app.schemas.db_schemas import RevenueCaseCreate
from app.services.db_service import db_service

logger = logging.getLogger("razorrecover.agents.detector")

class RevenueDetectorAgent:
    """
    Autonomous Revenue Detection Agent.
    Monitors incoming payment notifications, identifies revenue at risk,
    computes deterministic risk scores, and registers revenue recovery cases.
    
    SAFETY CONSTRAINT: Never executes financial actions (retries, charges, or refunds).
    """

    def detect(self, payload: DetectionRequest) -> DetectionResponse:
        logger.info(f"Analyzing payment notification for payment_id={payload.payment_id}")

        # 1. Check for successful payments with zero overdue days
        if payload.status == "SUCCESS" and payload.days_overdue == 0:
            return DetectionResponse(
                payment_id=payload.payment_id,
                customer_id=payload.customer_id,
                subscription_id=payload.subscription_id,
                amount_at_risk=Decimal("0.00"),
                risk_type="none",
                risk_score=0.00,
                priority="low",
                case_created=False,
                case_id=None,
                message="Payment was successful. No revenue at risk."
            )

        # 2. Classify Risk Type
        risk_type = self._classify_risk_type(payload)

        # 3. Calculate Deterministic Initial Risk Score
        risk_score = self._calculate_risk_score(payload, risk_type)

        # 4. Assign Priority
        priority = self._assign_priority(risk_score)

        # 5. Check for Duplicate Case in DB Service
        existing_cases = db_service.list_revenue_cases()
        for case in existing_cases:
            if str(case.payment_id) == str(payload.payment_id):
                logger.info(f"Duplicate payment detected for payment_id={payload.payment_id}")
                return DetectionResponse(
                    payment_id=payload.payment_id,
                    customer_id=payload.customer_id,
                    subscription_id=payload.subscription_id,
                    amount_at_risk=payload.amount,
                    risk_type=risk_type,
                    risk_score=risk_score,
                    priority=priority,
                    case_created=False,
                    case_id=case.id,
                    message="Duplicate case detected. Case already exists."
                )

        # 6. Create Revenue Recovery Case
        health_score = Decimal(str(round((1.0 - risk_score) * 100.0, 2)))
        new_case = db_service.create_revenue_case(
            RevenueCaseCreate(
                payment_id=payload.payment_id,
                customer_id=payload.customer_id,
                subscription_id=payload.subscription_id,
                amount_at_risk=payload.amount,
                recovered_amount=Decimal("0.00"),
                status="OPEN",
                recovery_health_score=health_score,
                current_stage="INITIAL_DETECTION"
            )
        )

        logger.info(f"Revenue case successfully created case_id={new_case.id} for payment_id={payload.payment_id}")

        return DetectionResponse(
            payment_id=payload.payment_id,
            customer_id=payload.customer_id,
            subscription_id=payload.subscription_id,
            amount_at_risk=payload.amount,
            risk_type=risk_type,
            risk_score=risk_score,
            priority=priority,
            case_created=True,
            case_id=new_case.id,
            message="Revenue at risk identified and recovery case registered."
        )

    def _classify_risk_type(self, payload: DetectionRequest) -> str:
        method = (payload.payment_method or "").upper()
        err = (payload.error_code or "").lower()

        if method == "CHECKOUT_ABANDONED" or err == "checkout_abandoned":
            return "checkout_abandonment"
        elif payload.days_overdue > 0:
            return "overdue_receivable"
        elif payload.subscription_id is not None and payload.status == "FAILED":
            return "subscription_failure"
        else:
            return "payment_failure"

    def _calculate_risk_score(self, payload: DetectionRequest, risk_type: str) -> float:
        # Base weight by risk type
        base_weights = {
            "checkout_abandonment": 0.65,
            "payment_failure": 0.75,
            "subscription_failure": 0.85,
            "overdue_receivable": 0.90
        }
        score = base_weights.get(risk_type, 0.75)

        # Error taxonomy adjustment
        err = (payload.error_code or "").lower()
        if err in ["insufficient_funds", "bank_declined", "authentication_failed"]:
            score += 0.10
        elif err in ["network_error", "timeout"]:
            score -= 0.15
        elif err == "temporary_bank_issue":
            score -= 0.10

        # Customer risk segment adjustment
        seg = (payload.customer_risk_segment or "MEDIUM").upper()
        if seg in ["HIGH", "CRITICAL"]:
            score += 0.10
        elif seg == "LOW":
            score -= 0.10

        # Days overdue adjustment
        if payload.days_overdue > 0:
            score += min(payload.days_overdue * 0.01, 0.10)

        # Clamp between 0.05 and 0.99
        return round(max(0.05, min(0.99, score)), 2)

    def _assign_priority(self, score: float) -> str:
        if score >= 0.90:
            return "critical"
        elif score >= 0.70:
            return "high"
        elif score >= 0.40:
            return "medium"
        else:
            return "low"

detector_agent = RevenueDetectorAgent()
