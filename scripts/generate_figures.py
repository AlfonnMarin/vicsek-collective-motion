"""Genera las figuras del README en docs/img/ (semilla fija, reproducible).

Uso (desde la raíz del repositorio):
    python scripts/generate_figures.py
"""

from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import PillowWriter

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from vicsek import VicsekSimulation, barrido_ruido  # noqa: E402
from vicsek.visualization import crear_animacion, graficar_transicion  # noqa: E402

SALIDA = RAIZ / "docs" / "img"
SEMILLA = 42


def instantaneas():
    """Estado tras 300 pasos con ruido bajo y alto (misma densidad)."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 6))
    for ax, eta, titulo in zip(axes, (0.3, 4.5), ("Ruido bajo: fase ordenada", "Ruido alto: fase desordenada")):
        np.random.seed(SEMILLA)
        sim = VicsekSimulation(num_agentes=400, tamano_mundo=10.0, ruido=eta)
        for _ in range(300):
            sim.paso_simulacion()
        ax.quiver(sim.posiciones[:, 0], sim.posiciones[:, 1], np.cos(sim.angulos), np.sin(sim.angulos),
                  sim.angulos, cmap="hsv", pivot="mid", clim=[-np.pi, np.pi], scale=30)
        ax.set_xlim(0, sim.L); ax.set_ylim(0, sim.L); ax.set_aspect("equal")
        ax.set_facecolor("#222222"); ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(rf"{titulo}  ($\eta$ = {eta}, $\phi$ = {sim.calcular_orden_global():.2f})")
    fig.suptitle(r"Modelo de Vicsek tras 300 pasos (N = 400, L = 10, $\rho$ = 4)")
    fig.tight_layout()
    fig.savefig(SALIDA / "instantaneas_orden_desorden.png", dpi=110)
    plt.close(fig)


def transiciones():
    """Transición de fase para la configuración por defecto y para un sistema denso."""
    for N, L, nombre in ((300, 20.0, "transicion_fase_rho075.png"), (400, 10.0, "transicion_fase_rho4.png")):
        np.random.seed(SEMILLA)
        res = barrido_ruido(N=N, L=L)
        print(f"  rho = {res.densidad:.2f}: eta_c ~ {res.ruido_critico:.2f}")
        fig = graficar_transicion(res)
        fig.savefig(SALIDA / nombre, dpi=110, bbox_inches="tight")
        plt.close(fig)


def animacion():
    np.random.seed(SEMILLA)
    fig, anim, _ = crear_animacion(N=300, L=10.0, eta=0.5, frames=150, interval=60)
    anim.save(SALIDA / "vicsek_animacion.gif", writer=PillowWriter(fps=15), dpi=60)
    plt.close(fig)


if __name__ == "__main__":
    SALIDA.mkdir(parents=True, exist_ok=True)
    plt.style.use("ggplot")
    print("Instantáneas..."); instantaneas()
    print("Transiciones de fase..."); transiciones()
    print("Animación..."); animacion()
    print(f"Figuras guardadas en {SALIDA}")
