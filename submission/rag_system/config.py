"""
Configuration constants for the RAG system.
"""

import os

# OpenAI API
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")

# Chunking configuration
CHUNK_SIZE = 2000  # characters (roughly 500 tokens)
CHUNK_OVERLAP = 200  # characters (roughly 50 tokens)

# Retrieval configuration
TOP_K_RETRIEVE = 12
TOP_K_RETRIEVE_SYNTHESIS = 20  # For synthesis questions
TOP_K_RETRIEVE_CANDIDATES = 40  # Candidates for reranking
MIN_RELEVANCE_SCORE = 0.35  # Below this, treat as unanswerable

# Model configuration
EMBEDDING_MODEL = "text-embedding-3-small"
CHAT_MODEL = "gpt-4o"
ROUTER_MODEL = "gpt-4o-mini"  # Small model for routing, verification

# Vector database configuration
COLLECTION_NAME = "novatech_kb"
VECTOR_DB_DIR_NAME = ".chroma_rag"

# Embedding batching
EMBED_BATCH_SIZE = 100  # OpenAI allows max 300k tokens per request

# Token budgeting
MAX_CHUNKS = 12  # Cap context chunks (increased for better accuracy)
MAX_CHUNK_TOKENS = 500  # Max tokens per chunk (~2000 chars, increased for better accuracy)
MIN_CONFIDENCE_FOR_ANSWER = 0.4  # Below this, say "not found"

# Caching
CACHE_ENABLED = True
SEMANTIC_CACHE_THRESHOLD = 0.90  # Similarity threshold for semantic cache (increased for accuracy)

# Source filtering
MIN_SOURCE_RELEVANCE = 0.15  # Minimum relevance to keep source (lowered to be less aggressive)
MAX_SOURCES_FOR_SINGLE_EXPECTED = 4  # Max sources when expected is 1 (increased for better recall)
