# Sistema RAG: Asistente de Física de Semiconductores ⚡

Proyecto de Inteligencia Artificial basado en una arquitectura de **Generación Aumentada por Recuperación (RAG)**. El sistema permite consultar apuntes técnicos sobre física de semiconductores y dispositivos electrónicos mediante búsqueda semántica local y generación de respuestas ancladas con citas, evitando alucinaciones cuando no existe evidencia suficiente en los documentos.

---

## 🛠️ Stack Tecnológico y Dependencias

* **Backend / API:** FastAPI + Uvicorn (Puerto `8000`)
* **Interfaz de Usuario (UI):** Streamlit (Puerto `8501`)
* **Base de Datos Vectorial:** ChromaDB (persistencia local en disco en la carpeta `chroma/`)
* **Inteligencia Artificial:** Google GenAI SDK (`google-genai`)
  * *Modelo de Embeddings:* `gemini-embedding-001`
  * *Modelo Generativo:* `gemini-3.5-flash-lite`

### Librerías principales (`requirements.txt`)
* `fastapi`
* `uvicorn`
* `streamlit`
* `chromadb`
* `google-genai`
* `python-dotenv`
* `pydantic`
* `requests`

---

## 📁 Estructura del Proyecto

```text
rag-app/
├── app/
│   ├── main.py          # Servidor FastAPI con endpoints /health, /ingest y /question
│   ├── chunk.py         # Lectura de documentos (.md / .txt) y división en fragmentos (chunks)
│   ├── embed.py         # Conexión con Google AI para generar los vectores embeddings
│   ├── store.py         # Gestión de ChromaDB y búsqueda por similitud (top-k)
│   └── generate.py      # Construcción del prompt, citas [n] y lógica de abstención
├── ui/
│   └── streamlit_app.py # Interfaz web interactiva para ingestar y consultar
├── data/                # Documentos fuente (.md / .txt) que conforman el corpus
├── chroma/              # Base de datos vectorial local generada tras la ingesta
├── .env                 # Variables de entorno (contiene GOOGLE_API_KEY)
└── requirements.txt     # Lista de dependencias de Python
```

---

## 🚀 Instalación y Configuración

### 1. Preparar el entorno virtual
Abre una terminal en la carpeta raíz del proyecto (`rag-app/`) y crea un entorno virtual aislado:

```bash
python -m venv venv
```

Activa el entorno virtual según tu sistema operativo:
* **macOS / Linux:**
  ```bash
  source venv/bin/activate
  ```
* **Windows:**
  ```bash
  venv\Scripts\activate
  ```

### 2. Instalar dependencias
Con el entorno virtual activo, instala todos los paquetes necesarios:

```bash
pip install -r requirements.txt
```

### 3. Configurar la API Key de Google AI
1. Genera una clave gratuita en [Google AI Studio](https://aistudio.google.com/apikey).
2. Crea un archivo llamado `.env` en la raíz del proyecto y añade tu clave con el siguiente formato:
   ```env
   GOOGLE_API_KEY=tu_clave_api_aqui
   ```

---

## 💻 Ejecución del Proyecto

Debido a que el sistema separa el backend de la interfaz gráfica, es necesario ejecutar **dos procesos simultáneamente** en dos pestañas o ventanas distintas de la terminal (ambas con el entorno virtual `venv` activado).

### Terminal 1: Iniciar el Backend (FastAPI)
Ejecuta el servidor ASGI en el puerto `8000`:

```bash
uvicorn app.main:app --reload --port 8000
```
* **Verificación:** Puedes comprobar que el servidor está activo abriendo `http://127.0.0.1:8000/docs` en el navegador para ver la documentación interactiva (Swagger UI) de los endpoints `/health`, `/ingest` y `/question`.

### Terminal 2: Iniciar la Interfaz Web (Streamlit)
En una segunda terminal, levanta la aplicación visual en el puerto `8501`:

```bash
streamlit run ui/streamlit_app.py
```
* **Verificación:** Se abrirá automáticamente una pestaña en tu navegador en `http://localhost:8501`.

---

## 🧪 Flujo de Uso y Funcionamiento

1. **Verificar Conexión:** En la barra lateral de Streamlit, presiona **"Verificar Estado del Servidor"** para confirmar comunicación con FastAPI (`/health`) y revisar cuántos vectores hay actualmente indexados.
2. **Ingesta de Documentos:** Haz clic en **"Ejecutar Ingesta (/ingest)"**. El backend leerá todos los archivos `.md` y `.txt` dentro de `data/`, los dividirá en bloques de **300 palabras con un solapamiento de 50 palabras**, calculará sus embeddings con `gemini-embedding-001` y los almacenará en ChromaDB.
3. **Consultas Técnicas con Citas:** Escribe una pregunta en el campo principal (por ejemplo: *"¿Qué es un diodo o una unión p-n?"*) y ajusta el parámetro `top_k` (cantidad de fragmentos a recuperar). El sistema devolverá la respuesta generada por `gemini-3.5-flash-lite` acompañada de las citas `[1]`, `[2]`, etc., y un menú desplegable con el texto exacto y el puntaje (*score*) de cada fuente.
4. **Criterio de Abstención:** Si se realiza una pregunta ajena al contenido de la carpeta `data/`, el modelo tiene instrucciones estrictas de no utilizar conocimiento externo ni inventar datos, respondiendo explícitamente que no cuenta con evidencia suficiente (`abstained: true`).