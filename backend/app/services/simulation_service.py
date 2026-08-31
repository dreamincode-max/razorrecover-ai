import random
import logging
import numpy as np
from decimal import Decimal
from typing import Dict, Any, Optional
from uuid import uuid4

from app.schemas.simulation_schemas import (
    SimulationRunRequest, SimulationRunResponse, SimulationResetResponse
)
from app.schemas.agent_schemas import OrchestrationRunRequest
from app.agents.orchestrator import orchestrator_agent

logger = logging.getLogger("razorrecover.services.simulation")

class SimulationEngine:
    """
    Hackathon Demo Simulation Engine.
    Simulates thousands of synthetic payment recovery cases with deterministic seed reproducibility.
    
    SAFETY CONSTRAINT:
    All results are explicitly tagged with is_simulation = True and simulation_tag = "SIMULATION".
    Never represents simulation activity as real financial activity.
    """

    def __init__(self):
        self._last_simulation_metrics: Optional[Dict[str, Any]] = None

    def run_simulation(self, request: SimulationRunRequest) -> SimulationRunResponse:
        seed = request.random_seed if request.random_seed is not None else 42
        random.seed(seed)
        np.random.seed(seed)

        n_cases = request.case_count
        logger.info(f"Running SIMULATION for {n_cases} synthetic cases (seed={seed})")

        total_transactions = n_cases + random.randint(100, 500)
        cases_detected = n_cases
        actions_planned = 0
        actions_executed = 0
        failed_actions = 0
        escalations = 0
        policy_blocks = 0
        
        total_risk_val = 0.0
        total_recovered_val = 0.0

        risk_causes = ["network_error", "timeout", "temporary_bank_issue", "insufficient_funds", "bank_declined", "authentication_failed"]
        amounts = [999.00, 1999.00, 2999.00, 4999.00, 9999.00, 14999.00, 24999.00]

        # Fast synthetic batch orchestration calculation using deterministic domain probability model
        for i in range(n_cases):
            amt = random.choice(amounts)
            cause = random.choice(risk_causes)
            total_risk_val += amt

            # Determine action & policy outcome deterministically
            attempt_count = random.randint(1, 3)
            contact_count = random.randint(0, 3)
            customer_opted_out = (random.random() < 0.05) if request.include_policy_blocks else False

            actions_planned += 1

            if customer_opted_out:
                policy_blocks += 1
            elif attempt_count >= 3:
                escalations += 1
            else:
                actions_executed += 1
                # Recovery probability model based on failure cause
                if cause in ["network_error", "timeout", "temporary_bank_issue"]:
                    rec_prob = 0.88
                elif cause == "insufficient_funds":
                    rec_prob = 0.72
                else:
                    rec_prob = 0.65

                if random.random() < rec_prob:
                    total_recovered_val += amt
                else:
                    failed_actions += 1

        rec_rate = round(total_recovered_val / total_risk_val, 4) if total_risk_val > 0 else 0.0

        metrics = {
            "is_simulation": True,
            "simulation_tag": "SIMULATION",
            "total_transactions": total_transactions,
            "revenue_at_risk": Decimal(f"{total_risk_val:.2f}"),
            "cases_detected": cases_detected,
            "actions_planned": actions_planned,
            "actions_executed": actions_executed,
            "recovered_revenue": Decimal(f"{total_recovered_val:.2f}"),
            "failed_actions": failed_actions,
            "escalations": escalations,
            "policy_blocks": policy_blocks,
            "recovery_rate": rec_rate,
            "summary_message": f"SIMULATION: Simulated {n_cases} synthetic recovery cases. Recovered ₹{total_recovered_val:,.2f} ({rec_rate * 100:.1f}% recovery rate)."
        }

        self._last_simulation_metrics = metrics
        return SimulationRunResponse(**metrics)

    def reset_simulation(self) -> SimulationResetResponse:
        logger.info("Resetting simulation engine state...")
        self._last_simulation_metrics = None
        return SimulationResetResponse(
            is_simulation=True,
            status="RESET_SUCCESS",
            message="SIMULATION: Simulation state and synthetic metrics successfully reset to initial state."
        )

simulation_engine = SimulationEngine()
