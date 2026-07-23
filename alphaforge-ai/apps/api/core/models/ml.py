import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Column,
    String,
    Float,
    DateTime,
    JSON
)
from sqlalchemy.dialects.postgresql import JSONB, UUID

from core.models.base import Base, UUIDMixin, TimestampMixin

class FeatureRegistry(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "feature_registries"

    name = Column(String(100), index=True, nullable=False)
    symbol = Column(String(50), index=True, nullable=False)
    category = Column(String(50), nullable=False)                         # e.g., "momentum", "volatility", "sentiment"
    formula_definition = Column(String(200), nullable=True)               # e.g., "RSI(close, 14)"
    feature_version = Column(String(25), default="v1.0", nullable=False)
    
    metadata_properties = Column(JSONB, nullable=False, default=dict)


class PredictionSnapshot(Base, UUIDMixin):
    __tablename__ = "prediction_snapshots"

    model_id = Column(String(100), index=True, nullable=False)             # e.g., "xgb_price_direction"
    model_version = Column(String(25), nullable=False)                     # e.g., "v1.2"
    
    workspace_id = Column(UUID(as_uuid=True), index=True, nullable=False)
    instrument_id = Column(String(50), index=True, nullable=False)         # e.g., "AAPL"
    
    prediction_timestamp = Column(DateTime(timezone=True), index=True, nullable=False)
    prediction_horizon = Column(String(30), nullable=False)                # e.g., "1d", "5m"
    feature_set_version = Column(String(25), nullable=False)               # e.g., "v1.0"
    
    prediction_value = Column(Float, nullable=False)
    probability = Column(Float, nullable=True)                             # Classifier probability map
    confidence_score = Column(Float, default=1.0, nullable=False)
    
    # Prediction intervals
    prediction_interval_lower = Column(Float, nullable=True)
    prediction_interval_upper = Column(Float, nullable=True)
    
    # Explainability Data
    top_contributing_features = Column(JSONB, nullable=False, default=list) # e.g., [{"feature": "RSI_14", "importance": 0.40}]
    explainability_metadata = Column(JSONB, nullable=False, default=dict)   # SHAP values map or decision node index path
    
    data_quality_score = Column(Float, default=1.0, nullable=False)
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=True)
