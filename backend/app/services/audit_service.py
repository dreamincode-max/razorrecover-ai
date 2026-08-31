from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import List
from fastapi import HTTPException
from app.schemas.db_schemas import AuditLogResponse
from app.schemas.api_schemas import AuditLogListResponse
from app.services.cases_service import cases_service

class AuditService:
    def get_audit_logs_for_case(self, case_id: UUID) -> AuditLogListResponse:
        # Verify case exists first (raises 404 if not found)
        case = cases_service.get_case_by_id(case_id)

        now = datetime.now(timezone.utc)
        items = [
            AuditLogResponse(
                id=uuid4(),
                entity_type="REVENUE_CASE",
                entity_id=case_id,
                event_type="CASE_OPENED",
                performed_by="RAZORPAY_WEBHOOK_HANDLER",
                payload={"payment_id": str(case.payment_id), "amount_at_risk": float(case.amount_at_risk)},
                created_at=case.created_at
            ),
            AuditLogResponse(
                id=uuid4(),
                entity_type="REVENUE_CASE",
                entity_id=case_id,
                event_type="RECOVERY_HEALTH_EVALUATED",
                performed_by="RISK_SCORING_ENGINE",
                payload={"health_score": float(case.recovery_health_score or 50.0)},
                created_at=case.created_at
            )
        ]

        if case.status == "RECOVERED":
            items.append(
                AuditLogResponse(
                    id=uuid4(),
                    entity_type="REVENUE_CASE",
                    entity_id=case_id,
                    event_type="PAYMENT_RECOVERY_SUCCESS",
                    performed_by="AUTOMATED_RETRY_ENGINE",
                    payload={"recovered_amount": float(case.recovered_amount)},
                    created_at=case.resolved_at or now
                )
            )

        return AuditLogListResponse(
            case_id=case_id,
            items=items,
            total_count=len(items)
        )

audit_service = AuditService()
