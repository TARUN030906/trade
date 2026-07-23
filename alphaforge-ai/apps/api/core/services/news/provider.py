import abc
import uuid
import random
from typing import List, Dict, Any
from datetime import datetime
from core.services.news.models import NormalizedArticle

class NewsProvider(abc.ABC):
    """
    Standard interface representing news publisher feeds (e.g. Reuters, Bloomberg, economic times).
    """
    @property
    @abc.abstractmethod
    def name(self) -> str:
        pass

    @abc.abstractmethod
    async def fetch_articles(self) -> List[NormalizedArticle]:
        pass

class MockNewsProvider(NewsProvider):
    """
    Generates high-velocity simulated Indian and global financial news articles.
    """
    @property
    def name(self) -> str:
        return "MockNewsFeed"

    async def fetch_articles(self) -> List[NormalizedArticle]:
        mock_templates = [
            {
                "headline": "RBI Keeps Repo Rate Unchanged at 6.5% amid Inflation target",
                "body": "The Monetary Policy Committee of the Reserve Bank of India has decided to keep the repo rate unchanged at 6.50% pointing to sticky inflation targets.",
                "publisher": "Economic Times",
                "author": "Ramesh Kumar",
                "source": "https://economictimes.indiatimes.com/rbi-repo-rate",
                "tags": ["RBI", "Repo Rate", "Inflation", "Economy"],
                "entities": {"COMPANIES": [], "ECONOMIC_INDICATORS": ["Repo Rate", "Inflation"], "COUNTRIES": ["India"]}
            },
            {
                "headline": "Reliance Industries Q3 Earnings Exceed Street Estimates",
                "body": "Reliance Industries announced retail and energy divisions drove a strong quarterly profit increase, beating expectations by 8.5%.",
                "publisher": "Reuters",
                "author": "Sarah Jenkins",
                "source": "https://reuters.com/reliance-q3-earnings",
                "tags": ["RIL", "Earnings", "Markets"],
                "entities": {"COMPANIES": ["Reliance Industries", "RIL"], "ECONOMIC_INDICATORS": ["Earnings"], "COUNTRIES": ["India"]}
            },
            {
                "headline": "TCS Secures Large European cloud Transformation Deal",
                "body": "Tata Consultancy Services won a major enterprise deal to transition European systems to modern hybrid cloud environments under AWS.",
                "publisher": "Bloomberg",
                "author": "Alan Vance",
                "source": "https://bloomberg.com/tcs-cloud-deal",
                "tags": ["TCS", "Cloud", "Business"],
                "entities": {"COMPANIES": ["TCS", "Tata Consultancy Services"], "ECONOMIC_INDICATORS": [], "COUNTRIES": ["Europe", "India"]}
            },
            {
                "headline": "Nifty Hits Record Highs as FII Inflows Expand",
                "body": "Domestic indices hit historic highs today as foreign institutional investors poured capital into banking and technology segments.",
                "publisher": "Moneycontrol",
                "author": "Priya Sharma",
                "source": "https://moneycontrol.com/nifty-highs-fii",
                "tags": ["Nifty", "Sensex", "FII", "Inflows"],
                "entities": {"INDICES": ["Nifty", "Sensex"], "ECONOMIC_INDICATORS": ["FII Inflows"], "COUNTRIES": ["India"]}
            }
        ]

        # Return a randomly generated selection of articles
        selected = random.choice(mock_templates)
        art_id = f"art_{uuid.uuid4().hex[:8]}"
        
        return [
            NormalizedArticle(
                id=art_id,
                headline=selected["headline"],
                body=selected["body"],
                author=selected["author"],
                publisher=selected["publisher"],
                publication_time=datetime.utcnow().isoformat(),
                language="en",
                source=selected["source"],
                tags=selected["tags"],
                entities=selected["entities"]
            )
        ]

class ProviderAdapterManager:
    """
    Manages collection adapters for various financial news pipelines.
    """
    def __init__(self):
        self._providers: Dict[str, NewsProvider] = {}
        # Prepopulate with mock provider
        self.register_provider(MockNewsProvider())

    def register_provider(self, provider: NewsProvider):
        self._providers[provider.name] = provider

    def get_providers(self) -> List[NewsProvider]:
        return list(self._providers.values())

# Global manager instance
provider_manager = ProviderAdapterManager()
