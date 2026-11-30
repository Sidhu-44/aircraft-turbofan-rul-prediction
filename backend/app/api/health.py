from fastapi import APIRouter
from app.ml.predict import predictor
from app.ml.trainer import get_models_dir
from app.ml.data_loader import get_default_data_dir

router = APIRouter(prefix="/health", tags=["Health"])

@router.get("")
def health_check():
    models_dir = get_models_dir()
    data_dir = get_default_data_dir()
    
    return {
        "status": "healthy",
        "service": "Turbofan Engine RUL Prediction API",
        "version": "1.0.0",
        "model_loaded": predictor.model is not None,
        "selected_model": predictor.metadata.get("selected_model") if predictor.metadata else None,
        "dataset_available": (data_dir / "train_FD001.txt").exists(),
        "shap_enabled": predictor.explainer is not None,
        "platform": "NASA C-MAPSS FD001 Supervised Regression"
    }
