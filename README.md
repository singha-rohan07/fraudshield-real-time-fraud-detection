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

### 1. Train the model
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

### 3. Access the Applications
- **Interactive Dashboard**: [http://localhost:8501](http://localhost:8501)
- **API Documentation (Swagger UI)**: [http://localhost:8000/docs](http://localhost:8000/docs)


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
