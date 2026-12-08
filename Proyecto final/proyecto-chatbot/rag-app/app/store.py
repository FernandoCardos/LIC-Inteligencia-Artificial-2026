from __future__ import annotations
from pathlib import Path
import chromadb
from chromadb import Documents, EmbeddingFunction, Embeddings
from app.embed import get_embeddings_batch


class GeminiEmbeddingFunction(EmbeddingFunction):
    """Función de embedding personalizada compatible con ChromaDB

    que utiliza la API de Google GenAI.
    """

    def __call__(self, input: Documents) -> Embeddings:
        return get_embeddings_batch(list(input))


class VectorStore:

    def __init__(self, persist_dir: str = "chroma", collection_name: str = "semiconductores_rag"):
        self.persist_path = str(Path(persist_dir).resolve())
        self.client = chromadb.PersistentClient(path=self.persist_path)
        self.embedding_fn = GeminiEmbeddingFunction()
        
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=self.embedding_fn,
        )

    def add_chunks(self, chunks: list) -> int:
        """Agrega una lista de chunks a ChromaDB con sus textos, IDs y metadatos."""
        if not chunks:
            return 0

        documents = [c.text for c in chunks]
        ids = [c.id for c in chunks]
        metadatas = [{"source": c.source, "chunk_index": c.chunk_index} for c in chunks]

        self.collection.upsert(
            documents=documents,
            ids=ids,
            metadatas=metadatas,
        )
        return len(chunks)

    def question(self, question_text: str, top_k: int = 3) -> dict:
        """Busca los top_k chunks más similares a la pregunta del usuario."""
        results = self.collection.query(
            query_texts=[question_text],
            n_results=top_k,
        )
        return results

    def count(self) -> int:
        return self.collection.count()