# Financial News Intelligence Engine — Testing & Extensibility

> pytest testing structures, news adapter mocks, similarity clustering asserts, and future expansion configurations.

---

## 1. Automated Unit Testing

The news parsing, LSH deduplication, and SBERT event clustering models are verified using a regression testing suite built on pytest.

### 1.1 MinHash LSH Deduplication Test Scenarios

```python
import pytest
from src.pipelines.deduplicator import MinHashDeduplicator

def test_minhash_lsh_duplicate_detection():
    """
    Given two headlines that share identical semantic wording but with different word forms
    When evaluated by the MinHashDeduplicator LSH
    Then the second headline must be identified as a DUPLICATE of the first.
    """
    headline_a = "RBI leaves repo rates unchanged at 6.50% pointing to inflation"
    headline_b = "Reserve Bank keeping repo rate flat at 6.5 percent on inflation concerns"
    
    deduper = MinHashDeduplicator(threshold=0.85)
    
    # Register first headline in cache
    is_dup_a = deduper.check_and_register("event_1", headline_a)
    # Check second headline
    is_dup_b = deduper.check_and_register("event_2", headline_b)
    
    assert is_dup_a is False
    assert is_dup_b is True  # Flags duplicate based Jaccard threshold
```

### 1.2 Event Similarity Clustering Match Test

```python
import numpy as np
from src.clustering.event_clusterer import EventClusterer

def test_event_similarity_clustering():
    """
    Given a new article semantic vector and a list of active event centroids
    When evaluated by the EventClusterer
    Then the article must be clustered under the closest event if cosine similarity >= 0.80.
    """
    clusterer = EventClusterer(similarity_threshold=0.80)
    
    # Mock embeddings (normalized vectors)
    centroid_rbi_policy = np.array([0.9, 0.1, 0.0, 0.0])
    centroid_rbi_policy = centroid_rbi_policy / np.linalg.norm(centroid_rbi_policy)
    
    # Mock active centroids in cache
    clusterer.register_centroid("evt_rbi_policy", centroid_rbi_policy)
    
    # New article vector (close to RBI policy topic)
    article_vector = np.array([0.88, 0.12, 0.01, 0.0])
    article_vector = article_vector / np.linalg.norm(article_vector)
    
    matched_event_id = clusterer.match_event(article_vector)
    
    assert matched_event_id == "evt_rbi_policy"
```

---

## 2. Dynamic Source Adapter Extensibility

To register a new news data format (e.g. Bloomberg Terminal feeds or exchange FTP announcements):
1. **Inherit Base Class**: Create a module implementing the `BaseNewsAdapter` class interface.
2. **Register Connector**: Append the class instance to the pipeline initializer configurations:
   ```python
   # inside src/main.py
   self.ingestion_service.register_adapter("bloomberg_terminal", BloombergAdapter())
   ```
3. **Map Reliability Parameters**: Allocate source reliability metrics inside settings configurations:
   ```json
   // inside config/settings.json
   "source_reliability_scores": {
     "reuters": 95.0,
     "economic_calendar": 90.0,
     "bloomberg_terminal": 96.0  // Newly configured provider
   }
   ```
This modular layout permits adding news sources easily without modifying text normalizers or event clustering services.
