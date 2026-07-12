from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db.redis import get_redis
from app.schemas.transaction import TransactionIn, ScoreResponse, FlaggedTransaction
from app.services.fraud_scorer import score_transaction
from app.models.transaction import Transaction
from app.core.security import verify_api_key

router = APIRouter()


@router.post("/score", response_model=ScoreResponse, dependencies=[Depends(verify_api_key)])
def score(
    txn: TransactionIn,
    db: Session = Depends(get_db),
):
    """
    Score a single transaction for fraud risk.
    Returns risk score (0-1), action (block/review/approve), and reason codes.
    """
    r = get_redis()
    return score_transaction(txn, db, r)


@router.get("/flagged", response_model=list[FlaggedTransaction], dependencies=[Depends(verify_api_key)])
def get_flagged(limit: int = 50, db: Session = Depends(get_db)):
    """Return the most recent flagged transactions."""
    records = (
        db.query(Transaction)
        .filter(Transaction.flagged == True)
        .order_by(Transaction.created_at.desc())
        .limit(limit)
        .all()
    )
    return records


@router.get("/stats", dependencies=[Depends(verify_api_key)])
def get_stats(db: Session = Depends(get_db)):
    """Quick summary stats."""
    total = db.query(Transaction).count()
    flagged = db.query(Transaction).filter(Transaction.flagged == True).count()
    blocked = db.query(Transaction).filter(Transaction.action == "block").count()
    return {
        "total_transactions": total,
        "flagged": flagged,
        "blocked": blocked,
        "flag_rate": round(flagged / total, 4) if total else 0,
    }


@router.get("/health")
def health():
    return {"status": "ok"}
