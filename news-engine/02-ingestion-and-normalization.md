# Financial News Intelligence Engine — Ingestion & Normalization

> Polymorphic adapter architecture setups, normalization schemas, and LSH minhash duplicate filters.

---

## 1. Polymorphic Ingestion Adapters

The engine consumes news from multiple providers (Reuters, Economic Calendar feeds, Corporate Exchange Announcements, SEC filings). To make registration of new providers seamless, all ingestion connectors inherit from a polymorphic parent.

```python
from abc import ABC, abstractmethod
from typing import List, Dict, Any

class BaseNewsAdapter(ABC):
    """
    Abstract Interface for News and Document Feed Connectors.
    """
    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Name of the news source (e.g. 'reuters', 'sec_filings')"""
        pass

    @abstractmethod
    def fetch_latest(self) -> List[Dict[str, Any]]:
        """
        Polls or listens to the provider source stream.
        Returns a list of raw unnormalized articles.
        """
        pass
```

### Concrete Adapter Example: Economic Calendar Adapter

```python
class EconCalendarAdapter(BaseNewsAdapter):
    @property
    def provider_name(self) -> str:
        return "economic_calendar"

    def fetch_latest(self) -> List[Dict[str, Any]]:
        # Polls economic release calendars APIs (e.g. Investing.com or TradingEconomics)
        # Returns raw event matrices: event name, country, actual value, forecast, previous...
        # ...
        return raw_calendar_events_payload
```

---

## 2. In-Memory Normalization Payload Schema

Every article compiled by adapters is processed by the `NewsNormalizer` class, outputs matching this unified format:

```json
{
  "article_id": "art_reuters_908234",
  "headline": "India RBI Keeps Repo Rate Unchanged at 6.50% in Policy Review",
  "body": "MUMBAI - The Reserve Bank of India's monetary policy committee kept the benchmark repo rate unchanged at 6.50 percent, maintaining its hawkish stance...",
  "publisher": "Reuters",
  "publication_time": "2026-07-18T10:30:00Z",
  "language": "EN",
  "category": "INFLATION_POLICY",
  "region": "IN",
  "source_reliability_score": 95.0,
  "related_companies": ["TCS", "RELIANCE"],
  "related_indices": ["NIFTY", "BANKNIFTY"],
  "tags": ["RBI", "Interest Rates", "Monetary Policy"]
}
```

---

## 3. Duplicate Detection & MinHash Filtering

Multiple publishers report identical stories. To prevent duplicate noise in the decision engine, unique articles are filtered using a **Locality Sensitive Hashing (LSH) MinHash** algorithm.

```
       New Article headline
                 │
                 ▼
       [ MinHash Calculator ]
                 │ (Generates 128-bit minhash signature)
                 ▼
       [ Redis LSH Cache Bucket ]
                 │ (Checks Jaccard Similarity index)
                 ├─► Overlaps by >= 85% ──► Mark DUPLICATE (Evict)
                 └─► Overlaps by < 85% ───► Proceed to Event cluster
```

- **Algorithm**:
  - The headline string is cleaned (lowercase, punctuation stripped) and split into 3-character n-gram shingles.
  - The shingle set is hashed into a 128-bit MinHash signature vector.
  - The vector is queried against the active cache (`Redis DB 5`) using Jaccard Similarity:
    $$J(A, B) = \frac{|A \cap B|}{|A \cup B|}$$
  - *If Jaccard similarity exceeds $0.85$, the incoming article is flagged as duplicate, linked to the parenting canonical article, and dropped from processing.*
- **Clean Registry**: Prevents re-analyzing the same headline published under other titles (e.g. *"RBI holds repo rates flat"* vs *"Reserve Bank keeping rates steady at 6.5%"*).
