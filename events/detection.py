def calcular_riesgo(brazos_arriba, agitacion, cabeza_baja, estilo):
    riesgo = 0

    # 🔹 señales básicas
    if brazos_arriba:
        riesgo += 1

    if agitacion:
        riesgo += 1

    if cabeza_baja:
        riesgo += 2  # más importante

    # 🔹 combinación crítica (muy importante)
    if agitacion and cabeza_baja:
        riesgo += 1

    # 🔹 postura rígida (opcional si luego usas ángulos)
    # if ang_izq < 80 and ang_der < 80:
    #     riesgo += 1

    # 🔹 evitar falso positivo (mariposa)
    if estilo == "MARIPOSA":
        riesgo -= 1

    # 🔹 evitar valores negativos
    if riesgo < 0:
        riesgo = 0

    return riesgo


def evaluar_estado(riesgo):
    # 🔥 NUEVOS UMBRALES (MÁS REALISTAS)

    if riesgo <= 1:
        return "NORMAL", (0, 200, 0)

    elif riesgo == 2:
        return "ADVERTENCIA", (0, 200, 255)

    else:  # riesgo >= 3
        return "PELIGRO", (0, 0, 255)