# ui/streamlit_app.py
import streamlit as st
import requests
from pathlib import Path

# Configuración de la página
st.set_page_config(
    page_title="RAG - Física de Semiconductores",
    page_icon="⚡",
    layout="wide"
)

# URL base de tu FastAPI (Puerto 8000)
API_URL = "http://127.0.0.1:8000"

st.title("⚡ Circuitos Electrónicos y Componentes")
st.markdown("Consulta tus apuntes y hojas de datos técnicas respaldadas por ChromaDB y generadas por Google Gemini.")

# --- BARRA LATERAL: Estado y Ingesta ---
with st.sidebar:
    st.header("⚙️ Control del Sistema")
    
    # 1. Botón para verificar estado (/health)
    if st.button("Verificar Estado del Servidor"):
        try:
            response = requests.get(f"{API_URL}/health")
            if response.status_code == 200:
                data = response.json()
                st.success("¡API conectada con éxito!")
                st.json(data)
            else:
                st.error(f"Error en el servidor: {response.status_code}")
        except requests.exceptions.ConnectionError:
            st.error("No se pudo conectar con FastAPI. ¿Está encendido Uvicorn?")

    st.divider()

    st.subheader("📚 Gestión de Documentos")
    
    # Widget para cargar archivos directamente desde Streamlit
    uploaded_file = st.file_uploader("Sube un datasheet o apunte (.pdf, .md, .txt)", type=["md", "txt", "pdf"])
    
    if uploaded_file is not None:
        data_dir = Path("data")
        data_dir.mkdir(exist_ok=True)
        file_path = data_dir / uploaded_file.name
        
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        st.success(f"¡Archivo '{uploaded_file.name}' guardado en `data/`!")

    # 2. Botón para indexar documentos (/ingest)
    if st.button("Ejecutar Ingesta (/ingest)"):
        with st.spinner("Indexando documentos en ChromaDB..."):
            try:
                response = requests.post(f"{API_URL}/ingest")
                if response.status_code == 200:
                    res_data = response.json()
                    st.success("¡Ingesta completada!")
                    st.json(res_data)
                else:
                    st.error(f"Error al ingestar: {response.text}")
            except requests.exceptions.ConnectionError:
                st.error("Error de conexión con la API.")

# --- PANTALLA PRINCIPAL: Consultas y Chat ---
st.subheader("💬 Pregúntale a tus Componentes y Apuntes")

# Configuración de parámetros de búsqueda
top_k = st.slider("Número de fragmentos a recuperar (top_k)", min_value=1, max_value=5, value=3)

# Caja de pregunta del usuario
question = st.text_input("Escribe tu pregunta técnica:", placeholder="Ej: ¿Cuáles son las características del transistor 2N2222 o de una unión p-n?")

if st.button("Enviar Pregunta"):
    if not question.strip():
        st.warning("Por favor, escribe una pregunta antes de enviar.")
    else:
        with st.spinner("Buscando evidencia y generando respuesta con Gemini..."):
            try:
                payload = {
                    "question": question,
                    "top_k": top_k
                }
                
                response = requests.post(f"{API_URL}/question", json=payload)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    if data.get("abstained", False):
                        st.warning("⚠️ **El sistema se ha abstenido:** No se encontró evidencia suficiente en el corpus para responder a esta pregunta.")
                    
                    st.markdown("### 🤖 Respuesta:")
                    st.write(data.get("answer", "Sin respuesta"))
                    
                    st.markdown("### 📖 Citas y Evidencia Utilizada:")
                    citations = data.get("citations", [])
                    
                    if citations:
                        for idx, cite in enumerate(citations, 1):
                            with st.expander(f"Cita [{idx}] — Fuente: {cite.get('source', 'Desconocida')} (Score: {cite.get('score', 'N/A')})"):
                                st.write(cite.get('text', 'Sin texto'))
                    else:
                        st.info("No se registraron citas para esta respuesta.")
                        
                else:
                    st.error(f"Error en la API: {response.status_code} - {response.text}")
                    
            except requests.exceptions.ConnectionError:
                st.error("No se pudo conectar con el servidor FastAPI en `http://127.0.0.1:8000`. Asegúrate de que Uvicorn esté activo.")