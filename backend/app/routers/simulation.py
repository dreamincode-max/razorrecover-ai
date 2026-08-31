from fastapi import APIRouter
from app.schemas.simulation_schemas import (
    SimulationRunRequest, SimulationRunResponse, SimulationResetResponse
)
from app.services.simulation_service import simulation_engine

router = APIRouter(prefix="/simulation", tags=["Simulation"])

@router.post("/run", response_model=SimulationRunResponse, summary="Run Hackathon Recovery Batch Simulation")
def run_simulation(request: SimulationRunRequest):
    """
    Simulates thousands of synthetic payment recovery cases with deterministic seed reproducibility.
    Returns aggregate recovery metrics clearly tagged with SIMULATION labels.
    """
    return simulation_engine.run_simulation(request)

@router.post("/reset", response_model=SimulationResetResponse, summary="Reset Simulation State")
def reset_simulation():
    """
    Resets simulation engine state and synthetic baseline metrics to initial state.
    """
    return simulation_engine.reset_simulation()
