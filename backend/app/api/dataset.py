from fastapi import APIRouter, Query
from app.services.analytics_service import analytics_service

router = APIRouter(tags=["Dataset & Sensors"])

@router.get("/dataset/summary")
def get_dataset_summary(dataset: str = Query("FD001", description="NASA C-MAPSS subset: FD001 or FD002")):
    return analytics_service.get_dataset_summary(dataset=dataset)

@router.get("/sensors/analytics")
def get_sensor_analytics(dataset: str = Query("FD001", description="NASA C-MAPSS subset: FD001 or FD002")):
    return analytics_service.get_sensor_analytics(dataset=dataset)
