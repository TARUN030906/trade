import uuid
from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from core.models.knowledge_platform import GraphEntity, GraphRelationship

class RelationshipEngine:
    """Manages creation, linking, and querying of network nodes in the Financial Knowledge Graph."""

    @staticmethod
    async def add_relationship(
        db: AsyncSession,
        source_id: uuid.UUID,
        target_id: uuid.UUID,
        rel_type: str,
        weight: float = 1.0,
        properties: Dict[str, Any] = None
    ) -> GraphRelationship:
        rel = GraphRelationship(
            source_entity_id=source_id,
            target_entity_id=target_id,
            relationship_type=rel_type,
            weight=weight,
            properties=properties or {},
            is_active=True
        )
        db.add(rel)
        await db.commit()
        await db.refresh(rel)
        return rel

    @staticmethod
    async def get_node_network(
        db: AsyncSession,
        entity_id: uuid.UUID,
        max_depth: int = 1
    ) -> Dict[str, Any]:
        """Runs breadth-first scan to fetch entity associations, memberships, and dependencies."""
        # Find outbound links
        out_stmt = select(GraphRelationship).where(GraphRelationship.source_entity_id == entity_id, GraphRelationship.is_active == True)
        out_res = await db.execute(out_stmt)
        out_rels = out_res.scalars().all()

        # Find inbound links
        in_stmt = select(GraphRelationship).where(GraphRelationship.target_entity_id == entity_id, GraphRelationship.is_active == True)
        in_res = await db.execute(in_stmt)
        in_rels = in_res.scalars().all()

        nodes = []
        links = []

        # Target entity metadata
        self_stmt = select(GraphEntity).where(GraphEntity.id == entity_id)
        self_res = await db.execute(self_stmt)
        root = self_res.scalar_one_or_none()
        
        if root:
            nodes.append({
                "id": str(root.id),
                "name": root.name,
                "type": root.entity_type,
                "ref_id": root.external_ref_id,
                "quality": root.data_quality_score
            })

            # Process outbound
            for r in out_rels:
                tgt_stmt = select(GraphEntity).where(GraphEntity.id == r.target_entity_id)
                tgt_res = await db.execute(tgt_stmt)
                tgt = tgt_res.scalar_one_or_none()
                if tgt:
                    nodes.append({
                        "id": str(tgt.id),
                        "name": tgt.name,
                        "type": tgt.entity_type,
                        "ref_id": tgt.external_ref_id,
                        "quality": tgt.data_quality_score
                    })
                    links.append({
                        "source": str(entity_id),
                        "target": str(tgt.id),
                        "type": r.relationship_type,
                        "weight": r.weight
                    })

            # Process inbound
            for r in in_rels:
                src_stmt = select(GraphEntity).where(GraphEntity.id == r.source_entity_id)
                src_res = await db.execute(src_stmt)
                src = src_res.scalar_one_or_none()
                if src:
                    # Deduplicate nodes list
                    if not any(n["id"] == str(src.id) for n in nodes):
                        nodes.append({
                            "id": str(src.id),
                            "name": src.name,
                            "type": src.entity_type,
                            "ref_id": src.external_ref_id,
                            "quality": src.data_quality_score
                        })
                    links.append({
                        "source": str(src.id),
                        "target": str(entity_id),
                        "type": r.relationship_type,
                        "weight": r.weight
                    })

        return {
            "nodes": nodes,
            "links": links
        }
