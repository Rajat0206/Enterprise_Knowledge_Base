"""
Caching utilities and conversation state management.
"""

import re
from typing import List, Dict, Any, Tuple, Optional

from .config import CACHE_ENABLED, OPENAI_API_KEY, SEMANTIC_CACHE_THRESHOLD
from .vector_store import get_query_embedding


class ConversationState:
    """Stores conversation context for multi-turn queries."""
    def __init__(self):
        self.topic = None
        self.filters = {}
        self.entities = {}
        self.last_cited_docs = []
        self.query_history = []
    
    def update(self, question: str, sources: List[str], topic: str = None):
        """Update conversation state."""
        self.query_history.append(question)
        self.last_cited_docs = sources
        if topic:
            self.topic = topic
    
    def get_summary(self) -> str:
        """Get compact state summary."""
        parts = []
        if self.topic:
            parts.append(f"Topic: {self.topic}")
        if self.filters:
            parts.append(f"Filters: {', '.join(f'{k}={v}' for k, v in self.filters.items())}")
        if self.last_cited_docs:
            parts.append(f"Last cited: {', '.join(self.last_cited_docs[:3])}")
        return "; ".join(parts) if parts else ""


# Simple in-memory cache (can be replaced with Redis for production)
_query_cache = {}  # normalized_query -> results
_query_embeddings_cache = {}  # normalized_query -> embedding (for semantic similarity)
_cache_results = {}  # normalized_query -> full response dict
_token_usage_cache = {}  # normalized_query -> token usage stats


def normalize_query(query: str) -> str:
    """Normalize query for caching (lowercase, remove extra spaces)."""
    return re.sub(r'\s+', ' ', query.lower().strip())


def get_cached_results(query: str) -> Optional[List[Dict[str, Any]]]:
    """Get cached retrieval results (exact match)."""
    if not CACHE_ENABLED:
        return None
    normalized = normalize_query(query)
    return _query_cache.get(normalized)


def get_semantically_similar_cache(query: str, similarity_threshold: float = None) -> Optional[Tuple[str, List[Dict[str, Any]]]]:
    """
    Find semantically similar cached query using embeddings.
    Returns (cached_query, cached_results) if similarity > threshold, else None.
    """
    if not CACHE_ENABLED or not OPENAI_API_KEY:
        return None
    
    # Use config threshold if not provided
    if similarity_threshold is None:
        similarity_threshold = SEMANTIC_CACHE_THRESHOLD
    
    normalized = normalize_query(query)
    
    # Only compute embedding if cache has entries (avoid unnecessary API calls)
    if len(_query_embeddings_cache) == 0:
        return None
    
    # Get embedding for current query
    try:
        query_embedding = get_query_embedding(query)
    except Exception:
        return None
    
    # Check against cached query embeddings
    best_match = None
    best_similarity = 0.0
    
    for cached_query, cached_embedding in _query_embeddings_cache.items():
        if cached_query == normalized:
            continue  # Skip exact match (handled by get_cached_results)
        
        # Calculate cosine similarity
        try:
            import numpy as np
            similarity = np.dot(query_embedding, cached_embedding) / (
                np.linalg.norm(query_embedding) * np.linalg.norm(cached_embedding)
            )
            if similarity > best_similarity and similarity >= similarity_threshold:
                best_similarity = similarity
                best_match = cached_query
        except Exception:
            continue
    
    if best_match:
        cached_chunks = _query_cache.get(best_match)
        # Only return cached chunks if they have reasonable relevance
        # Check average relevance of cached chunks
        if cached_chunks:
            avg_relevance = sum(c.get("relevance", 0.0) for c in cached_chunks) / len(cached_chunks) if cached_chunks else 0.0
            # Only use cache if chunks have decent relevance (>0.4)
            if avg_relevance >= 0.4:
                return (best_match, cached_chunks)
    return None


def cache_results(query: str, results: List[Dict[str, Any]], full_response: Optional[Dict[str, Any]] = None, token_usage: Optional[Dict[str, int]] = None):
    """Cache retrieval results with embedding for semantic similarity."""
    if not CACHE_ENABLED:
        return
    normalized = normalize_query(query)
    _query_cache[normalized] = results
    
    # Cache embedding for semantic similarity
    try:
        query_embedding = get_query_embedding(query)
        _query_embeddings_cache[normalized] = query_embedding
    except Exception:
        pass
    
    # Cache full response if provided
    if full_response:
        _cache_results[normalized] = full_response
    
    # Cache token usage if provided
    if token_usage:
        _token_usage_cache[normalized] = token_usage
    
    # Limit cache size
    if len(_query_cache) > 1000:
        # Remove oldest entries (simple FIFO)
        oldest_key = next(iter(_query_cache))
        del _query_cache[oldest_key]
        _query_embeddings_cache.pop(oldest_key, None)
        _cache_results.pop(oldest_key, None)
        _token_usage_cache.pop(oldest_key, None)


def clear_cache():
    """Clear all caches."""
    global _query_cache, _query_embeddings_cache, _cache_results, _token_usage_cache
    _query_cache.clear()
    _query_embeddings_cache.clear()
    _cache_results.clear()
    _token_usage_cache.clear()


def get_cache_stats() -> Dict[str, Any]:
    """Get cache statistics."""
    return {
        "query_cache_size": len(_query_cache),
        "embedding_cache_size": len(_query_embeddings_cache),
        "response_cache_size": len(_cache_results),
        "token_cache_size": len(_token_usage_cache),
    }


def get_cached_response(normalized_query: str) -> Optional[Dict[str, Any]]:
    """Get cached full response if available."""
    return _cache_results.get(normalized_query)
