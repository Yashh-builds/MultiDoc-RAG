
import uuid
import chromadb

from sentence_transformers import SentenceTransformer, CrossEncoder
from backend.config import EMBEDDING_MODEL, CHROMA_DB_PATH


# Lazy-loaded models
embedding_model = None
reranker = None

RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"


def get_embedding_model():
    global embedding_model

    if embedding_model is None:
        print("Loading embedding model...")
        embedding_model = SentenceTransformer(EMBEDDING_MODEL)

    return embedding_model


def get_reranker():
    global reranker

    if reranker is None:
        print("Loading Cross-Encoder reranker...")
        reranker = CrossEncoder(RERANKER_MODEL)

    return reranker


# Initialize persistent ChromaDB
client = chromadb.PersistentClient(path=CHROMA_DB_PATH)

collection = client.get_or_create_collection(
    name="multidoc_collection",
    metadata={"hnsw:space": "cosine"}
)


def index_chunks(chunks):
    """Generate embeddings and store document chunks."""

    if not chunks:
        return {"indexed_chunks": 0, "status": "no_chunks"}

    texts = [chunk["text"] for chunk in chunks]
    metadatas = [chunk["metadata"] for chunk in chunks]

    model = get_embedding_model()

    embeddings = model.encode(
        texts,
        show_progress_bar=True
    ).tolist()

    ids = [f"chunk_{uuid.uuid4().hex}" for _ in chunks]

    collection.add(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return {
        "indexed_chunks": len(chunks),
        "collection": collection.name,
        "status": "success"
    }


def search_chunks(query, top_k=5):
    """Search for semantically relevant document chunks."""

    total_chunks = collection.count()

    if total_chunks == 0:
        return {
            "ids": [[]],
            "documents": [[]],
            "metadatas": [[]],
            "distances": [[]]
        }

    model = get_embedding_model()
    query_embedding = model.encode([query]).tolist()

    return collection.query(
        query_embeddings=query_embedding,
        n_results=min(top_k, total_chunks)
    )


def search_all_chunks():
    """Retrieve all indexed document chunks."""

    results = collection.get(
        include=["documents", "metadatas"]
    )

    return {
        "ids": results["ids"],
        "documents": results["documents"],
        "metadatas": results["metadatas"]
    }


def search_chunks_by_document(
    query,
    top_k_per_document=8,
    final_top_k=10
):
    """Retrieve candidates and rerank them using a Cross-Encoder."""

    if not query or not query.strip():
        return []

    all_data = collection.get(include=["metadatas"])

    if not all_data["metadatas"]:
        return []

    sources = {
        metadata.get("source")
        for metadata in all_data["metadatas"]
        if metadata.get("source")
    }

    if not sources:
        return []

    model = get_embedding_model()
    query_embedding = model.encode([query]).tolist()

    candidates = []

    for source in sources:

        document_count = sum(
            1
            for metadata in all_data["metadatas"]
            if metadata.get("source") == source
        )

        results = collection.query(
            query_embeddings=query_embedding,
            n_results=min(top_k_per_document, document_count),
            where={"source": source}
        )

        for document, metadata, distance in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0]
        ):
            candidates.append({
                "text": document,
                "metadata": metadata,
                "distance": distance
            })

    if not candidates:
        return []

    rerank_model = get_reranker()

    pairs = [
        [query, candidate["text"]]
        for candidate in candidates
    ]

    scores = rerank_model.predict(pairs)

    for candidate, score in zip(candidates, scores):
        candidate["rerank_score"] = float(score)

    candidates.sort(
        key=lambda item: item["rerank_score"],
        reverse=True
    )

    return candidates[:final_top_k]


def list_documents():
    """Return uploaded documents and their indexed chunk counts."""

    results = collection.get(include=["metadatas"])

    documents = {}

    for metadata in results["metadatas"]:
        document_id = metadata.get(
            "document_id",
            metadata.get("source", "Unknown")
        )

        if document_id not in documents:
            documents[document_id] = {
                "document_id": document_id,
                "filename": metadata.get("source", "Unknown"),
                "file_type": metadata.get("file_type", "Unknown"),
                "total_chunks": 0
            }

        documents[document_id]["total_chunks"] += 1

    return list(documents.values())


def delete_document(document_id):
    """Delete all indexed chunks belonging to one document."""

    results = collection.get(
        where={"document_id": document_id},
        include=["metadatas"]
    )

    if not results["ids"]:
        results = collection.get(
            where={"source": document_id},
            include=["metadatas"]
        )

    if not results["ids"]:
        return 0

    deleted_count = len(results["ids"])
    collection.delete(ids=results["ids"])

    return deleted_count
