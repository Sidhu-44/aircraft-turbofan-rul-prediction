from datetime import datetime, timezone
from sqlalchemy import Column, Integer, Float, String, Text, DateTime
from app.db.database import Base

class PredictionRecord(Base):
    __tablename__ = "prediction_history"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    unit_id = Column(Integer, index=True)
    current_cycle = Column(Integer)
    predicted_rul = Column(Float)
    failure_cycle = Column(Float)
    maintenance_status = Column(String(20), index=True)
    input_mode = Column(String(20))  # 'manual' or 'upload'
    model_name = Column(String(50))
    model_version = Column(String(20), default="1.0.0")
    inputs_json = Column(Text, nullable=True)
    explanation_json = Column(Text, nullable=True)
