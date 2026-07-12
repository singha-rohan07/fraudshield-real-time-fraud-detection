import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from app.main import app

client = TestClient(app)
HEADERS = {"X-API-Key": "dev-secret-key"}


def mock_score_transaction(txn, db, r):
    from app.schemas.transaction import ScoreResponse
    from datetime import datetime, timezone
    return ScoreResponse(
        transaction_id=txn.transaction_id,
        user_id=txn.user_id,
        amount=txn.amount,
        risk_score=0.92,
        flagged=True,
        action="block",
        velocity_1h=3,
        reasons=["Amount 8x above average"],
        processed_at=datetime.now(timezone.utc),
    )


@patch("app.api.v1.endpoints.score_transaction", side_effect=mock_score_transaction)
@patch("app.api.v1.endpoints.get_redis", return_value=MagicMock())
def test_score_endpoint(mock_redis, mock_score):
    payload = {
        "transaction_id": "TXN-TEST-001",
        "user_id": "user_123",
        "amount": 4200.00,
        "country": "RU",
        **{f"V{i}": 0.0 for i in range(1, 29)},
    }
    response = client.post("/api/v1/score", json=payload, headers=HEADERS)
    assert response.status_code == 200
    data = response.json()
    assert data["flagged"] is True
    assert data["action"] == "block"
    assert data["risk_score"] == 0.92


def test_health():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_missing_api_key():
    payload = {"transaction_id": "TXN-001", "user_id": "u1", "amount": 100.0,
               **{f"V{i}": 0.0 for i in range(1, 29)}}
    response = client.post("/api/v1/score", json=payload)
    assert response.status_code == 403
