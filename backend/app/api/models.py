import json
import threading
from fastapi import APIRouter, BackgroundTasks, HTTPException, Query
from app.ml.trainer import get_models_dir, train_and_compare_models
from app.ml.predict import predictor

router = APIRouter(prefix="/models", tags=["Models"])

training_state = {
    "is_training": False,
    "last_trained_at": None,
    "status": "idle",
    "error": None
}

def run_training_background(dataset: str = "FD001"):
    global training_state
    try:
        training_state["is_training"] = True
        training_state["status"] = "training"
        train_and_compare_models(dataset=dataset)
        predictor.load_artifacts(dataset)
        training_state["status"] = "completed"
        training_state["is_training"] = False
    except Exception as e:
        training_state["is_training"] = False
        training_state["status"] = "failed"
        training_state["error"] = str(e)

@router.get("")
def get_models_info(dataset: str = Query("FD001", description="Dataset subset: FD001 or FD002")):
    meta = predictor.get_metadata(dataset)
    if not meta:
        predictor.load_artifacts(dataset)
        meta = predictor.get_metadata(dataset)
    
    if not meta:
        return {"models": [], "selected_model": None, "training_state": training_state}

    models_list = []
    comp = meta.get("models_comparison", {})
    for name, data in comp.items():
        models_list.append({
            "name": name,
            "validation_rmse": data["validation_metrics"]["rmse"],
            "validation_mae": data["validation_metrics"]["mae"],
            "validation_r2": data["validation_metrics"]["r2"],
            "phm08_score": data["validation_metrics"]["phm08_score"],
            "is_selected": name == meta.get("selected_model")
        })

    return {
        "dataset": dataset.upper(),
        "selected_model": meta.get("selected_model"),
        "models": models_list,
        "feature_mode": meta.get("feature_mode"),
        "rul_cap": meta.get("rul_cap"),
        "training_state": training_state
    }

@router.get("/metrics")
def get_model_metrics(dataset: str = Query("FD001", description="Dataset subset: FD001 or FD002")):
    meta = predictor.get_metadata(dataset)
    if not meta:
        predictor.load_artifacts(dataset)
        meta = predictor.get_metadata(dataset)
    if not meta:
        raise HTTPException(status_code=404, detail=f"Model metadata for {dataset} not found. Please train models.")
    res = dict(meta)
    res["dataset"] = dataset.upper()
    return res

@router.post("/train")
def trigger_training(background_tasks: BackgroundTasks, dataset: str = Query("FD001")):
    global training_state
    if training_state["is_training"]:
        return {"message": "Training is already in progress.", "status": "running"}

    background_tasks.add_task(run_training_background, dataset=dataset)
    return {"message": f"Model training and cross-comparison for {dataset} initiated in background.", "status": "started"}
