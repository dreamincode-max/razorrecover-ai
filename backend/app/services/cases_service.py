import os
import csv
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional, List
from uuid import UUID
from fastapi import HTTPException
from app.schemas.db_schemas import RevenueCaseResponse
from app.schemas.api_schemas import CaseListResponse

class CasesService:
    def _parse_row(self, row: dict) -> RevenueCaseResponse:
        return RevenueCaseResponse(
            id=UUID(row["id"]),
            payment_id=UUID(row["payment_id"]),
            customer_id=UUID(row["customer_id"]),
            subscription_id=UUID(row["subscription_id"]) if row.get("subscription_id") else None,
            amount_at_risk=Decimal(row["amount_at_risk"]),
            recovered_amount=Decimal(row["recovered_amount"]),
            status=row["status"],
            recovery_health_score=Decimal(row["recovery_health_score"]) if row.get("recovery_health_score") else None,
            current_stage=row["current_stage"],
            next_action_due_at=datetime.fromisoformat(row["next_action_due_at"]) if row.get("next_action_due_at") else None,
            resolved_at=datetime.fromisoformat(row["resolved_at"]) if row.get("resolved_at") else None,
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"])
        )

    def list_cases(
        self,
        status: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> CaseListResponse:
        csv_path = os.path.join("..", "data", "raw", "revenue_cases.csv")
        all_cases: List[RevenueCaseResponse] = []

        if os.path.exists(csv_path):
            with open(csv_path, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if status and row["status"] != status:
                        continue
                    all_cases.append(self._parse_row(row))

        total_count = len(all_cases)
        paginated_items = all_cases[offset : offset + limit]

        return CaseListResponse(
            items=paginated_items,
            total_count=total_count,
            limit=limit,
            offset=offset
        )

    def get_case_by_id(self, case_id: UUID) -> RevenueCaseResponse:
        csv_path = os.path.join("..", "data", "raw", "revenue_cases.csv")
        cid_str = str(case_id)

        if os.path.exists(csv_path):
            with open(csv_path, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row["id"] == cid_str:
                        return self._parse_row(row)

        raise HTTPException(
            status_code=404,
            detail=f"Revenue recovery case with ID '{case_id}' was not found."
        )

cases_service = CasesService()
