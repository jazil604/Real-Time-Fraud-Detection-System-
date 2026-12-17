from pathlib import Path
import json
import numpy as np
import pandas as pd
import mlflow
import mlflow.sklearn
from sklearn.datasets import make_classification
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.model_selection import train_test_split
import joblib

ROOT = Path(__file__).resolve().parent
MODEL_DIR = ROOT / "models"
MODEL_DIR.mkdir(exist_ok=True)
FEATURES = ["amount", "hour", "distance_from_home", "previous_failed_attempts",
            "is_international", "merchant_risk"]

def create_demo_data(n=5000):
    rng = np.random.default_rng(42)
    X, y = make_classification(n_samples=n, n_features=6, n_informative=4,
        n_redundant=0, n_repeated=0, n_classes=2, weights=[0.94, 0.06],
        class_sep=1.0, random_state=42)
    df = pd.DataFrame(X, columns=FEATURES)
    df["amount"] = np.clip(np.abs(df["amount"]) * 300 + 20, 1, 5000)
    df["hour"] = np.clip(((df["hour"] + 3) * 12).astype(int), 0, 23)
    df["distance_from_home"] = np.clip(np.abs(df["distance_from_home"]) * 20, 0, 500)
    df["previous_failed_attempts"] = np.clip((np.abs(df["previous_failed_attempts"]) * 2).astype(int), 0, 10)
    df["is_international"] = (df["is_international"] > 0).astype(int)
    df["merchant_risk"] = 1 / (1 + np.exp(-df["merchant_risk"]))
    return df, y

def main():
    X, y = create_demo_data()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y)
    model = RandomForestClassifier(n_estimators=150, max_depth=12,
                                   class_weight="balanced", random_state=42)
    mlflow.set_experiment("Real-Time-Fraud-Detection")
    with mlflow.start_run() as run:
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        metrics = {
            "accuracy": accuracy_score(y_test, pred),
            "precision": precision_score(y_test, pred, zero_division=0),
            "recall": recall_score(y_test, pred, zero_division=0),
            "f1_score": f1_score(y_test, pred, zero_division=0),
        }
        mlflow.log_params({"model": "RandomForestClassifier", "n_estimators": 150,
                           "max_depth": 12, "class_weight": "balanced"})
        mlflow.log_metrics(metrics)
        mlflow.sklearn.log_model(model, "fraud_model")
        joblib.dump(model, MODEL_DIR / "fraud_model.joblib")
        (MODEL_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2))
        print("Training completed. Run ID:", run.info.run_id)
        print("Evaluation metrics:", metrics)
        print("Saved:", MODEL_DIR / "fraud_model.joblib")

if __name__ == "__main__":
    main()
