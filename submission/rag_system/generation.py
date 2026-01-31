"""
Answer generation using OpenAI.
"""

import re
from typing import List, Dict, Any, Tuple, Optional

from .config import OPENAI_API_KEY, CHAT_MODEL, MAX_CHUNKS, MAX_CHUNK_TOKENS
from .retrieval import is_synthesis_question
from .cache import ConversationState


def generate_answer(
    question: str,
    chunks: List[Dict[str, Any]],
    conversation_state: Optional[ConversationState] = None,
    metadata_index: Dict[str, Dict[str, Any]] = None,
) -> Tuple[str, List[str], float, Dict[str, int]]:
    """
    Generate answer from retrieved chunks using OpenAI.
    Returns (answer, list of source paths, confidence, token_usage_dict).
    """
    if not OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY is required for generation.")

    from openai import OpenAI
    client = OpenAI(api_key=OPENAI_API_KEY)

    if not chunks:
        return (
            "This information is not available in the knowledge base.",
            [],
            0.0,
            {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
        )

    # Token budgeting: limit chunks and truncate if needed
    # Rough estimate: 1 token ≈ 4 characters
    # Use more chunks for synthesis questions
    is_synthesis = is_synthesis_question(question)
    max_chunks_to_use = MAX_CHUNKS + 4 if is_synthesis else MAX_CHUNKS
    chunks_to_use = chunks[:max_chunks_to_use]
    
    for chunk in chunks_to_use:
        text = chunk.get("text", "")
        # Increased truncation limit for better accuracy
        max_chars = MAX_CHUNK_TOKENS * 4  # ~2000 chars with new MAX_CHUNK_TOKENS
        if len(text) > max_chars:
            # Intelligent truncation: keep beginning and end, remove middle
            # This preserves important info at start (headers, key facts) and end (conclusions)
            keep_start = max_chars // 2
            keep_end = max_chars - keep_start - 10  # Reserve 10 chars for "..."
            chunk["text"] = text[:keep_start] + "...[truncated]..." + text[-keep_end:]

    # Build context with clear source labels and section info
    context_parts = []
    for i, c in enumerate(chunks_to_use, 1):
        source_label = c['source_path']
        section = c.get('section_path', '')
        chunk_id = f"chunk_{i}"
        if section:
            source_label = f"{source_label}#{section}"
        context_parts.append(f"[{chunk_id}] {source_label}\n{c['text']}")
    context = "\n\n---\n\n".join(context_parts)
    source_paths = list(dict.fromkeys([c["source_path"] for c in chunks_to_use]))  # preserve order, unique

    system_prompt = """You are a precise assistant that answers questions using ONLY the provided document excerpts from the NovaTech Solutions knowledge base.

ACCURACY AND GROUNDEDNESS:
1. Use EXACT numbers, dates, and policy names from the context. CRITICAL: Include ALL numbers exactly as written (e.g. "16 weeks" not "sixteen weeks", "$2,000" not "two thousand dollars", "12 characters" not "twelve"). Preserve exact formatting including commas, dollar signs, and percentages.
2. Use EXACT key terms and phrases from the context. Do not paraphrase important terms (e.g. use "primary caregiver" not "main caregiver", "paid leave" not "time off"). Match the exact wording from the source documents.
3. Every factual claim must come from the context. If any part of the question cannot be answered from the context, say clearly: "This information is not available in the knowledge base" for that part only.
4. Do not add, infer, or guess information. If the context does not contain enough to answer fully, say what is available and state what is not in the knowledge base.
5. Address all parts of the question completely. Include ALL details mentioned in the context that answer the question. Do not summarize or omit important details.
6. When multiple sources give DIFFERENT numbers for the same requirement (e.g. one says 12, another says 16), prefer the source that is the official requirements document: prefer a document whose path or title indicates it is the primary policy (e.g. "*_requirements.md", or a doc with a "Minimum Requirements" or "Requirements" section) over "best practices", "guide", or "policy" docs that may state stricter recommendations. Use the number from that primary requirements document in your answer.

SYNTHESIS FOR MULTI-PART QUESTIONS:
6. If the question asks for "all", "complete", "both", "considerations", "steps", "sequence", or similar multi-part information, you MUST synthesize information from MULTIPLE sources in the context. Combine details from different documents to provide a comprehensive answer.
7. For questions requiring synthesis (e.g. "all HR and IT considerations", "complete compensation package", "sequence of leave options"), organize your answer clearly:
   - List all components/parts/steps in a numbered or bulleted format
   - Include specific details from each relevant source
   - Cite each source inline where you use information from it using chunk IDs, e.g. [chunk_1]
   - Ensure you've covered all aspects mentioned in the question

CITATIONS:
8. For key facts (numbers, dates, policy names), cite the source inline using chunk IDs in brackets, e.g. [chunk_1]. Also include the document path when relevant: [chunk_1] hr/leave/parental_leave_policy.md.
9. At the end of your answer, on a new line, list every source you used in this exact format: Sources: path1, path2
10. Use only source paths exactly as shown in the context (e.g. hr/leave/parental_leave_policy.md). When multiple sources conflict, prefer sources with "policy" or "requirements" in the path over "faq" or "announcement" sources."""

    # Detect if this is a synthesis question
    is_synthesis = is_synthesis_question(question)
    
    synthesis_instruction = ""
    if is_synthesis:
        synthesis_instruction = """
- IMPORTANT: This question requires synthesizing information from MULTIPLE sources. Review ALL provided context chunks and combine information from different documents to provide a complete, comprehensive answer.
- Organize your answer clearly (numbered lists, sections) to address all parts of the question.
- Ensure you've covered all aspects mentioned in the question by checking multiple sources."""
    
    user_prompt = f"""Context from the knowledge base:

{context}

Question: {question}

Instructions:
- Answer using ONLY the context above. 
- CRITICAL: Use EXACT numbers, dates, and policy names exactly as written in the context. Include ALL numbers from the context that answer the question.
- CRITICAL: Use EXACT key terms and phrases from the context. Do not paraphrase important terms.
- Include ALL relevant details from the context. Be complete and thorough.
{synthesis_instruction}
- Cite sources inline for key facts using chunk IDs, e.g. [chunk_1] hr/leave/parental_leave_policy.md.
- If any part of the question is not answered by the context, say "This information is not available in the knowledge base" for that part.
- End with a new line: Sources: followed by the comma-separated list of source paths you used (exact paths from the context, use lowercase and forward slashes)."""

    # Track token usage
    token_usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
    
    try:
        response = client.chat.completions.create(
            model=CHAT_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.0,
            max_tokens=2000,
        )
        answer = response.choices[0].message.content or ""
        
        # Extract token usage
        if hasattr(response, 'usage'):
            token_usage = {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens,
            }
    except Exception as e:
        answer = f"An error occurred while generating the answer: {str(e)}"
        return answer, [], 0.0, token_usage

    # Parse sources: from "Sources: path1, path2" line and from inline [path] citations
    cited = list(source_paths)  # default to chunks we passed
    path_pattern = re.compile(r'[\w\-./]+\.md')
    # From "Sources:" line
    if "Sources:" in answer:
        try:
            after = answer.split("Sources:")[-1].strip()
            from_line = [p.strip().strip(",") for p in path_pattern.findall(after)]
            if from_line:
                cited = from_line
        except Exception:
            pass
    # Also collect inline [path] citations to ensure we return all cited docs
    inline_paths = path_pattern.findall(answer)
    for p in inline_paths:
        p_clean = p.strip().strip(",")
        if p_clean and p_clean not in cited:
            cited.append(p_clean)
    cited = list(dict.fromkeys(cited))  # preserve order, deduplicate
    
    # Normalize source paths to match evaluator's normalization (lowercase, forward slashes)
    def normalize_source_path(p: str) -> str:
        return p.lower().replace("\\", "/").strip("/")
    cited = [normalize_source_path(s) for s in cited if s]
    cited = list(dict.fromkeys(cited))  # Remove duplicates

    # Confidence: use average relevance of chunks if available
    avg_rel = sum(c.get("relevance", 0.5) for c in chunks_to_use) / len(chunks_to_use) if chunks_to_use else 0.0
    confidence = min(1.0, avg_rel + 0.2)

    return answer.split("Sources:")[0].strip(), cited, confidence, token_usage
