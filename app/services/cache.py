import json
from redis import Redis
from sqlalchemy.orm import Session
from app.models.user_profile import UserProfile


USER_CACHE_TTL = 3600      # 1 hour
SCORE_CACHE_TTL = 300      # 5 minutes


def get_user_profile(r: Redis, db: Session, user_id: str) -> dict:
    """Cache-aside: Redis first, PostgreSQL fallback."""
    key = f"profile:{user_id}"
    cached = r.get(key)
    if cached:
        return json.loads(cached)

    profile = db.query(UserProfile).filter_by(user_id=user_id).first()
    if not profile:
        return {"avg_transaction_amount": 0.0, "home_country": "US"}

    data = profile.to_dict()
    r.setex(key, USER_CACHE_TTL, json.dumps(data))
    return data


def get_cached_score(r: Redis, transaction_id: str) -> float | None:
    """Return cached score if same transaction was already scored (idempotency)."""
    val = r.get(f"score:{transaction_id}")
    return float(val) if val else None


def cache_score(r: Redis, transaction_id: str, score: float):
    r.setex(f"score:{transaction_id}", SCORE_CACHE_TTL, str(score))
