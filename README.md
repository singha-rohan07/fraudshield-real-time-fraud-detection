# 🛡️ Real-Time Fraud Detection System

A production-ready, machine learning-powered transaction fraud-scoring microservice. Given a transaction, this API returns a risk score, a decision (`approve`, `review`, or `block`), and human-readable reason codes using an unsupervised ML model paired with real-time velocity checks.

## ✨ Key Features

- **Machine Learning Integration**: Utilizes an `Isolation Forest` model (trained on normal transactions) for robust anomaly detection on highly imbalanced fraud datasets.
- **Real-Time Velocity Engine**: Uses **Redis** sliding-window counters to track high-frequency transactions and dynamically boost risk scores.
- **Idempotent API**: Guarantees safe retries by caching responses in Redis and validating unique constraints in PostgreSQL, preventing duplicate processing or double-charges.
- **Modern Microservice Architecture**: Built with **FastAPI** using domain-driven design, fully containerized via **Docker Compose**.
- **Interactive Dashboard**: A **Streamlit** frontend for testing transactions, viewing flagged data, and monitoring API stats in real-time.

---

## 🏗️ Project Structure

```text
fraud-detection/
├── app/                          ← FastAPI backend
│   ├── api/v1/                   ← Endpoints (/score, /flagged, /stats)
│   ├── core/                     ← Security, logging, and pydantic settings
│   ├── db/                       ← SQLAlchemy & Redis configurations
│   ├── models/                   ← PostgreSQL ORM models
│   ├── schemas/                  ← Pydantic validation schemas
│   ├── services/                 ← Core business logic (Scoring, Idempotency, Velocity)
│   └── ml/                       ← ML inference and feature extraction
├── dashboard/                    ← Streamlit UI
├── notebooks/                    ← Exploratory Data Analysis & Model Training
├── tests/                        ← Pytest suite
└── docker-compose.yml            ← Multi-container orchestration (API, UI, Postgres, Redis)
```

---

## ⚙️ How it works

1. **Ingestion**: A transaction payload arrives containing an amount, user, merchant/country, and 28 anonymized PCA features (`V1`–`V28`).
2. **Anomaly Detection**: An **Isolation Forest** evaluates how anomalous the transaction looks compared to historically normal data.
3. **Velocity Checks**: A **Redis sliding-window counter** tracks how many transactions this user made recently. High velocity triggers a risk penalty.
4. **Idempotency & Persistence**: The transaction ID is checked against the database and Redis cache. If new, it is scored, cached, and safely persisted to Postgres.
5. **Decision Engine**: Based on the final score, the API returns `approve`, `review`, or `block`, along with actionable reason codes.

---

## 🚀 Quickstart

### 1. Train the model (Optional if artifacts exist)
```bash
cd notebooks
jupyter notebook fraud_pipeline.ipynb
# run all cells — saves model to app/ml/artifacts/isolation_forest.pkl
```

### 2. Start the Stack
Ensure you have Docker and Docker Compose installed.
```bash
docker-compose up --build
```
*This spins up PostgreSQL, Redis, the FastAPI backend (localhost:8000), and the Streamlit dashboard (localhost:8501).*

### 3. Access the Applications
- **Interactive Dashboard**: [http://localhost:8501](http://localhost:8501)
- **API Documentation (Swagger UI)**: [http://localhost:8000/docs](http://localhost:8000/docs)

### 4. Test via cURL
```bash
curl -X POST http://localhost:8000/api/v1/score \
  -H "X-API-Key: dev-secret-key" \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "TXN-001",
    "user_id": "user_123",
    "amount": 4200.00,
    "country": "US",
    "V1": -1.35, "V2": -0.07, "V3": 2.53, "V4": 1.37,
    "V5": -0.33, "V6": 0.46, "V7": 0.23, "V8": 0.09,
    "V9": 0.36, "V10": 0.09, "V11": -0.55, "V12": -0.61,
    "V13": -0.99, "V14": -0.31, "V15": 1.46, "V16": -0.47,
    "V17": 0.20, "V18": 0.02, "V19": 0.40, "V20": 0.25,
    "V21": -0.01, "V22": 0.27, "V23": -0.11, "V24": 0.06,
    "V25": 0.12, "V26": -0.18, "V27": 0.13, "V28": -0.02
  }'
```

---

## 🛠️ Tech Stack

- **Backend**: FastAPI, Uvicorn, Python 3.12
- **Machine Learning**: Scikit-learn (Isolation Forest), Pandas, NumPy
- **Database**: PostgreSQL (SQLAlchemy ORM)
- **Cache & State**: Redis
- **Frontend**: Streamlit
- **DevOps**: Docker, Docker Compose, Pytest

---

## 📝 Notes & Future Improvements

- `API_KEY` and database credentials in docker configurations are for local development only.
- Designed as a portfolio piece to demonstrate real-world backend engineering concepts (Idempotency, Caching, ML integration). Production systems would require a managed retraining pipeline and drift monitoring.
