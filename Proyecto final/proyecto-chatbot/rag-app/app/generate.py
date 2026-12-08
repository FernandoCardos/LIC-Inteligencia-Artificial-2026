# app/generate.py
from __future__ import annotations
import os
from dotenv import load_dotenv, find_dotenv
from google import genai

load_dotenv(find_dotenv())
client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

# Modelo solicitado y configurado para evitar restricciones de modelos anteriores
GENERATION_MODEL = "gemini-3.5-flash-lite"


def generate_rag_answer(question: str, retrieved_results: dict, min_score_threshold: float = 0.3) -> dict:
    """Toma la pregunta y los resultados de ChromaDB, construye el prompt

    y genera una respuesta anclada con citas o abstención.
    """
    documents = retrieved_results.get("documents", [[]])[0]
    metadatas = retrieved_results.get("metadatas", [[]])[0]
    distances = retrieved_results.get("distances", [[]])[0] if "distances" in retrieved_results else []

    if not documents:
        return {
            "answer": "No cuento con información en mi base de datos para responder a esta pregunta.",
            "citations": [],
            "abstained": True,
        }

    context_blocks = []
    citations = []

    for idx, (doc, meta) in enumerate(zip(documents, metadatas), start=1):
        source = meta.get("source", "desconocido")
        score = 1.0 - distances[idx - 1] if idx - 1 < len(distances) else 0.0
        
        context_blocks.append(f"[{idx}] (Fuente: {source})\n{doc}")
        citations.append({
            "id": idx,
            "source": source,
            "text": doc,
            "score": round(float(score), 4),
        })

    context_str = "\n\n".join(context_blocks)

    prompt = f"""
Eres un asistente académico experto en física de semiconductores y dispositivos electrónicos.
Responde a la PREGUNTA del usuario UTILIZANDO ÚNICAMENTE la EVIDENCIA DEL CONTEXTO proporcionado a continuación.

Reglas estrictas que DEBES cumplir obligatoriamente:
1. Responde en español de forma clara y profesional.
2. Cita las fuentes utilizando el formato de corchetes con el número de evidencia (ej. [1], [2]) cada vez que utilices un dato del texto.
3. Si la respuesta a la pregunta NO se encuentra en la evidencia del contexto, NO inventes información ni uses tus conocimientos generales previos. En su lugar, responde exactamente: "No tengo evidencia suficiente en los documentos para responder a esta pregunta." y marca que te has abstenido.

---
CONTEXTO DE EVIDENCIA:
{context_str}
---

PREGUNTA DEL USUARIO:
{question}
"""

    response = client.models.generate_content(
        model=GENERATION_MODEL,
        contents=prompt
    )

    answer_text = response.text.strip()

    abstained = False
    if "no tengo evidencia suficiente" in answer_text.lower() or "no cuento con información" in answer_text.lower():
        abstained = True

    return {
        "answer": answer_text,
        "citations": citations,
        "abstained": abstained,
    }