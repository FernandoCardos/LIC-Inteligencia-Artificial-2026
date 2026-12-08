# utils/fetch_docs.py
from __future__ import annotations
import os
from pathlib import Path
import requests
from bs4 import BeautifulSoup

# Asegurar que la carpeta data/ exista
DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)


def download_pdf_datasheet(url: str, custom_filename: str | None = None) -> None:
    """Descarga un archivo PDF (datasheet) directamente desde una URL

    y lo guarda en la carpeta data/.
    """
    try:
        print(f"📥 Descargando PDF desde: {url}...")
        response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
        response.raise_for_status()

        # Determinar el nombre del archivo
        if custom_filename:
            filename = custom_filename if custom_filename.endswith(".pdf") else f"{custom_filename}.pdf"
        else:
            filename = url.split("/")[-1].split("?")[0]
            if not filename.endswith(".pdf"):
                filename = "documento_tecnico.pdf"

        file_path = DATA_DIR / filename
        with open(file_path, "wb") as f:
            f.write(response.content)
        
        print(f"✅ PDF guardado exitosamente en: {file_path}")
    except Exception as e:
        print(f"❌ Error al descargar el PDF {url}: {e}")


def scrape_web_to_markdown(url: str, filename_md: str) -> None:
    """Extrae el contenido de texto principal de una página web técnica,

    lo limpia y lo guarda como un archivo Markdown (.md) en la carpeta data/.
    """
    try:
        print(f"🌐 Scrapeando página web: {url}...")
        response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # Remover elementos basura (scripts, estilos, navegación, pies de página)
        for element in soup(["script", "style", "nav", "footer", "header", "aside"]):
            element.decompose()

        # Extraer título y cuerpo principal
        title = soup.title.string if soup.title else "Documento Técnico"
        
        # Buscar encabezados y párrafos para armar un Markdown estructurado
        md_content = f"# {title.strip()}\n\n*Fuente original: {url}*\n\n"
        
        for elem in soup.find_all(["h1", "h2", "h3", "p", "li", "table"]):
            if elem.name == "h1":
                md_content += f"\n# {elem.get_text(strip=True)}\n"
            elif elem.name == "h2":
                md_content += f"\n## {elem.get_text(strip=True)}\n"
            elif elem.name == "h3":
                md_content += f"\n### {elem.get_text(strip=True)}\n"
            elif elem.name == "p":
                text = elem.get_text(strip=True)
                if text:
                    md_content += f"\n{text}\n"
            elif elem.name == "li":
                text = elem.get_text(strip=True)
                if text:
                    md_content += f"* {text}\n"
            elif elem.name == "table":
                # Convertir tablas básicas a texto estructurado
                md_content += f"\n```text\n{elem.get_text(separator=' | ', strip=True)}\n```\n"

        file_path = DATA_DIR / (filename_md if filename_md.endswith(".md") else f"{filename_md}.md")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(md_content)

        print(f"✅ Markdown generado exitosamente en: {file_path}")
    except Exception as e:
        print(f"❌ Error al scrapear la web {url}: {e}")


if __name__ == "__main__":
    print("--- Utilidad de Adquisición de Documentos RAG ---")
    
    # Ejemplo 1: Descargar un PDF técnico directo (ej. datasheet o nota de aplicación)
    # download_pdf_datasheet("https://www.ti.com/lit/ds/symlink/lm741.pdf", "datasheet_lm741.pdf")

    # Ejemplo 2: Scrapear una página web de especificaciones y guardarla como Markdown
    # scrape_web_to_markdown("https://es.wikipedia.org/wiki/Diodo_emisor_de_luz", "diodo_led_wiki.md")
    
    print("Modifica el script o impórtalo para automatizar descargas masivas.")