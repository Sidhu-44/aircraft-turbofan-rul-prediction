from datetime import datetime
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field

class FeatureContribution(BaseModel):
    feature: str
    shap_value: float
    input_value: float

class ManualPredictionRequest(BaseModel):
    unit_id: int = Field(default=1, description="Engine unit identifier", ge=1)
    cycle: int = Field(default=1, description="Current operating cycle", ge=1)
    setting_1: float = Field(default=-0.0007, description="Altitude / Mach operating setting 1")
    setting_2: float = Field(default=-0.0004, description="TRA operating setting 2")
    setting_3: float = Field(default=100.0, description="Sea-level static operating setting 3")
    sensor_1: float = Field(default=518.67, description="Total temperature at fan inlet")
    sensor_2: float = Field(default=641.82, description="LPC outlet temperature")
    sensor_3: float = Field(default=1589.70, description="HPC outlet temperature")
    sensor_4: float = Field(default=1400.60, description="LPT outlet temperature")
    sensor_5: float = Field(default=14.62, description="Fan inlet pressure")
    sensor_6: float = Field(default=21.61, description="Bypass-duct pressure")
    sensor_7: float = Field(default=554.36, description="HPC outlet pressure")
    sensor_8: float = Field(default=2388.06, description="Physical fan speed")
    sensor_9: float = Field(default=9046.19, description="Physical core speed")
    sensor_10: float = Field(default=1.30, description="Engine pressure ratio (P50/P2)")
    sensor_11: float = Field(default=47.47, description="HPC static pressure")
    sensor_12: float = Field(default=521.66, description="Ratio of fuel flow to Ps30")
    sensor_13: float = Field(default=2388.02, description="Corrected fan speed")
    sensor_14: float = Field(default=8138.62, description="Corrected core speed")
    sensor_15: float = Field(default=8.4195, description="Bypass ratio")
    sensor_16: float = Field(default=0.03, description="Burner fuel-air ratio")
    sensor_17: float = Field(default=392.0, description="Bleed enthalpy")
    sensor_18: float = Field(default=2388.0, description="Required fan speed")
    sensor_19: float = Field(default=100.0, description="Required fan conversion speed")
    sensor_20: float = Field(default=39.06, description="HPT coolant bleed")
    sensor_21: float = Field(default=23.4190, description="LPT coolant bleed")
    window_history: Optional[List[Dict[str, float]]] = Field(
        default=None,
        description="Optional list of preceding cycle observations for sequential rolling features"
    )
    dataset: Optional[str] = Field(
        default="FD001",
        description="NASA C-MAPSS subset: FD001 or FD002"
    )

class PredictionResponse(BaseModel):
    id: Optional[int] = None
    unit_id: int
    current_cycle: int
    dataset: Optional[str] = "FD001"
    predicted_rul: float
    raw_predicted_rul: float
    estimated_failure_cycle: float
    maintenance_status: str
    model_name: str
    model_version: str
    history_window_used: int
    feature_contributions: List[FeatureContribution]
    disclaimer: str
    timestamp: Optional[datetime] = None

class PredictionHistoryRecord(BaseModel):
    id: int
    timestamp: datetime
    unit_id: int
    current_cycle: int
    predicted_rul: float
    failure_cycle: float
    maintenance_status: str
    input_mode: str
    model_name: str
    model_version: str

class BatchPredictionItem(BaseModel):
    unit_id: int
    max_cycle: int
    predicted_rul: float
    estimated_failure_cycle: float
    maintenance_status: str
    total_cycles_analyzed: int

class BatchPredictionResponse(BaseModel):
    total_records: int
    unique_engines: int
    engine_predictions: List[BatchPredictionItem]
    model_name: str
    disclaimer: str

class DatasetSummary(BaseModel):
    train_engines: int
    test_engines: int
    train_records: int
    test_records: int
    columns_count: int
    columns: List[str]
    constant_features: List[str]
    informative_features: List[str]
    rul_distribution: Dict[str, Any]
    status_distribution: Dict[str, int]

class SensorStat(BaseModel):
    name: str
    description: str
    unit: str
    subsystem: str
    mean: float
    std: float
    min: float
    max: float
    is_constant: bool
    correlation_with_rul: float

class SensorAnalyticsResponse(BaseModel):
    sensors: List[SensorStat]
    correlation_matrix: Dict[str, Dict[str, float]]

class ModelValidationMetrics(BaseModel):
    mae: float
    rmse: float
    r2: float
    phm08_score: float

class ModelComparisonItem(BaseModel):
    name: str
    validation_metrics: ModelValidationMetrics
    params: Dict[str, Any]

class ModelMetadataResponse(BaseModel):
    selected_model: str
    feature_mode: str
    window_size: int
    rul_cap: Optional[float]
    models_comparison: Dict[str, ModelComparisonItem]
    test_metrics_last_cycle: ModelValidationMetrics
    test_metrics_all_cycles: ModelValidationMetrics
    feature_importance: Dict[str, float]
    validation_strategy: Dict[str, Any]
    sample_residuals: List[Dict[str, float]]
    test_final_comparison: List[Dict[str, Any]]

class EngineCycleRecord(BaseModel):
    cycle: int
    rul: Optional[float]
    predicted_rul: Optional[float]
    setting_1: float
    setting_2: float
    sensor_2: float
    sensor_3: float
    sensor_4: float
    sensor_7: float
    sensor_8: float
    sensor_9: float
    sensor_11: float
    sensor_12: float
    sensor_13: float
    sensor_14: float
    sensor_15: float
    sensor_17: float
    sensor_20: float
    sensor_21: float

class EngineDetailResponse(BaseModel):
    unit_id: int
    is_test_engine: bool
    total_cycles: int
    final_cycle: int
    current_maintenance_status: str
    predicted_rul_at_end: float
    ground_truth_rul_at_end: Optional[float]
    cycle_history: List[EngineCycleRecord]
