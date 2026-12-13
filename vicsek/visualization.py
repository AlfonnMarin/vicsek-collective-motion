"""Animación del sistema y gráfica de la transición de fase."""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

from .model import VicsekSimulation


def crear_animacion(N=300, L=20.0, v=0.2, r=1.0, eta=0.3, frames=200, interval=30):
    """Crea la animación del modelo (flechas coloreadas por orientación).

    Devuelve ``(fig, anim, sim)``. Para verla: ``plt.show()``; para guardarla:
    ``anim.save('vicsek.gif')``.
    """
    sim = VicsekSimulation(num_agentes=N, tamano_mundo=L, velocidad=v, radio=r, ruido=eta)

    fig, ax = plt.subplots(figsize=(7, 7))
    ax.set_xlim(0, sim.L)
    ax.set_ylim(0, sim.L)
    ax.set_facecolor('#222222')
    ax.set_title(rf"Modelo Vicsek (N={N}, L={L}, $\eta$={eta})")
    ax.grid(False)

    flechas = ax.quiver(sim.posiciones[:, 0], sim.posiciones[:, 1],
                        np.cos(sim.angulos), np.sin(sim.angulos),
                        sim.angulos, cmap='hsv', pivot='mid',
                        clim=[-np.pi, np.pi], scale=25)

    def update(frame):
        sim.paso_simulacion()
        flechas.set_offsets(sim.posiciones)
        flechas.set_UVC(np.cos(sim.angulos), np.sin(sim.angulos), sim.angulos)
        orden = sim.calcular_orden_global()
        ax.set_title(f"Paso: {frame} | Ruido: {sim.eta} | Orden: {orden:.2f}", color="black")
        return flechas,

    anim = FuncAnimation(fig, update, frames=frames, interval=interval, blit=False)
    return fig, anim, sim


def graficar_transicion(res):
    """Dibuja phi frente a eta a partir de un ``ResultadoBarrido``. Devuelve la figura."""
    eta_c = res.ruido_critico
    eta_max = float(res.ruido.max())

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.errorbar(res.ruido, res.orden_medio, yerr=res.orden_std,
                fmt='-o', color='teal', ecolor='gray', capsize=3, label='Datos simulados')
    ax.axvline(x=eta_c, color='red', linestyle='--', alpha=0.6, label=r'$\eta_c$ (crítico)')

    ax.text(eta_c / 2, 0.2, "FASE\nORDENADA",
            fontsize=10, color='green', ha='center', weight='bold', alpha=0.5)
    ax.text(eta_c + (eta_max - eta_c) / 2, 0.2, "FASE\nDESORDENADA",
            fontsize=10, color='gray', ha='center', weight='bold', alpha=0.5)

    texto_params = (rf"$N = {res.N}$" + "\n" + rf"$L = {res.L}$" + "\n"
                    + rf"$\rho = {res.densidad:.2f}$" + "\n" + rf"$v = {res.v}$")
    props = dict(boxstyle='round', facecolor='white', alpha=0.8, edgecolor='gray')
    ax.text(0.95, 0.95, texto_params, transform=ax.transAxes, fontsize=10,
            verticalalignment='top', horizontalalignment='right', bbox=props)

    ax.set_title(rf"Transición de fase Vicsek ($\rho={res.densidad:.2f}$)")
    ax.set_xlabel(r"Ruido ($\eta$)")
    ax.set_ylabel(r"Orden ($\phi$)")
    ax.set_ylim(-0.05, 1.05)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='lower left')
    return fig
