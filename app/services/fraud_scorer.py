import functools
import time
from datetime import datetime, timezone

from sqlalchemy.orm import Session
from redis import Redis

from app.schemas.transaction import TransactionIn, ScoreResponse
from app.ml.features import extract_features, get_risk_reasons
from app.ml.model import predict_risk
from app.models.transaction import Transaction
from app.services.velocity import record_and_get_velocity
from app.services.cache import get_user_profile, get_cached_score, cache_score
from app.core.config import get_settings
from app.core.logging import logger

settings = get_settings()


def latency_log(fn):
    """Decorator: logs how long scoring takes."""
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = fn(*args, **kwargs)
        ms = (time.perf_counter() - start) * 1000
        logger.info(f"score_transaction took {ms:.1f}ms")
        return result
    return wrapper


def decide_action(risk_score: float) -> str:
    if risk_score >= settings.RISK_THRESHOLD_BLOCK:
        return "block"
    if risk_score >= settings.RISK_THRESHOLD_REVIEW:
        return "review"
    return "approve"


@latency_log
def score_transaction(txn: TransactionIn, db: Session, r: Redis) -> ScoreResponse:
    # 1. idempotency — don't score same transaction twice
    cached = get_cached_score(r, txn.transaction_id)
    if cached is not None:
        logger.info(f"Cache hit for {txn.transaction_id}")
        risk_score = cached
    else:
        features = extract_features(txn)
        risk_score = predict_risk(features)
        cache_score(r, txn.transaction_id, risk_score)

    # 2. velocity check (always update)
    velocity = record_and_get_velocity(r, txn.user_id)

    # 3. boost risk score if velocity is high
    if velocity >= 10:
        risk_score = min(risk_score + 0.3, 1.0)
    elif velocity >= 5:
        risk_score = min(risk_score + 0.15, 1.0)

    # 4. user profile context
    profile = get_user_profile(r, db, txn.user_id)

    # 5. reasons
    reasons = get_risk_reasons(txn, velocity, profile.get("avg_transaction_amount", 0))

    # 6. decision
    action = decide_action(risk_score)
    flagged = action in ("block", "review")

    # 7. persist to postgres (background task handles this in the API layer)
    existing = db.query(Transaction).filter_by(transaction_id=txn.transaction_id).first()
    if not existing:
        record = Transaction(
            transaction_id=txn.transaction_id,
            user_id=txn.user_id,
            amount=txn.amount,
            merchant=txn.merchant,
            country=txn.country,
            features={f"V{i}": getattr(txn, f"V{i}") for i in range(1, 29)},
            risk_score=risk_score,
            flagged=flagged,
            action=action,
        )
        db.add(record)
        db.commit()
    else:
        logger.info(f"Transaction {txn.transaction_id} already exists in DB, skipping insert.")

    if flagged:
        logger.warning(f"FLAGGED {txn.transaction_id} | score={risk_score:.3f} | action={action}")

    return ScoreResponse(
        transaction_id=txn.transaction_id,
        user_id=txn.user_id,
        amount=txn.amount,
        risk_score=round(risk_score, 4),
        flagged=flagged,
        action=action,
        velocity_1h=velocity,
        reasons=reasons,
        processed_at=datetime.now(timezone.utc),
    )
