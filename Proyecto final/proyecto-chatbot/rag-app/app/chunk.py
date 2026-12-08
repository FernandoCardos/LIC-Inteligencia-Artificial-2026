# app/chunk.py
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from pypdf import PdfReader


@dataclass
class Chunk:
    id: str
    text: str
    source: str
    chunk_index: int


def chunk_text(
    text: str, source_name: str, chunk_words: int = 300, overlap: int = 50
) -> list[Chunk]:
    """Divide un texto largo en chunks con solapamiento."""
    words = text.split()
    if not words:
        return []

    chunks = []
    start = 0
    chunk_idx = 0

    while start < len(words):
        end = start + chunk_words
        chunk_words_list = words[start:end]
        chunk_str = " ".join(chunk_words_list)

        chunk_id = f"{source_name}_chunk_{chunk_idx}"
        chunks.append(
            Chunk(
                id=chunk_id,
                text=chunk_str,
                source=source_name,
                chunk_index=chunk_idx,
            )
        )

        if end >= len(words):
            break

        start += chunk_words - overlap
        chunk_idx += 1

    return chunks


def extract_pdf_text(file_path: Path) -> str:
    """Extrae el texto de todas las páginas de un archivo PDF."""
    reader = PdfReader(str(file_path))
    pages_text = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages_text.append(text)
    return "\n".join(pages_text)


def load_corpus_docs(data_dir: str | Path) -> list[dict]:
    """Carga archivos .md, .txt y .pdf de la carpeta data/."""
    data_path = Path(data_dir)
    documents = []
    if not data_path.exists():
        return documents

    for file_path in sorted(data_path.glob("*.*")):
        ext = file_path.suffix.lower()
        content = ""
        
        if ext in [".md", ".txt"]:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
        elif ext == ".pdf":
            content = extract_pdf_text(file_path)
            
        if content.strip():
            documents.append({
                "title": file_path.stem,
                "source": file_path.name,
                "text": content,
            })
    return documents