# NovaTech KB RAG Submission

RAG system for the Enterprise Knowledge Base Q&A evaluation. Implements the interface required by `evaluation/evaluate.py`.

## Interface

- **`RAGSystem(knowledge_base_path: str)`** — Initialize with path to the NovaTech KB (directory containing `hr/`, `it/`, `products/`, etc.).
- **`query(question: str) -> dict`** — Returns `{"answer": str, "sources": list[str], "confidence": float}`.

## Requirements

- Python 3.9+
- `openai`, `chromadb` (see `requirements.txt`)
- **`OPENAI_API_KEY`** environment variable (for embeddings and answer generation)

## Setup

```bash
cd submission
pip install -r requirements.txt
export OPENAI_API_KEY=your-key
```

## Run evaluation

From the **project root**:

```bash
# Quick test (10 questions)
python evaluation/evaluate.py --submission submission/submission.py --knowledge-base novatech-kb --limit 10

# Test with 20 questions
python evaluation/evaluate.py --submission submission/submission.py --knowledge-base novatech-kb --limit 20

# Full evaluation
python evaluation/evaluate.py --submission submission/submission.py --knowledge-base novatech-kb

# With JSON output
python evaluation/evaluate.py --submission submission/submission.py --knowledge-base novatech-kb --output results.json --verbose

# Test specific difficulty
python evaluation/evaluate.py --submission submission/submission.py --knowledge-base novatech-kb --difficulty hard --limit 10

# Test specific category
python evaluation/evaluate.py --submission submission/submission.py --knowledge-base novatech-kb --category hr --limit 10
```

**Note:** Always specify `--knowledge-base novatech-kb` to point to the knowledge base directory containing `test_questions.json`.

## Local test (no evaluator)

```bash
cd submission
export OPENAI_API_KEY=your-key
python submission.py ../novatech-kb
```

## Design

- **Documents:** All `.md` files under `knowledge_base_path` are loaded and chunked (paragraph-based, 800 chars, 150 overlap).
- **Index:** ChromaDB with OpenAI `text-embedding-3-small`; stored under `{kb_path}/.chroma_rag/` (reused on later runs).
- **Retrieval:** Top-12 chunks by cosine similarity.
- **Generation:** Single OpenAI call (`gpt-4o-mini`) with strict “answer only from context; cite sources; say if not available.”
- **Unanswerable:** If no chunks or average relevance &lt; 0.35, returns “This information is not available in the knowledge base.” and empty sources.
