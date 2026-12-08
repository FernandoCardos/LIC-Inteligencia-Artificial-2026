# readme_sistema_rag_semiconductores-2

# ⚡ Sistema RAG: Asistente Técnico de Física de Semiconductores y Electrónica

[Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)

[FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688?logo=fastapi&logoColor=white)

[Streamlit](https://img.shields.io/badge/Streamlit-1.32%2B-FF4B4B?logo=streamlit&logoColor=white)

[ChromaDB](https://img.shields.io/badge/ChromaDB-Vector%20Store-orange)

[Google GenAI](https://img.shields.io/badge/Google%20AI-Gemini%203.5%20Flash%20Lite-4285F4?logo=google&logoColor=white)

Este proyecto implementa una aplicación completa basada en la arquitectura de **Generación Aumentada por Recuperación (RAG - *Retrieval-Augmented Generation*)**, diseñada específicamente para responder consultas técnicas sobre **física de semiconductores, dispositivos electrónicos y hojas de datos (datasheets)**.

El objetivo principal del sistema es eliminar las alucinaciones de los Modelos de Lenguaje Grandes (LLMs) obligando al modelo generativo a responder **única y exclusivamente** a partir de la evidencia documental indexada en una base de datos vectorial local, citando exactamente las fuentes utilizadas o absteniéndose formalmente cuando la información no existe en el corpus.

## LINK DEL VIDEO:

[https://alumnosuady-my.sharepoint.com/:v:/r/personal/a21200870_alumnos_uady_mx/_layouts/15/stream.aspx?id=%2Fpersonal%2Fa21200870_alumnos_uady_mx%2FDocuments%2FProyecto_final_video.mp4&share=cQoy3PSSXFcMSZv6wVPpwK1LEgUDOrp1ifj9TUL9g_g6pX7IAg&nav=eyJyZWZlcnJhbEluZm8iOnsicmVmZXJyYWxBcHAiOiJPbmVEcml2ZUZvckJ1c2luZXNzIiwicmVmZXJyYWxBcHBQbGF0Zm9ybSI6IldlYiIsInJlZmVycmFsTW9kZSI6InZpZXciLCJyZWZlcnJhbFZpZXciOiJNeUZpbGVzTGlua0NvcHkifX0](https://alumnosuady-my.sharepoint.com/:v:/r/personal/a21200870_alumnos_uady_mx/_layouts/15/stream.aspx?id=%2Fpersonal%2Fa21200870_alumnos_uady_mx%2FDocuments%2FProyecto_final_video.mp4&share=cQoy3PSSXFcMSZv6wVPpwK1LEgUDOrp1ifj9TUL9g_g6pX7IAg&nav=eyJyZWZlcnJhbEluZm8iOnsicmVmZXJyYWxBcHAiOiJPbmVEcml2ZUZvckJ1c2luZXNzIiwicmVmZXJyYWxBcHBQbGF0Zm9ybSI6IldlYiIsInJlZmVycmFsTW9kZSI6InZpZXciLCJyZWZlcnJhbFZpZXciOiJNeUZpbGVzTGlua0NvcHkifX0)

---

## 📑 Tabla de Contenidos

1. [Arquitectura General del Sistema](about:blank#-arquitectura-general-del-sistema)
2. [Stack Tecnológico y Modelos Utilizados](about:blank#-stack-tecnol%C3%B3gico-y-modelos-utilizados)
3. [Estructura del Proyecto y Desglose de Archivos](about:blank#-estructura-del-proyecto-y-desglose-de-archivos)
4. [Requisitos Previos e Instalación Paso a Paso](about:blank#-requisitos-previos-e-instalaci%C3%B3n-paso-a-paso)
5. [Guía de Ejecución (Backend + Frontend)](about:blank#-gu%C3%ADa-de-ejecuci%C3%B3n-backend--frontend)
6. [Especificación de la API (Endpoints)](about:blank#-especificaci%C3%B3n-de-la-api-endpoints)
7. [Flujo Interno de Datos (Ingesta y Consulta)](about:blank#-flujo-interno-de-datos-ingesta-y-consulta)
8. [Criterio de Abstención y Sistema de Citas](about:blank#-criterio-de-abstenci%C3%B3n-y-sistema-de-citas)
9. [Solución de Problemas Comunes (Troubleshooting)](about:blank#-soluci%C3%B3n-de-problemas-comunes-troubleshooting)

---

## 🏗️ Arquitectura General del Sistema

El sistema opera bajo una arquitectura desacoplada cliente-servidor dividida en tres capas principales:

```
+-----------------------+         HTTP / JSON         +------------------------+
|                       |  POST /ingest               |                        |
|   Frontend Web UI     | --------------------------> |   Backend REST API     |
|   (Streamlit)         |  POST /question             |   (FastAPI / Uvicorn)  |
|   Puerto: 8501        | <-------------------------- |   Puerto: 8000         |
+-----------------------+                             +------------------------+
                                                              |          |
                                    1. Embeddings /           |          | 2. Generación
                                       Búsqueda k-NN          |          |    Anclada
                                                              v          v
                                                    +--------------+  +--------------+
                                                    |   ChromaDB   |  |  Google AI   |
                                                    | (Persistencia|  |   GenAI SDK  |
                                                    |  en disco)   |  | (Gemini API) |
                                                    +--------------+  +--------------+
```

1. **Capa de Presentación (`ui/streamlit_app.py`):** Interfaz gráfica interactiva donde el usuario gestiona la ingesta de documentos, ajusta el parámetro de recuperación (`top_k`), formula preguntas y visualiza tanto la respuesta generada como los fragmentos originales con sus puntajes de similitud.
2. **Capa de Lógica y Orquestación (`app/main.py`):** Servidor API construido con FastAPI que expone los servicios del sistema, valida los esquemas de entrada mediante Pydantic y coordina la comunicación entre la base de datos vectorial y los modelos de Google.
3. **Capa de Persistencia e Inteligencia Artificial (`app/store.py`, `app/embed.py`, `app/generate.py`):** Almacena los vectores en disco mediante ChromaDB y utiliza el SDK oficial `google-genai` tanto para vectorizar textos como para generar respuestas fundamentadas.

---

## 🛠️ Stack Tecnológico y Modelos Utilizados

- **Lenguaje:** Python 3.10 o superior.
- **Framework Backend:** `FastAPI` + servidor ASGI `Uvicorn` (Puerto `8000`).
- **Framework Frontend:** `Streamlit` (Puerto `8501`).
- **Base de Datos Vectorial:** `ChromaDB` con persistencia local (`PersistentClient`).
- **SDK de Inteligencia Artificial:** `google-genai` (SDK oficial unificado de Google).
    - **Modelo de Embeddings:** `gemini-embedding-001` (convierte fragmentos de texto y preguntas en vectores numéricos densos en un mismo espacio semántico).
    - **Modelo Generativo:** `gemini-3.5-flash-lite` (seleccionado por su baja latencia, estabilidad ante límites de cuota y alta precisión en tareas de extracción y síntesis documental).
- **Validación y Entorno:** `Pydantic`, `python-dotenv`, `requests`.

---

## 📁 Estructura del Proyecto y Desglose de Archivos

```
rag-app/
├── app/
│   ├── __init__.py          # Inicializa el paquete Python 'app'
│   ├── main.py              # Punto de entrada de FastAPI y definición de endpoints
│   ├── chunk.py             # Carga de corpus (.md / .txt) y partición en chunks
│   ├── embed.py             # Cliente de Google AI para generación de embeddings
│   ├── store.py             # Abstracción de ChromaDB (inserción y búsqueda vectorial)
│   └── generate.py          # Ingeniería de prompts, generación con citas y abstención
├── ui/
│   └── streamlit_app.py     # Aplicación web interactiva para el usuario final
├── data/                    # Repositorio de documentos fuente en texto plano/Markdown
├── chroma/                  # Directorio autogenerado por ChromaDB (índices y SQLite)
├── .env                     # Archivo privado con la clave GOOGLE_API_KEY (no subir a Git)
├── .env.example             # Plantilla pública de variables de entorno
├── requirements.txt         # Dependencias exactas del entorno
└── README.md                # Documentación técnica del proyecto
```

### Descripción detallada de cada módulo:

- **`app/main.py`:** Configura la aplicación FastAPI y habilita el middleware **CORS** para permitir peticiones desde Streamlit. Instancia la clase `VectorStore` apuntando a la carpeta `chroma/` y define el modelo de validación `QuestionRequest` (que exige el campo `question: str` y `top_k: int = 3`). Expone tres rutas: `GET /health`, `POST /ingest` y `POST /question`.
- **`app/chunk.py`:** Contiene la estructura de datos `@dataclass class Chunk` (`id`, `text`, `source`, `chunk_index`). Implementa `load_corpus_docs()` para leer archivos `.md` y `.txt` de la carpeta `data/` con codificación UTF-8, y `chunk_text()`, que divide cada documento en bloques de **300 palabras** (`chunk_words=300`) con un solapamiento de **50 palabras** (`overlap=50`) para evitar la pérdida de contexto semántico en los cortes de párrafo.
- **`app/embed.py`:** Carga la variable `GOOGLE_API_KEY` desde `.env` mediante `dotenv` e inicializa el cliente `genai.Client`. Implementa `get_embedding()` y `get_embeddings_batch()` utilizando el modelo `gemini-embedding-001` para transformar listas de textos en vectores flotantes.
- **`app/store.py`:** Define la clase personalizada `GeminiEmbeddingFunction` (compatible con la interfaz `EmbeddingFunction` de ChromaDB) para que Chroma vectorice automáticamente los documentos al insertarlos y las preguntas al buscarlas. La clase `VectorStore` gestiona la colección `semiconductores_rag` mediante dos métodos clave:
    - `add_chunks()`: Usa `collection.upsert()` para insertar o actualizar fragmentos sin duplicar IDs.
    - `question()`: Ejecuta `collection.query()` devolviendo los `top_k` vecinos más cercanos junto con sus metadatos y distancias.
- **`app/generate.py`:** Contiene la función `generate_rag_answer()`. Toma los resultados crudos de ChromaDB, calcula el puntaje de similitud (`score = 1.0 - distance`), construye el diccionario de citas (`citations`) y ensambla un *System/User Prompt* estricto. Invoca a `gemini-3.5-flash-lite` y analiza la salida para determinar si el modelo activó la cláusula de abstención (`abstained: True/False`).
- **`ui/streamlit_app.py`:** Construye una interfaz limpia dividida en una barra lateral de control (verificación de estado de la API y disparador de ingesta) y un área principal de consulta con un deslizador (`st.slider`) para `top_k`, alertas visuales en caso de abstención y acordeones (`st.expander`) que muestran la evidencia exacta recuperada de cada fuente.

---

## 🚀 Requisitos Previos e Instalación Paso a Paso

### 1. Clonar o descargar el proyecto

Sitúate en la carpeta raíz del proyecto desde tu terminal:

```bash
cd ruta/hacia/rag-app
```

### 2. Crear y activar un entorno virtual (`venv`)

Es indispensable aislar las dependencias del proyecto para evitar conflictos de versiones con ChromaDB y Pydantic:

- **Crear el entorno:**
    
    ```bash
    python3 -m venv venv
    ```
    
- **Activar en macOS / Linux:**
    
    ```bash
    source venv/bin/activate
    ```
    
- **Activar en Windows (PowerShell / CMD):**
    
    ```bash
    venv\Scripts\activate
    ```
    
    *(Sabrás que está activo cuando veas `(venv)` al inicio de la línea de comandos).*
    

### 3. Instalar todas las dependencias

Con el entorno virtual activo, instala los paquetes requeridos:

```bash
pip install -r requirements.txt
```

*(En caso de instalar manualmente, los paquetes base son: `fastapi uvicorn streamlit chromadb google-genai python-dotenv pydantic requests`).*

### 4. Configurar la clave de API de Google AI Studio

1. Ingresa a [Google AI Studio](https://aistudio.google.com/apikey) con tu cuenta de Google y genera una **API Key** gratuita.
2. En la raíz del proyecto (`rag-app/`), crea un archivo llamado `.env` (puedes duplicar `.env.example`) y pega tu clave exactamente así (sin espacios ni comillas):
    
    ```
    GOOGLE_API_KEY=AIzaSyTuClaveSecretaDeGoogleAqui
    ```
    

### 5. Verificar los documentos del corpus

Asegúrate de que la carpeta `data/` contenga los archivos `.md` o `.txt` con la información técnica que deseas consultar (por ejemplo: apuntes sobre uniones p-n, diodos, transistores BJT/MOSFET, bandas de energía, etc.).

---

## 💻 Guía de Ejecución (Backend + Frontend)

Para que el sistema funcione correctamente, **ambos servidores deben estar encendidos al mismo tiempo**. Abre **dos pestañas o ventanas independientes** en tu terminal, activa el entorno virtual `(venv)` en ambas y ejecuta los siguientes comandos:

### Terminal 1: Levantar el servidor Backend (FastAPI)

```bash
uvicorn app.main:app --reload --port 8000
```

- **Salida esperada:** `Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)`
- **Documentación interactiva (Swagger UI):** Puedes probar los endpoints directamente desde tu navegador entrando a `http://127.0.0.1:8000/docs`.

### Terminal 2: Levantar la interfaz Frontend (Streamlit)

```bash
streamlit run ui/streamlit_app.py
```

- **Salida esperada:** `You can now view your Streamlit app in your browser. Local URL: http://localhost:8501`
- El navegador se abrirá automáticamente en el puerto `8501`.

---

## 🔌 Especificación de la API (Endpoints)

El backend en FastAPI expone tres endpoints RESTful diseñados bajo una nomenclatura uniforme centrada en el parámetro `question`:

### 1. `GET /health`

Verifica que el servidor esté operativo y reporta cuántos vectores están almacenados actualmente en ChromaDB.

- **Respuesta exitosa (`200 OK`):**
    
    ```json
    {
      "status": "healthy",
      "vector_count": 24
    }
    ```
    

### 2. `POST /ingest`

Lee todos los archivos válidos dentro de `data/`, los fragmenta, calcula sus embeddings con Google AI y los persiste en `chroma/`.

- **Respuesta exitosa (`200 OK`):**
    
    ```json
    {
      "message": "Corpus indexado exitosamente en ChromaDB",
      "documents_processed": 5,
      "total_chunks_indexed": 24,
      "total_in_db": 24
    }
    ```
    

### 3. `POST /question`

Recibe la consulta del usuario, recupera los `top_k` fragmentos más similares y genera la respuesta fundamentada.

- **Cuerpo de la petición (`Request Body`):**
    
    ```json
    {
      "question": "¿Cómo funciona una unión p-n en polarización directa?",
      "top_k": 3
    }
    ```
    
- **Respuesta exitosa (`200 OK`):**
    
    ```json
    {
      "question": "¿Cómo funciona una unión p-n en polarización directa?",
      "answer": "En polarización directa, el terminal positivo de la fuente se conecta a la región tipo p y el negativo a la región tipo n, reduciendo la barrera de potencial y permitiendo el flujo de corriente [1].",
      "citations": [
        {
          "id": 1,
          "source": "02_union_pn_diodos.md",
          "text": "Cuando se aplica un voltaje externo positivo al lado p...",
          "score": 0.8412
        }
      ],
      "abstained": false
    }
    ```
    

---

## 🔄 Flujo Interno de Datos (Ingesta y Consulta)

1. **Fase de Indexación (Offline / Bajo demanda):**
    - El usuario hace clic en **“Ejecutar Ingesta (/ingest)”** en Streamlit.
    - `chunk.py` recorre `data/` y corta el texto cada 300 palabras con traslape de 50 palabras.
    - `store.py` invoca a `embed.py`, enviando los textos a `gemini-embedding-001`.
    - ChromaDB guarda en disco (`chroma/`) el texto original, el vector numérico y los metadatos (`source` y `chunk_index`). Gracias al método `upsert()`, ejecutar la ingesta varias veces no duplica registros existentes.
2. **Fase de Recuperación y Generación (Online):**
    - El usuario escribe su pregunta en Streamlit y selecciona `top_k` (entre 1 y 5 fragmentos).
    - FastAPI recibe el JSON en `/question` y lo pasa a `vector_store.question()`.
    - ChromaDB vectoriza la pregunta con el mismo modelo `gemini-embedding-001` y calcula la distancia vectorial contra todos los chunks guardados, devolviendo los `top_k` más cercanos.
    - `generate.py` formatea esos fragmentos numerándolos (`[1]`, `[2]`, `[3]`) e inyecta el bloque en el prompt de `gemini-3.5-flash-lite`.
    - El LLM redacta la respuesta en español insertando las referencias `[n]`, y Streamlit despliega el resultado junto con los desplegables de evidencia.

---

## 🛡️ Criterio de Abstención y Sistema de Citas

Para garantizar rigor académico y evitar que el modelo responda usando su entrenamiento general cuando se le pregunta algo fuera de los apuntes, se implementaron dos mecanismos de control:

1. **Validación de Recuperación Vacía:** Si ChromaDB no devuelve ningún documento (`not documents`), el sistema corta la ejecución antes de llamar al LLM y retorna `abstained: true`.
2. **Restricción Estricta en el Prompt (*Grounding*):** El prompt instruye explícitamente a Gemini con tres reglas inquebrantables:
    - Usar **únicamente** la evidencia proporcionada en `CONTEXTO DE EVIDENCIA`.
    - Citar con corchetes `[1]`, `[2]` cada afirmación extraída.
    - Si la respuesta no está en el texto (por ejemplo, si se pregunta *“¿Cuál es la receta para hacer pan?”* o sobre un componente que no está en `data/`), responder literalmente: *“No tengo evidencia suficiente en los documentos para responder a esta pregunta.”*
3. **Detección Automática en Backend y UI:** `generate.py` detecta esta frase clave en la respuesta del modelo, marca el campo JSON `"abstained": true`, y Streamlit renderiza una alerta amarilla de advertencia indicando al usuario que el sistema se abstuvo por falta de evidencia documental.

---

## 🔧 Solución de Problemas Comunes (Troubleshooting)

- **Error `ConnectionError` en Streamlit:**
    - *Causa:* La interfaz web está encendida, pero el servidor FastAPI no está corriendo.
    - *Solución:* Verifica que la Terminal 1 tenga activo `uvicorn app.main:app --reload --port 8000` sin errores.
- **Error `401 / 403` o fallo de autenticación con Google AI:**
    - *Causa:* El archivo `.env` no existe, está mal escrito o la variable `GOOGLE_API_KEY` no se cargó.
    - *Solución:* Asegúrate de que el archivo se llame exactamente `.env` en la raíz del proyecto (no `.env.txt`) y reinicia Uvicorn después de guardarlo.
- **Error `429 Resource Exhausted` o alta demanda del modelo:**
    - *Causa:* Saturación temporal en los servidores gratuitos de Google AI o exceso de peticiones por minuto.
    - *Solución:* El proyecto ya está configurado con `gemini-3.5-flash-lite` para minimizar este problema; si ocurre durante una ingesta muy grande, espera 30 segundos y vuelve a intentarlo.
- **El sistema se abstiene en preguntas que sí están en mis archivos:**
    - *Causa:* Aún no se ha ejecutado la ingesta después de agregar o editar archivos en `data/`, o el parámetro `top_k` es muy bajo.
    - *Solución:* Presiona **“Ejecutar Ingesta (/ingest)”** en la barra lateral de Streamlit y aumenta `top_k` a `4` o `5`.