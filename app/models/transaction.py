from sqlalchemy import Column, Integer, Float, String, Boolean, DateTime, JSON
from sqlalchemy.sql import func
from app.db.base import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String, unique=True, index=True, nullable=False)
    user_id = Column(String, index=True, nullable=False)
    amount = Column(Float, nullable=False)
    merchant = Column(String, nullable=True)
    country = Column(String, nullable=True)

    # ML features (V1-V28 from Kaggle dataset)
    features = Column(JSON, nullable=True)

    # scoring output
    risk_score = Column(Float, nullable=False)
    flagged = Column(Boolean, default=False, index=True)
    action = Column(String, nullable=False)  # block / review / approve

    # audit
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    processed_at = Column(DateTime(timezone=True), onupdate=func.now())
