from sentence_transformers import SentenceTransformer
import numpy as np

# =========================
# 🔥 MODELO (REAL)
# =========================
model = SentenceTransformer('all-MiniLM-L6-v2')

# =========================
# 📚 BASE DE CONOCIMIENTO REAL
# =========================
documentos = [
    "En natación estilo crol el cuerpo debe mantenerse alineado para reducir resistencia hidrodinámica.",
    "El SWOLF es una métrica que combina tiempo y número de brazadas, menor valor indica mayor eficiencia.",
    "La respiración en crol debe ser lateral y coordinada con la brazada.",
    "Un exceso de brazadas indica mala eficiencia técnica.",
    "El entrenamiento de resistencia mejora el rendimiento en pruebas largas como 400 metros.",
    "La hidrodinámica depende de la alineación entre cabeza, cadera y piernas.",
    "Un nadador eficiente minimiza la resistencia del agua manteniendo el cuerpo horizontal.",
]

# 🔥 EMBEDDINGS
doc_embeddings = model.encode(documentos)


# =========================
# 🔍 BUSQUEDA SEMÁNTICA PRO
# =========================
def buscar_contexto(pregunta, top_k=2):
    q_emb = model.encode([pregunta])[0]

    scores = np.dot(doc_embeddings, q_emb)

    # 🔥 top_k documentos (NO solo uno)
    top_indices = np.argsort(scores)[-top_k:][::-1]

    contexto = " ".join([documentos[i] for i in top_indices])

    return contexto


# =========================
# 🤖 RESPUESTA PRO
# =========================
def responder_pregunta(pregunta, datos):

    pregunta = pregunta.lower()

    swolf = datos.get("swolf", 0)
    eficiencia = datos.get("eficiencia_brazada", 0)
    alerta = datos.get("alerta", "")

    # 🔥 contexto semántico
    contexto = buscar_contexto(pregunta)

    # =========================
    # 🔥 ANÁLISIS DINÁMICO REAL
    # =========================
    analisis = []

    # SWOLF
    if swolf:
        if swolf > 50:
            analisis.append("Tu SWOLF es alto, estás perdiendo eficiencia en el desplazamiento.")
        elif swolf > 40:
            analisis.append("Tu SWOLF es intermedio, aún puedes optimizar tu técnica.")
        else:
            analisis.append("Tu SWOLF indica un buen nivel de eficiencia.")

    # EFICIENCIA
    if eficiencia:
        if eficiencia < 50:
            analisis.append("Tu eficiencia de brazada es baja, probablemente estás generando resistencia innecesaria.")
        else:
            analisis.append("Tu eficiencia de brazada es adecuada.")

    # ALERTA
    if "MALA" in alerta:
        analisis.append("Se detecta mala hidrodinámica en tu postura corporal.")

    # =========================
    # 🔥 RESPUESTA FINAL (ESTILO ENTRENADOR)
    # =========================
    respuesta = f"""
    📚 Contexto técnico:
    {contexto}

    🧠 Análisis del nadador:
    {" ".join(analisis)}

    🎯 Recomendación:
    Trabaja en mantener una alineación corporal más horizontal y reduce el número de brazadas para mejorar tu eficiencia global.
    """

    return respuesta