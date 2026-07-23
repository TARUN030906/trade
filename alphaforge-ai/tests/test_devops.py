import pytest
import os
import sys
import uuid
import time
import random

# Setup environment variables
os.environ["TESTING"] = "true"

# Ensure apps/api directory is in PYTHONPATH
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alphaforge-ai", "apps", "api"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alphaforge-ai"))

# Import services and models using consistent core namespace
from core.services.devops.secrets import SecretsManager
from core.services.devops.environment import EnvironmentManager
from core.services.devops.configuration import ConfigurationManager
from core.services.devops.backup import BackupManager, RestoreManager
from core.services.devops.security import CertificateManager
from core.services.devops.health import HealthCheckManager
from core.services.devops.deployment import DeploymentManager
from core.models.deployment_snapshot import DeploymentSnapshot
from sqlalchemy import select

# Define Mock DB implementation to prevent pg connection/event-loop issues
class MockDBResult:
    def __init__(self, data=None):
        self._data = data or []
    def scalars(self):
        return self
    def scalar_one_or_none(self):
        return self._data[0] if self._data else None
    def first(self):
        return self._data[0] if self._data else None
    async def all(self):
        return self._data
    def __await__(self):
        return self._async_all().__await__()
    async def _async_all(self):
        return self._data

class MockAsyncSession:
    def __init__(self):
        self.added = []
    def add(self, obj):
        if hasattr(obj, 'id') and obj.id is None:
            obj.id = str(uuid.uuid4())
        self.added.append(obj)
    async def commit(self):
        pass
    async def refresh(self, obj):
        pass
    async def execute(self, query, *args, **kwargs):
        # Handle select query by returning matching snapshots
        from sqlalchemy.sql.selectable import Select
        if isinstance(query, Select):
            return MockDBResult(self.added)
        return MockDBResult([1])
    async def close(self):
        pass

def test_secrets_encryption_decryption():
    """Validates that SecretsManager correctly encrypts and decrypts values symmetrically."""
    sm = SecretsManager(key="test-auth-key-123!")
    orig_text = "AngelOneSecureAPISecretTextPayLoad!"
    
    cipher = sm.encrypt(orig_text)
    assert cipher != orig_text
    
    decrypted = sm.decrypt(cipher)
    assert decrypted == orig_text

def test_environment_manager_scaling():
    """Tests EnvironmentManager capacity nodes mapping scaling replica sets."""
    em = EnvironmentManager()
    
    # Assert initial replica counts
    assert em.get_env_details("staging")["replica_count"] == 3
    
    # Scale replica settings
    scaled = em.scale_replicas("staging", 5)
    assert scaled is True
    assert em.get_env_details("staging")["replica_count"] == 5
    assert len(em.get_env_details("staging")["nodes"]) == 5

def test_configuration_versions_matrix():
    """Validates ConfigurationManager config variables activation mappings."""
    cm = ConfigurationManager()
    
    # Test loading settings tags
    c1 = cm.get_config("v1")
    assert c1["PORT"] == 8000
    assert c1["RATE_LIMIT_PER_MIN"] == 60
    
    c2 = cm.get_config("v2")
    assert c2["RATE_LIMIT_PER_MIN"] == 120
    
    # Make active promotion
    cm.make_active("v2")
    assert os.environ.get("RATE_LIMIT_PER_MIN") == "120"
    
    # Rollback promotion
    cm.rollback_to("v1")
    assert os.environ.get("RATE_LIMIT_PER_MIN") == "60"

def test_certificates_renewal_check():
    """Verifies CertificateManager certificate register lists and renewals logic."""
    cm = CertificateManager()
    certs = cm.get_certificates()
    assert "api.alphaforge.ai" in certs
    
    # Test certificate renewal ACME mapping
    renewed = cm.renew_certificate("api.alphaforge.ai")
    assert renewed["status"] == "VALID"
    assert "Renewed" in renewed["issuer"]

@pytest.mark.asyncio
async def test_health_check_manager():
    """Checks HealthCheckManager evaluates database latency ping status."""
    hc = HealthCheckManager()
    db = MockAsyncSession()
    
    stats = await hc.get_system_health(db)
    assert stats["status"] in ("HEALTHY", "DEGRADED", "UNHEALTHY")
    assert "cpu_percent" in stats["resources"]
    assert "database" in stats["services"]
    assert stats["services"]["database"]["status"] in ("UP", "DOWN")

@pytest.mark.asyncio
async def test_backup_restore_workflow():
    """Validates database backups snapshotting write logs files, listing catalogues, and restore verification."""
    bm = BackupManager(backup_dir="database/backups")
    rm = RestoreManager(backup_dir="database/backups")
    db = MockAsyncSession()
    
    # Trigger backup snapshot
    meta = await bm.create_backup(db, triggered_by="TEST-AGENT")
    backup_id = meta["backup_id"]
    assert meta["status"] == "COMPLETED"
    assert meta["triggered_by"] == "TEST-AGENT"
    
    # Verify local file presence
    verified = bm.verify_backup(backup_id)
    assert verified is True
    
    # Perform database restoration check
    restored = await rm.restore_backup(backup_id, db)
    assert restored is True

@pytest.mark.asyncio
async def test_deployment_orchestrator():
    """Verifies DeploymentManager triggers STARTED and completed milestones snapshots log updates."""
    dm = DeploymentManager()
    db = MockAsyncSession()
    
    # Trigger automation deployment pipeline rollout
    snapshot = await dm.execute_deployment(
        db=db,
        environment="staging",
        version="v2.0.0",
        git_commit="8f3c4db8",
        docker_tag="alphaforge-api:v2.0.0",
        strategy="ROLLING",
        triggered_by="TEST-RUNNER"
    )
    
    # Check active status details
    assert snapshot.status in ("COMPLETED", "ROLLED_BACK")
    assert snapshot.environment == "staging"
    assert snapshot.version == "v2.0.0"
    assert snapshot.strategy == "ROLLING"
    assert snapshot.triggered_by == "TEST-RUNNER"
    
    # Verify database persistency lookup
    query = select(DeploymentSnapshot).where(DeploymentSnapshot.id == snapshot.id)
    res = await db.execute(query)
    db_record = res.scalar_one_or_none()
    assert db_record is not None
    assert db_record.id == snapshot.id
    
    # Verify rollback triggering execution
    success = await dm.trigger_rollback(db, snapshot.id, triggered_by="ROLLBACK-TEST")
    assert success is True
    assert db_record.status == "ROLLED_BACK"
