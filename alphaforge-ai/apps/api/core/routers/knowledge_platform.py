import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from core.database.session import get_db
from core.models.knowledge_platform import DataLakeRecord, GraphEntity, GraphRelationship, KnowledgeSnapshot, KnowledgeAuditTrail
from core.services.knowledge.document_processor import DocumentProcessor
from core.services.knowledge.entity_resolver import EntityResolver
from core.services.knowledge.relationship_engine import RelationshipEngine
from core.services.knowledge.semantic_search import SemanticSearch
from core.services.knowledge.rag_context_builder import RAGContextBuilder
from core.services.knowledge.governance import KnowledgeGovernanceService

router = APIRouter(prefix="/knowledge", tags=["enterprise-knowledge"])

# Pydantic Schemas
class DocumentIngest(BaseModel):
    name: str
    description: Optional[str] = None
    data_type: str = "News"
    source_system: str = "Reuters"
    content_raw: str
    classification_level: str = "INTERNAL"
    owner_id: Optional[str] = None

class EntityCreate(BaseModel):
    name: str
    entity_type: str
    external_ref_id: Optional[str] = None
    description: Optional[str] = None
    properties: Dict[str, Any] = {}

class RelationshipCreate(BaseModel):
    source_entity_id: str
    target_entity_id: str
    relationship_type: str
    weight: float = 1.0
    properties: Dict[str, Any] = {}

class SearchQueryRequest(BaseModel):
    query: str
    limit: int = 5
    classification_clearance: str = "INTERNAL"

class RAGContextRequest(BaseModel):
    query: str
    classification_clearance: str = "INTERNAL"

class GovernanceCheck(BaseModel):
    user_classification: str
    resource_classification: str

# 1. Document Lake Ingestion
@router.post("/ingest")
async def ingest_document(payload: DocumentIngest, db: AsyncSession = Depends(get_db)):
    try:
        parsed = DocumentProcessor.parse_file(payload.name, payload.content_raw)
        
        # Determine checksum
        import hashlib
        csum = hashlib.sha256(payload.content_raw.encode("utf-8")).hexdigest()

        record = DataLakeRecord(
            name=payload.name,
            description=payload.description or parsed["clean_content"][:200],
            data_type=payload.data_type,
            source_system=payload.source_system,
            storage_path=f"/lake/{payload.data_type.lower()}/{payload.name.lower().replace(' ', '_')}",
            file_size_bytes=len(payload.content_raw),
            checksum=csum,
            classification_level=payload.classification_level,
            raw_metadata={
                "parsed_structure": parsed["structure"],
                "chunk_count": len(parsed["chunks"])
            }
        )
        db.add(record)
        await db.commit()
        await db.refresh(record)

        # Trigger entity resolution in background (simulated resolution storage)
        resolved = EntityResolver.resolve_entity(payload.content_raw)
        resolved_details = {}
        if resolved:
            # Upsert entity if not exists
            stmt = select(GraphEntity).where(GraphEntity.name == resolved["matched_name"])
            res = await db.execute(stmt)
            entity = res.scalar_one_or_none()
            if not entity:
                entity = GraphEntity(
                    name=resolved["matched_name"],
                    entity_type=resolved["entity_type"],
                    external_ref_id=resolved["external_ref_id"],
                    description=f"Auto-resolved from document {payload.name}"
                )
                db.add(entity)
                await db.commit()
                await db.refresh(entity)
            resolved_details = {
                "entity_id": str(entity.id),
                "name": entity.name,
                "type": entity.entity_type
            }

        return {
            "status": "success",
            "record_id": str(record.id),
            "original_filename": payload.name,
            "processed_chunks": len(parsed["chunks"]),
            "resolved_entities": resolved_details
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# 2. Hybrid Semantic Search
@router.post("/search")
async def hybrid_semantic_search(payload: SearchQueryRequest, db: AsyncSession = Depends(get_db)):
    try:
        results = await SemanticSearch.hybrid_search(
            db, payload.query, limit=payload.limit, user_classification=payload.classification_clearance
        )
        return {"status": "success", "query": payload.query, "results": results}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# 3. Graph Routing
@router.post("/graph/entities")
async def create_graph_entity(payload: EntityCreate, db: AsyncSession = Depends(get_db)):
    try:
        entity = GraphEntity(
            name=payload.name,
            entity_type=payload.entity_type,
            external_ref_id=payload.external_ref_id,
            description=payload.description,
            properties=payload.properties
        )
        db.add(entity)
        await db.commit()
        await db.refresh(entity)
        return {"status": "success", "entity_id": str(entity.id)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/graph/relationships")
async def create_graph_relationship(payload: RelationshipCreate, db: AsyncSession = Depends(get_db)):
    try:
        src = uuid.UUID(payload.source_entity_id)
        tgt = uuid.UUID(payload.target_entity_id)
        rel = await RelationshipEngine.add_relationship(
            db, src, tgt, payload.relationship_type, payload.weight, payload.properties
        )
        return {"status": "success", "relationship_id": str(rel.id)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/graph/network/{entity_id}")
async def get_entity_network(entity_id: str, db: AsyncSession = Depends(get_db)):
    try:
        ent_uuid = uuid.UUID(entity_id)
        network = await RelationshipEngine.get_node_network(db, ent_uuid)
        return {"status": "success", "network": network}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# 4. RAG Synthesizer
@router.post("/rag/context")
async def retrieve_rag_context(payload: RAGContextRequest, db: AsyncSession = Depends(get_db)):
    try:
        context = await RAGContextBuilder.build_context(
            db, payload.query, user_classification=payload.classification_clearance
        )
        return {"status": "success", "context": context}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# 5. Snapshots & Governance
@router.get("/snapshots/{snapshot_id}")
async def get_knowledge_snapshot(snapshot_id: str, db: AsyncSession = Depends(get_db)):
    try:
        snap_uuid = uuid.UUID(snapshot_id)
        stmt = select(KnowledgeSnapshot).where(KnowledgeSnapshot.id == snap_uuid)
        res = await db.execute(stmt)
        snapshot = res.scalar_one_or_none()
        if not snapshot:
            raise HTTPException(status_code=404, detail="Knowledge snapshot not found")
        return {
            "id": str(snapshot.id),
            "entity_id": str(snapshot.entity_id),
            "entity_type": snapshot.entity_type,
            "source_systems": snapshot.source_systems,
            "relationship_graph_version": snapshot.relationship_graph_version,
            "embedding_version": snapshot.embedding_version,
            "metadata_version": snapshot.metadata_version,
            "classification_level": snapshot.classification_level,
            "lineage_info": snapshot.lineage_info,
            "retrieval_confidence": snapshot.retrieval_confidence,
            "citation_references": snapshot.citation_references,
            "data_quality_score": snapshot.data_quality_score,
            "last_synchronization_time": snapshot.last_synchronization_time.isoformat(),
            "governance_status": snapshot.governance_status
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/governance/check")
async def evaluate_clearance(payload: GovernanceCheck):
    granted = KnowledgeGovernanceService.check_access(payload.user_classification, payload.resource_classification)
    return {"access_granted": granted, "checked_at": datetime.utcnow().isoformat()}

@router.post("/governance/audit")
async def write_audit_log(
    action: str,
    resource_id: Optional[str] = None,
    resource_type: str = "DataLakeRecord",
    access_granted: bool = True,
    classification_checked: str = "INTERNAL",
    db: AsyncSession = Depends(get_db)
):
    try:
        res_uuid = uuid.UUID(resource_id) if resource_id else None
        audit = await KnowledgeGovernanceService.log_audit(
            db, None, action, res_uuid, resource_type, access_granted, classification_checked
        )
        return {"status": "success", "audit_id": str(audit.id)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
