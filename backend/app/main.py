import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.db.database import init_db
from app.ml.predict import predictor
from app.api.health import router as health_router
from app.api.dataset import router as dataset_router
from app.api.models import router as models_router
from app.api.predict import router as predict_router
from app.api.engines import router as engines_router
from app.api.predictions import router as predictions_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("aircraft_rul_api")

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing database...")
    init_db()
    logger.info("Loading ML model artifacts and SHAP explainer...")
    predictor.load_artifacts()
    logger.info("Backend service startup completed.")
    yield
    logger.info("Backend service shutting down.")

app = FastAPI(
    title="Aircraft Turbofan Engine RUL Prediction API",
    description="Supervised Machine Learning predictive maintenance platform using NASA C-MAPSS FD001 dataset.",
    version="1.0.0",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Exception Handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception at {request.url.path}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred. Please check backend logs."}
    )

# Include Routers under /api
app.include_router(health_router, prefix="/api")
app.include_router(dataset_router, prefix="/api")
app.include_router(models_router, prefix="/api")
app.include_router(predict_router, prefix="/api")
app.include_router(engines_router, prefix="/api")
app.include_router(predictions_router, prefix="/api")

@app.get("/")
def root():
    return {
        "message": "Aircraft Turbofan Engine RUL Prediction Platform API",
        "documentation": "/docs",
        "health": "/api/health"
    }
