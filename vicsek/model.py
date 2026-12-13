"""Núcleo del modelo de Vicsek (1995) con condiciones de frontera periódicas."""

import numpy as np


class VicsekSimulation:
    """Sistema de N partículas autopropulsadas en un dominio cuadrado toroidal de lado L.

    En cada paso, cada partícula adopta la dirección media de sus vecinos (radio ``r``,
    incluida ella misma), más un ruido uniforme en [-eta/2, eta/2], y avanza una
    distancia ``v``.

    Parámetros
    ----------
    num_agentes : int
        Número de partículas N.
    tamano_mundo : float
        Lado L del dominio.
    velocidad : float
        Módulo de la velocidad v0 (desplazamiento por paso).
    radio : float
        Radio de interacción r.
    ruido : float
        Amplitud del ruido eta.
    """

    # 1. Inicialización de la clase
    def __init__(self, num_agentes=300, tamano_mundo=20.0, velocidad=0.2, radio=1.0, ruido=0.3):
        self.N = int(num_agentes)
        self.L = float(tamano_mundo)
        self.v = float(velocidad)
        self.r = float(radio)
        self.eta = float(ruido)

        # 1.1 Posiciones iniciales aleatorias
        self.posiciones = np.random.rand(self.N, 2) * self.L

        # 1.2 Ángulos iniciales aleatorios (-pi, pi)
        self.angulos = np.random.rand(self.N) * 2 * np.pi - np.pi

    @property
    def densidad(self):
        """Densidad numérica rho = N / L^2."""
        return self.N / self.L**2

    # 2. Condiciones de frontera (mundo toroidal)
    def _aplicar_condiciones_toroidales(self):
        self.posiciones = self.posiciones % self.L

    # 3. Lógica del paso temporal (núcleo del modelo)
    def paso_simulacion(self):
        """Avanza un paso de tiempo (dt = 1)."""
        # 3.1 Matriz de distancias con convención de mínima imagen
        delta = self.posiciones[:, np.newaxis, :] - self.posiciones[np.newaxis, :, :]
        delta -= self.L * np.round(delta / self.L)
        dist_cuadrada = (delta**2).sum(axis=2)
        matriz_vecinos = dist_cuadrada <= self.r**2

        # 3.2 Regla de alineamiento (promedio vectorial de los vecinos)
        suma_cos = matriz_vecinos.dot(np.cos(self.angulos))
        suma_sin = matriz_vecinos.dot(np.sin(self.angulos))
        angulos_promedio = np.arctan2(suma_sin, suma_cos)

        # 3.3 Ruido uniforme en [-eta/2, eta/2]
        perturbacion = self.eta * (np.random.rand(self.N) - 0.5)
        self.angulos = angulos_promedio + perturbacion

        # 3.4 Actualización de posiciones (Euler explícito)
        vector_direccion = np.column_stack((np.cos(self.angulos), np.sin(self.angulos)))
        self.posiciones += self.v * vector_direccion

        # 3.5 Fronteras periódicas
        self._aplicar_condiciones_toroidales()

    # 4. Parámetro de orden
    def calcular_orden_global(self):
        """Parámetro de orden phi = |<(cos theta, sin theta)>|, entre 0 (desorden) y 1 (orden)."""
        promedio_x = np.cos(self.angulos).mean()
        promedio_y = np.sin(self.angulos).mean()
        return np.sqrt(promedio_x**2 + promedio_y**2)
