from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.v1.endpoints import router as api_router
from app.core.config import get_settings
from app.core.logging import logger
from app.db.base import Base
from app.db.session import engine
from app.ml.model import load_model
import app.models  # noqa: F401 — registers Transaction/UserProfile on Base.metadata

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # startup
    logger.info("Starting up fraud detection API...")
    Base.metadata.create_all(bind=engine)    # create tables if not exist
    load_model()

    yield

    # shutdown
    logger.info("Shutting down...")


app = FastAPI(
    title="Fraud Detection API",
    description="Transaction fraud scoring using an Isolation Forest model, "
                 "with Redis-backed velocity checks and caching.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(api_router, prefix="/api/v1")
