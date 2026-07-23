from typing import List, Dict, Any, Optional
import numpy as np

class NewsIntelligenceEngine:
    """
    Sub-engine responsible for parsing corporate announcements, breaking news,
    regulatory filing disclosures, management changes, and sentiment vectors.
    """
    
    @staticmethod
    def process_news_feed(articles: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Groups articles into topics, scores headline sentiments, and aggregates vectors.
        """
        scored_sentiments = []
        breaking_news = []
        announcements = []
        mergers_acquisitions = []
        regulatory_changes = []
        
        for art in articles:
            headline = art.get("headline", "")
            content = art.get("content", "")
            category = art.get("category", "breaking").lower()
            
            # Simple sentiment proxy scoring using financial vocabulary
            positive_words = ["bullish", "growth", "upgrade", "beat", "dividend", "acquisition", "merger", "profit", "surpassed"]
            negative_words = ["bearish", "decline", "miss", "loss", "layoff", "fine", "investigation", "lawsuit", "downgrade"]
            
            combined_text = (headline + " " + content).lower()
            pos_count = sum(1 for w in positive_words if w in combined_text)
            neg_count = sum(1 for w in negative_words if w in combined_text)
            
            sentiment_score = 0.0
            if (pos_count + neg_count) > 0:
                sentiment_score = (pos_count - neg_count) / (pos_count + neg_count)
            
            scored_sentiments.append(sentiment_score)
            
            packaged_article = {
                "headline": headline,
                "sentiment": sentiment_score,
                "timestamp": art.get("timestamp", ""),
                "source": art.get("source", "AlphaForge Intel")
            }
            
            if "merger" in category or "acquisition" in category:
                mergers_acquisitions.append(packaged_article)
            elif "regulatory" in category or "sec" in category:
                regulatory_changes.append(packaged_article)
            elif "announce" in category or "corporate" in category:
                announcements.append(packaged_article)
            else:
                breaking_news.append(packaged_article)

        mean_sentiment = float(np.mean(scored_sentiments)) if scored_sentiments else 0.0
        
        return {
            "aggregated_sentiment_score": mean_sentiment,
            "categories": {
                "breaking_news": breaking_news,
                "corporate_announcements": announcements,
                "mergers_and_acquisitions": mergers_acquisitions,
                "regulatory_changes": regulatory_changes
            },
            "evidence_references": [art["headline"] for art in articles[:5]]
        }
