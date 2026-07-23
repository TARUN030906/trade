import uuid
from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from core.models.knowledge_platform import GraphEntity, GraphRelationship, DataLakeRecord
from core.services.knowledge.embedding_manager import EmbeddingManager
from core.services.knowledge.entity_resolver import EntityResolver

class SemanticSearch:
    """Performs hybrid vector scoring + keyword search + relationship graph retrieval."""

    @staticmethod
    async def hybrid_search(
        db: AsyncSession,
        query: str,
        limit: int = 5,
        user_classification: str = "INTERNAL"
    ) -> List[Dict[str, Any]]:
        # 1. Resolve query entities (Knowledge Graph context)
        resolved = EntityResolver.resolve_entity(query)
        graph_entities = []
        if resolved:
            # Query matched entity rows
            stmt = select(GraphEntity).where(GraphEntity.name == resolved["matched_name"])
            res = await db.execute(stmt)
            graph_entities = res.scalars().all()

        # 2. Vector search matching (derived query embedding)
        query_vector = EmbeddingManager.get_embedding(query)

        # 3. Retrieve Data Lake records matching classification policies
        stmt = select(DataLakeRecord).where(DataLakeRecord.is_archived == False)
        # Classification filtering: PUBLIC -> INTERNAL -> RESTRICTED -> CONFIDENTIAL
        level_hierarchy = {"PUBLIC": 0, "INTERNAL": 1, "RESTRICTED": 2, "CONFIDENTIAL": 3}
        user_level = level_hierarchy.get(user_classification, 1)

        result_lake = await db.execute(stmt)
        all_records = result_lake.scalars().all()

        scored_results = []
        for rec in all_records:
            rec_level = level_hierarchy.get(rec.classification_level, 1)
            # Skip restricted records
            if rec_level > user_level:
                continue

            # Calculate content matches
            text_snippet = rec.description or rec.name
            record_vector = EmbeddingManager.get_embedding(text_snippet)
            vector_score = EmbeddingManager.similarity(query_vector, record_vector)

            # Keyword matches
            query_words = set(query.lower().split())
            content_words = set(text_snippet.lower().split())
            overlap = query_words.intersection(content_words)
            keyword_score = len(overlap) / max(len(query_words), 1)

            # Final hybrid score representation
            hybrid_score = (vector_score * 0.7) + (keyword_score * 0.3)
            
            # Boost score if a related graph entity connects to text
            entity_boost = 0.0
            matched_ents = []
            for ent in graph_entities:
                if ent.name.lower() in text_snippet.lower() or ent.external_ref_id.lower() in text_snippet.lower():
                    entity_boost = 0.15
                    matched_ents.append(ent.name)

            final_score = min(hybrid_score + entity_boost, 1.0)

            scored_results.append({
                "record_id": str(rec.id),
                "name": rec.name,
                "data_type": rec.data_type,
                "classification_level": rec.classification_level,
                "score": round(final_score, 4),
                "matched_entities": matched_ents,
                "text_snippet": text_snippet[:300]
            })

        # Sort and limit
        scored_results.sort(key=lambda x: x["score"], reverse=True)
        return scored_results[:limit]
