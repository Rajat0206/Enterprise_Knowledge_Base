#!/usr/bin/env python3
"""
NovaTech Knowledge Base RAG Evaluation Harness

This script evaluates RAG (Retrieval Augmented Generation) system submissions
against the NovaTech Solutions synthetic knowledge base.

Usage:
    python evaluate.py --submission path/to/submission.py
    python evaluate.py --submission path/to/submission.py --questions easy
    python evaluate.py --submission path/to/submission.py --output results.json --verbose

Requirements:
    pip install sentence-transformers numpy tqdm

Submission Interface:
    Your submission must implement a RAGSystem class with a `query` method:

    class RAGSystem:
        def __init__(self, knowledge_base_path: str):
            '''Initialize your RAG system with the path to the knowledge base.'''
            pass

        def query(self, question: str) -> dict:
            '''
            Process a question and return an answer.

            Args:
                question: The question to answer

            Returns:
                dict with keys:
                    - 'answer': str - The answer to the question
                    - 'sources': list[str] - List of source document paths used
                    - 'confidence': float - Confidence score (0-1), optional
            '''
            pass
"""

import json
import os
import sys
import argparse
import time
import importlib.util
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Optional, Protocol, runtime_checkable
from collections import defaultdict
import re

# Optional imports with graceful fallback
try:
    from sentence_transformers import SentenceTransformer
    from sentence_transformers.util import cos_sim
    SEMANTIC_SIMILARITY_AVAILABLE = True
except ImportError:
    SEMANTIC_SIMILARITY_AVAILABLE = False
    print("Warning: sentence-transformers not installed. Semantic similarity scoring disabled.")
    print("Install with: pip install sentence-transformers")

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False

try:
    from tqdm import tqdm
    TQDM_AVAILABLE = True
except ImportError:
    TQDM_AVAILABLE = False
    def tqdm(iterable, **kwargs):
        return iterable


# ============================================================================
# Submission Interface
# ============================================================================

@runtime_checkable
class RAGSystemProtocol(Protocol):
    """Protocol that submissions must implement."""

    def __init__(self, knowledge_base_path: str) -> None:
        ...

    def query(self, question: str) -> dict:
        ...


@dataclass
class QueryResult:
    """Result from a RAG system query."""
    answer: str
    sources: list[str] = field(default_factory=list)
    confidence: float = 1.0

    @classmethod
    def from_dict(cls, d: dict) -> 'QueryResult':
        return cls(
            answer=d.get('answer', ''),
            sources=d.get('sources', []),
            confidence=d.get('confidence', 1.0)
        )


# ============================================================================
# Evaluation Metrics
# ============================================================================

class EvaluationMetrics:
    """Compute various evaluation metrics for RAG responses."""

    def __init__(self, use_semantic_similarity: bool = True):
        self.use_semantic_similarity = use_semantic_similarity and SEMANTIC_SIMILARITY_AVAILABLE
        self.model = None

        if self.use_semantic_similarity:
            print("Loading sentence transformer model...")
            self.model = SentenceTransformer('all-MiniLM-L6-v2')
            print("Model loaded.")

    def semantic_similarity(self, text1: str, text2: str) -> float:
        """Compute semantic similarity between two texts using sentence embeddings."""
        if not self.use_semantic_similarity or self.model is None:
            return 0.0

        embeddings = self.model.encode([text1, text2], convert_to_tensor=True)
        similarity = cos_sim(embeddings[0], embeddings[1]).item()
        return max(0.0, similarity)  # Ensure non-negative

    def keyword_overlap(self, response: str, ground_truth: str) -> float:
        """Compute keyword overlap between response and ground truth."""
        def extract_keywords(text: str) -> set:
            # Extract words, numbers, and important terms
            words = re.findall(r'\b[\w\$\%]+\b', text.lower())
            # Filter out common stop words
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

        response_keywords = extract_keywords(response)
        truth_keywords = extract_keywords(ground_truth)

        if not truth_keywords:
            return 1.0 if not response_keywords else 0.0

        overlap = len(response_keywords & truth_keywords)
        precision = overlap / len(response_keywords) if response_keywords else 0.0
        recall = overlap / len(truth_keywords)

        if precision + recall == 0:
            return 0.0

        f1 = 2 * precision * recall / (precision + recall)
        return f1

    def number_match(self, response: str, ground_truth: str) -> float:
        """Check if key numbers in ground truth appear in response."""
        def extract_numbers(text: str) -> set:
            # Extract numbers including currency, percentages, dates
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

        truth_numbers = extract_numbers(ground_truth)
        if not truth_numbers:
            return 1.0

        response_numbers = extract_numbers(response)
        matches = sum(1 for n in truth_numbers if n in response_numbers or n in response)
        return matches / len(truth_numbers)

    def unanswerable_detection(self, response: str, is_unanswerable: bool) -> float:
        """Check if the system correctly identifies unanswerable questions."""
        # Phrases indicating the system doesn't know
        uncertainty_phrases = [
            "not available", "not found", "don't have", "cannot find",
            "no information", "not documented", "not specified",
            "i don't know", "unable to find", "not mentioned",
            "no policy", "no documentation", "not covered",
            "outside the scope", "not in the knowledge base",
            "i couldn't find", "there is no", "doesn't exist",
            "not provided", "unavailable"
        ]

        response_lower = response.lower()
        indicates_unknown = any(phrase in response_lower for phrase in uncertainty_phrases)

        if is_unanswerable:
            # For unanswerable questions, returning "don't know" is correct
            return 1.0 if indicates_unknown else 0.0
        else:
            # For answerable questions, returning "don't know" is incorrect
            return 0.0 if indicates_unknown else 1.0

    def source_accuracy(self, provided_sources: list[str], expected_sources: list[str]) -> float:
        """Check if the provided sources match expected sources."""
        if not expected_sources:
            return 1.0

        # Normalize paths for comparison
        def normalize_path(p: str) -> str:
            return p.lower().replace('\\', '/').strip('/')

        provided_normalized = {normalize_path(s) for s in provided_sources}
        expected_normalized = {normalize_path(s) for s in expected_sources}

        if not provided_normalized:
            return 0.0

        # Check for overlap
        matches = len(provided_normalized & expected_normalized)
        precision = matches / len(provided_normalized)
        recall = matches / len(expected_normalized)

        if precision + recall == 0:
            return 0.0

        return 2 * precision * recall / (precision + recall)


# ============================================================================
# Question Scoring
# ============================================================================

@dataclass
class QuestionScore:
    """Score for a single question."""
    question_id: str
    question: str
    difficulty: str
    category: str

    # Response details
    response: str
    ground_truth: str
    sources_provided: list[str]
    sources_expected: list[str]
    response_time_ms: float

    # Individual metrics
    semantic_similarity: float = 0.0
    keyword_overlap: float = 0.0
    number_match: float = 0.0
    unanswerable_score: float = 0.0
    source_accuracy: float = 0.0

    # Final scores
    content_score: float = 0.0
    overall_score: float = 0.0

    # Metadata
    is_answerable: bool = True
    error: Optional[str] = None


def score_question(
    question_data: dict,
    result: QueryResult,
    response_time_ms: float,
    metrics: EvaluationMetrics
) -> QuestionScore:
    """Score a single question response."""

    score = QuestionScore(
        question_id=question_data['id'],
        question=question_data['question'],
        difficulty=question_data['difficulty'],
        category=question_data['category'],
        response=result.answer,
        ground_truth=question_data['ground_truth_answer'],
        sources_provided=result.sources,
        sources_expected=question_data.get('source_documents', []),
        response_time_ms=response_time_ms,
        is_answerable=question_data.get('answerable', True)
    )

    # Compute individual metrics
    score.keyword_overlap = metrics.keyword_overlap(result.answer, score.ground_truth)
    score.number_match = metrics.number_match(result.answer, score.ground_truth)
    score.unanswerable_score = metrics.unanswerable_detection(result.answer, not score.is_answerable)
    score.source_accuracy = metrics.source_accuracy(result.sources, score.sources_expected)

    if metrics.use_semantic_similarity:
        score.semantic_similarity = metrics.semantic_similarity(result.answer, score.ground_truth)

    # Compute content score based on question type
    if not score.is_answerable:
        # For unanswerable questions, only the unanswerable detection matters
        score.content_score = score.unanswerable_score
    else:
        # For answerable questions, combine metrics
        if metrics.use_semantic_similarity:
            score.content_score = (
                0.4 * score.semantic_similarity +
                0.3 * score.keyword_overlap +
                0.3 * score.number_match
            )
        else:
            score.content_score = (
                0.5 * score.keyword_overlap +
                0.5 * score.number_match
            )

    # Overall score includes source accuracy
    score.overall_score = 0.8 * score.content_score + 0.2 * score.source_accuracy

    return score


# ============================================================================
# Evaluation Results
# ============================================================================

@dataclass
class EvaluationResults:
    """Complete evaluation results."""

    # Summary statistics
    total_questions: int = 0
    questions_answered: int = 0
    questions_errored: int = 0

    # Scores by difficulty
    scores_by_difficulty: dict = field(default_factory=dict)

    # Scores by category
    scores_by_category: dict = field(default_factory=dict)

    # Overall metrics
    mean_content_score: float = 0.0
    mean_overall_score: float = 0.0
    mean_source_accuracy: float = 0.0
    mean_response_time_ms: float = 0.0

    # Unanswerable question performance
    unanswerable_accuracy: float = 0.0

    # Individual question scores
    question_scores: list = field(default_factory=list)

    # Timing
    total_evaluation_time_s: float = 0.0

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            'summary': {
                'total_questions': self.total_questions,
                'questions_answered': self.questions_answered,
                'questions_errored': self.questions_errored,
                'mean_content_score': round(self.mean_content_score, 4),
                'mean_overall_score': round(self.mean_overall_score, 4),
                'mean_source_accuracy': round(self.mean_source_accuracy, 4),
                'mean_response_time_ms': round(self.mean_response_time_ms, 2),
                'unanswerable_accuracy': round(self.unanswerable_accuracy, 4),
                'total_evaluation_time_s': round(self.total_evaluation_time_s, 2),
            },
            'scores_by_difficulty': {
                k: {kk: round(vv, 4) for kk, vv in v.items()}
                for k, v in self.scores_by_difficulty.items()
            },
            'scores_by_category': {
                k: {kk: round(vv, 4) for kk, vv in v.items()}
                for k, v in self.scores_by_category.items()
            },
            'question_scores': [
                {
                    'id': qs.question_id,
                    'difficulty': qs.difficulty,
                    'category': qs.category,
                    'content_score': round(qs.content_score, 4),
                    'overall_score': round(qs.overall_score, 4),
                    'response_time_ms': round(qs.response_time_ms, 2),
                    'is_answerable': qs.is_answerable,
                    'error': qs.error,
                }
                for qs in self.question_scores
            ]
        }


# ============================================================================
# Main Evaluator
# ============================================================================

class RAGEvaluator:
    """Main evaluator for RAG system submissions."""

    def __init__(
        self,
        knowledge_base_path: str,
        questions_path: Optional[str] = None,
        use_semantic_similarity: bool = True
    ):
        self.knowledge_base_path = Path(knowledge_base_path)

        # Load questions
        if questions_path is None:
            questions_path = self.knowledge_base_path / 'test_questions.json'

        with open(questions_path, 'r') as f:
            data = json.load(f)
            self.questions = data['test_questions']
            self.questions_metadata = data.get('metadata', {})

        # Initialize metrics
        self.metrics = EvaluationMetrics(use_semantic_similarity=use_semantic_similarity)

        print(f"Loaded {len(self.questions)} test questions")

    def load_submission(self, submission_path: str):
        """Load a submission module and instantiate the RAG system."""
        spec = importlib.util.spec_from_file_location("submission", submission_path)
        module = importlib.util.module_from_spec(spec)
        sys.modules["submission"] = module
        spec.loader.exec_module(module)

        if not hasattr(module, 'RAGSystem'):
            raise ValueError("Submission must define a RAGSystem class")

        print(f"Initializing RAG system from {submission_path}...")
        rag_system = module.RAGSystem(str(self.knowledge_base_path))

        if not hasattr(rag_system, 'query'):
            raise ValueError("RAGSystem must have a query method")

        return rag_system

    def filter_questions(
        self,
        difficulty: Optional[str] = None,
        category: Optional[str] = None,
        answerable_only: bool = False,
        limit: Optional[int] = None
    ) -> list[dict]:
        """Filter questions based on criteria."""
        filtered = self.questions

        if difficulty:
            difficulties = difficulty.split(',')
            filtered = [q for q in filtered if q['difficulty'] in difficulties]

        if category:
            categories = category.split(',')
            filtered = [q for q in filtered if q['category'] in categories]

        if answerable_only:
            filtered = [q for q in filtered if q.get('answerable', True)]

        if limit:
            filtered = filtered[:limit]

        return filtered

    def evaluate(
        self,
        rag_system,
        questions: Optional[list[dict]] = None,
        verbose: bool = False
    ) -> EvaluationResults:
        """Run evaluation on a RAG system."""

        if questions is None:
            questions = self.questions

        results = EvaluationResults(total_questions=len(questions))
        start_time = time.time()

        # Track scores by difficulty and category
        difficulty_scores = defaultdict(list)
        category_scores = defaultdict(list)
        unanswerable_scores = []

        # Iterate through questions
        iterator = tqdm(questions, desc="Evaluating") if TQDM_AVAILABLE else questions

        for q in iterator:
            try:
                # Query the RAG system
                query_start = time.time()
                response = rag_system.query(q['question'])
                query_time_ms = (time.time() - query_start) * 1000

                # Parse response
                if isinstance(response, dict):
                    result = QueryResult.from_dict(response)
                elif isinstance(response, str):
                    result = QueryResult(answer=response)
                else:
                    result = QueryResult(answer=str(response))

                # Score the response
                score = score_question(q, result, query_time_ms, self.metrics)
                results.questions_answered += 1

            except Exception as e:
                # Handle errors gracefully
                score = QuestionScore(
                    question_id=q['id'],
                    question=q['question'],
                    difficulty=q['difficulty'],
                    category=q['category'],
                    response="",
                    ground_truth=q['ground_truth_answer'],
                    sources_provided=[],
                    sources_expected=q.get('source_documents', []),
                    response_time_ms=0,
                    is_answerable=q.get('answerable', True),
                    error=str(e)
                )
                results.questions_errored += 1

                if verbose:
                    print(f"\nError on question {q['id']}: {e}")

            results.question_scores.append(score)

            # Track by difficulty and category
            difficulty_scores[score.difficulty].append(score)
            category_scores[score.category].append(score)

            if not score.is_answerable:
                unanswerable_scores.append(score)

            if verbose and not TQDM_AVAILABLE:
                print(f"  {q['id']}: {score.overall_score:.3f}")

        # Compute aggregate statistics
        valid_scores = [s for s in results.question_scores if s.error is None]

        if valid_scores:
            results.mean_content_score = sum(s.content_score for s in valid_scores) / len(valid_scores)
            results.mean_overall_score = sum(s.overall_score for s in valid_scores) / len(valid_scores)
            results.mean_source_accuracy = sum(s.source_accuracy for s in valid_scores) / len(valid_scores)
            results.mean_response_time_ms = sum(s.response_time_ms for s in valid_scores) / len(valid_scores)

        if unanswerable_scores:
            results.unanswerable_accuracy = sum(s.unanswerable_score for s in unanswerable_scores) / len(unanswerable_scores)

        # Scores by difficulty
        for diff, scores in difficulty_scores.items():
            valid = [s for s in scores if s.error is None]
            if valid:
                results.scores_by_difficulty[diff] = {
                    'count': len(valid),
                    'mean_content_score': sum(s.content_score for s in valid) / len(valid),
                    'mean_overall_score': sum(s.overall_score for s in valid) / len(valid),
                }

        # Scores by category
        for cat, scores in category_scores.items():
            valid = [s for s in scores if s.error is None]
            if valid:
                results.scores_by_category[cat] = {
                    'count': len(valid),
                    'mean_content_score': sum(s.content_score for s in valid) / len(valid),
                    'mean_overall_score': sum(s.overall_score for s in valid) / len(valid),
                }

        results.total_evaluation_time_s = time.time() - start_time

        return results

    def print_results(self, results: EvaluationResults):
        """Print evaluation results in a readable format."""
        print("\n" + "=" * 60)
        print("EVALUATION RESULTS")
        print("=" * 60)

        print(f"\nSummary:")
        print(f"  Total questions:     {results.total_questions}")
        print(f"  Questions answered:  {results.questions_answered}")
        print(f"  Questions errored:   {results.questions_errored}")
        print(f"  Evaluation time:     {results.total_evaluation_time_s:.2f}s")

        print(f"\nOverall Scores:")
        print(f"  Mean Content Score:    {results.mean_content_score:.4f}")
        print(f"  Mean Overall Score:    {results.mean_overall_score:.4f}")
        print(f"  Mean Source Accuracy:  {results.mean_source_accuracy:.4f}")
        print(f"  Unanswerable Accuracy: {results.unanswerable_accuracy:.4f}")
        print(f"  Mean Response Time:    {results.mean_response_time_ms:.2f}ms")

        print(f"\nScores by Difficulty:")
        for diff in ['easy', 'medium', 'hard', 'adversarial']:
            if diff in results.scores_by_difficulty:
                data = results.scores_by_difficulty[diff]
                print(f"  {diff:12s}: {data['mean_overall_score']:.4f} (n={data['count']})")

        print(f"\nScores by Category:")
        for cat, data in sorted(results.scores_by_category.items()):
            print(f"  {cat:12s}: {data['mean_overall_score']:.4f} (n={data['count']})")

        # Show worst performing questions
        print(f"\nLowest Scoring Questions:")
        sorted_scores = sorted(
            [s for s in results.question_scores if s.error is None],
            key=lambda s: s.overall_score
        )[:5]
        for s in sorted_scores:
            print(f"  {s.question_id}: {s.overall_score:.4f} ({s.difficulty})")

        print("\n" + "=" * 60)


# ============================================================================
# Sample Submission (for testing)
# ============================================================================

class SampleRAGSystem:
    """
    A simple baseline RAG system for testing the evaluation harness.

    This is a basic keyword-matching system. Real submissions should
    implement proper document retrieval and language model generation.
    """

    def __init__(self, knowledge_base_path: str):
        self.kb_path = Path(knowledge_base_path)
        self.documents = {}
        self._load_documents()

    def _load_documents(self):
        """Load all markdown documents from the knowledge base."""
        for md_file in self.kb_path.rglob("*.md"):
            rel_path = md_file.relative_to(self.kb_path)
            with open(md_file, 'r', encoding='utf-8') as f:
                self.documents[str(rel_path)] = f.read()
        print(f"Loaded {len(self.documents)} documents")

    def query(self, question: str) -> dict:
        """Simple keyword-based search and response generation."""
        question_lower = question.lower()

        # Find relevant documents by keyword matching
        scored_docs = []
        for path, content in self.documents.items():
            content_lower = content.lower()
            # Count keyword matches
            words = set(re.findall(r'\b\w+\b', question_lower))
            matches = sum(1 for w in words if w in content_lower and len(w) > 3)
            if matches > 0:
                scored_docs.append((path, content, matches))

        # Sort by relevance
        scored_docs.sort(key=lambda x: x[2], reverse=True)

        if not scored_docs:
            return {
                'answer': "I couldn't find information about this in the knowledge base.",
                'sources': [],
                'confidence': 0.0
            }

        # Use top document
        top_path, top_content, _ = scored_docs[0]

        # Extract a relevant snippet (very basic)
        lines = top_content.split('\n')
        relevant_lines = []
        for i, line in enumerate(lines):
            line_lower = line.lower()
            if any(w in line_lower for w in question_lower.split() if len(w) > 3):
                # Get context around the matching line
                start = max(0, i - 1)
                end = min(len(lines), i + 3)
                relevant_lines.extend(lines[start:end])
                if len(relevant_lines) > 10:
                    break

        if relevant_lines:
            answer = ' '.join(relevant_lines[:5])
        else:
            # Fall back to first few lines after the title
            answer = ' '.join(lines[2:7])

        # Clean up the answer
        answer = re.sub(r'\s+', ' ', answer).strip()
        answer = answer[:500]  # Limit length

        return {
            'answer': answer,
            'sources': [top_path] + [p for p, _, _ in scored_docs[1:3]],
            'confidence': min(scored_docs[0][2] / 10, 1.0)
        }


# ============================================================================
# CLI Interface
# ============================================================================

def main():
    parser = argparse.ArgumentParser(
        description='Evaluate RAG system submissions against NovaTech knowledge base',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run with sample baseline system
  python evaluate.py --sample

  # Evaluate a submission
  python evaluate.py --submission my_rag_system.py

  # Evaluate only easy questions
  python evaluate.py --submission my_rag_system.py --difficulty easy

  # Evaluate with detailed output
  python evaluate.py --submission my_rag_system.py --verbose --output results.json

  # Limit to 10 questions for quick testing
  python evaluate.py --submission my_rag_system.py --limit 10
        """
    )

    parser.add_argument(
        '--submission', '-s',
        type=str,
        help='Path to submission Python file with RAGSystem class'
    )

    parser.add_argument(
        '--sample',
        action='store_true',
        help='Run evaluation with the sample baseline system'
    )

    parser.add_argument(
        '--knowledge-base', '-kb',
        type=str,
        default='.',
        help='Path to the knowledge base directory (default: current directory)'
    )

    parser.add_argument(
        '--questions', '-q',
        type=str,
        help='Path to test questions JSON file (default: <kb>/test_questions.json)'
    )

    parser.add_argument(
        '--difficulty', '-d',
        type=str,
        help='Filter by difficulty: easy, medium, hard, adversarial (comma-separated)'
    )

    parser.add_argument(
        '--category', '-c',
        type=str,
        help='Filter by category: hr, it, product, compliance, company (comma-separated)'
    )

    parser.add_argument(
        '--answerable-only',
        action='store_true',
        help='Only evaluate answerable questions (exclude adversarial)'
    )

    parser.add_argument(
        '--limit', '-l',
        type=int,
        help='Limit number of questions to evaluate'
    )

    parser.add_argument(
        '--output', '-o',
        type=str,
        help='Output file for detailed results (JSON)'
    )

    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Print verbose output during evaluation'
    )

    parser.add_argument(
        '--no-semantic',
        action='store_true',
        help='Disable semantic similarity scoring (faster, but less accurate)'
    )

    args = parser.parse_args()

    # Validate arguments
    if not args.submission and not args.sample:
        parser.error("Either --submission or --sample is required")

    # Initialize evaluator
    evaluator = RAGEvaluator(
        knowledge_base_path=args.knowledge_base,
        questions_path=args.questions,
        use_semantic_similarity=not args.no_semantic
    )

    # Load or create RAG system
    if args.sample:
        print("Using sample baseline RAG system...")
        rag_system = SampleRAGSystem(args.knowledge_base)
    else:
        rag_system = evaluator.load_submission(args.submission)

    # Filter questions
    questions = evaluator.filter_questions(
        difficulty=args.difficulty,
        category=args.category,
        answerable_only=args.answerable_only,
        limit=args.limit
    )

    print(f"\nEvaluating {len(questions)} questions...")

    # Run evaluation
    results = evaluator.evaluate(rag_system, questions, verbose=args.verbose)

    # Print results
    evaluator.print_results(results)

    # Save detailed results if requested
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(results.to_dict(), f, indent=2)
        print(f"\nDetailed results saved to {args.output}")

    # Return exit code based on overall score
    # Score >= 0.5 is passing
    if results.mean_overall_score >= 0.5:
        return 0
    else:
        return 1


if __name__ == '__main__':
    sys.exit(main())
