import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime
from core.services.news.models import NormalizedArticle, MarketEvent, EventStatus, EventType
from core.services.news.extraction import entity_extraction_engine
from core.services.news.sentiment import sentiment_analysis_engine
from core.services.news.impact import impact_estimation_engine

class EventClusteringEngine:
    """
    Coalesces separate incoming articles into singular, evolving MarketEvents
    enriched with aggregated sentiments and timelines.
    """
    def __init__(self):
        self._active_events: Dict[str, MarketEvent] = {}

    def process_article(self, art: NormalizedArticle) -> MarketEvent:
        # 1. Extract entities & map instruments/sectors
        symbols, sectors, indices = entity_extraction_engine.extract_entities(art.headline, art.body)
        
        # 2. Check if this matches any active events in self._active_events
        matched_event: Optional[MarketEvent] = None
        for evt in self._active_events.values():
            # If they share companies/symbols and have a title similarity of >= 0.5 Jaccard
            from core.services.news.normalizer import article_normalizer
            title_sim = article_normalizer.compute_jaccard(art.headline, evt.title)
            
            # Match condition: title similarity or exact overlap in symbols + indices
            overlap_symbols = set(symbols).intersection(set(evt.related_instruments))
            if title_sim >= 0.40 or len(overlap_symbols) > 0:
                matched_event = evt
                break

        # 3. Handle matches
        if matched_event:
            # Append article
            matched_event.linked_articles.append(art)
            matched_event.status = EventStatus.DEVELOPING
            
            # Update timeline points
            matched_event.timeline.append({
                "time": art.publication_time,
                "headline": art.headline,
                "publisher": art.publisher
            })
            
            # Recalculate aggregate sentiment
            sents = []
            for a in matched_event.linked_articles:
                m_syms, m_secs, _ = entity_extraction_engine.extract_entities(a.headline, a.body)
                metric = sentiment_analysis_engine.analyze_sentiment(a.headline, a.body, m_syms, m_secs)
                sents.append(metric.overall_sentiment)
            
            avg_sent = sum(sents) / len(sents)
            matched_event.sentiment_evolution.append({
                "time": art.publication_time,
                "sentiment": avg_sent
            })
            
            # Re-estimate overall impact metrics over updated article set
            matched_event.related_companies = list(set(matched_event.related_companies + symbols))
            matched_event.related_sectors = list(set(matched_event.related_sectors + sectors))
            matched_event.related_instruments = list(set(matched_event.related_instruments + symbols))
            
            return matched_event
            
        else:
            # Create a brand new MarketEvent
            evt_id = f"evt_{uuid.uuid4().hex[:8]}"
            sent_metric = sentiment_analysis_engine.analyze_sentiment(art.headline, art.body, symbols, sectors)
            impact_metric = impact_estimation_engine.estimate_impact(art.headline, symbols, sectors)
            
            # EventType categorization by headline keywords
            evt_type = EventType.MARKET_WIDE
            text_l = art.headline.lower()
            if "earnings" in text_l or "profit" in text_l:
                evt_type = EventType.EARNINGS
            elif "dividends" in text_l:
                evt_type = EventType.DIVIDENDS
            elif "repo rate" in text_l or "rates" in text_l or "inflation" in text_l:
                evt_type = EventType.MACROECONOMIC
            elif "announcement" in text_l or "regulator" in text_l:
                evt_type = EventType.REGULATORY_EVENTS
                
            new_evt = MarketEvent(
                event_id=evt_id,
                event_type=evt_type,
                title=art.headline,
                summary=art.body[:150] + "...",
                status=EventStatus.BREAKING,
                timeline=[{
                    "time": art.publication_time,
                    "headline": art.headline,
                    "publisher": art.publisher
                }],
                linked_articles=[art],
                related_companies=symbols,
                related_sectors=sectors,
                related_instruments=symbols,
                sentiment_evolution=[{
                    "time": art.publication_time,
                    "sentiment": sent_metric.overall_sentiment
                }],
                impact_assessment=impact_metric,
                confidence=0.90,
                evidence_sources=[art.publisher]
            )
            
            self._active_events[evt_id] = new_evt
            return new_evt

    def get_events(self, status: Optional[EventStatus] = None) -> List[MarketEvent]:
        events = list(self._active_events.values())
        if status:
            events = [e for e in events if e.status == status]
        return events

# Global clustering engine instance
event_clustering_engine = EventClusteringEngine()
