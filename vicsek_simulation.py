"""Simulador del modelo de Vicsek: interfaz de consola.

Ejecución:
    python vicsek_simulation.py

Modos:
    1. Animación: visualización en tiempo real del movimiento de las partículas.
    2. Experimento: barrido de ruido y gráfica de la transición de fase phi(eta).
"""

import numpy as np
import matplotlib.pyplot as plt

from vicsek.experiment import barrido_ruido
from vicsek.visualization import crear_animacion, graficar_transicion

plt.style.use('ggplot')


# =======
# CONSOLA
# =======

def solicitar_parametro(mensaje, valor_defecto, tipo=float):
    """Solicita un valor por consola mostrando la sugerencia por defecto."""
    entrada = input(f"{mensaje} [Por defecto: {valor_defecto}]: ")
    if not entrada:
        return valor_defecto
    try:
        return tipo(entrada)
    except ValueError:
        print(f"Error: Entrada no válida. Usando valor por defecto: {valor_defecto}")
        return valor_defecto


def configurar_semilla():
    """Fija la semilla del generador aleatorio (reproducibilidad) o usa una aleatoria."""
    entrada = input("Semilla aleatoria (Enter para usar reloj del sistema/aleatorio): ")
    if entrada:
        try:
            semilla = int(entrada)
            np.random.seed(semilla)
            print(f"-> Semilla fijada en: {semilla}")
            return
        except ValueError:
            print("-> Entrada no numérica. Usando modo aleatorio.")
    else:
        print("-> Modo aleatorio activado (sin semilla fija).")
    np.random.seed(None)


# ==================
# MODOS DE EJECUCIÓN
# ==================

def ejecutar_animacion(N, L, v, r, eta):
    print("\n--- INICIANDO ANIMACIÓN ---")
    fig, anim, _ = crear_animacion(N, L, v, r, eta)
    plt.show()
    return anim


def ejecutar_experimento_fase(N, L, v, r):
    print("\n--- INICIANDO EXPERIMENTO (Barrido de Ruido) ---")
    print(f"Parámetros: N={N}, L={L}, v={v}, r={r}, rho={N / L**2:.2f}")
    res = barrido_ruido(N, L, v, r)
    print(f"Generando gráfica... (Punto crítico estimado en eta={res.ruido_critico:.2f})")
    graficar_transicion(res)
    plt.show()
    return res


# ================
# CÓDIGO PRINCIPAL
# ================

def main():
    print("=== CONFIGURACIÓN DEL MODELO DE VICSEK ===")
    configurar_semilla()

    print("\nSeleccione el modo de ejecución:")
    print("1. Animación (Ver comportamiento)")
    print("2. Experimento (Gráfica de transición de fase)")
    modo = input("Opción [1/2] (Por defecto 1): ")

    print("\n--- Configuración de Parámetros ---")
    n_agentes = solicitar_parametro("Número de Agentes (N)", 300, int)
    tamano = solicitar_parametro("Tamaño del Mundo (L)", 20.0, float)
    velocidad = solicitar_parametro("Velocidad (v)", 0.2, float)
    radio = solicitar_parametro("Radio de interacción (r)", 1.0, float)

    if modo == "2":
        ejecutar_experimento_fase(n_agentes, tamano, velocidad, radio)
    else:
        # En el experimento el ruido se barre; aquí se pide un valor fijo
        ruido = solicitar_parametro("Nivel de Ruido (eta)", 0.3, float)
        ejecutar_animacion(n_agentes, tamano, velocidad, radio, ruido)


if __name__ == "__main__":
    main()
