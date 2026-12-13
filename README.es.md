# Movimiento colectivo: el modelo de Vicsek

*[English version](README.md)*

[![CI](https://github.com/AlfonnMarin/vicsek-collective-motion/actions/workflows/ci.yml/badge.svg)](https://github.com/AlfonnMarin/vicsek-collective-motion/actions/workflows/ci.yml)
[![Licencia: MIT](https://img.shields.io/badge/licencia-MIT-blue.svg)](LICENSE)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)

Simulador en Python del **modelo de Vicsek** (1995) de partículas autopropulsadas. Muestra cómo el orden colectivo (bandadas de aves, bancos de peces) surge de reglas locales simples, sin líder, y cómo ese orden se rompe por encima de un nivel crítico de ruido (**transición de fase**).

Trabajo final de la asignatura de **Programación** (1.º del Grado en Ingeniería Aeroespacial, ETSIAE-UPM, curso 2025-26), calificado con **9,4/10**.

![Animación del modelo de Vicsek](docs/img/vicsek_animacion.gif)

## Contenido

1. [El modelo](#1-el-modelo)
2. [Instalación y uso](#2-instalación-y-uso)
3. [Resultados](#3-resultados)
4. [Estructura del repositorio](#4-estructura-del-repositorio)
5. [Implementación](#5-implementación)
6. [Pruebas](#6-pruebas)
7. [Autores](#7-autores)
8. [Referencias](#8-referencias)

## 1. El modelo

N partículas se mueven con velocidad constante v₀ en un dominio cuadrado de lado L con fronteras periódicas (topología de toro). En cada paso de tiempo, cada partícula:

1. **Se alinea:** adopta la dirección media de los vecinos que tiene dentro de un radio r.
2. **Sufre ruido:** se le suma una perturbación aleatoria uniforme en [−η/2, η/2].
3. **Avanza:** se desplaza v₀ en su nueva dirección.

```
θᵢ(t+1) = ⟨θⱼ(t)⟩_{|rᵢ − rⱼ| ≤ r} + ξᵢ(t)
rᵢ(t+1) = rᵢ(t) + v₀ · (cos θᵢ, sin θᵢ)
```

El grado de coordinación se mide con el **parámetro de orden**, que vale 1 si todas las partículas van en la misma dirección y 0 si se mueven al azar:

```
φ = | (1/N) Σ (cos θᵢ, sin θᵢ) |
```

La fundamentación teórica completa está en el [cuaderno de análisis](notebooks/Vicsek_Analysis_Notebook.ipynb).

## 2. Instalación y uso

Requiere Python 3.10 o superior.

```bash
git clone https://github.com/AlfonnMarin/vicsek-collective-motion.git
```

```bash
cd vicsek-collective-motion
```

```bash
pip install -r requirements.txt
```

```bash
python vicsek_simulation.py
```

El programa pide por consola una semilla (opcional, para reproducir resultados), el modo y los parámetros. Pulsando Enter se usan los valores por defecto.

| Modo | Qué hace |
|---|---|
| 1. Animación | Muestra en tiempo real el movimiento de las partículas, coloreadas según su dirección, y el orden φ en cada paso. |
| 2. Experimento | Barre el ruido η de 0 a 5, mide φ en régimen estacionario y dibuja la transición de fase con el punto crítico estimado. |

| Parámetro | Defecto | Significado |
|---|---|---|
| N | 300 | Número de partículas |
| L | 20,0 | Lado del dominio |
| v | 0,2 | Velocidad (desplazamiento por paso) |
| r | 1,0 | Radio de interacción |
| η | 0,3 | Amplitud del ruido (solo en modo animación) |

### Uso desde código

```python
import numpy as np
from vicsek import VicsekSimulation, barrido_ruido

np.random.seed(42)
sim = VicsekSimulation(num_agentes=400, tamano_mundo=10.0, ruido=0.5)
for _ in range(300):
    sim.paso_simulacion()
print(sim.calcular_orden_global())

res = barrido_ruido(N=400, L=10.0)   # transición de fase
print(res.ruido_critico)
```

## 3. Resultados

**Ruido bajo frente a ruido alto.** Con la misma densidad, el sistema forma bandadas alineadas con poco ruido (φ ≈ 1) y se desordena con mucho ruido (φ ≈ 0).

![Fase ordenada y fase desordenada](docs/img/instantaneas_orden_desorden.png)

**Transición de fase.** Orden medio φ frente al ruido η. Las barras son la desviación típica de φ en el régimen estacionario; el punto crítico η_c se estima donde esas fluctuaciones son máximas.

| Densidad baja (ρ = 0,75; valores por defecto) | Densidad alta (ρ = 4) |
|---|---|
| ![Transición de fase con ρ = 0,75](docs/img/transicion_fase_rho075.png) | ![Transición de fase con ρ = 4](docs/img/transicion_fase_rho4.png) |
| η_c ≈ 1,7 | η_c ≈ 3,5 |

Cuanto mayor es la densidad, más vecinos tiene cada partícula y más ruido hace falta para destruir el orden: η_c crece con ρ.

Todas estas figuras se generan con el código del repositorio y semilla fija:

```bash
python scripts/generate_figures.py
```

## 4. Estructura del repositorio

```
vicsek-collective-motion/
├── vicsek_simulation.py            Programa principal (menú de consola)
├── vicsek/
│   ├── model.py                    Clase VicsekSimulation: dinámica del modelo
│   ├── experiment.py               Barrido de ruido (transición de fase)
│   └── visualization.py            Animación y gráfica de la transición
├── notebooks/
│   ├── Vicsek_Analysis_Notebook.ipynb   Cuaderno con la teoría, el desarrollo y las conclusiones
│   └── img/                        Esquemas usados en el cuaderno
├── docs/
│   ├── Vicsek_Model_Presentation.pdf    Presentación (se ve directamente en GitHub)
│   ├── Vicsek_Model_Presentation.pptx   Presentación original
│   └── img/                        Figuras de resultados
├── scripts/generate_figures.py     Regenera las figuras de docs/img
├── tests/test_model.py             Pruebas automáticas
└── requirements.txt
```

## 5. Implementación

- **Vectorización con NumPy.** El estado del sistema son dos matrices (posiciones N×2 y ángulos N). Las distancias entre todos los pares se calculan de una vez con *broadcasting*, sin bucles de Python.
- **Convención de mínima imagen.** En el toro, la separación entre dos partículas se corrige con Δx − L·round(Δx/L), de modo que dos partículas a ambos lados de un borde se reconocen como vecinas.
- **Promedio angular vectorial.** La dirección media se obtiene sumando los vectores unitarios (cos θ, sin θ) y aplicando `arctan2`. Así se evita el error del promedio aritmético de ángulos cerca de ±π (la media de 179° y −179° es 180°, no 0°).
- **Protocolo del experimento.** Para cada nivel de ruido se descartan 200 pasos de transitorio y se promedia φ durante 100 pasos.

## 6. Pruebas

```bash
pip install pytest
```

```bash
pytest
```

Las pruebas comprueban que las partículas permanecen en el dominio y se mueven a velocidad constante, el parámetro de orden en casos límite, la interacción a través de las fronteras periódicas y la transición orden-desorden. GitHub Actions las ejecuta en cada cambio.

## 7. Autores

Trabajo en grupo (grupo M4, 1.º GIA):

- **Alfonso Marín-Herlinger Requena**: arquitectura y desarrollo del motor de simulación vectorizado, matemática de la topología toroidal, análisis de la transición de fase y coordinación del proyecto.
- Jaime Márquez Andrés
- Bruno López-Nava Velasco
- Guillermo Larios Álvarez de Toledo

Asignatura de Programación, profesor Santiago Madruga. ETSIAE, Universidad Politécnica de Madrid.

## 8. Referencias

1. Vicsek, T., Czirók, A., Ben-Jacob, E., Cohen, I. y Shochet, O. (1995). *Novel type of phase transition in a system of self-driven particles*. Physical Review Letters, 75(6), 1226.
2. Reynolds, C. W. (1987). *Flocks, herds and schools: A distributed behavioral model*. SIGGRAPH '87.
