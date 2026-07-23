# Financial News Intelligence Engine — Event Clustering & Timelines

> Semantic vector clustering models, canonical event structures, and chronological timeline builders.

---

## 1. Vector Clustering Pipeline

To avoid duplicate notifications from different publishers reporting the same story, the engine matches incoming normalized articles against active **Canonical Market Events** within a rolling 24-hour window.

```
       New Article Vector (SBERT)
                   │
                   ▼
     ┌───────────────────────────┐
     │   Event Similarity Match  │
     └─────────────┬─────────────┘
                   ├─► Cosine Sim >= 0.80 ──► Link as follow-up to active Event
                   └─► Cosine Sim < 0.80 ───► Spawn new Canonical Event
```

### Mathematical Clustering Formulation
1. **Embedding generation**: Standardized article texts (Headline + Summary) are processed by an encoder (e.g. `Sentence-BERT` or a lightweight `MiniLM` model) to yield a dense semantic vector:
   $$\vec{v}_{article} = \text{Embed}(Headline + Summary)$$
2. **Similarity Scoring**: The cosine similarity between the new article's vector and the centroid vectors of active events is calculated:
   $$\text{Similarity}(\vec{a}, \vec{b}) = \frac{\vec{a} \cdot \vec{b}}{\|\vec{a}\| \|\vec{b}\|}$$
3. **Cluster Assignment**:
   - If $\text{Similarity} \ge 0.80$, the article is grouped under the matching Canonical Event (e.g. *“RBI Repo Rate Unchanged”*), and the event's summary and timeline are updated.
   - If $\text{Similarity} < 0.80$, a new **Canonical Event** is initialized.

---

## 2. Canonical Event Schema

A Canonical Event acts as a single point of intelligence that groups multiple related articles:

```json
{
  "event_id": "evt_rbi_policy_2026_07_18",
  "canonical_title": "RBI Monetary Policy Review - July 2026",
  "first_detected": "2026-07-18T10:30:00Z",
  "last_updated": "2026-07-18T12:45:00Z",
  "importance": "CRITICAL",
  "linked_articles": [
    { "id": "art_reuters_123", "publisher": "Reuters", "title": "RBI keeps repo rate flat at 6.5%" },
    { "id": "art_bloomberg_456", "publisher": "Bloomberg", "title": "India maintains hawkish policy stance" }
  ],
  "event_summary": "The Reserve Bank of India kept interest rates flat at 6.50% pointing to inflation concerns, but signaled growth remains robust.",
  "status": "DEVELOPING"
}
```

---

## 3. Dynamic Chronological Event Timelines

As developing stories unfold, the engine builds a timeline linking news events to market price reactions, providing historical context for similar future moves.

```
   10:30 Economic Release ──► 10:31 Price Action ───► 11:15 Analyst Commentary
   - RBI keeps rate flat      - NIFTY Drops -0.4%     - Finance min statement
   - Hawkish commentary       - Bank sector declines  - Market stabilizes
```

This structural clustering output gives the Decision Support Engine a clean, noise-free feed of market-moving events rather than a flooded list of duplicate headlines.
