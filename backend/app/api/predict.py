import io
import json
import logging
from datetime import datetime, timezone
from typing import Optional, List
import pandas as pd
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Response
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import PredictionRecord
from app.ml.predict import predictor
from app.ml.data_loader import COLUMN_NAMES
from app.ml.features import ALL_24_INPUT_COLS
from app.schemas.schemas import ManualPredictionRequest, PredictionResponse, BatchPredictionResponse, BatchPredictionItem

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/predict", tags=["Prediction"])

@router.post("", response_model=PredictionResponse)
def predict_manual(req: ManualPredictionRequest, db: Session = Depends(get_db)):
    """
    Predicts Remaining Useful Life for a manual sensor entry.
    Supports optional preceding cycle window history for exact rolling features.
    Saves prediction record to SQLite database.
    """
    sensor_dict = {
        "setting_1": req.setting_1,
        "setting_2": req.setting_2,
        "setting_3": req.setting_3,
    }
    for i in range(1, 22):
        s_key = f"sensor_{i}"
        sensor_dict[s_key] = getattr(req, s_key)

    ds = req.dataset.upper() if req.dataset else "FD001"
    try:
        pred_res = predictor.predict_single(
            unit_id=req.unit_id,
            cycle=req.cycle,
            sensor_data=sensor_dict,
            dataset=ds,
            window_history=req.window_history
        )
    except Exception as e:
        logger.error(f"Prediction failed: {e}")
        raise HTTPException(status_code=400, detail=f"Inference error: {str(e)}")

    now_utc = datetime.now(timezone.utc)
    # Save to SQLite
    record = PredictionRecord(
        timestamp=now_utc,
        unit_id=pred_res["unit_id"],
        current_cycle=pred_res["current_cycle"],
        predicted_rul=pred_res["predicted_rul"],
        failure_cycle=pred_res["estimated_failure_cycle"],
        maintenance_status=pred_res["maintenance_status"],
        input_mode="manual",
        model_name=pred_res["model_name"],
        model_version=pred_res["model_version"],
        inputs_json=json.dumps(sensor_dict),
        explanation_json=json.dumps(pred_res["feature_contributions"])
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    pred_res["id"] = record.id
    pred_res["timestamp"] = now_utc
    return pred_res

@router.post("/upload", response_model=BatchPredictionResponse)
async def predict_upload(
    file: UploadFile = File(...),
    selected_unit_id: Optional[int] = Form(None),
    dataset: Optional[str] = Form("FD001"),
    db: Session = Depends(get_db)
):
    """
    Uploads a CSV or NASA-style whitespace-delimited TXT file.
    Validates format, checks required columns/sensor values, sorts by unit_id and cycle,
    computes rolling features using historical sequence, and generates predictions.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="Empty filename provided.")

    ext = file.filename.split(".")[-1].lower()
    if ext not in ["txt", "csv"]:
        raise HTTPException(status_code=400, detail="Unsupported file format. Please upload a .txt or .csv file.")

    content = await file.read()
    if len(content) > 10 * 1024 * 1024:  # 10 MB limit
        raise HTTPException(status_code=400, detail="File too large. Maximum allowed size is 10 MB.")

    try:
        # Determine format
        if ext == "csv":
            df = pd.read_csv(io.BytesIO(content))
            # Check if columns match
            if not {"unit_id", "cycle"}.issubset(df.columns):
                # Try headerless CSV
                df = pd.read_csv(io.BytesIO(content), header=None)
                if df.shape[1] >= 26:
                    df = df.iloc[:, :26]
                    df.columns = COLUMN_NAMES
                else:
                    raise HTTPException(
                        status_code=422,
                        detail="CSV must contain 'unit_id', 'cycle', and sensor columns or have 26 unnamed columns."
                    )
        else:
            # NASA TXT whitespace-separated
            df = pd.read_csv(io.BytesIO(content), sep=r"\s+", header=None)
            if df.shape[1] >= 26:
                df = df.iloc[:, :26]
                df.columns = COLUMN_NAMES
            else:
                raise HTTPException(
                    status_code=422,
                    detail=f"NASA TXT file must contain at least 26 columns, found {df.shape[1]}."
                )

        # Validate numeric
        df = df.apply(pd.to_numeric, errors="coerce")
        if df.isnull().any().any():
            raise HTTPException(status_code=422, detail="Uploaded file contains invalid or non-numeric values.")

        df["unit_id"] = df["unit_id"].astype(int)
        df["cycle"] = df["cycle"].astype(int)
        df = df.sort_values(by=["unit_id", "cycle"])

        # Filter if a specific unit was requested
        available_units = sorted(df["unit_id"].unique().tolist())
        if selected_unit_id is not None:
            if selected_unit_id not in available_units:
                raise HTTPException(
                    status_code=404,
                    detail=f"Selected unit_id {selected_unit_id} not found. Available units: {available_units[:10]}"
                )
            target_units = [selected_unit_id]
        else:
            target_units = available_units

        engine_predictions = []
        now_utc = datetime.now(timezone.utc)

        for u in target_units:
            u_df = df[df["unit_id"] == u].sort_values("cycle")
            total_cycles = len(u_df)
            last_cycle = int(u_df["cycle"].iloc[-1])
            last_row = u_df.iloc[-1].to_dict()

            # Preceding window (up to 4 preceding rows)
            hist = []
            if len(u_df) > 1:
                hist = u_df.iloc[-5:-1].to_dict(orient="records")

            pred = predictor.predict_single(
                unit_id=u,
                cycle=last_cycle,
                sensor_data=last_row,
                dataset=dataset or "FD001",
                window_history=hist
            )

            engine_predictions.append(BatchPredictionItem(
                unit_id=u,
                max_cycle=last_cycle,
                predicted_rul=pred["predicted_rul"],
                estimated_failure_cycle=pred["estimated_failure_cycle"],
                maintenance_status=pred["maintenance_status"],
                total_cycles_analyzed=total_cycles
            ))

            # Persist record for this engine's latest cycle
            rec = PredictionRecord(
                timestamp=now_utc,
                unit_id=u,
                current_cycle=last_cycle,
                predicted_rul=pred["predicted_rul"],
                failure_cycle=pred["estimated_failure_cycle"],
                maintenance_status=pred["maintenance_status"],
                input_mode="upload",
                model_name=pred["model_name"],
                model_version=pred["model_version"],
                inputs_json=json.dumps({k: float(v) for k, v in last_row.items() if k in ALL_24_INPUT_COLS}),
                explanation_json=json.dumps(pred["feature_contributions"])
            )
            db.add(rec)

        db.commit()

        return BatchPredictionResponse(
            total_records=len(df),
            unique_engines=len(available_units),
            engine_predictions=engine_predictions,
            model_name=predictor.metadata.get("selected_model", "XGBoost") if predictor.metadata else "XGBoost",
            disclaimer="Research prototype trained on simulated NASA C-MAPSS data. Not certified for flight operations or aircraft maintenance decision-making."
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error parsing file upload: {e}")
        raise HTTPException(status_code=400, detail=f"Failed to process file: {str(e)}")

@router.get("/template")
def download_template():
    """
    Returns a sample CSV template with 26 valid columns for user upload.
    """
    headers = COLUMN_NAMES
    sample_row = [
        1, 1, -0.0007, -0.0004, 100.0,
        518.67, 641.82, 1589.70, 1400.60, 14.62,
        21.61, 554.36, 2388.06, 9046.19, 1.30,
        47.47, 521.66, 2388.02, 8138.62, 8.4195,
        0.03, 392, 2388, 100.0, 39.06, 23.4190
    ]
    csv_str = ",".join(headers) + "\n" + ",".join(map(str, sample_row)) + "\n"
    return Response(
        content=csv_str,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=turbofan_sensor_template.csv"}
    )
