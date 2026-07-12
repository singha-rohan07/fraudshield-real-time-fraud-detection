import joblib
import numpy as np
from pathlib import Path
from app.core.config import get_settings
from app.core.logging import logger

settings = get_settings()
_model = None


def load_model():
    global _model
    path = Path(settings.MODEL_PATH)
    if not path.exists():
        logger.warning(f"Model not found at {path}. Run scripts/train_model.py first.")
        return None
    _model = joblib.load(path)
    logger.info(f"Model loaded from {path}")
    return _model


def get_model():
    global _model
    if _model is None:
        load_model()
    return _model


def predict_risk(features: np.ndarray) -> float:
    """
    Returns a risk score between 0 and 1.
    Isolation Forest decision_function returns negative scores for anomalies.
    We flip and normalize so higher = more suspicious.
    """
    model = get_model()
    if model is None:
        # fallback: random score for dev without trained model
        return float(np.random.uniform(0, 0.3))

    raw_score = model.decision_function(features)[0]
    # raw_score: negative = anomaly, positive = normal
    # flip sign, then clip to [0, 1]
    risk = float(np.clip(-raw_score, 0, 1))
    return round(risk, 4)
