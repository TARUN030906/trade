import hashlib
from typing import List, Dict, Any

class EmbeddingManager:
    """Manages embedding generation (128-dimensional mock/real layout) and index query vector caching."""
    
    _cache: Dict[str, List[float]] = {}

    @classmethod
    def get_embedding(cls, text: str) -> List[float]:
        # Clean text
        text_key = text.strip().lower()
        if text_key in cls._cache:
            return cls._cache[text_key]
            
        # Generate stable mock 128-dimensional vector using hash values
        h = hashlib.sha256(text_key.encode("utf-8")).digest()
        vector = []
        for i in range(128):
            # Derive float index based on byte residues
            byte_idx = i % len(h)
            val = (h[byte_idx] / 255.0) - 0.5  # bound between -0.5 and +0.5
            # Scale slightly based on position index to look organic
            val = val * (1.0 + (i / 128.0))
            vector.append(round(val, 6))
            
        cls._cache[text_key] = vector
        return vector

    @classmethod
    def clear_cache(cls):
        cls._cache.clear()

    @classmethod
    def similarity(cls, vec_a: List[float], vec_b: List[float]) -> float:
        """Compute helper cosine similarity score between vectors."""
        if len(vec_a) != len(vec_b) or not vec_a:
            return 0.0
            
        dot_product = sum(a * b for a, b in zip(vec_a, vec_b))
        norm_a = sum(a * a for a in vec_a) ** 0.5
        norm_b = sum(b * b for b in vec_b) ** 0.5
        
        if norm_a == 0.0 or norm_b == 0.0:
            return 0.0
            
        return round(dot_product / (norm_a * norm_b), 6)
