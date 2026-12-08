# app/main.py
from __future__ import annotations
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.chunk import load_corpus_docs, chunk_text
from app.store import VectorStore
from app.generate import generate_rag_answer

app = FastAPI(
    title="RAG Semiconductores API",
    version="1.0.0",
    description="API de Recuperación y Generación Aumentada para física de semiconductores."
)

# Configurar CORS para permitir peticiones desde Streamlit u otros clientes
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inicializar la base de datos vectorial local
vector_store = VectorStore(persist_dir="chroma")


class QuestionRequest(BaseModel):
    question: str
    top_k: int = 3


@app.get("/health")
def health_check():
    """Endpoint de verificación de estado del servidor."""
    return {
        "status": "healthy",
        "vector_count": vector_store.count()
    }


@app.post("/ingest")
def ingest_corpus():
    """Carga los documentos de la carpeta data/, los fragmenta e indexa en ChromaDB."""
    try:
        docs = load_corpus_docs("/Users/fernandocardos/Documents/proyecto-chatbot/rag-app/data")
        if not docs:
            raise HTTPException(status_code=404, detail="No se encontraron documentos en la carpeta data/")

        total_chunks = 0
        for doc in docs:
            chunks = chunk_text(doc["text"], source_name=doc["source"], chunk_words=300, overlap=50)
            vector_store.add_chunks(chunks)
            total_chunks += len(chunks)

        return {
            "message": "Corpus indexado exitosamente en ChromaDB",
            "documents_processed": len(docs),
            "total_chunks_indexed": total_chunks,
            "total_in_db": vector_store.count()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/question")
def question_rag(req: QuestionRequest):
    """Ejecuta la búsqueda semántica y genera la respuesta anclada con Gemini."""
    try:
        if not req.question.strip():
            raise HTTPException(status_code=400, detail="La consulta no puede estar vacía.")

        # 1. Recuperar los chunks más relevantes de ChromaDB
        results = vector_store.question(req.question, top_k=req.top_k)

        # 2. Generar la respuesta usando Gemini
        answer_data = generate_rag_answer(req.question, results)

        return {
            "question": req.question,
            "answer": answer_data["answer"],
            "citations": answer_data["citations"],
            "abstained": answer_data["abstained"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))