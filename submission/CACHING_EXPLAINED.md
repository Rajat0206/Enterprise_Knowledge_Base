# Caching Implementation Explained

1. **Cost Reduction**: Avoids redundant API calls to OpenAI (embeddings + LLM)
2. **Latency Reduction**: Instant responses for cached queries
3. **Consistency**: Same query returns same answer
4. **Efficiency**: Reuses expensive computations (embeddings, retrieval, generation)

---

## 📦 What Gets Cached?

### 1. **Query Cache** (`_query_cache`)
- **What**: Retrieval results (chunks) for each query
- **Key**: Normalized query string
- **Value**: List of document chunks with metadata

### 2. **Embedding Cache** (`_query_embeddings_cache`)
- **What**: Query embeddings for semantic similarity matching
- **Key**: Normalized query string
- **Value**: Embedding vector (1536 dimensions for `text-embedding-3-small`)

### 3. **Response Cache** (`_cache_results`)
- **What**: Complete response (answer + sources + metadata)
- **Key**: Normalized query string
- **Value**: Full response dictionary

### 4. **Token Usage Cache** (`_token_usage_cache`)
- **What**: Token usage statistics per query
- **Key**: Normalized query string
- **Value**: `{"prompt_tokens": X, "completion_tokens": Y, "total_tokens": Z}`

---

## 🔄 How It Works

### Step 1: Query Normalization
```python
def normalize_query(query: str) -> str:
    """Normalize query for caching (lowercase, remove extra spaces)."""
    return re.sub(r'\s+', ' ', query.lower().strip())
```

**Example**:
- Input: `"What is the password length?"`
- Normalized: `"what is the password length?"`
- Also handles: `"What  is   the password length?  "` → same normalized form

### Step 2: Cache Lookup (Two Levels)

#### Level 1: **Exact Match Cache**
```python
cached_chunks = get_cached_results(question)
if cached_chunks:
    chunks = cached_chunks
    cache_hit_type = "exact"
```

**What happens**:
- Checks if normalized query exists in `_query_cache`
- If found → returns cached chunks immediately
- **Benefit**: Zero API calls, instant response

#### Level 2: **Semantic Similarity Cache**
```python
similar_cache = get_semantically_similar_cache(question)
if similar_cache:
    cached_query, cached_chunks = similar_cache
    chunks = cached_chunks
    cache_hit_type = f"semantic (similar to: '{cached_query[:50]}...')"
```

**What happens**:
1. Computes embedding for current query (if cache has entries)
2. Compares with all cached query embeddings using cosine similarity
3. If similarity ≥ threshold (0.90), returns cached chunks
4. Validates cached chunks have reasonable relevance (>0.4)

**Example**:
- Cached: `"what is the minimum password length?"`
- New query: `"what's the required password length?"`
- Similarity: 0.92 → **Cache hit!** ✅

### Step 3: Cache Miss → Fresh Retrieval
```python
if not cached_chunks and not similar_cache:
    chunks = search_collection(self.collection, question, top_k=TOP_K_RETRIEVE)
    cache_results(question, chunks)  # Cache for next time
```

**What happens**:
- Performs vector search in ChromaDB
- Retrieves top K chunks
- **Caches results** for future use

### Step 4: Full Response Caching
```python
# After generating answer
cached_response = get_cached_response(normalized)
if cached_response and cache_hit_type:
    return cached_response  # Return complete cached response
```

**What happens**:
- If full response is cached AND we have cache hit → return immediately
- **Benefit**: Skips LLM generation entirely (biggest cost savings!)

---

## 🧮 Semantic Similarity Calculation

```python
# Cosine similarity between query embeddings
similarity = np.dot(query_embedding, cached_embedding) / (
    np.linalg.norm(query_embedding) * np.linalg.norm(cached_embedding)
)
```

**Threshold**: `SEMANTIC_CACHE_THRESHOLD = 0.90` (configurable)

**Why 0.90?**
- High threshold ensures cached results are truly similar
- Prevents returning irrelevant cached results
- Balances cache hit rate vs. accuracy

---

## 💾 Cache Storage

### Current Implementation: **In-Memory**
```python
_query_cache = {}  # Python dictionary
_query_embeddings_cache = {}  # Python dictionary
_cache_results = {}  # Python dictionary
_token_usage_cache = {}  # Python dictionary
```

**Pros**:
- ✅ Fast (no I/O)
- ✅ Simple (no dependencies)
- ✅ Works for single-process applications

**Cons**:
- ❌ Lost on restart
- ❌ Not shared across processes
- ❌ Limited by memory

**Future**: Can be replaced with Redis for production

---

## 🗑️ Cache Management

### Cache Size Limit
```python
if len(_query_cache) > 1000:
    # Remove oldest entries (simple FIFO)
    oldest_key = next(iter(_query_cache))
    del _query_cache[oldest_key]
    # ... remove from all caches
```

**Strategy**: FIFO (First In, First Out)
- Keeps cache size manageable
- Prevents memory issues
- Simple and effective

### Cache Clearing
```python
def clear_cache():
    """Clear all caches."""
    _query_cache.clear()
    _query_embeddings_cache.clear()
    _cache_results.clear()
    _token_usage_cache.clear()
```

**Use cases**:
- Testing
- Debugging
- After knowledge base updates
- Memory management

---

## 📊 Cache Statistics

```python
def get_cache_stats() -> Dict[str, Any]:
    return {
        "query_cache_size": len(_query_cache),
        "embedding_cache_size": len(_query_embeddings_cache),
        "response_cache_size": len(_cache_results),
        "token_cache_size": len(_token_usage_cache),
    }
```

**Available in Streamlit UI** for monitoring!

---

## 🎯 Cache Flow Diagram

```
User Query
    ↓
Normalize Query
    ↓
┌─────────────────────────────────────┐
│ Check Exact Match Cache             │
│ - Normalized query in _query_cache? │
└─────────────────────────────────────┘
    ↓ (miss)
┌─────────────────────────────────────┐
│ Check Semantic Similarity Cache     │
│ - Compute query embedding           │
│ - Compare with cached embeddings    │
│ - Similarity ≥ 0.90?                │
└─────────────────────────────────────┘
    ↓ (miss)
┌─────────────────────────────────────┐
│ Fresh Retrieval                     │
│ - Vector search in ChromaDB         │
│ - Get top K chunks                  │
│ - Cache results                     │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ Check Full Response Cache            │
│ - Full response cached?              │
│ - Return immediately if yes          │
└─────────────────────────────────────┘
    ↓ (miss)
┌─────────────────────────────────────┐
│ Generate Answer                      │
│ - Call LLM                          │
│ - Cache full response               │
└─────────────────────────────────────┘
    ↓
Return Response
```

---

## 💰 Cost Savings Example

### Without Caching:
- Query 1: `"What is the password length?"`
  - Embedding API call: $0.00002
  - LLM API call: $0.001
  - **Total**: $0.00102

- Query 2: `"what is the password length?"` (same question, different casing)
  - Embedding API call: $0.00002
  - LLM API call: $0.001
  - **Total**: $0.00102

**Total**: $0.00204

### With Caching:
- Query 1: `"What is the password length?"`
  - Embedding API call: $0.00002
  - LLM API call: $0.001
  - Cache results
  - **Total**: $0.00102

- Query 2: `"what is the password length?"` (exact match cache hit)
  - No API calls!
  - **Total**: $0.00

**Total**: $0.00102 (**50% savings!**)

### With Semantic Caching:
- Query 1: `"What is the password length?"`
  - Cache results

- Query 2: `"what's the required password length?"` (semantic similarity: 0.92)
  - Embedding API call: $0.00002 (to check similarity)
  - No LLM call (uses cached chunks)
  - **Total**: $0.00002

**Total**: $0.00104 (**49% savings!**)

---

## ⚙️ Configuration

```python
# config.py
CACHE_ENABLED = True
SEMANTIC_CACHE_THRESHOLD = 0.90  # High threshold for accuracy
```

**Can be disabled** for testing or debugging:
```python
CACHE_ENABLED = False
```

---

## 🔍 Cache Hit Types

The response includes `cache_hit` field:

1. **`"exact"`**: Exact query match
2. **`"semantic (similar to: '...')"`**: Semantic similarity match
3. **`None`**: Cache miss (fresh retrieval)

**Example Response**:
```json
{
  "answer": "12 characters minimum.",
  "sources": ["it/account-access/password_requirements.md"],
  "cache_hit": "exact",
  "token_usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
}
```

---

## ✅ Benefits Summary

| Benefit | Impact |
|---------|--------|
| **Cost Reduction** | 50-90% fewer API calls for repeated/similar queries |
| **Latency Reduction** | Instant responses for cached queries (<1ms vs. 500-2000ms) |
| **Consistency** | Same query always returns same answer |
| **Scalability** | Handles high query volumes efficiently |
| **Accuracy** | Semantic cache validates relevance (>0.4) before use |

---

## 🚀 Future Enhancements

1. **Redis Backend**: Persistent, shared cache across processes
2. **TTL (Time To Live)**: Auto-expire old cache entries
3. **Cache Warming**: Pre-cache common queries
4. **Cache Analytics**: Track hit rates, cost savings
5. **Distributed Caching**: Share cache across multiple instances

---

## 📝 Summary

**Yes, we are implementing caching!** It's a **multi-level caching system** that:

1. ✅ Caches retrieval results (chunks)
2. ✅ Caches query embeddings for semantic matching
3. ✅ Caches full responses (answer + sources)
4. ✅ Uses exact match AND semantic similarity
5. ✅ Validates cached results for quality
6. ✅ Manages cache size (FIFO eviction)
7. ✅ Provides cache statistics and clearing

**Result**: Faster, cheaper, more efficient RAG system! 🎉
