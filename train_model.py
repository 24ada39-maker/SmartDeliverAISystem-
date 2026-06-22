"""
Model Training & Evaluation Pipeline
─────────────────────────────────────
Orchestrates the full ML workflow:
  1. Generate training data (if not present)
  2. Preprocess & clean
  3. Feature engineering
  4. Train Random Forest Classifier
  5. Evaluate with full metrics suite
  6. Save model + feature engineer with joblib

Usage:
    python ml/train_model.py
"""

import os
import sys
import time
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
    roc_auc_score,
)

# ── Ensure project root is on sys.path ──────────────────────────────────────
SCRIPT_DIR  = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
sys.path.insert(0, PROJECT_DIR)

from ml.data_preprocessing import load_data, clean_data, split_data
from ml.feature_engineering import FeatureEngineer

# ── Paths ───────────────────────────────────────────────────────────────────
DATA_PATH       = os.path.join(PROJECT_DIR, "data", "training_data.csv")
MODEL_DIR       = os.path.join(PROJECT_DIR, "models")
MODEL_PATH      = os.path.join(MODEL_DIR, "rf_deliverability_model.joblib")
FE_PATH         = os.path.join(MODEL_DIR, "feature_engineer.joblib")
METRICS_PATH    = os.path.join(MODEL_DIR, "evaluation_metrics.txt")


def print_banner(text: str):
    width = 60
    print("\n" + "=" * width)
    print(f"  {text}")
    print("=" * width)


# ═════════════════════════════════════════════════════════════════════════════
# STEP 1 — DATA GENERATION (if needed)
# ═════════════════════════════════════════════════════════════════════════════

def ensure_training_data():
    if os.path.exists(DATA_PATH):
        print(f"[Data] Found existing training data at {DATA_PATH}")
        return

    print("[Data] No training data found — generating 5000 samples...")
    from ml.generate_training_data import generate

    rows = generate(5000)
    os.makedirs(os.path.dirname(DATA_PATH), exist_ok=True)

    df = pd.DataFrame(rows)
    df.to_csv(DATA_PATH, index=False)
    print(f"[Data] Training data saved to {DATA_PATH}")


# ═════════════════════════════════════════════════════════════════════════════
# STEP 2 & 3 — PREPROCESSING + FEATURE ENGINEERING
# ═════════════════════════════════════════════════════════════════════════════

def prepare_data():
    """Load → Clean → Split → Engineer features."""
    df = load_data(DATA_PATH)
    df = clean_data(df)

    X_train, X_test, y_train, y_test = split_data(df, target_col="deliverable")

    fe = FeatureEngineer()
    X_train_fe = fe.fit_transform(X_train)
    X_test_fe  = fe.transform(X_test)

    return X_train_fe, X_test_fe, y_train, y_test, fe


# ═════════════════════════════════════════════════════════════════════════════
# STEP 4 — MODEL TRAINING
# ═════════════════════════════════════════════════════════════════════════════

def train_model(X_train, y_train):
    """
    Train a Random Forest Classifier with tuned hyperparameters.

    Hyperparameter choices:
      n_estimators=200    — enough trees for stable predictions
      max_depth=15        — prevents overfitting on synthetic data
      min_samples_split=5 — avoids learning noise
      class_weight='balanced' — handles any class imbalance
    """
    print_banner("TRAINING RANDOM FOREST CLASSIFIER")

    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=15,
        min_samples_split=5,
        min_samples_leaf=2,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
    )

    start = time.time()
    model.fit(X_train, y_train)
    elapsed = time.time() - start

    print(f"[Training] Completed in {elapsed:.2f}s")
    print(f"[Training] Trees: {model.n_estimators}, Max Depth: {model.max_depth}")

    return model


# ═════════════════════════════════════════════════════════════════════════════
# STEP 5 — EVALUATION
# ═════════════════════════════════════════════════════════════════════════════

def evaluate_model(model, X_test, y_test, feature_names):
    """
    Comprehensive evaluation suite:
      - Accuracy, Precision, Recall, F1 (weighted & per-class)
      - ROC-AUC
      - Confusion Matrix
      - Feature Importances
    """
    print_banner("MODEL EVALUATION")

    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1]

    # ── Core Metrics ────────────────────────────────────────────────────
    accuracy  = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, average="weighted")
    recall    = recall_score(y_test, y_pred, average="weighted")
    f1        = f1_score(y_test, y_pred, average="weighted")
    roc_auc   = roc_auc_score(y_test, y_proba)

    print(f"\n  Accuracy  : {accuracy:.4f}")
    print(f"  Precision : {precision:.4f}")
    print(f"  Recall    : {recall:.4f}")
    print(f"  F1 Score  : {f1:.4f}")
    print(f"  ROC-AUC   : {roc_auc:.4f}")

    # ── Confusion Matrix ────────────────────────────────────────────────
    cm = confusion_matrix(y_test, y_pred)
    print(f"\n  Confusion Matrix:")
    print(f"                    Predicted")
    print(f"                  No      Yes")
    print(f"  Actual No   [{cm[0][0]:5d}   {cm[0][1]:5d}]")
    print(f"  Actual Yes  [{cm[1][0]:5d}   {cm[1][1]:5d}]")

    # ── Classification Report ───────────────────────────────────────────
    report = classification_report(
        y_test, y_pred,
        target_names=["Not Deliverable", "Deliverable"],
    )
    print(f"\n  Classification Report:\n{report}")

    # ── Feature Importances ─────────────────────────────────────────────
    importances = model.feature_importances_
    feat_imp = sorted(
        zip(feature_names, importances),
        key=lambda x: x[1],
        reverse=True,
    )

    print("  Feature Importances:")
    print("  " + "-" * 45)
    for name, imp in feat_imp:
        bar = "#" * int(imp * 50)
        print(f"  {name:25s} {imp:.4f}  {bar}")

    # ── Save metrics to file ────────────────────────────────────────────
    os.makedirs(MODEL_DIR, exist_ok=True)
    with open(METRICS_PATH, "w") as f:
        f.write("DELIVERABILITY PREDICTION MODEL — EVALUATION METRICS\n")
        f.write("=" * 55 + "\n\n")
        f.write(f"Accuracy  : {accuracy:.4f}\n")
        f.write(f"Precision : {precision:.4f}\n")
        f.write(f"Recall    : {recall:.4f}\n")
        f.write(f"F1 Score  : {f1:.4f}\n")
        f.write(f"ROC-AUC   : {roc_auc:.4f}\n\n")
        f.write(f"Confusion Matrix:\n{cm}\n\n")
        f.write(f"Classification Report:\n{report}\n")
        f.write(f"Feature Importances:\n")
        for name, imp in feat_imp:
            f.write(f"  {name:25s} : {imp:.4f}\n")

    print(f"\n  Metrics saved to: {METRICS_PATH}")

    return {
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "roc_auc": roc_auc,
        "confusion_matrix": cm,
        "feature_importances": feat_imp,
    }


# ═════════════════════════════════════════════════════════════════════════════
# STEP 6 — SAVE MODEL
# ═════════════════════════════════════════════════════════════════════════════

def save_artifacts(model, feature_engineer):
    """Persist the trained model and feature engineer with joblib."""
    print_banner("SAVING ARTIFACTS")

    os.makedirs(MODEL_DIR, exist_ok=True)

    joblib.dump(model, MODEL_PATH)
    print(f"  Model saved           : {MODEL_PATH}")

    joblib.dump(feature_engineer, FE_PATH)
    print(f"  Feature engineer saved : {FE_PATH}")

    model_size = os.path.getsize(MODEL_PATH) / (1024 * 1024)
    fe_size    = os.path.getsize(FE_PATH) / 1024

    print(f"  Model size : {model_size:.2f} MB")
    print(f"  FE size    : {fe_size:.2f} KB")


# ═════════════════════════════════════════════════════════════════════════════
# MAIN
# ═════════════════════════════════════════════════════════════════════════════

def main():
    print_banner("DELIVERABILITY PREDICTION PIPELINE")
    pipeline_start = time.time()

    # Step 1 — Ensure data exists
    ensure_training_data()

    # Step 2 & 3 — Preprocess + Feature engineer
    X_train, X_test, y_train, y_test, fe = prepare_data()

    # Step 4 — Train
    model = train_model(X_train, y_train)

    # Step 5 — Evaluate
    evaluate_model(model, X_test, y_test, feature_names=list(X_train.columns))

    # Step 6 — Save
    save_artifacts(model, fe)

    elapsed = time.time() - pipeline_start
    print_banner(f"PIPELINE COMPLETE  ({elapsed:.1f}s)")


if __name__ == "__main__":
    main()
