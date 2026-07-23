import re
from typing import List, Set
from core.services.news.models import NormalizedArticle

class ArticleNormalizer:
    """
    Cleanses, normalizes, and filters duplicate incoming articles.
    """
    def sanitize(self, art: NormalizedArticle) -> NormalizedArticle:
        # Clean headline and body text (remove extra spaces and bad HTML/markdown signs)
        clean_headline = re.sub(r"\s+", " ", art.headline).strip()
        clean_body = re.sub(r"\s+", " ", art.body).strip()
        
        art.headline = clean_headline
        art.body = clean_body
        art.language = art.language.lower()
        if not art.language:
             art.language = "en"
             
        return art

    def compute_jaccard(self, title1: str, title2: str) -> float:
        """
        Computes Jaccard word set intersection ratio to identify duplicates.
        """
        w1 = set(title1.lower().split())
        w2 = set(title2.lower().split())
        
        if not w1 and not w2:
            return 1.0
            
        return len(w1.intersection(w2)) / len(w1.union(w2))

    def deduplicate(self, new_article: NormalizedArticle, existing_articles: List[NormalizedArticle], threshold: float = 0.75) -> bool:
        """
        Returns True if the article is a duplicate of any existing articles based on Jaccard distance of the headlines.
        """
        for ext in existing_articles:
            similarity = self.compute_jaccard(new_article.headline, ext.headline)
            if similarity >= threshold:
                return True
        return False

# Global normalizer
article_normalizer = ArticleNormalizer()
