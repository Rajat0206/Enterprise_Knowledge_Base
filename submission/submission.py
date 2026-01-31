#!/usr/bin/env python3
"""
NovaTech Knowledge Base RAG Submission

Implements RAGSystem for the evaluation harness:
- __init__(knowledge_base_path: str)
- query(question: str) -> dict with 'answer', 'sources', 'confidence'

This module provides backward compatibility by importing from the modular rag_system package.
"""

from pathlib import Path
import sys

# Add the submission directory to Python path to allow importing rag_system
# This handles both direct execution and module import scenarios
_submission_dir = Path(__file__).resolve().parent
if str(_submission_dir) not in sys.path:
    sys.path.insert(0, str(_submission_dir))

from rag_system import RAGSystem

# Re-export for backward compatibility
__all__ = ['RAGSystem']

# -----------------------------------------------------------------------------
# Local test
# -----------------------------------------------------------------------------

if __name__ == "__main__":
    import sys
    kb = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parent.parent / "novatech-kb")
    print(f"Using KB path: {kb}")
    rag = RAGSystem(kb)
    for q in [
        # "What is NovaTech's policy on bringing pets to the office?",
        # "How many weeks of paid parental leave does a primary caregiver receive at NovaTech?",
        # "What is the annual learning and development budget for employees",
        # "What is the home office stipend amount for remote employees?",
        # "What is the standard vesting schedule for equity grants at NovaTech?",
        # "How many days of annual leave do UK employees receive?",
        # "If I'm promoted from L3 to L4 mid-year, how is my annual bonus calculated?",
        # "An employee is relocating from Austin to London. What are all the HR and IT considerations?",
        # "What is the complete exit process when an employee resigns?",
        "What happens to carryover leave if an employee goes on parental leave in Q1?"
    ]:
        print(f"\nQ: {q}")
        out = rag.query(q)
        print(f"A: {out['answer']}...")
        print(f"Sources: {out['sources']}")
        print(f"Confidence: {out['confidence']}")
