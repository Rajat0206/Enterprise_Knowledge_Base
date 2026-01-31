#!/usr/bin/env python3
"""
NovaTech RAG System Submission Template

This template provides the interface you need to implement for your RAG system.
Modify the RAGSystem class to implement your retrieval and generation logic.

Usage:
    # Test your implementation
    python evaluate.py --submission submission_template.py --limit 10

Requirements:
    Your implementation should return accurate answers based on the NovaTech
    knowledge base documents, citing the source documents used.
"""

import os
from pathlib import Path
from typing import Optional


class RAGSystem:
    """
    Your RAG (Retrieval Augmented Generation) system implementation.

    This class must implement:
    1. __init__(knowledge_base_path: str) - Initialize with path to knowledge base
    2. query(question: str) -> dict - Process questions and return answers

    You may add additional methods and attributes as needed.
    """

    def __init__(self, knowledge_base_path: str):
        """
        Initialize your RAG system.

        This is where you should:
        - Load and index documents from the knowledge base
        - Initialize your embedding model
        - Set up your vector store
        - Initialize your language model

        Args:
            knowledge_base_path: Path to the novatech-kb directory containing
                                 all markdown documents organized in subdirectories.

        Directory structure:
            novatech-kb/
            ├── hr/
            │   ├── leave/
            │   ├── compensation/
            │   ├── employment/
            │   └── ...
            ├── it/
            │   ├── account-access/
            │   ├── hardware/
            │   └── ...
            ├── products/
            │   ├── cloudforge/
            │   ├── devpipeline/
            │   └── ...
            ├── compliance/
            ├── communications/
            ├── faqs/
            ├── metadata.json
            └── test_questions.json
        """
        self.kb_path = Path(knowledge_base_path)

        # TODO: Implement your initialization logic here
        # Example steps:
        # 1. Load all markdown documents
        # 2. Chunk documents into smaller pieces
        # 3. Generate embeddings for each chunk
        # 4. Store in a vector database

        self.documents = self._load_documents()
        print(f"Initialized RAG system with {len(self.documents)} documents")

    def _load_documents(self) -> dict[str, str]:
        """
        Load all markdown documents from the knowledge base.

        Returns:
            Dictionary mapping relative file paths to document contents
        """
        documents = {}

        for md_file in self.kb_path.rglob("*.md"):
            rel_path = str(md_file.relative_to(self.kb_path))
            try:
                with open(md_file, 'r', encoding='utf-8') as f:
                    documents[rel_path] = f.read()
            except Exception as e:
                print(f"Warning: Could not load {rel_path}: {e}")

        return documents

    def query(self, question: str) -> dict:
        """
        Process a question and return an answer based on the knowledge base.

        This method should:
        1. Retrieve relevant documents/chunks from the knowledge base
        2. Generate an answer using the retrieved context
        3. Return the answer with source citations

        Args:
            question: The user's question as a string

        Returns:
            A dictionary with the following keys:
            - 'answer' (str, required): The answer to the question.
              For unanswerable questions, indicate that the information
              is not available in the knowledge base.
            - 'sources' (list[str], required): List of source document paths
              that were used to generate the answer (relative to kb root).
              Example: ['hr/leave/parental_leave_policy.md']
            - 'confidence' (float, optional): Confidence score from 0 to 1.
              Use this to indicate how confident you are in the answer.

        Example return values:

        For an answerable question:
            {
                'answer': 'Primary caregivers receive 16 weeks of paid leave.',
                'sources': ['hr/leave/parental_leave_policy.md'],
                'confidence': 0.95
            }

        For an unanswerable question:
            {
                'answer': 'This information is not available in the knowledge base.',
                'sources': [],
                'confidence': 0.1
            }
        """
        # TODO: Implement your RAG logic here

        # Step 1: Retrieve relevant documents
        relevant_docs = self._retrieve(question)

        # Step 2: Generate answer from context
        answer, sources, confidence = self._generate(question, relevant_docs)

        return {
            'answer': answer,
            'sources': sources,
            'confidence': confidence
        }

    def _retrieve(self, question: str, top_k: int = 3) -> list[tuple[str, str]]:
        """
        Retrieve the most relevant documents for a question.

        TODO: Implement your retrieval logic here.

        Options to consider:
        - BM25 keyword search
        - Dense vector similarity search
        - Hybrid search combining both
        - Reranking retrieved results

        Args:
            question: The user's question
            top_k: Number of documents to retrieve

        Returns:
            List of (doc_path, doc_content) tuples
        """
        # Placeholder: simple keyword matching
        # Replace with proper vector similarity search

        question_words = set(question.lower().split())
        scored_docs = []

        for path, content in self.documents.items():
            content_lower = content.lower()
            score = sum(1 for w in question_words if w in content_lower)
            if score > 0:
                scored_docs.append((path, content, score))

        scored_docs.sort(key=lambda x: x[2], reverse=True)

        return [(path, content) for path, content, _ in scored_docs[:top_k]]

    def _generate(
        self,
        question: str,
        context_docs: list[tuple[str, str]]
    ) -> tuple[str, list[str], float]:
        """
        Generate an answer using retrieved context.

        TODO: Implement your generation logic here.

        Options to consider:
        - Use an LLM (GPT-4, Claude, Llama, etc.)
        - Use a smaller model fine-tuned for QA
        - Extract answers directly from context

        Args:
            question: The user's question
            context_docs: List of (doc_path, doc_content) tuples

        Returns:
            Tuple of (answer, source_paths, confidence)
        """
        if not context_docs:
            return (
                "I couldn't find information about this in the knowledge base.",
                [],
                0.1
            )

        # Placeholder: extract first paragraph from top document
        # Replace with proper LLM-based generation

        top_path, top_content = context_docs[0]

        # Very basic answer extraction
        lines = top_content.split('\n')
        answer_lines = []
        for line in lines:
            if line.strip() and not line.startswith('#'):
                answer_lines.append(line.strip())
                if len(answer_lines) >= 3:
                    break

        answer = ' '.join(answer_lines)
        sources = [path for path, _ in context_docs]
        confidence = 0.5

        return answer, sources, confidence


# ============================================================================
# Example Advanced Implementation (commented out)
# ============================================================================

"""
Here's an example of a more sophisticated implementation using
popular RAG libraries. Uncomment and modify as needed.

Requirements:
    pip install langchain chromadb sentence-transformers openai

from langchain.document_loaders import DirectoryLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import Chroma
from langchain.chat_models import ChatOpenAI
from langchain.chains import RetrievalQA


class RAGSystemAdvanced:
    def __init__(self, knowledge_base_path: str):
        self.kb_path = Path(knowledge_base_path)

        # Load documents
        loader = DirectoryLoader(
            str(self.kb_path),
            glob="**/*.md",
            loader_cls=TextLoader,
            loader_kwargs={'encoding': 'utf-8'}
        )
        documents = loader.load()

        # Split into chunks
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        chunks = splitter.split_documents(documents)

        # Create embeddings and vector store
        embeddings = HuggingFaceEmbeddings(
            model_name='sentence-transformers/all-MiniLM-L6-v2'
        )
        self.vectorstore = Chroma.from_documents(
            chunks,
            embeddings,
            persist_directory=str(self.kb_path / '.chroma')
        )

        # Create retrieval chain
        llm = ChatOpenAI(model='gpt-3.5-turbo', temperature=0)
        self.qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type='stuff',
            retriever=self.vectorstore.as_retriever(search_kwargs={'k': 3}),
            return_source_documents=True
        )

    def query(self, question: str) -> dict:
        result = self.qa_chain({'query': question})

        sources = list(set(
            doc.metadata.get('source', '').replace(str(self.kb_path) + '/', '')
            for doc in result.get('source_documents', [])
        ))

        return {
            'answer': result['result'],
            'sources': sources,
            'confidence': 0.8
        }
"""


# ============================================================================
# Local Testing
# ============================================================================

if __name__ == '__main__':
    # Quick local test
    import sys

    if len(sys.argv) > 1:
        kb_path = sys.argv[1]
    else:
        kb_path = '..'  # Assume running from evaluation directory

    print("Testing RAG system...")
    rag = RAGSystem(kb_path)

    test_questions = [
        "How many weeks of paid parental leave does a primary caregiver receive?",
        "What is the annual learning and development budget?",
        "What is the password minimum length requirement?",
        "What is NovaTech's pet policy?",  # Unanswerable
    ]

    for q in test_questions:
        print(f"\nQ: {q}")
        result = rag.query(q)
        print(f"A: {result['answer'][:200]}...")
        print(f"Sources: {result['sources']}")
        print(f"Confidence: {result['confidence']}")
