# Architecture Diagram

## System Architecture Flow

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         KNOWLEDGE BASE (1,300 docs)                      │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐ │
│  │   HR/    │  │   IT/    │  │ Products/│  │Compliance│  │  FAQs/   │ │
│  │ (150)    │  │  (200)   │  │  (300)   │  │  (100)    │  │  (50)    │ │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘  └──────────┘ │
│  + metadata.json (rich metadata: category, doc_type, dates, regions)     │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    PREPROCESSING PIPELINE                              │
│                                                                         │
│  ┌──────────────────────────────────────────────────────────────┐      │
│  │ 1. Document Loading                                          │      │
│  │    • Recursively load all .md files                          │      │
│  │    • Normalize paths                                         │      │
│  └──────────────────────────────────────────────────────────────┘      │
│                              │                                          │
│                              ▼                                          │
│  ┌──────────────────────────────────────────────────────────────┐      │
│  │ 2. Metadata Indexing                                         │      │
│  │    • Load metadata.json                                      │      │
│  │    • Create path → metadata lookup                           │      │
│  └──────────────────────────────────────────────────────────────┘      │
│                              │                                          │
│                              ▼                                          │
│  ┌──────────────────────────────────────────────────────────────┐      │
│  │ 3. Structure-Aware Chunking                                  │      │
│  │    • Split by markdown headers (##, ###, ####)              │      │
│  │    • Preserve complete sections                              │      │
│  │    • Target: 2000 chars, 200 overlap                        │      │
│  │    • Fallback: paragraph splitting                            │      │
│  └──────────────────────────────────────────────────────────────┘      │
│                              │                                          │
│                              ▼                                          │
│  ┌──────────────────────────────────────────────────────────────┐      │
│  │ 4. Metadata Extraction                                       │      │
│  │    • Primary: metadata.json (accurate)                       │      │
│  │    • Fallback: regex from content/path                        │      │
│  │    • Extract: category, doc_type, section_path, dates, etc.  │      │
│  └──────────────────────────────────────────────────────────────┘      │
│                              │                                          │
│                              ▼                                          │
│  ┌──────────────────────────────────────────────────────────────┐      │
│  │ 5. Embedding & Indexing                                     │      │
│  │    • Model: OpenAI text-embedding-3-small                  │      │
│  │    • Batch: 100 chunks per batch                            │      │
│  │    • Store: ChromaDB persistent collection                  │      │
│  └──────────────────────────────────────────────────────────────┘      │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    CHROMADB VECTOR STORE                                │
│  • ~4,000 chunks                                                       │
│  • Rich metadata per chunk                                             │
│  • Persistent storage (.chroma_rag/)                                  │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    │ (used during retrieval)
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      QUERY PROCESSING PIPELINE                          │
│                                                                         │
│  ┌──────────────────────────────────────────────────────────────┐      │
│  │ USER QUESTION                                                 │      │
│  │ "If I'm promoted from L3 to L4 mid-year, how is my bonus   │      │
│  │  calculated?"                                                 │      │
│  └──────────────────────────────────────────────────────────────┘      │
│                              │                                          │
│                              ▼                                          │
│  ┌──────────────────────────────────────────────────────────────┐      │
│  │ QUERY ANALYSIS                                                │      │
│  │  • Synthesis Detection (keywords: "all", "complete", etc.)   │      │
│  │  • Category Routing (HR, IT, Products, etc.)                  │      │
│  │  • Conflict Detection (password, L&D budget)                  │      │
│  └──────────────────────────────────────────────────────────────┘      │
│                              │                                          │
│                    ┌─────────┴─────────┐                               │
│                    │                   │                               │
│                    ▼                   ▼                               │
│  ┌──────────────────────┐  ┌──────────────────────┐                   │
│  │ Normal Question      │  │ Synthesis Question   │                   │
│  │ → 12 chunks          │  │ → 20 chunks         │                   │
│  └──────────────────────┘  └──────────────────────┘                   │
│                    │                   │                               │
│                    └─────────┬─────────┘                               │
│                              │                                          │
│                              ▼                                          │
│  ┌──────────────────────────────────────────────────────────────┐      │
│  │ RETRIEVAL LAYER                                               │      │
│  │                                                                │      │
│  │  1. Vector Search                                             │      │
│  │     • Query embedding (text-embedding-3-small)               │      │
│  │     • ChromaDB similarity search                              │      │
│  │     • Top 40 candidates                                       │      │
│  │                                                                │      │
│  │  2. Metadata-Based Re-ranking                                 │      │
│  │     • Policy docs > Requirements docs > Others               │      │
│  │     • Penalize FAQs/announcements                             │      │
│  │                                                                │      │
│  │  3. Source Diversity Enforcement (if synthesis)              │      │
│  │     • Group by source_path                                    │      │
│  │     • Ensure chunks from multiple documents                   │      │
│  │                                                                │      │
│  │  4. Targeted Injection (if conflict detected)                  │      │
│  │     • Direct file read (password_requirements.md, etc.)      │      │
│  │     • Replace retrieved chunks                               │      │
│  └──────────────────────────────────────────────────────────────┘      │
│                              │                                          │
│                              ▼                                          │
│  ┌──────────────────────────────────────────────────────────────┐      │
│  │ CONTEXT ASSEMBLY                                               │      │
│  │  • Format chunks with source labels                          │      │
│  │  • Include section hierarchy                                 │      │
│  │  • 12-20 chunks (depending on question type)                 │      │
│  └──────────────────────────────────────────────────────────────┘      │
│                              │                                          │
│                              ▼                                          │
│  ┌──────────────────────────────────────────────────────────────┐      │
│  │ ANSWER GENERATION                                             │      │
│  │                                                                │      │
│  │  Model: gpt-4o                                                │      │
│  │  Temperature: 0.0 (deterministic)                            │      │
│  │  Max Tokens: 2000                                             │      │
│  │                                                                │      │
│  │  System Prompt:                                               │      │
│  │    • Strict grounding instructions                            │      │
│  │    • Conflict resolution rules                               │      │
│  │    • Synthesis instructions (if multi-part)                   │      │
│  │                                                                │      │
│  │  User Prompt:                                                 │      │
│  │    • Context with labeled sources                             │      │
│  │    • Question                                                 │      │
│  │    • Synthesis-specific instructions (if detected)            │      │
│  └──────────────────────────────────────────────────────────────┘      │
│                              │                                          │
│                              ▼                                          │
│  ┌──────────────────────────────────────────────────────────────┐      │
│  │ POST-PROCESSING                                               │      │
│  │  • Extract sources from "Sources:" line and inline citations  │      │
│  │  • Deduplicate and normalize paths                           │      │
│  │  • Compute confidence from chunk relevance                    │      │
│  └──────────────────────────────────────────────────────────────┘      │
│                              │                                          │
│                              ▼                                          │
│  ┌──────────────────────────────────────────────────────────────┐      │
│  │ RESPONSE                                                      │      │
│  │  {                                                            │      │
│  │    "answer": "Your bonus is blended...",                     │      │
│  │    "sources": ["hr/compensation/bonus_structure.md", ...],   │      │
│  │    "confidence": 0.85                                        │      │
│  │  }                                                            │      │
│  └──────────────────────────────────────────────────────────────┘      │
└─────────────────────────────────────────────────────────────────────────┘
```

## Key Components

### 1. Preprocessing Pipeline
- **Structure-Aware Chunking**: Preserves semantic units (sections, procedures)
- **Rich Metadata**: Extracts category, doc_type, dates, regions, audience
- **Efficient Embedding**: Batched processing (100 chunks/batch)

### 2. Query Processing
- **Adaptive Retrieval**: 12 chunks (normal) vs 20 chunks (synthesis)
- **Intelligent Re-ranking**: Metadata-based preference (policy > requirements > others)
- **Source Diversity**: Ensures multi-document coverage for synthesis questions
- **Targeted Injection**: Direct file access for known conflicts

### 3. Answer Generation
- **Single LLM Call**: No multi-agent complexity
- **Enhanced Prompting**: Synthesis-aware instructions
- **Strict Grounding**: Exact numbers, no paraphrasing

## Data Flow

```
Knowledge Base (1,300 docs)
    ↓
Preprocessing (chunking, metadata, embedding)
    ↓
ChromaDB Vector Store (~4,000 chunks)
    ↑
    │ (retrieval)
    │
User Question
    ↓
Query Analysis (synthesis detection, routing)
    ↓
Retrieval (vector search + re-ranking + diversity)
    ↓
Context Assembly (12-20 chunks)
    ↓
Answer Generation (gpt-4o, single call)
    ↓
Post-processing (source extraction, confidence)
    ↓
Response (answer, sources, confidence)
```

## Key Innovations

1. **Structure-Aware Chunking**: Chunks at markdown headers, preserving semantic sections
2. **Adaptive Retrieval**: Adjusts chunk count based on question complexity
3. **Source Diversity**: Guarantees multi-document coverage for synthesis questions
4. **Targeted Injection**: Direct file access for known conflicts (password, L&D budget)
5. **Rich Metadata**: Enables intelligent re-ranking and conflict resolution
