from ultralytics import YOLO
import cv2

# =========================
# 🔥 CARGA DEL MODELO
# =========================
model = YOLO("yolov8n.pt")


# =========================
# 🔍 DETECCIÓN DE PERSONAS
# =========================
def detectar_personas(frame):

    frame_small = cv2.resize(frame, (320, 240))
    results = model(frame_small, imgsz=320, verbose=False)

    detecciones = []

    for r in results:
        for box in r.boxes:

            cls = int(box.cls[0])
            conf = float(box.conf[0])

            # Solo personas
            if cls == 0 and conf > 0.5:

                x1, y1, x2, y2 = map(int, box.xyxy[0])

                # Escalar al tamaño original
                scale_x = frame.shape[1] / 320
                scale_y = frame.shape[0] / 240

                x1 = int(x1 * scale_x)
                x2 = int(x2 * scale_x)
                y1 = int(y1 * scale_y)
                y2 = int(y2 * scale_y)

                detecciones.append((x1, y1, x2, y2))

    return detecciones


# =========================
# 🧠 ANÁLISIS DE ESCENA (CLAVE)
# =========================
def analizar_escena(detecciones, prev_detecciones):

    # ❌ SIN PERSONAS
    if len(detecciones) == 0:
        return "AUSENCIA"

    # ⚠ MUCHAS PERSONAS
    if len(detecciones) > 3:
        return "MULTITUD"

    # ⚠ CAMBIOS BRUSCOS
    if prev_detecciones:
        cambio = abs(len(detecciones) - len(prev_detecciones))
        if cambio > 1:
            return "MOVIMIENTO_EXTRAÑO"

    return "NORMAL"