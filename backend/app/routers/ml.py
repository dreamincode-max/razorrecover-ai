from fastapi import APIRouter
from app.schemas.ml_schemas import RecoveryPredictionRequest, RecoveryPredictionResponse
from app.ml.predictor import predictor_service

router = APIRouter(prefix="/ml", tags=["ML Predictions"])

@router.post("/predict", response_model=RecoveryPredictionResponse, summary="Predict Intervention Recovery Probabilities")
def predict_recovery(payload: RecoveryPredictionRequest):
    """
    Invoke scikit-learn ML model to predict payment recovery probabilities across
    candidate interventions (retry, payment_link, reminder, wait) and recommend optimal action.
    """
    input_dict = payload.model_dump()
    candidate_interventions = payload.candidate_interventions
    
    result = predictor_service.predict_intervention_probabilities(
        payload=input_dict,
        interventions=candidate_interventions
    )
    return RecoveryPredictionResponse(**result)
