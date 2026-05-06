import cv2
import time
import math

from vision.yolo import detectar_personas, analizar_escena
from vision.pose import (
    detectar_pose,
    detectar_brazos_arriba,
    detectar_agitacion,
    detectar_cabeza_baja,
    detectar_cuerpo_horizontal,
    detectar_riesgo,
    eficiencia_brazada
)

from analysis.ritmo import detectar_ritmo
from analysis.swolf import SwolfCalculator


class Processor:

    def __init__(self):
        self.contador = 0
        self.detecciones = []
        self.prev_detecciones = []

        self.swolf_calc = SwolfCalculator()
        self.ultima_actualizacion_tiempo = time.time()

        self.ultima_brazada = 0
        self.cooldown_brazada = 1.5

        self.nivel = "---"
        self.last_results = None


    def calcular_angulo(self, a, b, c):
        try:
            ang = math.degrees(math.atan2(c.y - b.y, c.x - b.x) - math.atan2(a.y - b.y, a.x - b.x))
            ang = abs(ang)
            if ang > 180: ang = 360 - ang
            return round(ang, 2)
        except: return 0

    def procesar(self, frame):
        self.contador += 1
        ahora = time.time()
        delta_t = ahora - self.ultima_actualizacion_tiempo
        self.ultima_actualizacion_tiempo = ahora

        frame_small = cv2.resize(frame, (256, 192))
        if self.contador % 12 == 0:
            self.detecciones = detectar_personas(frame_small)

        estado_yolo = analizar_escena(self.detecciones, self.prev_detecciones)
        self.prev_detecciones = self.detecciones

        if not self.detecciones:
            self.swolf_calc.reset() # Resetear si no hay nadie
            return self.vacio_dict("PISCINA VACIA")

        if self.contador % 10 == 0:
            self.last_results = detectar_pose(frame)
        
        results = self.last_results
        if results is None or not results.pose_landmarks:
            return self.vacio_dict("DETECTANDO...")

        # =========================================
        # 🔥 LÓGICA DE VALIDACIÓN TOTAL
        # =========================================
        horizontal = detectar_cuerpo_horizontal(results)
        agitacion = detectar_agitacion(results)
        
        # SI NO ESTÁ HORIZONTAL, RESETEAMOS EL SWOLF (No permitimos puntos gratis)
        if not horizontal:
            self.swolf_calc.reset()
            swolf_val = 0
            self.nivel = "---"
            estado_alerta = "MALA HIDRODINAMICA (VERTICAL)"
        else:
            # SOLO SI ESTÁ HORIZONTAL Y SE MUEVE, SUMAMOS TIEMPO
            if agitacion:
                self.swolf_calc.sumar_tiempo(delta_t)
                if (ahora - self.ultima_brazada) > self.cooldown_brazada:
                    self.swolf_calc.contar_brazada()
                    self.ultima_brazada = ahora
                estado_alerta = "TECNICA CORRECTA"
            else:
                estado_alerta = "NADADOR DETENIDO"

            datos_swolf = self.swolf_calc.calcular()
            swolf_val = datos_swolf["swolf"]

            # Asignación de Nivel solo si hay nado real
            if swolf_val > 0:
                if swolf_val < 35: self.nivel = "AVANZADO"
                elif swolf_val < 50: self.nivel = "INTERMEDIO"
                else: self.nivel = "PRINCIPIANTE"
            else:
                self.nivel = "---"

        # Métricas Biomecánicas
        cabeza_baja = detectar_cabeza_baja(results)
        riesgo = detectar_riesgo(results, agitacion, cabeza_baja)
        eficiencia = eficiencia_brazada(results) if horizontal else 0
        
        lm = results.pose_landmarks.landmark
        angulo_brazada = self.calcular_angulo(lm[11], lm[13], lm[15])

        if riesgo: estado_alerta = "PELIGRO: POSIBLE AHOGAMIENTO"

        return {
            "estado_yolo": estado_yolo,
            "ritmo": detectar_ritmo(results) if (horizontal and agitacion) else "PARADO",
            "swolf": swolf_val,
            "nivel": self.nivel,
            "alerta": estado_alerta,
            "eficiencia_brazada": eficiencia,
            "respiracion": "RESPIRANDO" if abs(lm[0].x - (lm[11].x + lm[12].x)/2) > 0.08 else "NO RESPIRA",
            "angulo_brazada": angulo_brazada,
            "horizontal": horizontal
        }

    def vacio_dict(self, alerta):
        return {
            "estado_yolo": "AUSENCIA", "ritmo": "---", "swolf": 0, "nivel": "---",
            "alerta": alerta, "eficiencia_brazada": 0, "respiracion": "---",
            "angulo_brazada": 0, "horizontal": False
        }