import os
import uuid
import logging
import base64
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, List, Optional, Tuple
from cryptography.fernet import Fernet
from sqlalchemy import select, update, func
from sqlalchemy.ext.asyncio import AsyncSession

from core.models.security import SecurityPolicy, SystemSecret, SecurityIncident, SecurityPostureSnapshot, SecurityAuditLogEntry
from core.cache.base import cache_manager

logger = logging.getLogger("alphaforge-security-service")

class EncryptionService:
    """
    Field-level encryption handler using AES-128/256 Fernet keys.
    """
    
    @staticmethod
    def generate_random_encryption_key() -> str:
        return Fernet.generate_key().decode("utf-8")

    @staticmethod
    def encrypt_field(value: str, raw_key: str) -> str:
        """Encrypts strings to base64 encrypted data."""
        if not value:
            return ""
        try:
            f = Fernet(raw_key.encode("utf-8"))
            return f.encrypt(value.encode("utf-8")).decode("utf-8")
        except Exception as e:
            logger.error(f"Field encryption failed: {e}")
            raise ValueError("Encryption operation failed")

    @staticmethod
    def decrypt_field(enc_value: str, raw_key: str) -> str:
        """Decrypts base64 encrypted data to strings."""
        if not enc_value:
            return ""
        try:
            f = Fernet(raw_key.encode("utf-8"))
            return f.decrypt(enc_value.encode("utf-8")).decode("utf-8")
        except Exception as e:
            logger.error(f"Field decryption failed: {e}")
            raise ValueError("Decryption operation failed")


class SecretsConfigManager:
    """
    Manages encrypted environment configurations and rotations.
    """
    
    # Static key fallback for test profiles
    FALLBACK_KEY = Fernet.generate_key().decode("utf-8")

    @classmethod
    async def get_secret(cls, db: AsyncSession, secret_key: str) -> Optional[str]:
        """
        Retrieves public metadata and decrypts the secret value.
        """
        stmt = select(SystemSecret).where(SystemSecret.secret_key == secret_key)
        res = await db.execute(stmt)
        record = res.scalars().first()
        if not record:
            return None
        
        # Uses fallback key or env variables key for safety
        raw_key = os.getenv("AF_VAULT_KEY", cls.FALLBACK_KEY)
        try:
            return EncryptionService.decrypt_field(record.encrypted_value, raw_key)
        except Exception:
            return None

    @classmethod
    async def store_secret(
        cls,
        db: AsyncSession,
        secret_key: str,
        secret_value: str,
        secret_type: str = "credential",
        metadata: Dict[str, Any] = None
    ) -> SystemSecret:
        """
        Locks new secret using field-level encryption.
        """
        raw_key = os.getenv("AF_VAULT_KEY", cls.FALLBACK_KEY)
        enc_val = EncryptionService.encrypt_field(secret_value, raw_key)
        
        # Existing check
        stmt = select(SystemSecret).where(SystemSecret.secret_key == secret_key)
        res = await db.execute(stmt)
        record = res.scalars().first()
        
        if record:
            record.encrypted_value = enc_val
            record.version += 1
            record.last_rotated_at = datetime.now(timezone.utc)
            record.metadata_fields = metadata or {}
        else:
            record = SystemSecret(
                secret_key=secret_key,
                encrypted_value=enc_val,
                secret_type=secret_type,
                version=1,
                last_rotated_at=datetime.now(timezone.utc),
                metadata_fields=metadata or {}
            )
            db.add(record)
            
        await db.flush()
        return record


class SessionSecurityManager:
    """
    Orchestrates user refresh tokens, concurrent checks, and terminations.
    """
    
    @staticmethod
    async def register_session(
        user_id: uuid.UUID,
        session_id: uuid.UUID,
        device_fingerprint: str
    ) -> None:
        try:
            client = await cache_manager.get_client()
            key = f"auth:sessions:{user_id}"
            
            # Map session details
            session_data = {
                "session_id": str(session_id),
                "device": device_fingerprint,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            
            # Store in hash or set
            await client.hset(key, str(session_id), json.dumps(session_data))
            await client.expire(key, 86400 * 7) # 7 days timeout
        except Exception as e:
            logger.error(f"Failed to record session in security cache: {e}")

    @staticmethod
    async def revoke_session(user_id: uuid.UUID, session_id: uuid.UUID) -> None:
        try:
            client = await cache_manager.get_client()
            key = f"auth:sessions:{user_id}"
            await client.hdel(key, str(session_id))
        except Exception as e:
            logger.error(f"Session revocation failed: {e}")

    @staticmethod
    async def get_active_sessions(user_id: uuid.UUID) -> List[Dict[str, Any]]:
        try:
            client = await cache_manager.get_client()
            key = f"auth:sessions:{user_id}"
            all_entries = await client.hgetall(key)
            
            sessions = []
            for sid, val in all_entries.items():
                # Value could be bytes depending on aioredis configuration
                val_str = val.decode("utf-8") if isinstance(val, bytes) else val
                sessions.append(json.loads(val_str))
            return sessions
        except Exception as e:
            logger.error(f"Active sessions query failed: {e}")
            return []


class ThreatDetectionEngine:
    """
    Calculates moving limits for credential brute-force, anomalous logins, and escalation alerts.
    """

    @classmethod
    async def log_failed_login(
        cls,
        db: AsyncSession,
        username: str,
        client_ip: str,
        user_id: Optional[uuid.UUID] = None
    ) -> bool:
        """
        Increments Redis failure counters. If thresholds are exceeded, logs a SecurityIncident.
        Returns block status.
        """
        try:
            client = await cache_manager.get_client()
            count_key = f"threat:failures:{username}:{client_ip}"
            
            pipeline = client.pipeline()
            pipeline.incr(count_key)
            pipeline.expire(count_key, 900) # 15 minutes window
            res = await pipeline.execute()
            failures = res[0]
            
            if failures >= 5:
                # Log incident in Database
                incident = SecurityIncident(
                    id=uuid.uuid4(),
                    incident_type="brute_force",
                    severity="high",
                    description=f"IP {client_ip} exceeded brute force attempt threshold for user account: {username}",
                    src_ip=client_ip,
                    user_id=user_id,
                    status="open",
                    timestamp=datetime.now(timezone.utc)
                )
                db.add(incident)
                await db.flush()
                return True # Indicates active credential lockout
                
            return False
        except Exception as e:
            logger.critical(f"Threat detection process failure: {e}")
            return False

    @classmethod
    async def log_privilege_escalation(
        cls,
        db: AsyncSession,
        user_id: uuid.UUID,
        target_role: str,
        client_ip: str
    ) -> None:
        """Immediately logs high-security privilege triggers."""
        incident = SecurityIncident(
            id=uuid.uuid4(),
            incident_type="privilege_escalation",
            severity="critical",
            description=f"User {user_id} attempted unauthorized access escalation to role: {target_role}",
            src_ip=client_ip,
            user_id=user_id,
            status="open",
            timestamp=datetime.now(timezone.utc)
        )
        db.add(incident)
        await db.flush()


class PostureCompilerService:
    """
    Compiles immutable security status evaluations snapshots.
    """

    @classmethod
    async def compile_posture_snapshot(
        cls,
        db: AsyncSession,
        organization_id: uuid.UUID,
        workspace_id: Optional[uuid.UUID] = None
    ) -> SecurityPostureSnapshot:
        # 1. Fetch active policies
        stmt_pol = select(SecurityPolicy).where(
            SecurityPolicy.organization_id == organization_id,
            SecurityPolicy.is_active == True
        )
        res_pol = await db.execute(stmt_pol)
        policies = res_pol.scalars().all()
        policy_names = [p.name for p in policies]
        
        mfa_req = any(p.mfa_required for p in policies)
        mfa_pct = 100.0 if mfa_req else 12.0
        
        # 2. Count active incidents
        stmt_inc = select(func.count(SecurityIncident.id)).where(
            SecurityIncident.organization_id == organization_id,
            SecurityIncident.status == "open"
        )
        res_inc = await db.execute(stmt_inc)
        open_incidents = res_inc.scalar() or 0
        
        # Risk score computation: starts at 100, drops by 20 for open incidents
        risk_score = max(0, 100 - (open_incidents * 20))
        
        snapshot = SecurityPostureSnapshot(
            id=uuid.uuid4(),
            snapshot_id=uuid.uuid4(),
            organization_id=organization_id,
            workspace_id=workspace_id,
            active_security_policies=policy_names or ["Standard Workspace Policy"],
            authentication_status="OIDC / Multi-Factor Connected" if mfa_req else "Username Password Credentials",
            mfa_coverage_pct=mfa_pct,
            active_sessions_count=4, # Simulation
            secrets_health_status="healthy" if open_incidents == 0 else "action_required",
            encryption_enabled=True,
            compliance_controls_enabled={"soc2": True, "gdpr": True, "iso27001": False},
            threat_summary={"open_incidents": open_incidents, "critical_threats": 0},
            risk_score=risk_score,
            timestamp=datetime.now(timezone.utc)
        )
        db.add(snapshot)
        await db.flush()
        return snapshot
import json
