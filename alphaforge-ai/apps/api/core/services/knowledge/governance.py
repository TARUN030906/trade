import uuid
from typing import Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from core.models.knowledge_platform import KnowledgeAuditTrail

class KnowledgeGovernanceService:
    """Enforces data access policies, records data lineage logs, and stores system action audit trails."""

    CLASSIFICATION_LEVELS = {"PUBLIC": 0, "INTERNAL": 1, "RESTRICTED": 2, "CONFIDENTIAL": 3}

    @classmethod
    def check_access(
        cls,
        user_classification: str,
        resource_classification: str
    ) -> bool:
        user_val = cls.CLASSIFICATION_LEVELS.get(user_classification.upper(), 0)
        res_val = cls.CLASSIFICATION_LEVELS.get(resource_classification.upper(), 0)
        return user_val >= res_val

    @staticmethod
    async def log_audit(
        db: AsyncSession,
        user_id: Optional[uuid.UUID],
        action: str,
        resource_id: Optional[uuid.UUID],
        resource_type: str,
        access_granted: bool,
        classification_checked: str,
        ip_address: Optional[str] = None
    ) -> KnowledgeAuditTrail:
        audit = KnowledgeAuditTrail(
            user_id=user_id,
            action=action,
            resource_id=resource_id,
            resource_type=resource_type,
            access_granted=access_granted,
            classification_checked=classification_checked,
            ip_address=ip_address
        )
        db.add(audit)
        await db.commit()
        await db.refresh(audit)
        return audit
