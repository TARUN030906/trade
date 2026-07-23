import pytest
import uuid
import json
from datetime import datetime, timezone, timedelta
from unittest.mock import AsyncMock, patch

from core.models.observability import TelemetrySnapshot, IncidentTimeline, SloTracker, CapacityForecastSnapshot
from core.services.personalization.observability_service import TelemetryCollectorService, StructuredLogger, SloSlaManager, CapacityPlannerService

# Mock Helpers
class MockResult:
    def __init__(self, items):
        self.items = items
    def scalars(self):
        return self
    def first(self):
        return self.items[0] if self.items else None
    def all(self):
        return self.items
    def scalar(self):
        return self.items[0] if self.items else 0

@pytest.fixture
def mock_db():
    db = AsyncMock()
    db.execute = AsyncMock()
    return db

def test_structured_json_logging():
    """Verify logger output formats variables as valid JSON serialization."""
    log_str = StructuredLogger.format_log(
        message="clearing trade executed successfully",
        severity="INFO",
        correlation_id="corr-1234",
        trace_id="tr-5678",
        context={"trade_id": "trade_001", "fill_price": 142.5}
    )
    
    payload = json.loads(log_str)
    assert payload["severity"] == "INFO"
    assert payload["message"] == "clearing trade executed successfully"
    assert payload["correlation_id"] == "corr-1234"
    assert payload["trace_id"] == "tr-5678"
    assert payload["context"]["trade_id"] == "trade_001"
    assert "timestamp" in payload

@pytest.mark.asyncio
async def test_slo_burn_computation(mock_db):
    """Test SLO metric evaluation and error budget depletion logic."""
    # 1. First execution - tracker not found triggers registration
    mock_db.execute.return_value = MockResult([])
    
    current, budget = await SloSlaManager.log_slo_request(
        db=mock_db,
        service_name="Clearing Gateway",
        is_error=True,
        latency_ms=450.0
    )
    
    assert current < 100.0
    # Error budget must drop below 100.0 on error status
    assert budget < 100.0
    assert mock_db.add.called
    
    # 2. Second execution - tracker exists
    existing_tracker = SloTracker(
        service_name="Clearing Gateway",
        threshold_value=99.9,
        current_value=99.9,
        remaining_error_budget=95.0
    )
    mock_db.execute.return_value = MockResult([existing_tracker])
    
    current_2, budget_2 = await SloSlaManager.log_slo_request(
        db=mock_db,
        service_name="Clearing Gateway",
        is_error=False,
        latency_ms=10.0
    )
    # Successful request improves current metric availability slightly
    assert current_2 > 99.9
    assert budget_2 == 95.0

def test_linear_regression_forecast():
    """Verify linear estimation math computes accurate warning breach timelines."""
    # Contraction/Flat line history (slope <= 0) should yield -1 days
    slope_neg, days_neg, date_neg = CapacityPlannerService.forecast_breach_timeline(
        history_points=[50, 48, 46, 44, 42],
        warning_threshold=80.0
    )
    assert slope_neg == -2.0
    assert days_neg == -1
    assert date_neg is None

    # Positive growth trend simulation: 10, 20, 30, 40 (slope: +10 / interval)
    # Final value is 40. Days to reach 80: (80 - 40) / 10 = 4 days.
    slope_pos, days_pos, date_pos = CapacityPlannerService.forecast_breach_timeline(
        history_points=[10, 20, 30, 40],
        warning_threshold=80.0
    )
    assert slope_pos == 10.0
    assert days_pos == 4
    assert date_pos is not None
    # Check date matches
    expected_date = datetime.now(timezone.utc) + timedelta(days=4)
    assert abs((date_pos - expected_date).total_seconds()) < 10

@pytest.mark.asyncio
async def test_telemetry_snapshot_creation(mock_db):
    """Test TelemetryCollectorService compiles the immutable domain model with alerts."""
    # Mocking first query execution for SLO tracker search inside service
    mock_db.execute.return_value = MockResult([])
    
    snap = await TelemetryCollectorService.record_telemetry_snapshot(
        db=mock_db,
        service_name="Core Matching Engine",
        correlation_id="corr-abc",
        trace_id="tr-xyz",
        latency_ms=620.0, # Exceeds 500ms warning bounds
        is_error=True,
        meta={"operation": "order_book_fill"}
    )
    
    assert snap.service_name == "Core Matching Engine"
    assert snap.correlation_id == "corr-abc"
    assert snap.trace_id == "tr-xyz"
    assert snap.error_status is True
    assert snap.health_status == "degraded"
    assert "high_latency_warning" in snap.active_alerts
    assert "http_error_alert" in snap.active_alerts
    assert mock_db.add.called
