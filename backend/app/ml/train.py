#!/usr/bin/env python3
"""
RazorRecover AI - Recovery Probability ML Model Trainer
Trains a scikit-learn classifier to predict recovery success probabilities.
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

import csv
import random
import joblib
import numpy as np
from typing import Dict, Any, Tuple, List

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, roc_auc_score, confusion_matrix
)

from app.ml.features import create_feature_pipeline, prepare_feature_dict, ALL_FEATURE_KEYS

# Seed for reproducibility
RANDOM_SEED = 42
random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)

MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")
os.makedirs(MODEL_DIR, exist_ok=True)
MODEL_FILEPATH = os.path.join(MODEL_DIR, "recovery_model.joblib")

def generate_synthetic_ml_dataset(n_samples: int = 5000) -> Tuple[List[Dict[str, Any]], List[int]]:
    """
    Generates training samples based on realistic domain patterns.
    """
    failure_reasons = ["network_error", "timeout", "temporary_bank_issue", "insufficient_funds", "bank_declined", "authentication_failed"]
    interventions = ["retry", "payment_link", "reminder", "wait"]

    samples = []
    labels = []

    for _ in range(n_samples):
        reason = random.choice(failure_reasons)
        interv = random.choice(interventions)
        amt = float(random.choice([999, 1999, 2999, 4999, 9999]))
        succ_rate = float(random.uniform(0.30, 0.98))
        prev_fail = random.randint(0, 5)
        prev_succ = random.randint(1, 20)
        tenure = random.randint(10, 730)
        sub_val = amt
        hours = float(random.uniform(0.5, 48.0))
        prev_outcome = float(random.uniform(0.2, 0.95))

        # Probability calculation based on domain rules
        prob = 0.50
        if reason in ["network_error", "timeout", "temporary_bank_issue"]:
            if interv == "retry":
                prob += 0.35
            elif interv == "payment_link":
                prob += 0.15
        elif reason == "insufficient_funds":
            if interv == "reminder":
                prob += 0.25
            elif interv == "payment_link":
                prob += 0.20
            elif interv == "retry":
                prob += 0.05
        elif reason in ["bank_declined", "authentication_failed"]:
            if interv == "payment_link":
                prob += 0.35
            elif interv == "reminder":
                prob += 0.15

        prob += (succ_rate - 0.5) * 0.30
        prob -= (prev_fail * 0.05)
        prob = max(0.05, min(0.95, prob))

        target = 1 if random.random() < prob else 0

        feat_dict = {
            "payment_amount": amt,
            "customer_success_rate": succ_rate,
            "previous_failures": prev_fail,
            "previous_successes": prev_succ,
            "customer_tenure_days": tenure,
            "subscription_value": sub_val,
            "time_since_failure_hours": hours,
            "previous_intervention_outcomes": prev_outcome,
            "failure_reason": reason,
            "intervention_type": interv
        }
        samples.append(feat_dict)
        labels.append(target)

    return samples, labels

def train_recovery_model() -> Dict[str, Any]:
    print(f"Generating ML training dataset (seed={RANDOM_SEED})...")
    raw_samples, labels = generate_synthetic_ml_dataset(n_samples=5000)

    # 80/20 Train/Test Split
    X_train_raw, X_test_raw, y_train, y_test = train_test_split(
        raw_samples, labels, test_size=0.20, random_state=RANDOM_SEED, stratify=labels
    )

    import pandas as pd
    X_train = pd.DataFrame(X_train_raw)
    X_test = pd.DataFrame(X_test_raw)

    preprocessor = create_feature_pipeline()
    classifier = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        random_state=RANDOM_SEED,
        class_weight="balanced"
    )

    model_pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("classifier", classifier)
    ])

    print("Fitting model pipeline on training dataset...")
    model_pipeline.fit(X_train, y_train)

    print("Evaluating model performance on held-out test dataset...")
    y_pred = model_pipeline.predict(X_test)
    y_proba = model_pipeline.predict_proba(X_test)[:, 1]

    acc = float(accuracy_score(y_test, y_pred))
    prec = float(precision_score(y_test, y_pred))
    rec = float(recall_score(y_test, y_pred))
    auc = float(roc_auc_score(y_test, y_proba))
    cm = confusion_matrix(y_test, y_pred).tolist()

    metrics = {
        "accuracy": round(acc, 4),
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "roc_auc": round(auc, 4),
        "confusion_matrix": cm,
        "test_sample_count": len(y_test)
    }

    print("\nEmpirical Test Set Evaluation Results:")
    print(f" - Accuracy:         {metrics['accuracy']:.4f}")
    print(f" - Precision:        {metrics['precision']:.4f}")
    print(f" - Recall:           {metrics['recall']:.4f}")
    print(f" - ROC-AUC:          {metrics['roc_auc']:.4f}")
    print(f" - Confusion Matrix: {metrics['confusion_matrix']}")

    # Save joblib model artifact
    joblib.dump(model_pipeline, MODEL_FILEPATH)
    print(f"\nModel artifact saved to: {os.path.relpath(MODEL_FILEPATH)}")

    return metrics

if __name__ == "__main__":
    train_recovery_model()
