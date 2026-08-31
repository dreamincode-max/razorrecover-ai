import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

import logging
import joblib
import pandas as pd
from typing import Dict, Any, List
from app.ml.features import prepare_feature_dict
from app.ml.train import MODEL_FILEPATH, train_recovery_model

logger = logging.getLogger("razorrecover.ml.predictor")

CANDIDATE_INTERVENTIONS = ["retry", "payment_link", "reminder", "wait"]

class RecoveryPredictor:
    """
    ML Recovery Probability Inference Service.
    Loads joblib scikit-learn model artifact to predict recovery probabilities
    across candidate intervention choices (retry, payment_link, reminder, wait).
    """

    def __init__(self):
        self._model = None
        self._load_or_train_model()

    def _load_or_train_model(self):
        if os.path.exists(MODEL_FILEPATH):
            try:
                self._model = joblib.load(MODEL_FILEPATH)
                logger.info("Loaded trained recovery ML model artifact successfully.")
            except Exception as e:
                logger.warning(f"Failed to load saved model artifact: {e}. Retraining model...")
                train_recovery_model()
                self._model = joblib.load(MODEL_FILEPATH)
        else:
            logger.info("Model artifact not found. Training model baseline...")
            train_recovery_model()
            self._model = joblib.load(MODEL_FILEPATH)

    def predict_intervention_probabilities(
        self,
        payload: Dict[str, Any],
        interventions: List[str] = None
    ) -> Dict[str, Any]:
        """
        Predict recovery probabilities for candidate interventions.
        Returns dictionary mapping each intervention to predicted recovery probability.
        """
        if not interventions:
            interventions = CANDIDATE_INTERVENTIONS

        probabilities: Dict[str, float] = {}

        for interv in interventions:
            feat_dict = prepare_feature_dict(payload, intervention_type=interv)
            df = pd.DataFrame([feat_dict])
            
            try:
                if self._model:
                    proba = self._model.predict_proba(df)[0, 1]
                    probabilities[interv] = round(float(proba), 4)
                else:
                    probabilities[interv] = 0.50
            except Exception as e:
                logger.warning(f"ML prediction error for intervention '{interv}': {e}. Using rule fallback.")
                probabilities[interv] = self._rule_fallback_probability(feat_dict, interv)

        # Select optimal intervention
        recommended = max(probabilities, key=probabilities.get) if probabilities else "retry"

        return {
            "probabilities": probabilities,
            "recommended_intervention": recommended,
            "highest_probability": probabilities.get(recommended, 0.0)
        }

    def _rule_fallback_probability(self, feat_dict: Dict[str, Any], interv: str) -> float:
        reason = feat_dict["failure_reason"]
        prob = 0.50
        if reason in ["network_error", "timeout", "temporary_bank_issue"]:
            prob = 0.85 if interv == "retry" else 0.65
        elif reason == "insufficient_funds":
            prob = 0.75 if interv == "reminder" else 0.55
        elif reason in ["bank_declined", "authentication_failed"]:
            prob = 0.80 if interv == "payment_link" else 0.50
        return prob

predictor_service = RecoveryPredictor()
