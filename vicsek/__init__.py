"""Simulación del modelo de Vicsek de movimiento colectivo.

Módulos:
    model          Clase ``VicsekSimulation`` (dinámica del modelo).
    experiment     Barrido de ruido para estudiar la transición de fase.
    visualization  Animación y gráfica de la transición de fase.
"""

from .model import VicsekSimulation
from .experiment import barrido_ruido, ResultadoBarrido

__all__ = ["VicsekSimulation", "barrido_ruido", "ResultadoBarrido"]
__version__ = "1.1.0"
