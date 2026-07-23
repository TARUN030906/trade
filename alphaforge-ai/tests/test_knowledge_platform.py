import sys
import os
import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient

# Adjust path to enable apps/api imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../apps/api")))
os.environ["TESTING"] = "true"

from apps.api.main import app
from core.database.session import get_db
from core.services.knowledge.document_processor import DocumentProcessor
from core.services.knowledge.embedding_manager import EmbeddingManager
from core.services.knowledge.entity_resolver import EntityResolver

# 1. Document Processor Unit Tests
def test_document_processor_chunking_and_parsing():
    content = "Apple Inc. reported record revenues. The company also launched new chips. These models outpaced existing solutions."
    parsed = DocumentProcessor.parse_file("AAPL.txt", content)
    
    assert parsed["clean_content"] == DocumentProcessor.clean_text(content)
    assert len(parsed["chunks"]) >= 1
    assert parsed["structure"]["format"] == "txt"
    assert parsed["structure"]["word_count"] > 0

# 2. Embedding Manager Unit Tests
def test_embeddings_and_similarity():
    # Deterministic vectors
    vec_1 = EmbeddingManager.get_embedding("Apple AAPL")
    vec_2 = EmbeddingManager.get_embedding("Apple AAPL")
    vec_3 = EmbeddingManager.get_embedding("Inflation fed rates")
    
    assert len(vec_1) == 128
    assert vec_1 == vec_2  # Cache or deterministic check
    
    sim_same = EmbeddingManager.similarity(vec_1, vec_2)
    sim_diff = EmbeddingManager.similarity(vec_1, vec_3)
    
    assert sim_same == 1.0
    assert sim_diff < 1.0

# 3. Entity Resolver Unit Tests
def test_entity_resolver_regex_and_fallback():
    resolved_aapl = EntityResolver.resolve_entity("This is about AAPL stock trends")
    assert resolved_aapl is not None
    assert resolved_aapl["matched_name"] == "Apple Inc."
    assert resolved_aapl["entity_type"] == "Stock"
    
    resolved_fallback = EntityResolver.resolve_entity("Custom Unknown Token")
    assert resolved_fallback is not None
    assert resolved_fallback["entity_type"] == "Unknown"
    assert resolved_fallback["method"] == "HEURISTIC_FALLBACK"

# 4. Router Endpoints Test
@pytest.fixture
def mock_db():
    db = AsyncMock()
    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = []
    db.execute.return_value = mock_result
    yield db

@pytest.fixture
def test_client(mock_db):
    app.dependency_overrides[get_db] = lambda: mock_db
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()

def test_knowledge_router_endpoints_exist(test_client):
    # Ingest document endpoint
    ingest_payload = {
        "name": "MarketUpdate.txt",
        "description": "Weekly market insights",
        "data_type": "News",
        "source_system": "Bloomberg",
        "content_raw": "NVIDIA stock soared following high demand for GPU hardware.",
        "classification_level": "PUBLIC"
    }
    res_ingest = test_client.post("/knowledge/ingest", json=ingest_payload)
    assert res_ingest.status_code == 200
    assert res_ingest.json()["status"] == "success"
    
    # Semantic Search endpoint
    search_payload = {
        "query": "NVDA gpu chip demand",
        "limit": 3,
        "classification_clearance": "INTERNAL"
    }
    res_search = test_client.post("/knowledge/search", json=search_payload)
    assert res_search.status_code == 200
    assert res_search.json()["status"] == "success"

    # RAG Context retrieval endpoint
    rag_payload = {
        "query": "Inflation and AAPL Q3",
        "classification_clearance": "INTERNAL"
    }
    res_rag = test_client.post("/knowledge/rag/context", json=rag_payload)
    assert res_rag.status_code == 200
    assert res_rag.json()["status"] == "success"

    # Governance clearance check
    gov_payload = {
        "user_classification": "INTERNAL",
        "resource_classification": "PUBLIC"
    }
    res_gov = test_client.post("/knowledge/governance/check", json=gov_payload)
    assert res_gov.status_code == 200
    assert res_gov.json()["access_granted"] is True
