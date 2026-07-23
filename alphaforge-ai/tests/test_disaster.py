import pytest
import uuid
import json
from datetime import datetime, timezone, timedelta
from unittest.mock import AsyncMock, patch

from core.models.disaster import RecoveryStateSnapshot, BackupJobRecord, ChaosExperimentRecord
from core.services.personalization.disaster_service import (
    BackupManager,
    ReplicationManager,
    FailoverOrchestrator,
    ChaosEngineeringManager,
    IntegrityVerificationService,
    DisasterRecoveryControllerService
)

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

@pytest.fixture
def mock_db():
    db = AsyncMock()
    db.execute = AsyncMock()
    return db

@pytest.mark.asyncio
async def test_trigger_logical_backup(mock_db):
    """Verify BackupManager registers incremental backup jobs and generates SHA256 matches."""
    record = await BackupManager.trigger_logical_backup(mock_db, "full")
    
    assert record.backup_type == "full"
    assert record.status == "successful"
    assert "s3://alphaforge-vault-backups/full/" in record.storage_path
    assert len(record.checksum_sha256) == 64
    assert record.size_bytes > 0
    assert mock_db.add.called

@pytest.mark.asyncio
async def test_replication_delay_monitoring():
    """Verify WAL replication delay checker metrics lag and bytes differences."""
    metrics = await ReplicationManager.check_replication_delay()
    
    assert metrics["status"] in ["synced", "lagging", "disconnected"]
    assert metrics["latency_seconds"] == 0.8
    assert metrics["unresolved_bytes"] == 4096
    assert "timestamp" in metrics

@pytest.mark.asyncio
async def test_failover_promotion_orchestration(mock_db):
    """Test FailoverOrchestrator region promotion, DNS traffic routing redirect, and step logging."""
    success, steps = await FailoverOrchestrator.execute_failover(
        db=mock_db,
        source_region="us-east-1",
        target_region="eu-west-1"
    )
    
    assert success is True
    assert len(steps) >= 4
    assert any("Drained global ingress traffic" in msg for msg in steps)
    assert any("Promoted cluster" in msg for msg in steps)

@pytest.mark.asyncio
async def test_chaos_anomalies_injection(mock_db):
    """Verify chaos experiment registration, active logs path, and blast radius remediation."""
    exp = await ChaosEngineeringManager.deploy_chaos_experiment(
        db=mock_db,
        experiment_name="Redis Latency Sim",
        failure_target="redis_sentinel_01",
        failure_type="latency_injection",
        duration=60
    )
    
    assert exp.experiment_name == "Redis Latency Sim"
    assert exp.failure_target == "redis_sentinel_01"
    assert exp.status == "completed"
    assert exp.blast_radius_remediated is True
    assert len(exp.logs) > 0
    assert mock_db.add.called

@pytest.mark.asyncio
async def test_integrity_check_service():
    """Verify checksum verifications output correct integrity indexes."""
    report = await IntegrityVerificationService.verify_system_integrity()
    
    assert report["overall_integrity_score"] == 1.0
    assert report["database_validated"] is True
    assert len(report["models_version_hash"]) > 0

@pytest.mark.asyncio
async def test_disaster_snapshot_compilation(mock_db):
    """Validate compilation of multi-region active-passive recovery state snapshots."""
    # First query inside DisasterRecoveryControllerService search for backups
    mock_db.execute.return_value = MockResult([])
    
    snap = await DisasterRecoveryControllerService.compile_recovery_snapshot(mock_db, "eu-west-1")
    
    assert snap.region_id == "eu-west-1"
    assert snap.environment == "production"
    assert snap.replication_health == "synced"
    assert snap.recovery_objective_rto_sec == 30
    assert snap.recovery_point_objective_rpo_sec == 10
    assert snap.data_integrity_score == 1.0
    assert mock_db.add.called
