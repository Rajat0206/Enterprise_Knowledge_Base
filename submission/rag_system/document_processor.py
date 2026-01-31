"""
Document loading, chunking, and metadata extraction.
"""

import re
import json
import hashlib
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional

from .config import CHUNK_SIZE, CHUNK_OVERLAP


def load_markdown_documents(kb_path: Path) -> List[Tuple[str, str]]:
    """Load all .md files under kb_path. Returns list of (relative_path, content)."""
    results = []
    kb_path = kb_path.resolve()
    for md_file in sorted(kb_path.rglob("*.md")):
        try:
            rel = md_file.relative_to(kb_path)
            rel_str = str(rel).replace("\\", "/")
            content = md_file.read_text(encoding="utf-8", errors="replace")
            results.append((rel_str, content))
        except Exception:
            # Skip broken files
            continue
    return results


def load_metadata_index(kb_path: Path) -> Dict[str, Dict[str, Any]]:
    """Load metadata.json and create a lookup by path."""
    metadata_file = kb_path / "metadata.json"
    if not metadata_file.exists():
        return {}
    try:
        with open(metadata_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        index = {}
        for doc in data.get("documents", []):
            path = doc.get("path", "")
            if path:
                index[path] = doc
        return index
    except Exception:
        return {}


def extract_metadata(source_path: str, content: str = "", metadata_index: Dict[str, Dict[str, Any]] = None) -> Dict[str, str]:
    """
    Extract metadata from metadata.json (preferred) or fallback to path/content extraction.
    Uses the provided metadata_index lookup for accurate, complete metadata.
    """
    metadata_index = metadata_index or {}
    
    # Try to get from metadata.json first
    doc_meta = metadata_index.get(source_path, {})
    if doc_meta:
        category = doc_meta.get("category", "unknown")
        subcategory = doc_meta.get("subcategory", "")
        last_updated = doc_meta.get("last_updated", "")
        regions = doc_meta.get("regions", [])
        applies_to = doc_meta.get("applies_to", [])
        
        # Infer doc_type from path if not in metadata
        doc_type = "unknown"
        path_lower = source_path.lower()
        if "faq" in path_lower or "faqs" in path_lower:
            doc_type = "faq"
        elif "announcement" in path_lower or "memo" in path_lower:
            doc_type = "announcement"
        elif "policy" in path_lower or "requirements" in path_lower or "budget" in path_lower:
            doc_type = "policy"
        elif "guide" in path_lower or "setup" in path_lower or "procedures" in path_lower:
            doc_type = "guide"
        elif "meeting" in path_lower or "notes" in path_lower:
            doc_type = "meeting_notes"
        
        # Product name
        product_name = ""
        if category == "products":
            parts = source_path.split("/")
            if len(parts) > 1:
                product_name = parts[1]
        
        # Format regions and audience
        jurisdiction = ",".join(regions) if regions else ""
        audience = ",".join(applies_to) if applies_to else ""
        
        return {
            "category": category,
            "doc_type": doc_type,
            "product_name": product_name,
            "effective_date": doc_meta.get("created_date", ""),
            "last_updated": last_updated,
            "jurisdiction": jurisdiction,
            "audience": audience,
            "subcategory": subcategory,
        }
    
    # Fallback: extract from path/content (for docs not in metadata.json)
    parts = source_path.split("/")
    category = parts[0] if parts else "unknown"
    
    doc_type = "unknown"
    path_lower = source_path.lower()
    if "faq" in path_lower or "faqs" in path_lower:
        doc_type = "faq"
    elif "announcement" in path_lower or "memo" in path_lower:
        doc_type = "announcement"
    elif "policy" in path_lower or "requirements" in path_lower or "budget" in path_lower:
        doc_type = "policy"
    elif "guide" in path_lower or "setup" in path_lower:
        doc_type = "guide"
    elif "meeting" in path_lower or "notes" in path_lower:
        doc_type = "meeting_notes"
    
    product_name = ""
    if category == "products" and len(parts) > 1:
        product_name = parts[1]
    
    # Extract dates from content
    effective_date = ""
    last_updated = ""
    if content:
        eff_match = re.search(r'(?:Effective|Effective Date)[:\s]+([A-Za-z]+\s+\d{1,2},?\s+\d{4})', content, re.IGNORECASE)
        if eff_match:
            effective_date = eff_match.group(1)
        upd_match = re.search(r'(?:Last Updated|Updated)[:\s]+([A-Za-z]+\s+\d{1,2},?\s+\d{4})', content, re.IGNORECASE)
        if upd_match:
            last_updated = upd_match.group(1)
    
    # Extract jurisdiction
    jurisdiction = ""
    if content:
        for pattern in [r'\b(?:California|CA|EU|Europe|UK|United Kingdom|India|IN|US|USA)\b']:
            match = re.search(pattern, content[:500], re.IGNORECASE)
            if match:
                jurisdiction = match.group(0)
                break
    
    # Extract audience
    audience = ""
    if content:
        audience_match = re.search(r'(?:Applies To|Audience|For)[:\s]+([^\n]+)', content[:500], re.IGNORECASE)
        if audience_match:
            audience_text = audience_match.group(1).lower()
            if "employee" in audience_text:
                audience = "employee"
            if "manager" in audience_text:
                audience = "manager" if not audience else f"{audience},manager"
    
    return {
        "category": category,
        "doc_type": doc_type,
        "product_name": product_name,
        "effective_date": effective_date,
        "last_updated": last_updated,
        "jurisdiction": jurisdiction,
        "audience": audience,
        "subcategory": "",
    }


def chunk_text_structure_aware(
    text: str,
    source_path: str,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
    metadata_index: Dict[str, Dict[str, Any]] = None,
) -> List[Dict[str, Any]]:
    """
    Structure-aware chunking: split by markdown headers (##, ###) while respecting size limits.
    Preserves complete sections/lists for better answer completeness.
    Returns chunks with section hierarchy metadata.
    """
    # Split by markdown headers (##, ###, ####)
    header_pattern = re.compile(r'^(#{2,4})\s+(.+)$', re.MULTILINE)
    
    sections = []
    last_pos = 0
    last_header = ("", "")  # (level, title)
    section_stack = []  # Track hierarchy: [(level, title), ...]
    
    for match in header_pattern.finditer(text):
        # Save previous section
        if last_pos < match.start():
            section_text = text[last_pos:match.start()].strip()
            if section_text:
                sections.append({
                    "text": section_text,
                    "header_level": len(last_header[0]) if last_header[0] else 0,
                    "header_title": last_header[1],
                    "section_path": " > ".join([h[1] for h in section_stack] + ([last_header[1]] if last_header[1] else [])),
                })
        
        # Update current header
        level = len(match.group(1))
        title = match.group(2).strip()
        
        # Update section stack (remove deeper levels)
        section_stack = [h for h in section_stack if len(h[0]) < level]
        if level > 0:
            section_stack.append((match.group(1), title))
        
        last_header = (match.group(1), title)
        last_pos = match.start()
    
    # Add final section
    if last_pos < len(text):
        section_text = text[last_pos:].strip()
        if section_text:
            sections.append({
                "text": section_text,
                "header_level": len(last_header[0]) if last_header[0] else 0,
                "header_title": last_header[1],
                "section_path": " > ".join([h[1] for h in section_stack] + ([last_header[1]] if last_header[1] else [])),
            })
    
    # If no headers found, fall back to paragraph-based chunking
    if not sections:
        sections = [{"text": text, "header_level": 0, "header_title": "", "section_path": ""}]
    
    # Now chunk sections respecting size limits
    chunks = []
    current_chunk_parts = []
    current_len = 0
    current_section_path = ""
    
    for section in sections:
        section_text = section["text"]
        section_len = len(section_text)
        section_path = section.get("section_path", "")
        
        # If section fits in one chunk, keep it whole
        if section_len <= chunk_size:
            if current_len + section_len > chunk_size and current_chunk_parts:
                # Flush current chunk
                chunk_text_val = "\n\n".join([p["text"] for p in current_chunk_parts])
                chunk_id = hashlib.md5(f"{source_path}_{len(chunks)}_{chunk_text_val[:50]}".encode()).hexdigest()[:16]
                meta = extract_metadata(source_path, chunk_text_val, metadata_index)
                chunks.append({
                    "text": chunk_text_val,
                    "source_path": source_path,
                    "chunk_id": chunk_id,
                    "section_path": current_section_path,
                    **meta,
                })
                # Overlap: keep last section(s) that fit
                overlap_remaining = overlap
                new_parts = []
                for p in reversed(current_chunk_parts):
                    if overlap_remaining <= 0:
                        break
                    new_parts.insert(0, p)
                    overlap_remaining -= len(p["text"]) + 2
                current_chunk_parts = new_parts
                current_len = sum(len(p["text"]) + 2 for p in current_chunk_parts)
            
            current_chunk_parts.append({"text": section_text, "section_path": section_path})
            current_len += section_len + 2
            current_section_path = section_path
        else:
            # Large section: split by paragraphs
            if current_chunk_parts:
                chunk_text_val = "\n\n".join([p["text"] for p in current_chunk_parts])
                chunk_id = hashlib.md5(f"{source_path}_{len(chunks)}_{chunk_text_val[:50]}".encode()).hexdigest()[:16]
                meta = extract_metadata(source_path, chunk_text_val, metadata_index)
                chunks.append({
                    "text": chunk_text_val,
                    "source_path": source_path,
                    "chunk_id": chunk_id,
                    "section_path": current_section_path,
                    **meta,
                })
                current_chunk_parts = []
                current_len = 0
            
            # Split large section by paragraphs
            paragraphs = re.split(r'\n\s*\n', section_text)
            for para in paragraphs:
                para = para.strip()
                if not para:
                    continue
                para_len = len(para) + 2
                if current_len + para_len > chunk_size and current_chunk_parts:
                    chunk_text_val = "\n\n".join([p["text"] for p in current_chunk_parts])
                    chunk_id = hashlib.md5(f"{source_path}_{len(chunks)}_{chunk_text_val[:50]}".encode()).hexdigest()[:16]
                    meta = extract_metadata(source_path, chunk_text_val, metadata_index)
                    chunks.append({
                        "text": chunk_text_val,
                        "source_path": source_path,
                        "chunk_id": chunk_id,
                        "section_path": section_path,
                        **meta,
                    })
                    # Overlap
                    overlap_remaining = overlap
                    new_parts = []
                    for p in reversed(current_chunk_parts):
                        if overlap_remaining <= 0:
                            break
                        new_parts.insert(0, p)
                        overlap_remaining -= len(p["text"]) + 2
                    current_chunk_parts = new_parts
                    current_len = sum(len(p["text"]) + 2 for p in current_chunk_parts)
                current_chunk_parts.append({"text": para, "section_path": section_path})
                current_len += para_len
            current_section_path = section_path
    
    # Final chunk
    if current_chunk_parts:
        chunk_text_val = "\n\n".join([p["text"] for p in current_chunk_parts])
        chunk_id = hashlib.md5(f"{source_path}_{len(chunks)}_{chunk_text_val[:50]}".encode()).hexdigest()[:16]
        meta = extract_metadata(source_path, chunk_text_val, metadata_index)
        chunks.append({
            "text": chunk_text_val,
            "source_path": source_path,
            "chunk_id": chunk_id,
            "section_path": current_section_path,
            **meta,
        })
    
    return chunks


def build_chunks_from_kb(kb_path: Path) -> List[Dict[str, Any]]:
    """Load all .md and chunk using structure-aware chunking. Returns list of chunks with metadata."""
    # Load metadata index for accurate metadata
    metadata_index = load_metadata_index(kb_path)
    
    docs = load_markdown_documents(kb_path)
    all_chunks = []
    for rel_path, content in docs:
        chunks = chunk_text_structure_aware(content, rel_path, CHUNK_SIZE, CHUNK_OVERLAP, metadata_index)
        all_chunks.extend(chunks)
    return all_chunks
