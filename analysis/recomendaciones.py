def generar_recomendacion(estado, agitacion, cabeza_baja, estilo):

    if estado == "PELIGRO":
        return "🚨 Intervenir inmediatamente"

    if agitacion and not cabeza_baja:
        return "⚠️ Movimiento inusual"

    if estilo == "MARIPOSA":
        return "✔ Técnica avanzada detectada"

    return "Nado normal"