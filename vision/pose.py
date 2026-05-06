import mediapipe as mp
import cv2
from collections import deque

# ===============================
# 🔥 CONFIG MEDIAPIPE (OPTIMIZADO)
# ===============================
mp_pose = mp.solutions.pose

pose = mp_pose.Pose(
    model_complexity=0,              # 🔥 MÁS RÁPIDO
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# ===============================
# 🔥 HISTORIALES (MEJORADOS)
# ===============================
ventana = 10

historial_muneca_izq = deque(maxlen=ventana)
historial_muneca_der = deque(maxlen=ventana)

# ===============================
# 🔥 DETECCIÓN BASE (OPTIMIZADA)
# ===============================
def detectar_pose(frame):
    # 🔥 Reducir resolución SOLO para pose
    small = cv2.resize(frame, (256, 192))
    rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)

    results = pose.process(rgb)
    return results


# ===============================
# 🔥 BRAZOS ARRIBA
# ===============================
def detectar_brazos_arriba(results):
    if not results or not results.pose_landmarks:
        return False

    lm = results.pose_landmarks.landmark

    return lm[15].y < lm[11].y or lm[16].y < lm[12].y


# ===============================
# 🔥 AGITACIÓN (MÁS ESTABLE)
# ===============================
def detectar_agitacion(results, umbral=0.25):
    if not results or not results.pose_landmarks:
        historial_muneca_izq.clear()
        historial_muneca_der.clear()
        return False

    lm = results.pose_landmarks.landmark

    historial_muneca_izq.append(lm[15].y)
    historial_muneca_der.append(lm[16].y)

    if len(historial_muneca_izq) < ventana:
        return False

    # 🔥 Movimiento acumulado (más robusto)
    mov_izq = sum(abs(historial_muneca_izq[i] - historial_muneca_izq[i-1]) for i in range(1, len(historial_muneca_izq)))
    mov_der = sum(abs(historial_muneca_der[i] - historial_muneca_der[i-1]) for i in range(1, len(historial_muneca_der)))

    return mov_izq > umbral or mov_der > umbral


# ===============================
# 🔥 CABEZA BAJA (RESPIRACIÓN)
# ===============================
def detectar_cabeza_baja(results, umbral=0.05):
    if not results or not results.pose_landmarks:
        return False

    lm = results.pose_landmarks.landmark

    nariz = lm[0].y
    hombros = (lm[11].y + lm[12].y) / 2

    return nariz > hombros - umbral


# ===============================
# 🔥 CUERPO HORIZONTAL
# ===============================
def detectar_cuerpo_horizontal(results, tolerancia=0.08):
    if not results or not results.pose_landmarks:
        return False

    lm = results.pose_landmarks.landmark

    hombro = lm[11].y
    cadera = lm[23].y

    return abs(hombro - cadera) < tolerancia


# ===============================
# 🔥 EFICIENCIA (MEJORADA)
# ===============================
def eficiencia_brazada(results):
    if not results or not results.pose_landmarks:
        return 0

    lm = results.pose_landmarks.landmark

    hombro = lm[11].y
    muneca = lm[15].y

    distancia = abs(muneca - hombro)

    eficiencia = 1 - min(distancia, 0.5)

    return round(eficiencia * 100, 2)


# ===============================
# 🔥 DETECCIÓN DE RIESGO (MEJOR)
# ===============================
def detectar_riesgo(results, agitacion, cabeza_baja):
    if not results or not results.pose_landmarks:
        return False

    # 🔴 Condición principal
    if agitacion and cabeza_baja:
        return True

    # 🔴 Movimiento caótico (más robusto)
    if len(historial_muneca_izq) >= ventana:
        variacion = sum(
            abs(historial_muneca_izq[i] - historial_muneca_izq[i-1])
            for i in range(1, len(historial_muneca_izq))
        )

        if variacion > 0.6:
            return True

    return False


# ===============================
# 🔥 SIMETRÍA (MEJORADA)
# ===============================
def detectar_simetria(results):
    if not results or not results.pose_landmarks:
        return 0

    lm = results.pose_landmarks.landmark

    return round(abs(lm[15].y - lm[16].y), 3)