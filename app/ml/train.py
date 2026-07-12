import pandas as pd
import numpy as np
import joblib
from pathlib import Path
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report


def train(data_path: str = "data/creditcard.csv", output_path: str = "app/ml/artifacts/isolation_forest.pkl"):
    print("Loading dataset...")
    df = pd.read_csv(data_path)

    # train only on normal transactions (unsupervised — like real fraud detection)
    normal = df[df["Class"] == 0].drop(columns=["Class", "Time"])
    X_train = normal.sample(n=min(50000, len(normal)), random_state=42)

    # keep fraud for evaluation
    X_eval = df.drop(columns=["Class", "Time"])
    y_eval = df["Class"]

    print(f"Training on {len(X_train)} normal transactions...")

    pipeline = Pipeline([
        ("scaler", StandardScaler()),
        ("model", IsolationForest(
            n_estimators=200,
            contamination=0.002,   # ~0.17% fraud in dataset
            random_state=42,
            n_jobs=-1,
        ))
    ])

    pipeline.fit(X_train)

    # evaluate
    preds = pipeline.predict(X_eval)
    preds_binary = (preds == -1).astype(int)   # -1 = anomaly = fraud
    print("\nEvaluation on full dataset:")
    print(classification_report(y_eval, preds_binary, target_names=["normal", "fraud"]))

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, output_path)
    print(f"\nModel saved to {output_path}")


if __name__ == "__main__":
    train()
