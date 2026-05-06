historial_izq = []
historial_der = []

def detectar_ritmo(results, ventana=10):
    global historial_izq, historial_der

    if not results or not results.pose_landmarks:
        historial_izq.clear()
        historial_der.clear()
        return "SIN_DATOS"

    landmarks = results.pose_landmarks.landmark

    izq = landmarks[15].y
    der = landmarks[16].y

    historial_izq.append(izq)
    historial_der.append(der)

    if len(historial_izq) > ventana:
        historial_izq.pop(0)
        historial_der.pop(0)

    if len(historial_izq) < ventana:
        return "ANALIZANDO"

    diferencia = sum(abs(historial_izq[i] - historial_der[i]) for i in range(ventana))
    cambio = sum(abs(historial_izq[i] - historial_izq[i-1]) for i in range(1, ventana))

    if diferencia < 0.1 and cambio > 0.3:
        return "MARIPOSA"

    if diferencia > 0.2:
        return "CROL"

    return "INDEFINIDO"