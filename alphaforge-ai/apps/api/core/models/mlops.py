import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Column,
    String,
    Float,
    DateTime,
    JSON,
    ForeignKey
)
from sqlalchemy.dialects.postgresql import JSONB, UUID

from core.models.base import Base, UUIDMixin, TimestampMixin

class ModelLifecycleSnapshot(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "model_lifecycle_snapshots"

    model_id = Column(String(100), index=True, nullable=False)             # e.g., "xgb_regime_classifier"
    model_version = Column(String(25), nullable=False)                     # e.g., "v1.2.0"
    experiment_id = Column(String(100), index=True, nullable=False)        # e.g., "exp_run_nifty_v5"
    
    feature_set_version = Column(String(50), nullable=False)               # e.g., "fset_v2.0"
    dataset_version = Column(String(50), nullable=False)                   # e.g., "ds_nifty_2026_07"
    
    hyperparameters = Column(JSONB, nullable=False, default=dict)          # e.g., {"max_depth": 6, "learning_rate": 0.05}
    validation_metrics = Column(JSONB, nullable=False, default=dict)       # e.g., {"rmse": 0.012, "f1_score": 0.74}
    
    approval_status = Column(String(30), default="PENDING_REVIEW")         # PENDING_REVIEW, APPROVED, REJECTED
    
    deployment_environment = Column(String(20), default="DEV")             # DEV, STAGING, PRODUCTION
    deployment_timestamp = Column(DateTime(timezone=True), nullable=True)
    serving_endpoint = Column(String(250), nullable=True)                  # e.g., "/api/serving/predict/nifty_classifier"
    
    drift_metrics = Column(JSONB, nullable=False, default=dict)             # e.g., {"ks_p_value": 0.42, "drifting": false}
    monitoring_status = Column(String(30), default="HEALTHY")              # HEALTHY, DEGRADED, DRIFTING
    
    # Traceability links
    rollback_reference_id = Column(UUID(as_uuid=True), nullable=True)      # Previous snapshot ID to roll back to
    
    lifecycle_state = Column(String(30), default="EXPERIMENT")             # EXPERIMENT, VALIDATED, DEPLOYED, ACTIVE, RETIRED
    
    audit_metadata = Column(JSONB, nullable=False, default=dict)            # e.g., {"reviewer": "admin_user", "notes": "Approved after testing.", "compliance_signoff": True}
