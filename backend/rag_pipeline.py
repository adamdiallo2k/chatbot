"""
RAG (Retrieval-Augmented Generation) Pipeline
Uses LlamaParse for document parsing, FAISS for vector storage, and GPT-4o for generation.
"""

import os
from typing import List, Optional
from pathlib import Path

from llama_index.core import (
    VectorStoreIndex,
    SimpleDirectoryReader,
    StorageContext,
    load_index_from_storage,
    Settings
)
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.llms.openai import OpenAI
from llama_parse import LlamaParse
from dotenv import load_dotenv

load_dotenv()

# Configuration
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
LLAMA_CLOUD_API_KEY = os.getenv('LLAMA_CLOUD_API_KEY')
DOCUMENTS_DIR = os.getenv('DOCUMENTS_DIR', './documents')
INDEX_STORAGE_DIR = os.getenv('INDEX_STORAGE_DIR', './storage')

# Global RAG components
_index: Optional[VectorStoreIndex] = None
_query_engine = None


def initialize_rag_pipeline(force_rebuild: bool = False):
    """
    Initialize the RAG pipeline.

    Args:
        force_rebuild: If True, rebuild the index even if storage exists

    This function:
    1. Configures LlamaIndex settings (LLM, embeddings, chunking)
    2. Either loads existing index or builds new one from documents
    3. Creates a query engine for answering questions
    """
    global _index, _query_engine

    print("🚀 Initializing RAG pipeline...")

    # Configure LlamaIndex settings
    Settings.llm = OpenAI(
        model="gpt-4o",
        api_key=OPENAI_API_KEY,
        temperature=0.7
    )

    Settings.embed_model = OpenAIEmbedding(
        model="text-embedding-3-small",
        api_key=OPENAI_API_KEY
    )

    Settings.node_parser = SentenceSplitter(
        chunk_size=512,
        chunk_overlap=50
    )

    # Check if we should rebuild or load existing index
    storage_path = Path(INDEX_STORAGE_DIR)
    documents_path = Path(DOCUMENTS_DIR)

    # Create directories if they don't exist
    documents_path.mkdir(exist_ok=True)

    if not force_rebuild and storage_path.exists():
        try:
            print("📂 Loading existing index from storage...")
            storage_context = StorageContext.from_defaults(persist_dir=str(storage_path))
            _index = load_index_from_storage(storage_context)
            print("✅ Index loaded successfully")
        except Exception as e:
            print(f"⚠️  Failed to load index: {e}")
            print("🔨 Building new index...")
            _index = _build_index_from_documents(documents_path, storage_path)
    else:
        print("🔨 Building new index from documents...")
        _index = _build_index_from_documents(documents_path, storage_path)

    # Create query engine
    _query_engine = _index.as_query_engine(
        similarity_top_k=5,
        response_mode="compact"
    )

    print("✅ RAG pipeline initialized successfully")


def _build_index_from_documents(documents_path: Path, storage_path: Path) -> VectorStoreIndex:
    """
    Build a new vector index from documents in the documents directory.

    Args:
        documents_path: Path to directory containing documents
        storage_path: Path where index will be persisted

    Returns:
        VectorStoreIndex instance
    """
    # Check if documents directory has files
    doc_files = list(documents_path.glob('*'))
    doc_files = [f for f in doc_files if f.is_file() and not f.name.startswith('.')]

    if not doc_files:
        print(f"⚠️  No documents found in {documents_path}")
        print("📝 Creating empty index...")
        # Create empty index
        index = VectorStoreIndex([])
    else:
        print(f"📄 Found {len(doc_files)} documents to index")

        # Configure LlamaParse for document parsing
        parser = LlamaParse(
            api_key=LLAMA_CLOUD_API_KEY,
            result_type="markdown",
            verbose=True
        )

        # Load documents using LlamaParse
        file_extractor = {
            ".pdf": parser,
            ".docx": parser,
        }

        reader = SimpleDirectoryReader(
            input_dir=str(documents_path),
            file_extractor=file_extractor,
            recursive=True
        )

        print("📖 Loading and parsing documents...")
        documents = reader.load_data()
        print(f"✅ Loaded {len(documents)} document chunks")

        # Create index
        print("🔨 Building vector index...")
        index = VectorStoreIndex.from_documents(documents)

    # Persist index to disk
    print(f"💾 Persisting index to {storage_path}...")
    storage_path.mkdir(exist_ok=True)
    index.storage_context.persist(persist_dir=str(storage_path))

    return index


def query_rag(question: str) -> str:
    """
    Query the RAG pipeline with a question.

    Args:
        question: User's question

    Returns:
        Answer from the RAG system

    Raises:
        RuntimeError: If RAG pipeline hasn't been initialized
    """
    global _query_engine

    if _query_engine is None:
        raise RuntimeError(
            "RAG pipeline not initialized. Call initialize_rag_pipeline() first."
        )

    print(f"❓ Query: {question}")

    try:
        response = _query_engine.query(question)
        answer = str(response)
        print(f"✅ Generated answer ({len(answer)} chars)")
        return answer
    except Exception as e:
        print(f"❌ Error querying RAG: {e}")
        return (
            "Je suis désolé, j'ai rencontré une erreur en essayant de répondre "
            "à votre question. Veuillez réessayer ou reformuler votre question."
        )


def add_documents_to_index(file_paths: List[str]):
    """
    Add new documents to the existing index.

    Args:
        file_paths: List of file paths to add

    Note: This requires rebuilding the index. In production, consider using
    an incremental update strategy.
    """
    global _index

    if _index is None:
        raise RuntimeError(
            "RAG pipeline not initialized. Call initialize_rag_pipeline() first."
        )

    print(f"📄 Adding {len(file_paths)} new documents to index...")

    # For simplicity, we'll rebuild the entire index
    # In production, implement incremental updates
    initialize_rag_pipeline(force_rebuild=True)

    print("✅ Documents added successfully")


def get_rag_stats() -> dict:
    """
    Get statistics about the RAG index.

    Returns:
        Dictionary with index statistics
    """
    global _index

    if _index is None:
        return {
            'initialized': False,
            'document_count': 0,
            'node_count': 0
        }

    # Get document store
    docstore = _index.docstore

    return {
        'initialized': True,
        'document_count': len(docstore.docs),
        'node_count': len(_index.index_struct.nodes_dict) if hasattr(_index.index_struct, 'nodes_dict') else 'N/A',
        'storage_dir': INDEX_STORAGE_DIR,
        'documents_dir': DOCUMENTS_DIR
    }


if __name__ == '__main__':
    """
    Run this script directly to initialize/rebuild the RAG index.

    Usage:
        python rag_pipeline.py
    """
    print("=" * 60)
    print("RAG Pipeline Initialization Script")
    print("=" * 60)

    try:
        initialize_rag_pipeline(force_rebuild=True)

        # Print stats
        stats = get_rag_stats()
        print("\n" + "=" * 60)
        print("RAG Pipeline Statistics:")
        print("=" * 60)
        for key, value in stats.items():
            print(f"  {key}: {value}")
        print("=" * 60)

        # Test query
        print("\n🧪 Testing RAG pipeline with sample query...")
        test_question = "Qu'est-ce qu'Actual?"
        answer = query_rag(test_question)
        print(f"\nQ: {test_question}")
        print(f"A: {answer}\n")

    except Exception as e:
        print(f"\n❌ Error: {e}")
