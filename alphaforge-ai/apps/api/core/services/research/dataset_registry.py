import uuid
from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from core.models.quant_research import ResearchWorkspace, DatasetRegistry, DatasetVersion

class DatasetRegistryService:
    @staticmethod
    async def create_workspace(
        db: AsyncSession,
        user_id: uuid.UUID,
        name: str,
        description: Optional[str] = None,
        workspace_type: str = "PRIVATE",
        organization_id: Optional[uuid.UUID] = None
    ) -> ResearchWorkspace:
        workspace = ResearchWorkspace(
            user_id=user_id,
            name=name,
            description=description,
            workspace_type=workspace_type,
            organization_id=organization_id
        )
        db.add(workspace)
        await db.commit()
        await db.refresh(workspace)
        return workspace

    @staticmethod
    async def get_workspace(db: AsyncSession, workspace_id: uuid.UUID) -> Optional[ResearchWorkspace]:
        stmt = select(ResearchWorkspace).where(ResearchWorkspace.id == workspace_id)
        res = await db.execute(stmt)
        return res.scalar_one_or_none()

    @staticmethod
    async def register_dataset(
        db: AsyncSession,
        workspace_id: uuid.UUID,
        name: str,
        description: Optional[str],
        data_type: str,
        import_source: str,
        schema_definition: Dict[str, Any]
    ) -> DatasetRegistry:
        registry = DatasetRegistry(
            workspace_id=workspace_id,
            name=name,
            description=description,
            data_type=data_type,
            import_source=import_source,
            schema_definition=schema_definition
        )
        db.add(registry)
        await db.commit()
        await db.refresh(registry)
        return registry

    @staticmethod
    async def get_dataset(db: AsyncSession, dataset_id: uuid.UUID) -> Optional[DatasetRegistry]:
        stmt = select(DatasetRegistry).where(DatasetRegistry.id == dataset_id)
        res = await db.execute(stmt)
        return res.scalar_one_or_none()

    @staticmethod
    async def create_version(
        db: AsyncSession,
        dataset_id: uuid.UUID,
        version_str: str,
        storage_path: str,
        file_size_bytes: int,
        checksum: str,
        schema_evolution: Dict[str, Any],
        metadata_stats: Dict[str, Any],
        lineage_parent_ids: List[str] = []
    ) -> DatasetVersion:
        version = DatasetVersion(
            dataset_id=dataset_id,
            version_str=version_str,
            storage_path=storage_path,
            file_size_bytes=file_size_bytes,
            checksum=checksum,
            schema_evolution=schema_evolution,
            metadata_stats=metadata_stats,
            lineage_parent_ids=lineage_parent_ids
        )
        db.add(version)
        
        # Update current version in registry
        stmt = select(DatasetRegistry).where(DatasetRegistry.id == dataset_id)
        res = await db.execute(stmt)
        registry = res.scalar_one_or_none()
        if registry:
            registry.current_version_str = version_str
            
        await db.commit()
        await db.refresh(version)
        return version

    @staticmethod
    async def get_version(db: AsyncSession, version_id: uuid.UUID) -> Optional[DatasetVersion]:
        stmt = select(DatasetVersion).where(DatasetVersion.id == version_id)
        res = await db.execute(stmt)
        return res.scalar_one_or_none()
