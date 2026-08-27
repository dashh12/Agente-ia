import os
import streamlit as st
from groq import Groq
import pdfplumber

#  Configuración de la interfaz
st.set_page_config(page_title="Agente Lector con pdf", layout="wide")
st.title(" Agente IA ")

#  Cliente de Groq
api_key_groq = "GROQ_API_KEY"
client = Groq(api_key=api_key_groq)

#  Inicializar contadores globales de tokens en Session State
if "total_prompt_tokens" not in st.session_state:
    st.session_state.total_prompt_tokens = 0
if "total_completion_tokens" not in st.session_state:
    st.session_state.total_completion_tokens = 0
if "total_cost" not in st.session_state:
    st.session_state.total_cost = 0.0

#  Función para extraer texto de PDF
@st.cache_data
def load_pdf_text(filepath):
    if not os.path.exists(filepath):
        return None, 0
    
    extracted_text = ""
    total_pages = 0
    try:
        with pdfplumber.open(filepath) as pdf:
            total_pages = len(pdf.pages)
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    extracted_text += text + "\n"
    except Exception as e:
        st.error(f"Error al abrir el PDF: {e}")
        return None, 0
        
    return extracted_text, total_pages

pdf_filename = "manual_gym_titan_10paginas.pdf"
pdf_text, num_pages = load_pdf_text(pdf_filename)

#  Barra Lateral: Estado del PDF y Registro de Tokens / Costos
st.sidebar.header(" Uso del Sistema")

if pdf_text and len(pdf_text.strip()) > 0:
    st.sidebar.success(f"PDF cargado con éxito ({num_pages} páginas)")
else:
    st.sidebar.error("No se encontró o no se pudo leer el archivo PDF.")

# Selección del modelo
selected_model = st.sidebar.selectbox(
    "Modelo de IA:",
    ["openai/gpt-oss-20b"]
)

# Diccionario de tarifas (por millón de tokens)
PRICING = {
    "openai/gpt-oss-20b": {"input": 0.05, "output": 0.08}
}

st.sidebar.subheader(" Contador de Tokens")
st.sidebar.write(f"**Tokens Entrada:** {st.session_state.total_prompt_tokens:,}")
st.sidebar.write(f"**Tokens Salida:** {st.session_state.total_completion_tokens:,}")
total_tokens_acumulados = st.session_state.total_prompt_tokens + st.session_state.total_completion_tokens
st.sidebar.write(f"**Tokens Totales:** {total_tokens_acumulados:,}")


#  Historial de conversación
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 
#  Procesar pregunta
if prompt := st.chat_input("Hacé una pregunta sobre el documento..."):

    if not pdf_text:
        st.warning(" Carga un PDF válido para realizar consultas.")
    else:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        contexto_seguro = pdf_text[:12000]

        system_instruction = (
            "Sos un asistente experto en analizar documentos. "
            "Respondé basándote ÚNICAMENTE en la siguiente información extraída del PDF:\n\n"
            f"--- INICIO DEL DOCUMENTO ---\n{contexto_seguro}\n--- FIN DEL DOCUMENTO ---\n\n"
            "Si la respuesta no está en el documento, indicalo amablemente."
        )

        historial_reciente = st.session_state.messages[-4:]
        api_messages = [{"role": "system", "content": system_instruction}] + [
            {"role": m["role"], "content": m["content"]}
            for m in historial_reciente
        ]

        with st.chat_message("assistant"):
            with st.spinner("Analizando documento..."):
                try:
                    completion = client.chat.completions.create(
                        model=selected_model,
                        messages=api_messages,
                        temperature=0.3,
                    )
                    
                    response = completion.choices[0].message.content
                    st.markdown(response)

                    # --- EXTRACCIÓN Y CÁLCULO DE TOKENS ---
                    prompt_tokens = completion.usage.prompt_tokens
                    completion_tokens = completion.usage.completion_tokens
                    total_tokens = completion.usage.total_tokens

                    

                    # Acumular en el estado general
                    st.session_state.total_prompt_tokens += prompt_tokens
                    st.session_state.total_completion_tokens += completion_tokens
                   

                  

                    st.session_state.messages.append({"role": "assistant", "content": response})

                except Exception as e:
                    st.error(f"Error al consultar la API: {e}")