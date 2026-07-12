import numpy as np
import pytest
from unittest.mock import MagicMock, patch
from app.schemas.transaction import TransactionIn
from app.ml.features import extract_features, get_risk_reasons


def make_txn(**kwargs):
    defaults = {
        "transaction_id": "TXN-001",
        "user_id": "user_1",
        "amount": 100.0,
        "country": "US",
        **{f"V{i}": 0.0 for i in range(1, 29)},
    }
    defaults.update(kwargs)
    return TransactionIn(**defaults)


def test_extract_features_shape():
    txn = make_txn(amount=500.0)
    features = extract_features(txn)
    assert features.shape == (1, 29)    # Amount + V1-V28
    assert features[0][0] == 500.0


def test_risk_reasons_high_amount():
    txn = make_txn(amount=900.0)
    reasons = get_risk_reasons(txn, velocity=1, user_avg=100.0)
    assert any("above user average" in r for r in reasons)


def test_risk_reasons_high_velocity():
    txn = make_txn()
    reasons = get_risk_reasons(txn, velocity=8, user_avg=100.0)
    assert any("velocity" in r.lower() for r in reasons)


def test_risk_reasons_foreign_country():
    txn = make_txn(country="RU")
    reasons = get_risk_reasons(txn, velocity=1, user_avg=100.0)
    assert any("Foreign country" in r for r in reasons)
