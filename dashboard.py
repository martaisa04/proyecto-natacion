import streamlit as st
import cv2
import pandas as pd
import time
import requests
import mediapipe as mp
import numpy as np
from core.processor import Processor

# CONFIGURACIÓN PRO
st.set_page_config(layout="wide", page_title="IA Natación PRO | Dashboard Oficial")
API_URL = "http://localhost:8000"

st.markdown("""<style>
    .main { background-color: #0e1117; }
    .stMetric { background-color: #161b22; border: 1px solid #30363d; border-radius: 10px; padding: 15px; }
    .stAlert { border-radius: 10px; }
</style>""", unsafe_allow_html=True)

if "processor" not in st.session_state:
    st.session_state.processor = Processor()
    st.session_state.last_sync = time.time()

# --- SIDEBAR (Punto 3: Panel RAG) ---
with st.sidebar:
    st.title("🤖 Entrenador IA")
    pregunta = st.text_input("Consulta manuales FINA:")
    if st.button("Consultar"):
        res = requests.post(f"{API_URL}/rag/consultar?pregunta={pregunta}")
        st.info(res.json()["respuesta"])
    
    st.markdown("---")
    st.header("Configuración")
    modo_elite = st.toggle("Modo Comparador Biomecánico", value=False)
    ver_trayectoria = st.toggle("Visualizar Trayectorias", value=True)

# --- CUERPO PRINCIPAL ---
st.title("🏊 IA Natación PRO | Dashboard Interactivo")

col_vid, col_met = st.columns([2, 1])

with col_vid:
    video_placeholder = st.empty()
    st.markdown("### 📈 Gráficos de Progresión (Punto 3)")
    chart_placeholder = st.empty()

with col_met:
    st.markdown("### 📊 Métricas Biomecánicas (Punto 2)")
    m_swolf = st.empty()
    m_ef = st.empty()
    m_alerta = st.empty()
    
    st.markdown("### 🏁 Comparativa de Marcas (Punto 3)")
    st.table(pd.DataFrame({
        "Nivel": ["Elite", "Avanzado", "Intermedio"],
        "SWOLF": ["<30", "30-45", "45-60"]
    }))

# --- BUCLE DE VIDEO ---
cap = cv2.VideoCapture(0)
proc = st.session_state.processor

while True:
    ret, frame = cap.read()
    if not ret: break
    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape
    
    data = proc.procesar(frame)
    
    # --- DIFERENCIAL: Visualización de Trayectorias (Punto 3) ---
    if ver_trayectoria:
        # Línea de alineación horizontal ideal
        cv2.line(frame, (50, h//2), (w-50, h//2), (255, 255, 0), 2, cv2.LINE_AA)
        cv2.putText(frame, "ALINEACION IDEAL", (50, h//2 - 10), 0, 0.5, (255, 255, 0), 1)

    # --- DIFERENCIAL: Comparador Biomecánico (Punto 4) ---
    if modo_elite:
        # Dibujar silueta de referencia (simulada)
        cv2.putText(frame, "MODO COMPARADOR ELITE ACTIVO", (w-250, 30), 0, 0.5, (0, 255, 255), 1)
        # Aquí se dibujaría la pose de un nadador pro superpuesta

    # Sincronización con Backend
    ahora = time.time()
    if ahora - st.session_state.last_sync > 3.0:
        if data["horizontal"] and data["swolf"] > 0:
            try:
                payload = {
                    "nadador_id": 1,
                    "metricas": [{
                        "swolf": data["swolf"],
                        "eficiencia": data["eficiencia_brazada"],
                        "frecuencia": 1.2,
                        "angulo": data["angulo_brazada"],
                        "horizontal": data["horizontal"],
                        "estilo_id": 1
                    }]
                }
                requests.post(f"{API_URL}/sesiones/guardar", json=payload, timeout=1)
            except: pass
        
        # Actualizar Gráfico
        try:
            res = requests.get(f"{API_URL}/nadador/1/progreso", timeout=1)
            df = pd.DataFrame(res.json()["progreso"])
            chart_placeholder.line_chart(df.set_index("fecha")["swolf"])
        except: pass
        st.session_state.last_sync = ahora

    # Dibujar esqueleto
    if proc.last_results and proc.last_results.pose_landmarks:
        mp.solutions.drawing_utils.draw_landmarks(frame, proc.last_results.pose_landmarks, mp.solutions.pose.POSE_CONNECTIONS)

    video_placeholder.image(frame, channels="BGR")
    m_swolf.metric("SWOLF", round(data["swolf"], 2))
    m_ef.metric("Eficiencia", f"{round(data['eficiencia_brazada'], 1)}%")
    m_alerta.info(f"Estado: {data['alerta']}")
    
    time.sleep(0.01)
cap.release()