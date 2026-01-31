#!/usr/bin/env python3
"""
Test script to analyze accuracy issues by running sample questions
and comparing with ground truth.
"""

import json
import sys
from pathlib import Path

# Add submission to path
sys.path.insert(0, str(Path(__file__).parent))

from rag_system import RAGSystem

def extract_numbers(text: str) -> set:
    """Extract numbers from text (same as evaluator)."""
    import re
    patterns = [
        r'\$[\d,]+(?:\.\d+)?',  # Currency
        r'\d+(?:\.\d+)?%',       # Percentages
        r'\d{1,2}/\d{1,2}/\d{2,4}',  # Dates
        r'\d+(?:,\d{3})*(?:\.\d+)?',  # Regular numbers with commas
        r'\d+',                   # Simple numbers
    ]
    numbers = set()
    for pattern in patterns:
        matches = re.findall(pattern, text)
        numbers.update(matches)
    return numbers

def extract_keywords(text: str) -> set:
    """Extract keywords from text (same as evaluator)."""
    import re
    words = re.findall(r'\b[\w\$\%]+\b', text.lower())
    stop_words = {'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been',
                 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
                 'would', 'could', 'should', 'may', 'might', 'must', 'shall',
                 'can', 'need', 'dare', 'ought', 'used', 'to', 'of', 'in',
                 'for', 'on', 'with', 'at', 'by', 'from', 'as', 'into',
                 'through', 'during', 'before', 'after', 'above', 'below',
                 'between', 'under', 'again', 'further', 'then', 'once',
                 'and', 'but', 'or', 'nor', 'so', 'yet', 'both', 'either',
                 'neither', 'not', 'only', 'own', 'same', 'than', 'too',
                 'very', 'just', 'also', 'now', 'here', 'there', 'when',
                 'where', 'why', 'how', 'all', 'each', 'every', 'both',
                 'few', 'more', 'most', 'other', 'some', 'such', 'no',
                 'any', 'this', 'that', 'these', 'those', 'i', 'you', 'he',
                 'she', 'it', 'we', 'they', 'what', 'which', 'who', 'whom'}
    return {w for w in words if w not in stop_words and len(w) > 1}

def calculate_number_match(response: str, ground_truth: str) -> float:
    """Calculate number match score."""
    truth_numbers = extract_numbers(ground_truth)
    if not truth_numbers:
        return 1.0
    response_numbers = extract_numbers(response)
    matches = sum(1 for n in truth_numbers if n in response_numbers or n in response)
    return matches / len(truth_numbers)

def calculate_keyword_overlap(response: str, ground_truth: str) -> float:
    """Calculate keyword overlap F1 score."""
    response_keywords = extract_keywords(response)
    truth_keywords = extract_keywords(ground_truth)
    
    if not truth_keywords:
        return 1.0 if not response_keywords else 0.0
    
    overlap = len(response_keywords & truth_keywords)
    precision = overlap / len(response_keywords) if response_keywords else 0.0
    recall = overlap / len(truth_keywords)
    
    if precision + recall == 0:
        return 0.0
    
    return 2 * precision * recall / (precision + recall)

def calculate_source_accuracy(provided: list, expected: list) -> float:
    """Calculate source accuracy F1 score."""
    def normalize_path(p: str) -> str:
        return p.lower().replace('\\', '/').strip('/')
    
    provided_normalized = {normalize_path(s) for s in provided}
    expected_normalized = {normalize_path(s) for s in expected}
    
    if not expected_normalized:
        return 1.0
    if not provided_normalized:
        return 0.0
    
    matches = len(provided_normalized & expected_normalized)
    precision = matches / len(provided_normalized)
    recall = matches / len(expected_normalized)
    
    if precision + recall == 0:
        return 0.0
    
    return 2 * precision * recall / (precision + recall)

def main():
    kb_path = Path(__file__).parent.parent / "novatech-kb"
    questions_path = kb_path / "test_questions.json"
    
    # Load questions
    with open(questions_path, 'r') as f:
        data = json.load(f)
        questions = data['test_questions']
    
    # Initialize RAG system
    print("Initializing RAG system...")
    rag = RAGSystem(str(kb_path))
    print("RAG system initialized.\n")
    
    # Test first 10 questions
    test_questions = questions[:10]
    
    print("=" * 80)
    print("ACCURACY ANALYSIS")
    print("=" * 80)
    
    total_content_score = 0
    total_source_accuracy = 0
    total_overall = 0
    
    for q in test_questions:
        q_id = q['id']
        question = q['question']
        ground_truth = q['ground_truth_answer']
        expected_sources = q.get('source_documents', [])
        
        print(f"\n{q_id}: {question}")
        print(f"Expected: {ground_truth}")
        print(f"Expected Sources: {expected_sources}")
        
        # Query system
        result = rag.query(question)
        answer = result['answer']
        sources = result.get('sources', [])
        
        print(f"Got Answer: {answer[:200]}...")
        print(f"Got Sources: {sources}")
        
        # Calculate scores
        number_match = calculate_number_match(answer, ground_truth)
        keyword_overlap = calculate_keyword_overlap(answer, ground_truth)
        source_acc = calculate_source_accuracy(sources, expected_sources)
        
        # Content score (without semantic similarity)
        content_score = 0.5 * keyword_overlap + 0.5 * number_match
        overall_score = 0.8 * content_score + 0.2 * source_acc
        
        print(f"\nScores:")
        print(f"  Number Match: {number_match:.3f}")
        print(f"  Keyword Overlap: {keyword_overlap:.3f}")
        print(f"  Source Accuracy: {source_acc:.3f}")
        print(f"  Content Score: {content_score:.3f}")
        print(f"  Overall Score: {overall_score:.3f}")
        
        # Check what's missing
        truth_numbers = extract_numbers(ground_truth)
        response_numbers = extract_numbers(answer)
        missing_numbers = truth_numbers - response_numbers
        
        truth_keywords = extract_keywords(ground_truth)
        response_keywords = extract_keywords(answer)
        missing_keywords = truth_keywords - response_keywords
        
        if missing_numbers:
            print(f"  ⚠️  Missing Numbers: {missing_numbers}")
        if missing_keywords:
            print(f"  ⚠️  Missing Keywords: {list(missing_keywords)[:10]}")
        
        missing_sources = set(expected_sources) - set(sources)
        extra_sources = set(sources) - set(expected_sources)
        if missing_sources:
            print(f"  ⚠️  Missing Sources: {missing_sources}")
        if extra_sources:
            print(f"  ⚠️  Extra Sources: {extra_sources}")
        
        total_content_score += content_score
        total_source_accuracy += source_acc
        total_overall += overall_score
    
    print("\n" + "=" * 80)
    print("SUMMARY (First 10 Questions)")
    print("=" * 80)
    print(f"Mean Content Score: {total_content_score / len(test_questions):.3f}")
    print(f"Mean Source Accuracy: {total_source_accuracy / len(test_questions):.3f}")
    print(f"Mean Overall Score: {total_overall / len(test_questions):.3f}")
    print("=" * 80)

if __name__ == "__main__":
    main()
