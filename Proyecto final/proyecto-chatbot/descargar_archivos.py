import json
import os
import re
import urllib.parse
import urllib.request

os.makedirs("proyecto_final/rag-app/data", exist_ok=True)

articulos = [
    ("01_semiconductor.md", "Semiconductor"),
    ("02_teoria_de_bandas.md", "Teoría de bandas"),
    ("03_union_pn.md", "Unión p-n"),
    ("04_diodo.md", "Diodo"),
    ("05_transistor_bipolar.md", "Transistor de unión bipolar"),
    ("06_mosfet.md", "MOSFET"),
]

for archivo, titulo in articulos:
  url = (
      "https://es.wikipedia.org/w/api.php?action=query&prop=extracts"
      f"&explaintext=1&titles={urllib.parse.quote(titulo)}&format=json"
  )
  req = urllib.request.Request(
      url, headers={"User-Agent": "ProyectoRAG-Ingenieria/1.0"}
  )
  with urllib.request.urlopen(req) as resp:
    data = json.loads(resp.read().decode("utf-8"))

  pagina = next(iter(data["query"]["pages"].values()))
  texto = pagina["extract"]

  # Convertir subtítulos de Wikipedia a Markdown estándar
  texto = re.sub(r"^===\s*(.+?)\s*===$", r"### \1", texto, flags=re.MULTILINE)
  texto = re.sub(r"^==\s*(.+?)\s*==$", r"## \1", texto, flags=re.MULTILINE)

  # Recortar secciones finales sin prosa (Referencias, Bibliografía, etc.)
  texto = re.split(
      r"\n## (?:Véase también|Referencias|Bibliografía|Enlaces externos)\b",
      texto,
  )[0].strip()

  ruta = os.path.join("proyecto_final/rag-app/data", archivo)
  with open(ruta, "w", encoding="utf-8") as f:
    f.write(f"# {titulo}\n\n{texto}\n")

  palabras = len(texto.split())
  print(f"Generado: {archivo} ({palabras} palabras de texto puro)")