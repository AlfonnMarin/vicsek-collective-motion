"""Experimento de transición de fase: parámetro de orden frente al ruido."""

import sys
from dataclasses import dataclass

import numpy as np

from .model import VicsekSimulation


@dataclass
class ResultadoBarrido:
    """Resultado de un barrido de ruido."""

    ruido: np.ndarray        # niveles de ruido eta
    orden_medio: np.ndarray  # phi medio en el régimen estacionario
    orden_std: np.ndarray    # desviación típica de phi (máxima cerca del punto crítico)
    N: int
    L: float
    v: float
    r: float

    @property
    def densidad(self):
        return self.N / self.L**2

    @property
    def ruido_critico(self):
        """Estimación de eta_c: ruido con la máxima fluctuación del orden."""
        return float(self.ruido[np.argmax(self.orden_std)])


def barrido_ruido(N=300, L=20.0, v=0.2, r=1.0, niveles_ruido=None,
                  pasos_calentamiento=200, pasos_medicion=100, verbose=True):
    """Simula el sistema para cada nivel de ruido y mide el parámetro de orden.

    Para cada eta se descartan ``pasos_calentamiento`` pasos (régimen transitorio) y se
    promedia phi durante ``pasos_medicion`` pasos.
    """
    if niveles_ruido is None:
        niveles_ruido = np.linspace(0, 5.0, 25)
    niveles_ruido = np.asarray(niveles_ruido, dtype=float)

    medias, desviaciones = [], []
    for i, ruido_val in enumerate(niveles_ruido):
        if verbose:
            sys.stdout.write(f"\rSimulando... Ruido {ruido_val:.2f} ({i + 1}/{len(niveles_ruido)})")
            sys.stdout.flush()

        sim = VicsekSimulation(num_agentes=N, tamano_mundo=L, velocidad=v, radio=r, ruido=ruido_val)
        for _ in range(pasos_calentamiento):
            sim.paso_simulacion()

        orden_temporal = []
        for _ in range(pasos_medicion):
            sim.paso_simulacion()
            orden_temporal.append(sim.calcular_orden_global())

        medias.append(np.mean(orden_temporal))
        desviaciones.append(np.std(orden_temporal))

    if verbose:
        print()
    return ResultadoBarrido(niveles_ruido, np.array(medias), np.array(desviaciones), N, L, v, r)
