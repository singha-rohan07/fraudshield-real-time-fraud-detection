from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func
from app.db.base import Base


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, unique=True, index=True, nullable=False)
    avg_transaction_amount = Column(Float, default=0.0)
    home_country = Column(String, default="US")
    total_transactions = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def to_dict(self):
        return {
            "user_id": self.user_id,
            "avg_transaction_amount": self.avg_transaction_amount,
            "home_country": self.home_country,
            "total_transactions": self.total_transactions,
        }
