from typing import Optional
from fastapi import APIRouter, HTTPException, Query
from app.services.analytics_service import analytics_service

router = APIRouter(prefix="/engines", tags=["Engines"])

@router.get("")
def list_engines(
    dataset: str = Query("FD001", description="Dataset subset: FD001 or FD002"),
    is_test: bool = Query(True, description="Filter for test engines (True) or train engines (False)")
):
    ds = dataset.upper()
    analytics_service._ensure_data(ds)
    source_df = analytics_service._datasets[ds]["test"] if is_test else analytics_service._datasets[ds]["train"]
    
    engines_summary = []
    grouped = source_df.groupby("unit_id")
    for u_id, group in grouped:
        max_c = int(group["cycle"].max())
        last_rul = float(group["RUL"].iloc[-1]) if "RUL" in group else 0.0
        
        status = "Healthy"
        if last_rul <= 10:
            status = "Critical"
        elif last_rul <= 30:
            status = "Warning"
            
        engines_summary.append({
            "unit_id": int(u_id),
            "total_cycles": max_c,
            "final_cycle": max_c,
            "ground_truth_rul": round(last_rul, 1),
            "status": status,
            "dataset": f"{ds} {'Test' if is_test else 'Train'}"
        })
        
    return engines_summary

@router.get("/{engine_id}")
def get_engine_detail(
    engine_id: int,
    dataset: str = Query("FD001", description="Dataset subset: FD001 or FD002"),
    is_test: bool = Query(True, description="Look up in test or train engines")
):
    try:
        return analytics_service.get_engine_history(unit_id=engine_id, dataset=dataset, is_test=is_test)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
