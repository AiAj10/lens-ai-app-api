"""ChromaDB vector store client for RAG pipeline."""

import chromadb
from chromadb.config import Settings as ChromaSettings
from sentence_transformers import SentenceTransformer

from app.config import settings

_client = None
_embedding_model = None
COLLECTION_NAME = "lens_ai_documents"


def get_embedding_model() -> SentenceTransformer:
    """Get or create the embedding model."""
    global _embedding_model
    if _embedding_model is None:
        _embedding_model = SentenceTransformer(settings.embedding_model)
    return _embedding_model


def get_chroma_client() -> chromadb.ClientAPI:
    """Get or create ChromaDB persistent client."""
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(
            path=settings.chroma_persist_dir,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
    return _client


def get_collection() -> chromadb.Collection:
    """Get or create the documents collection."""
    client = get_chroma_client()
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Generate embeddings for a list of texts."""
    model = get_embedding_model()
    embeddings = model.encode(texts, show_progress_bar=False)
    return embeddings.tolist()


def add_documents(
    doc_ids: list[str],
    texts: list[str],
    metadatas: list[dict],
) -> None:
    """Add documents to the vector store."""
    collection = get_collection()
    embeddings = embed_texts(texts)
    collection.add(
        ids=doc_ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas,
    )


def search_documents(query: str, n_results: int = 5) -> list[dict]:
    """Search documents using KNN similarity search."""
    collection = get_collection()
    query_embedding = embed_texts([query])[0]
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        include=["documents", "metadatas", "distances"],
    )
    docs = []
    for i in range(len(results["ids"][0])):
        docs.append({
            "id": results["ids"][0][i],
            "content": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "distance": results["distances"][0][i],
        })
    return docs
