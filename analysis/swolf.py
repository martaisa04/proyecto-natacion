import time

class SwolfCalculator:
    def __init__(self):
        self.tiempo_acumulado = 0
        self.ultimo_check = None
        self.brazadas = 0
        self.activo = False

    def iniciar(self):
        """Inicia o reanuda el cronómetro"""
        if not self.activo:
            self.ultimo_check = time.time()
            self.activo = True

    def pausar(self):
        """Pausa el cronómetro para que el tiempo no siga subiendo solo"""
        if self.activo and self.ultimo_check is not None:
            self.tiempo_acumulado += time.time() - self.ultimo_check
            self.ultimo_check = None
            self.activo = False

    def contar_brazada(self):
        """Solo cuenta brazadas si el sistema está activo"""
        if self.activo:
            self.brazadas += 1

    def calcular(self):
        """Calcula el SWOLF real basado solo en tiempo de actividad"""
        tiempo_total = self.tiempo_acumulado
        
        # Si está activo, sumamos el tiempo desde el último check hasta ahora
        if self.activo and self.ultimo_check is not None:
            tiempo_total += time.time() - self.ultimo_check

        # SWOLF = Tiempo (segundos) + Brazadas
        # Si no hay tiempo ni brazadas, el SWOLF es 0
        swolf = tiempo_total + self.brazadas if (tiempo_total > 0 or self.brazadas > 0) else 0

        return {
            "tiempo": round(tiempo_total, 2),
            "brazadas": self.brazadas,
            "swolf": round(swolf, 2)
        }

    def reset(self):
        """Reinicia todos los valores"""
        self.tiempo_acumulado = 0
        self.ultimo_check = None
        self.brazadas = 0
        self.activo = False