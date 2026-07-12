import numpy as np
from app.schemas.transaction import TransactionIn


V_COLS = [f"V{i}" for i in range(1, 29)]


def extract_features(txn: TransactionIn) -> np.ndarray:
    """
    Build the feature vector fed into the model.
    Matches the column order used during training.
    """
    v_features = [getattr(txn, col) for col in V_COLS]
    features = [txn.amount] + v_features   # [Amount, V1..V28] = 29 features
    return np.array(features).reshape(1, -1)


def get_risk_reasons(txn: TransactionIn, velocity: int, user_avg: float) -> list[str]:
    """
    Human-readable signals explaining why a transaction was flagged.
    Used in the API response (like Stripe Radar's reason codes).
    """
    reasons = []

    if txn.amount > user_avg * 3 and user_avg > 0:
        reasons.append(f"Amount {txn.amount / user_avg:.1f}x above user average")

    if velocity >= 5:
        reasons.append(f"High velocity: {velocity} transactions in last hour")

    if txn.country and txn.country not in ("US", "CA", "GB"):
        reasons.append(f"Foreign country: {txn.country}")

    if txn.amount > 2000:
        reasons.append("Large transaction amount")

    return reasons if reasons else ["Anomaly detected by model"]
