# 🛡️ Real-Time Intelligent Fraud Detection System

A machine learning-powered fraud detection microservice that scores financial transactions in real time and decides whether to **approve, review, or block** each one.

Built with **Python, FastAPI, Scikit-learn, PostgreSQL, Redis, and Docker**. It combines an unsupervised anomaly detection model (Isolation Forest) with real-time transaction velocity checks.

## 🚀 Key Features

- **ML-based anomaly detection:** Isolation Forest trained on normal transaction patterns.
- **Real-time risk scoring:** Combines the model output and velocity signals into one risk score.
- **Velocity monitoring:** Redis sliding-window counters flag unusually frequent transactions.
- **Decision engine:** Returns `approve`, `review`, or `block` with human-readable reason codes.
- **Idempotent API:** Redis caching and PostgreSQL constraints prevent duplicate processing on retries.
- **Persistent storage:** Transactions and predictions are stored in PostgreSQL.
- **Interactive dashboard:** Streamlit UI to submit transactions, inspect flagged ones, and view statistics.
- **Containerized:** Docker Compose runs the API, dashboard, PostgreSQL, and Redis together.

## 🏗️ System Architecture

```mermaid
flowchart TD
    U([User / Client]) --> D[Streamlit Dashboard :8501]
    U --> A
    D --> A[FastAPI Backend :8000]

    A --> M[Isolation Forest Model]
    A --> R[(Redis<br/>velocity + idempotency cache)]
    A --> P[(PostgreSQL<br/>transactions + predictions)]

    M --> S[Risk Score Engine]
    R --> S
    S --> E{Decision Engine}

    E -->|low risk| AP[✅ APPROVE]
    E -->|needs verification| RV[⚠️ REVIEW]
    E -->|high risk| BL[⛔ BLOCK]
```

## ⚙️ How It Works

### Request lifecycle

```mermaid
sequenceDiagram
    autonumber
    participant C as Client / Dashboard
    participant API as FastAPI
    participant R as Redis
    participant ML as Isolation Forest
    participant DB as PostgreSQL

    C->>API: POST /api/v1/score (transaction)
    API->>R: Idempotency check (transaction ID)
    alt Duplicate transaction
        R-->>API: Cached result
        API-->>C: Previous decision (no reprocessing)
    else New transaction
        API->>ML: Score 28 PCA features + amount
        ML-->>API: Anomaly score
        API->>R: Update sliding-window counter (user)
        R-->>API: Recent transaction count
        API->>API: Combine into risk score, pick decision + reason codes
        API->>DB: Persist transaction + prediction
        API->>R: Cache result
        API-->>C: Decision + risk score + reasons
    end
```

### Pipeline stages

**1. Transaction ingestion** – the API receives:
- Transaction ID
- User ID
- Amount
- Merchant
- Country code
- 28 anonymized PCA features (V1–V28)

**2. Anomaly detection** – the Isolation Forest compares the transaction against normal behavior learned during training.

**3. Velocity checks** – Redis sliding-window counters track how often a user transacts. Unusually frequent activity raises the risk score.

**4. Idempotency and persistence** – transaction IDs are checked via Redis and enforced with PostgreSQL constraints so retries never create duplicates.

**5. Risk scoring and decision** – the decision engine maps the final risk to an outcome:

| Decision | Meaning |
|---|---|
| `approve` | Low risk |
| `review` | Requires additional verification |
| `block` | High risk |

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Core language |
| FastAPI | REST API |
| Scikit-learn | Isolation Forest anomaly detection |
| Pandas & NumPy | Data processing |
| PostgreSQL + SQLAlchemy | Persistent storage and ORM |
| Redis | Caching, idempotency, velocity tracking |
| Streamlit | Dashboard |
| Docker & Docker Compose | Containerization and orchestration |
| Pytest | Automated testing |

## 📂 Project Structure

```text
fraud-detection-api/
├── app/
│   ├── api/v1/          # REST API endpoints
│   ├── core/            # Configuration, security, logging
│   ├── db/              # PostgreSQL and Redis connections
│   ├── models/          # Database models
│   ├── schemas/         # Pydantic request/response schemas
│   ├── services/        # Business logic and risk scoring
│   └── ml/              # ML inference and model artifacts
├── dashboard/           # Streamlit frontend
├── notebooks/           # EDA and model training
├── tests/               # Automated tests
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env                 # Local config (do not commit)
└── README.md
```

## 🚀 Getting Started

### Prerequisites

- Python 3.12
- Docker Desktop and Docker Compose
- Git

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd fraud-detection-api
```

### 2. Configure environment variables

Create a `.env` file in the project root:

```env
API_KEY=dev-secret-key

POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_DB=fraud_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=password

REDIS_HOST=redis
REDIS_PORT=6379
REDIS_DB=0
```

> **Note:** These are local development credentials. Never use them in production or commit your `.env` file.

### 3. Train the model

```bash
cd notebooks
jupyter notebook fraud_pipeline.ipynb
```

Run all cells. The trained model is saved to `app/ml/artifacts/isolation_forest.pkl`. Make sure it exists before starting the services.

### 4. Start the services

From the project root:

```bash
docker compose up --build
docker compose ps        # check running containers
```

### 5. Access the application

| Component | URL |
|---|---|
| Streamlit Dashboard | http://localhost:8501 |
| FastAPI Swagger Docs | http://localhost:8000/docs |
| API Health Check | http://localhost:8000/api/v1/health |

## 🖥️ Dashboard

- **Test a Transaction:** enter details, generate sample PCA features, submit for scoring, view the result.
- **Flagged Transactions:** browse transactions flagged by the system.
- **Statistics:** monitor transaction statistics and system activity.

## 🔌 API

Interactive docs: http://localhost:8000/docs

Main functionality:
- Transaction scoring (`/api/v1/score`)
- Flagged transaction retrieval
- Transaction statistics
- Health check (`/api/v1/health`)

See Swagger UI for exact request parameters and response schemas.

## 🧪 Testing

```bash
pytest
```

## 🔄 Stopping the Application

```bash
docker compose down     # stop
docker compose up       # start again
```

## 🔮 Future Improvements

```mermaid
flowchart LR
    Now[Current: REST scoring<br/>+ Isolation Forest] --> K[Kafka streaming ingestion]
    Now --> V[Model retraining<br/>+ versioning]
    V --> Mon[Performance monitoring<br/>+ drift detection]
    Now --> Ens[Ensemble models]
    Now --> Auth[Auth + RBAC]
    Now --> Obs[Centralized logging<br/>+ monitoring]
```

## 🎯 Project Objective

Demonstrates machine learning and backend engineering applied to financial fraud detection:

- Unsupervised learning and anomaly detection
- REST API design and microservice architecture
- Redis-based caching and real-time velocity monitoring
- Database persistence and idempotent, reliable APIs
- Docker-based deployment

**Built to explore intelligent fraud detection and scalable backend system design.**
