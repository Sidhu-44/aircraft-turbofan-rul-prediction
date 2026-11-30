import csv
import io
import json
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc

from app.db.database import get_db
from app.db.models import PredictionRecord
from app.schemas.schemas import PredictionHistoryRecord

router = APIRouter(prefix="/predictions", tags=["Prediction History"])

@router.get("")
def get_prediction_history(
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    unit_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    input_mode: Optional[str] = Query(None),
    sort_by: str = Query("timestamp"),
    order: str = Query("desc"),
    db: Session = Depends(get_db)
):
    query = db.query(PredictionRecord)

    if unit_id is not None:
        query = query.filter(PredictionRecord.unit_id == unit_id)
    if status is not None:
        query = query.filter(PredictionRecord.maintenance_status == status)
    if input_mode is not None:
        query = query.filter(PredictionRecord.input_mode == input_mode)

    total_count = query.count()

    order_col = getattr(PredictionRecord, sort_by, PredictionRecord.timestamp)
    if order.lower() == "asc":
        query = query.order_by(asc(order_col))
    else:
        query = query.order_by(desc(order_col))

    records = query.offset(offset).limit(limit).all()

    items = []
    for r in records:
        items.append({
            "id": r.id,
            "timestamp": r.timestamp.isoformat() if r.timestamp else "",
            "unit_id": r.unit_id,
            "current_cycle": r.current_cycle,
            "predicted_rul": round(r.predicted_rul, 2),
            "failure_cycle": round(r.failure_cycle, 2),
            "maintenance_status": r.maintenance_status,
            "input_mode": r.input_mode,
            "model_name": r.model_name,
            "model_version": r.model_version
        })

    return {
        "total": total_count,
        "offset": offset,
        "limit": limit,
        "items": items
    }

@router.get("/export")
def export_predictions_csv(db: Session = Depends(get_db)):
    records = db.query(PredictionRecord).order_by(desc(PredictionRecord.timestamp)).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "ID", "Timestamp (UTC)", "Engine ID", "Cycle",
        "Predicted RUL", "Estimated Failure Cycle", "Status",
        "Input Mode", "Model Name", "Model Version"
    ])

    for r in records:
        writer.writerow([
            r.id,
            r.timestamp.isoformat() if r.timestamp else "",
            r.unit_id,
            r.current_cycle,
            round(r.predicted_rul, 2),
            round(r.failure_cycle, 2),
            r.maintenance_status,
            r.input_mode,
            r.model_name,
            r.model_version
        ])

    csv_data = output.getvalue()
    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=turbofan_prediction_history.csv"}
    )

@router.get("/{prediction_id}")
def get_prediction_detail(prediction_id: int, db: Session = Depends(get_db)):
    r = db.query(PredictionRecord).filter(PredictionRecord.id == prediction_id).first()
    if not r:
        raise HTTPException(status_code=404, detail=f"Prediction record with ID {prediction_id} not found.")

    inputs = {}
    if r.inputs_json:
        try:
            inputs = json.loads(r.inputs_json)
        except Exception:
            pass

    explanations = []
    if r.explanation_json:
        try:
            explanations = json.loads(r.explanation_json)
        except Exception:
            pass

    return {
        "id": r.id,
        "timestamp": r.timestamp.isoformat() if r.timestamp else "",
        "unit_id": r.unit_id,
        "current_cycle": r.current_cycle,
        "predicted_rul": round(r.predicted_rul, 2),
        "failure_cycle": round(r.failure_cycle, 2),
        "maintenance_status": r.maintenance_status,
        "input_mode": r.input_mode,
        "model_name": r.model_name,
        "model_version": r.model_version,
        "inputs": inputs,
        "feature_contributions": explanations
    }
