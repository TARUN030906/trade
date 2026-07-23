import uuid
from datetime import datetime
from sqlalchemy import (
    Column,
    String,
    Float,
    Integer,
    DateTime,
    Boolean
)
from sqlalchemy.dialects.postgresql import JSONB

from core.models.base import Base, UUIDMixin, TimestampMixin

class DigitalTwin(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "digital_twins"

    name = Column(String(100), index=True, nullable=False)
    twin_type = Column(String(50), index=True, nullable=False) # "PORTFOLIO", "MARKET", "WORKFLOW", "INFRASTRUCTURE", "AI_MODEL", "ORGANIZATION"
    description = Column(String(300), nullable=True)
    version = Column(String(30), default="1.0.0", nullable=False)
    state_data = Column(JSONB, nullable=False, default=dict)


class Scenario(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "scenarios"

    name = Column(String(100), index=True, nullable=False)
    description = Column(String(300), nullable=True)
    version = Column(String(30), default="1.0.0", nullable=False)
    scenario_type = Column(String(50), index=True, nullable=False) # "HISTORICAL", "FORWARD", "HYPOTHETICAL"
    variables = Column(JSONB, nullable=False, default=dict)


class SimulationSnapshot(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "simulation_snapshots"

    simulation_id = Column(String(100), unique=True, index=True, nullable=False)
    twin_id = Column(String(100), index=True, nullable=False)
    scenario_id = Column(String(100), index=True, nullable=False)
    simulation_type = Column(String(50), index=True, nullable=False) # "MONTE_CARLO", "STRESS_TEST", "FORECAST", "HISTORICAL_REPLAY", "FORWARD_SIMULATE"

    market_state_version = Column(String(30), nullable=True)
    portfolio_state_version = Column(String(30), nullable=True)
    
    assumptions = Column(JSONB, nullable=False, default=dict)
    input_parameters = Column(JSONB, nullable=False, default=dict)
    random_seed = Column(Integer, nullable=True)

    optimization_objectives = Column(JSONB, nullable=False, default=dict)
    risk_metrics = Column(JSONB, nullable=False, default=dict)
    forecast_results = Column(JSONB, nullable=False, default=dict)
    decision_recommendations = Column(JSONB, nullable=False, default=dict)

    confidence_score = Column(Float, default=1.0, nullable=False)
    execution_duration_ms = Column(Float, default=0.0, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
