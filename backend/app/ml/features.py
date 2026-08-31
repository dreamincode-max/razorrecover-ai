from typing import Dict, Any, List
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline

NUMERICAL_FEATURES = [
    "payment_amount",
    "customer_success_rate",
    "previous_failures",
    "previous_successes",
    "customer_tenure_days",
    "subscription_value",
    "time_since_failure_hours",
    "previous_intervention_outcomes"
]

CATEGORICAL_FEATURES = [
    "failure_reason",
    "intervention_type"
]

ALL_FEATURE_KEYS = NUMERICAL_FEATURES + CATEGORICAL_FEATURES

def create_feature_pipeline() -> ColumnTransformer:
    """
    Creates a scikit-learn ColumnTransformer feature processing pipeline.
    Handles numeric imputation + scaling and categorical one-hot encoding.
    """
    num_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ])

    cat_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="constant", fill_value="unknown")),
        ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False))
    ])

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", num_pipeline, NUMERICAL_FEATURES),
            ("cat", cat_pipeline, CATEGORICAL_FEATURES)
        ]
    )

    return preprocessor

def prepare_feature_dict(payload: Dict[str, Any], intervention_type: str = "retry") -> Dict[str, Any]:
    """
    Converts input payload dict into a clean feature dictionary with safe fallback defaults.
    """
    return {
        "payment_amount": float(payload.get("payment_amount") or payload.get("amount") or 2999.00),
        "customer_success_rate": float(payload.get("customer_success_rate") or payload.get("historical_success_rate") or 0.85),
        "previous_failures": int(payload.get("previous_failures") or payload.get("total_past_failures") or 0),
        "previous_successes": int(payload.get("previous_successes") or 5),
        "customer_tenure_days": int(payload.get("customer_tenure_days") or 90),
        "subscription_value": float(payload.get("subscription_value") or payload.get("amount") or 2999.00),
        "time_since_failure_hours": float(payload.get("time_since_failure_hours") or 2.0),
        "previous_intervention_outcomes": float(payload.get("previous_intervention_outcomes") or 0.70),
        "failure_reason": str(payload.get("failure_reason") or payload.get("error_code") or "network_error").lower(),
        "intervention_type": str(intervention_type).lower()
    }
