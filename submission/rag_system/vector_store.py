"""
Vector store operations using ChromaDB.
"""

from pathlib import Path
from typing import List, Dict, Any

from .config import (
    OPENAI_API_KEY,
    EMBEDDING_MODEL,
    COLLECTION_NAME,
    VECTOR_DB_DIR_NAME,
    EMBED_BATCH_SIZE,
)


def get_vector_store(kb_path: Path):
    """Create or get ChromaDB persistent client and collection with OpenAI embeddings."""
    import chromadb
    from chromadb.config import Settings
    from chromadb.utils import embedding_functions

    if not OPENAI_API_KEY:
        raise ValueError(
            "OPENAI_API_KEY environment variable is required. "
            "Set it with: export OPENAI_API_KEY=your-key"
        )

    vector_path = kb_path.resolve() / VECTOR_DB_DIR_NAME
    vector_path.mkdir(parents=True, exist_ok=True)

    client = chromadb.PersistentClient(
        path=str(vector_path),
        settings=Settings(anonymized_telemetry=False),
    )
    ef = embedding_functions.OpenAIEmbeddingFunction(
        api_key=OPENAI_API_KEY,
        model_name=EMBEDDING_MODEL,
    )
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=ef,
        metadata={"hnsw:space": "cosine"},
    )
    return collection


def add_chunks_to_collection(collection, chunks: List[Dict[str, Any]]) -> None:
    """Add chunks to ChromaDB in batches to stay under OpenAI token limit (300k/request)."""
    if not chunks:
        return
    for start in range(0, len(chunks), EMBED_BATCH_SIZE):
        batch = chunks[start : start + EMBED_BATCH_SIZE]
        ids = [c["chunk_id"] for c in batch]
        documents = [c["text"] for c in batch]
        metadatas = [
            {
                "source_path": c["source_path"],
                "category": c.get("category", "unknown"),
                "doc_type": c.get("doc_type", "unknown"),
                "section_path": c.get("section_path", ""),
                "product_name": c.get("product_name", ""),
                "effective_date": c.get("effective_date", ""),
                "last_updated": c.get("last_updated", ""),
                "jurisdiction": c.get("jurisdiction", ""),
                "audience": c.get("audience", ""),
                "subcategory": c.get("subcategory", ""),
            }
            for c in batch
        ]
        collection.add(ids=ids, documents=documents, metadatas=metadatas)


def get_query_embedding(query: str) -> List[float]:
    """Get embedding for a query string using OpenAI (same model as index)."""
    from openai import OpenAI
    client = OpenAI(api_key=OPENAI_API_KEY)
    resp = client.embeddings.create(model=EMBEDDING_MODEL, input=query)
    return resp.data[0].embedding


def chunks_from_results(results, include_relevance: bool = True) -> List[Dict[str, Any]]:
    """Build chunk list from Chroma query results."""
    out = []
    if not results or not results["documents"] or not results["documents"][0]:
        return out
    for i, doc in enumerate(results["documents"][0]):
        meta = results["metadatas"][0][i] if results["metadatas"] else {}
        dist = results["distances"][0][i] if results["distances"] else 1.0
        relevance = max(0, 1 - (dist / 2.0)) if include_relevance else 0.8
        out.append({
            "text": doc,
            "source_path": meta.get("source_path", ""),
            "distance": dist,
            "relevance": relevance,
            "category": meta.get("category", "unknown"),
            "doc_type": meta.get("doc_type", "unknown"),
            "section_path": meta.get("section_path", ""),
            "product_name": meta.get("product_name", ""),
            "effective_date": meta.get("effective_date", ""),
            "last_updated": meta.get("last_updated", ""),
            "jurisdiction": meta.get("jurisdiction", ""),
            "audience": meta.get("audience", ""),
            "subcategory": meta.get("subcategory", ""),
        })
    return out
