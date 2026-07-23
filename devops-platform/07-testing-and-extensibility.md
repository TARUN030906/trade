# DevOps & Infrastructure — Testing Strategy

> Pytest CI/CD rollback triggers integration tests, backup verification checks, and custom pipeline steps extends.

---

## 1. Automated Integration & Testing

The deployment canary routers, automated rollback systems, and database backup verification processes are tested using our pytest suite.

### 1.1 Automated Canary Rollback Verification

```python
import pytest
from unittest.mock import Mock, patch
from src.gateway.limiter import DeploymentManager

def test_automated_rollback_trigger_on_error_spike():
    """
    Given a new canary deployment routing 10% of traffic
    When the canary container's error rate spikes to 2.5%
    Then the DeploymentManager must trigger a rollback, resetting traffic back to the stable version.
    """
    deploy_manager = DeploymentManager()
    
    mock_deploy = {
        "deploy_id": "dep_canary_04",
        "stable_version": "v1.4.0",
        "canary_version": "v1.5.0",
        "active_split_pct": 10
    }
    
    # Mock elevated error rate metrics payload (exceeds the 1.0% limit)
    mock_metrics = {
        "error_rate_pct": 2.5,
        "p99_latency_ms": 120
    }
    
    with patch("src.gateway.limiter.PrometheusClient.query") as mock_metrics_query, \
         patch.object(deploy_manager, "route_traffic") as mock_traffic:
            
        mock_metrics_query.return_value = mock_metrics
        
        # Verify rollback triggers
        action = deploy_manager.verify_canary_stability(mock_deploy)
        
        assert action == "TRIGGER_ROLLBACK"
        # Verify traffic routed 100% back to stable
        mock_traffic.assert_called_once_with(version="v1.4.0", split_pct=100)
```

### 1.2 Database Backup Integrity Verification

```python
import pytest
from src.encryption.crypt_engine import BackupVerifier

def test_backup_snapshot_integrity_checksum():
    """
    Given a completed TimescaleDB backup snapshot archive
    When validated against its SHA-256 manifest logs
    Then the checksum verification must succeed, confirming no file corruption.
    """
    verifier = BackupVerifier()
    
    mock_backup_path = "/backups/db-backup-2026-07-18.tar.gz"
    mock_manifest = {
        "file": "db-backup-2026-07-18.tar.gz",
        "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    }
    
    with patch("src.encryption.crypt_engine.calculate_file_hash") as mock_hash:
        mock_hash.return_value = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        
        is_intact = verifier.verify_backup_hash(mock_backup_path, mock_manifest)
        assert is_intact is True
```

---

## 2. Platform Extensibility

To extend the deployment system (e.g. adding support for deployment to an additional cloud provider):
1. **Extend Cloud Adapters**: Inherit from `BaseCloudDeployer` in `deploy/deployment_manager.py`.
2. **Add Workflow Configuration**: Define new build steps in `.github/workflows/devops-pipeline.yml`.
