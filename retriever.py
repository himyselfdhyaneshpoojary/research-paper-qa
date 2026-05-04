import chromadb
from langchain_ollama import OllamaEmbeddings
from config import EMBED_MODEL, CHROMA_PATH, TOP_K


def get_chroma_client() -> chromadb.PersistentClient:
    return chromadb.PersistentClient(path=CHROMA_PATH)


def retrieve(query: str, k: int = TOP_K) -> list[dict]:
    client = get_chroma_client()
    collections = client.list_collections()
    if not collections:
        return []

    embeddings = OllamaEmbeddings(model=EMBED_MODEL)
    query_vector = embeddings.embed_query(query)

    all_results = []
    for col in collections:
        collection = client.get_collection(col.name)
        results = collection.query(query_embeddings=[query_vector], n_results=min(k, collection.count()))
        for i, doc in enumerate(results["documents"][0]):
            all_results.append({
                "text": doc,
                "source": results["metadatas"][0][i].get("source", col.name),
                "page": results["metadatas"][0][i].get("page", "?"),
                "distance": results["distances"][0][i],
            })

    all_results.sort(key=lambda x: x["distance"])
    return all_results[:k]


def list_collections() -> list[str]:
    client = get_chroma_client()
    return [col.name for col in client.list_collections()]
