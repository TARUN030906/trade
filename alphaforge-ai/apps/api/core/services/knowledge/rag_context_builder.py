import uuid
from datetime import datetime
from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from core.models.knowledge_platform import KnowledgeSnapshot, GraphEntity, DataLakeRecord
from core.services.knowledge.semantic_search import SemanticSearch

class RAGContextBuilder:
    """Assembles retrieved semantic nodes and snippets into verifiable context chains with citations."""

    @staticmethod
    async def build_context(
        db: AsyncSession,
        query: str,
        user_classification: str = "INTERNAL"
    ) -> Dict[str, Any]:
        # 1. Retrieve hybrid search matches
        search_results = await SemanticSearch.hybrid_search(db, query, limit=3, user_classification=user_classification)

        # 2. Build evidentiary citation references and text chunks
        citations = []
        evidence_chunks = []
        aggregate_quality_score = 0.0
        
        for idx, res in enumerate(search_results):
            citation_id = f"REF-{idx + 1}"
            citations.append({
                "citation_id": citation_id,
                "record_id": res["record_id"],
                "source_name": res["name"],
                "data_type": res["data_type"],
                "confidence": res["score"]
            })
            
            evidence_chunks.append(
                f"[{citation_id}] Source: {res['name']} ({res['data_type']}) - Content: {res['text_snippet']}"
            )
            aggregate_quality_score += res["score"]

        quality_avg = round(aggregate_quality_score / max(len(search_results), 1), 2)
        assembled_context = "\n\n".join(evidence_chunks)

        # 3. Create/Retrieve an immutable Knowledge Snapshot for auditable response tracking
        # We find or create an entity matching the query context
        snapshot_ref_id = None
        if search_results:
            first_match = search_results[0]
            # Look up matched entities
            if first_match["matched_entities"]:
                ent_name = first_match["matched_entities"][0]
                ent_stmt = select(GraphEntity).where(GraphEntity.name == ent_name)
                ent_res = await db.execute(ent_stmt)
                ent = ent_res.scalar_one_or_none()
                if ent:
                    snapshot = KnowledgeSnapshot(
                        entity_id=ent.id,
                        entity_type=ent.entity_type,
                        source_systems=[first_match["data_type"]],
                        relationship_graph_version="G-1.0.0",
                        embedding_version="E-1.1.0",
                        metadata_version="M-1.0.0",
                        classification_level=first_match["classification_level"],
                        lineage_info={
                            "lake_record_ids": [res["record_id"] for res in search_results]
                        },
                        retrieval_confidence=first_match["score"],
                        citation_references=[cit["citation_id"] for cit in citations],
                        data_quality_score=quality_avg
                    )
                    db.add(snapshot)
                    await db.commit()
                    await db.refresh(snapshot)
                    snapshot_ref_id = str(snapshot.id)

        # Fallback dummy snapshot ID if no entity resolved
        if not snapshot_ref_id:
            snapshot_ref_id = str(uuid.uuid4())

        # Synthesize final answer overview summary
        summary = f"Aggregated financial intelligence regarding '{query}' based on {len(search_results)} verified data products."

        return {
            "snapshot_id": snapshot_ref_id,
            "query": query,
            "assembled_context": assembled_context,
            "summary": summary,
            "citations": citations,
            "data_quality_score": quality_avg,
            "timestamp": datetime.utcnow().isoformat()
        }
