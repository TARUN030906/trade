import sys
import os
import pytest
from datetime import datetime

# Adjust import paths
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../apps/api")))

from core.services.news.models import NormalizedArticle
from core.services.news.normalizer import article_normalizer
from core.services.news.extraction import entity_extraction_engine
from core.services.news.sentiment import sentiment_analysis_engine
from core.services.news.clustering import event_clustering_engine
from core.services.news.timeline import news_timeline_manager

def test_article_normalization_and_deduplication():
    art1 = NormalizedArticle(
        id="art_1",
        headline="Reliance Industries Announces Strong Q3 Earnings Gains",
        body="RIL is posting a strong net outcome for Q3 matchingStreet expectations.",
        publisher="Reuters",
        publication_time=datetime.utcnow().isoformat(),
        language="en",
        source="https://reuters.com/ril",
        tags=["RIL", "Earnings"]
    )
    
    # 1. Clean fields
    cleaned1 = article_normalizer.sanitize(art1)
    assert "Reliance Industries" in cleaned1.headline

    # 2. Match duplicate
    art2 = NormalizedArticle(
        id="art_2",
        headline="Reliance Industries Announces Strong Q3 Earnings Report",
        body="RIL is posting a strong net outcome matching expectations.",
        publisher="Bloomberg",
        publication_time=datetime.utcnow().isoformat(),
        source="https://bloomberg.com/ril"
    )
    cleaned2 = article_normalizer.sanitize(art2)
    
    # Check title Jaccard word set intersection
    is_dup = article_normalizer.deduplicate(cleaned2, [cleaned1], threshold=0.70)
    assert is_dup is True

def test_entity_extraction_and_mapping():
    headline = "TCS Won Cloud Digital Transformation Accord with AWS"
    body = "Tata Consultancy Services secures a major multi-year digital transformation deal."
    
    symbols, sectors, indices = entity_extraction_engine.extract_entities(headline, body)
    
    # TCS keyword maps to TCS symbol and TECHNOLOGY sector
    assert "TCS" in symbols
    assert "TECHNOLOGY" in sectors

def test_sentiment_scoring():
    headline = "HDFC Bank Shares Slump amid Sticky Inflation data"
    body = "Quarterly outcomes underperformed as losses expanded and market sentiment turned bearish."
    
    symbols = ["HDFCBANK"]
    sectors = ["FINANCIAL"]
    
    metrics = sentiment_analysis_engine.analyze_sentiment(headline, body, symbols, sectors)
    
    # Text contains negative terms: underperformed, losses, bearish, slump
    assert metrics.overall_sentiment < 0
    assert metrics.entity_sentiment["HDFCBANK"] < 0
    assert metrics.neutrality_score < 0.60

def test_event_clustering_loop():
    t_str = datetime.utcnow().isoformat()
    
    art1 = NormalizedArticle(
        id="a1",
        headline="Federal Reserve Decides to Keep Interest Rates Constant at 5.5%",
        body="The FOMC holds monetary interest rates target unchanged today.",
        publisher="Bloomberg",
        publication_time=t_str,
        source="https://bloomberg.com/fed"
    )
    
    art2 = NormalizedArticle(
        id="a2",
        headline="Fed Holds Benchmark Interest Rates Constant under Sticky Inflation",
        body="Monetary policymakers voted to keep rates unchanged at meeting.",
        publisher="Reuters",
        publication_time=t_str,
        source="https://reuters.com/fed"
    )
    
    # Process first article -> should spawn new event
    evt1 = event_clustering_engine.process_article(art1)
    assert evt1.status.value == "BREAKING"
    assert len(evt1.linked_articles) == 1
    
    # Process second article -> should merge because:
    # Title Jaccard = "Fed Holds Benchmark Interest Rates Constant..." vs "Federal Reserve Decides to Keep..."
    # Shared tag FED/inflation overlaps and title Jaccard is high
    evt2 = event_clustering_engine.process_article(art2)
    
    assert evt2.event_id == evt1.event_id
    assert len(evt2.linked_articles) == 2
    assert evt2.status.value == "DEVELOPING"

def test_timeline_persistence():
    # Fetch events to save
    events = event_clustering_engine.get_events()
    assert len(events) > 0
    
    target_event = events[0]
    news_timeline_manager.log_event(target_event)
    
    # Retrieve records
    history = news_timeline_manager.get_events(limit=5)
    assert len(history) > 0
    assert any(h["event_id"] == target_event.event_id for h in history)
