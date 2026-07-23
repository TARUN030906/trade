import asyncio
import logging
from core.services.news.provider import provider_manager
from core.services.news.normalizer import article_normalizer
from core.services.news.clustering import event_clustering_engine
from core.services.news.timeline import news_timeline_manager

logger = logging.getLogger(__name__)

class NewsPipeline:
    """
    Continually harvests feed publications, filters duplicates, extracts target entities,
    groups into evolving MarketEvents, and streams updates.
    """
    def __init__(self):
        self._running = False
        self._task = None

    def start(self):
        if not self._running:
            self._running = True
            self._task = asyncio.create_task(self._loop())
            logger.info("News Intelligence Pipeline loop started.")

    def stop(self):
        self._running = False
        if self._task:
            self._task.cancel()

    async def _loop(self):
        while self._running:
            try:
                providers = provider_manager.get_providers()
                for prov in providers:
                    articles = await prov.fetch_articles()
                    for art in articles:
                        # 1. Sanitize text fields
                        cleaned = article_normalizer.sanitize(art)
                        
                        # 2. Match duplicate criteria
                        # For simplicity, we query existing list of recent articles from events
                        existing_articles = []
                        for dev_evt in event_clustering_engine.get_events():
                            existing_articles.extend(dev_evt.linked_articles)
                            
                        is_duplicate = article_normalizer.deduplicate(cleaned, existing_articles)
                        if is_duplicate:
                            continue
                            
                        # 3. Cluster and update MarketEvent status
                        event = event_clustering_engine.process_article(cleaned)
                        
                        # 4. Save updates and broadcast to subscribers
                        news_timeline_manager.log_event(event)
                        
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in news pipeline loop: {e}")
                
            await asyncio.sleep(5.0)

# Global pipeline instance
news_pipeline = NewsPipeline()
