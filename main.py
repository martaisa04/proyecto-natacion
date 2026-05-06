import os
import cv2
import time
import pyttsx3
import mediapipe as mp
import threading

from core.processor import Processor

os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

# =========================
# 🔊 VOZ (NO BLOQUEANTE)
# =========================
engine = pyttsx3.init()
engine.setProperty('rate', 170)

def hablar(texto):
    def run():
        engine.say(texto)
        engine.runAndWait()
    threading.Thread(target=run, daemon=True).start()

ultima_alerta = 0
cooldown_alerta = 5

# =========================
# 🦴 MEDIAPIPE
# =========================
mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

# =========================
# 🔥 CÁMARA (MÁS RÁPIDA)
# =========================
cap = None

for i in range(3):
    test = cv2.VideoCapture(i)
    if test.isOpened():
        cap = test
        break

if cap is None:
    print("🚨 No se encontró cámara")
    exit()

# 🔥 MENOR RESOLUCIÓN = MÁS FPS
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 480)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 360)

processor = Processor()
prev_time = 0

# 🔥 FRAME SKIP
frame_skip = 2
frame_count = 0
data = {}

# =========================
# 🎨 COLORES
# =========================
COLOR_PANEL = (25, 25, 25)
COLOR_TEXT = (230, 230, 230)
COLOR_OK = (0, 200, 0)
COLOR_WARN = (0, 200, 255)
COLOR_DANGER = (0, 0, 255)
COLOR_INFO = (200, 200, 0)

# =========================
# 🔁 LOOP
# =========================
try:
    while True:
        ret, frame = cap.read()

        if not ret or frame is None:
            continue

        # 🔥 SOLO ESPEJO (CAMARA DERECHA)
        frame = cv2.flip(frame, 1)

        # 🔥 PROCESAR SOLO CADA N FRAMES
        frame_count += 1
        if frame_count % frame_skip == 0:
            data = processor.procesar(frame)

        alerta = data.get("alerta", "")

        # =========================
        # 🔊 VOZ SIN BLOQUEO
        # =========================
        if "PELIGRO" in alerta:
            ahora = time.time()
            if ahora - ultima_alerta > cooldown_alerta:
                hablar("Peligro en piscina")
                ultima_alerta = ahora

        # =========================
        # 🦴 ESQUELETO
        # =========================
        if processor.last_results and processor.last_results.pose_landmarks:
            mp_drawing.draw_landmarks(
                frame,
                processor.last_results.pose_landmarks,
                mp_pose.POSE_CONNECTIONS,
                mp_drawing.DrawingSpec(color=(0,255,0), thickness=2, circle_radius=2),
                mp_drawing.DrawingSpec(color=(0,200,255), thickness=2)
            )

        # =========================
        # 🎨 COLOR ALERTA
        # =========================
        if "PELIGRO" in alerta:
            color_barra = COLOR_DANGER
        elif "MALA" in alerta:
            color_barra = COLOR_WARN
        else:
            color_barra = COLOR_OK

        # =========================
        # 🔥 HEADER
        # =========================
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (frame.shape[1], 60), color_barra, -1)
        frame = cv2.addWeighted(overlay, 0.85, frame, 0.15, 0)

        cv2.putText(frame, "SISTEMA IA NATACION", (15, 30),
                    0, 0.7, (255,255,255), 2)

        cv2.putText(frame, alerta, (15, 55),
                    0, 0.6, (255,255,255), 2)

        # 🔴 PARPADEO
        if "PELIGRO" in alerta:
            if int(time.time()*2) % 2 == 0:
                cv2.putText(frame, "!!! PELIGRO !!!", (200,100),
                            0,1.2,(0,0,255),3)

        # =========================
        # 📊 PANEL
        # =========================
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 60), (300, frame.shape[0]), COLOR_PANEL, -1)
        frame = cv2.addWeighted(overlay, 0.9, frame, 0.1, 0)

        y = [100]

        def draw(label, value, color=COLOR_TEXT):
            cv2.putText(frame, f"{label}: {value}", (15, y[0]),
                        0, 0.55, color, 2)
            y[0] += 28

        draw("Deteccion", data.get("estado_yolo","--"), COLOR_OK)
        draw("Estilo", data.get("ritmo","--"))
        draw("SWOLF", data.get("swolf","--"), (0,255,150))
        draw("Nivel", data.get("nivel","--"), COLOR_INFO)

        draw("Respiracion", data.get("respiracion","--"),
             COLOR_WARN if data.get("respiracion")=="NO RESPIRA" else COLOR_OK)

        draw("Angulo", f"{data.get('angulo_brazada',0)}°", COLOR_INFO)
        draw("Eficiencia", f"{data.get('eficiencia_brazada',0)}%", COLOR_OK)

        draw("Horizontal", "SI" if data.get("horizontal") else "NO",
             COLOR_OK if data.get("horizontal") else COLOR_WARN)

        # =========================
        # 🔥 FPS
        # =========================
        current = time.time()
        fps = int(1/(current-prev_time)) if prev_time else 0
        prev_time = current

        cv2.putText(frame,f"FPS:{fps}",(frame.shape[1]-100,30),
                    0,0.5,(255,255,255),1)

        cv2.imshow("🏊 Sistema IA Natacion PRO", frame)

        if cv2.waitKey(1) & 0xFF == 27:
            break

except KeyboardInterrupt:
    print("Sistema detenido")

finally:
    cap.release()
    cv2.destroyAllWindows()