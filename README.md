# Collective Motion: the Vicsek Model

[![CI](https://github.com/AlfonnMarin/vicsek-collective-motion/actions/workflows/ci.yml/badge.svg)](https://github.com/AlfonnMarin/vicsek-collective-motion/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)

*[Versión en español](README.es.md)*

Python simulator of the **Vicsek model** (1995) of self-propelled particles. It shows how collective order (bird flocks, fish schools) emerges from simple local rules without a leader, and how that order breaks down above a critical noise level (**phase transition**).

Final project for the **Programming** course (1st year, BSc in Aerospace Engineering, ETSIAE-UPM, 2025-26), graded **9.4/10**.

![Vicsek model animation](docs/img/vicsek_animacion.gif)

## Contents

1. [The model](#1-the-model)
2. [Installation and usage](#2-installation-and-usage)
3. [Results](#3-results)
4. [Repository structure](#4-repository-structure)
5. [Implementation](#5-implementation)
6. [Tests](#6-tests)
7. [Authors](#7-authors)
8. [References](#8-references)

## 1. The model

N particles move at constant speed v₀ in a square domain of side L with periodic boundaries (torus topology). At each time step, every particle:

1. **Aligns:** takes the mean direction of the neighbours within a radius r.
2. **Gets noise:** a uniform random perturbation in [−η/2, η/2] is added.
3. **Moves:** advances v₀ in its new direction.

```
θᵢ(t+1) = ⟨θⱼ(t)⟩_{|rᵢ − rⱼ| ≤ r} + ξᵢ(t)
rᵢ(t+1) = rᵢ(t) + v₀ · (cos θᵢ, sin θᵢ)
```

The degree of coordination is measured with the **order parameter**, which is 1 when all particles move in the same direction and 0 when they move at random:

```
φ = | (1/N) Σ (cos θᵢ, sin θᵢ) |
```

The full theoretical background is in the [analysis notebook](notebooks/Vicsek_Analysis_Notebook.ipynb) (in Spanish).

## 2. Installation and usage

Requires Python 3.10 or later.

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

The program asks in the console for a seed (optional, to reproduce results), the mode and the parameters. Pressing Enter uses the defaults. The console interface is in Spanish.

| Mode | What it does |
|---|---|
| 1. Animation | Shows the particles moving in real time, coloured by heading, with the order φ at each step. |
| 2. Experiment | Sweeps the noise η from 0 to 5, measures φ in steady state and plots the phase transition with the estimated critical point. |

| Parameter | Default | Meaning |
|---|---|---|
| N | 300 | Number of particles |
| L | 20.0 | Domain side |
| v | 0.2 | Speed (displacement per step) |
| r | 1.0 | Interaction radius |
| η | 0.3 | Noise amplitude (animation mode only) |

### Using it from code

```python
import numpy as np
from vicsek import VicsekSimulation, barrido_ruido

np.random.seed(42)
sim = VicsekSimulation(num_agentes=400, tamano_mundo=10.0, ruido=0.5)
for _ in range(300):
    sim.paso_simulacion()
print(sim.calcular_orden_global())

res = barrido_ruido(N=400, L=10.0)   # noise sweep (phase transition)
print(res.ruido_critico)
```

## 3. Results

**Low noise vs high noise.** At the same density, the system forms aligned flocks with little noise (φ ≈ 1) and becomes disordered with a lot of noise (φ ≈ 0).

![Ordered and disordered phases](docs/img/instantaneas_orden_desorden.png)

**Phase transition.** Mean order φ versus noise η. Error bars are the standard deviation of φ in steady state; the critical point η_c is estimated where those fluctuations peak.

| Low density (ρ = 0.75; defaults) | High density (ρ = 4) |
|---|---|
| ![Phase transition at ρ = 0.75](docs/img/transicion_fase_rho075.png) | ![Phase transition at ρ = 4](docs/img/transicion_fase_rho4.png) |
| η_c ≈ 1.7 | η_c ≈ 3.5 |

The higher the density, the more neighbours each particle has and the more noise is needed to destroy the order: η_c increases with ρ.

All these figures are generated with the code in this repository and a fixed seed:

```bash
python scripts/generate_figures.py
```

## 4. Repository structure

```
vicsek-collective-motion/
├── vicsek_simulation.py            Main program (console menu)
├── vicsek/
│   ├── model.py                    VicsekSimulation class: model dynamics
│   ├── experiment.py               Noise sweep (phase transition)
│   └── visualization.py            Animation and phase-transition plot
├── notebooks/
│   ├── Vicsek_Analysis_Notebook.ipynb   Notebook with theory, development and conclusions
│   └── img/                        Diagrams used in the notebook
├── docs/
│   ├── Vicsek_Model_Presentation.pdf    Presentation (viewable directly on GitHub)
│   ├── Vicsek_Model_Presentation.pptx   Original presentation
│   └── img/                        Result figures
├── scripts/generate_figures.py     Regenerates the figures in docs/img
├── tests/test_model.py             Automated tests
└── requirements.txt
```

The notebook, the presentation and the code identifiers are in Spanish.

## 5. Implementation

- **NumPy vectorisation.** The system state is two arrays (positions N×2 and angles N). All pairwise distances are computed at once with broadcasting, without Python loops.
- **Minimum image convention.** On the torus, the separation between two particles is corrected as Δx − L·round(Δx/L), so two particles on either side of a boundary are recognised as neighbours.
- **Vector angular average.** The mean heading is obtained by summing the unit vectors (cos θ, sin θ) and applying `arctan2`. This avoids the error of averaging angles arithmetically near ±π (the mean of 179° and −179° is 180°, not 0°).
- **Experiment protocol.** For each noise level, 200 transient steps are discarded and φ is averaged over 100 steps.

## 6. Tests

```bash
pip install pytest
```

```bash
pytest
```

The tests check that particles stay inside the domain and move at constant speed, the order parameter in limiting cases, interaction across the periodic boundaries and the order–disorder transition. GitHub Actions runs them on every change.

## 7. Authors

Group project (group M4, 1st year Aerospace Engineering):

- **Alfonso Marín-Herlinger Requena**: architecture and development of the vectorised simulation engine, toroidal topology, phase-transition analysis and project coordination.
- Jaime Márquez Andrés
- Bruno López-Nava Velasco
- Guillermo Larios Álvarez de Toledo

Programming course, lecturer Santiago Madruga. ETSIAE, Universidad Politécnica de Madrid.

## 8. References

1. Vicsek, T., Czirók, A., Ben-Jacob, E., Cohen, I. and Shochet, O. (1995). *Novel type of phase transition in a system of self-driven particles*. Physical Review Letters, 75(6), 1226.
2. Reynolds, C. W. (1987). *Flocks, herds and schools: A distributed behavioral model*. SIGGRAPH '87.
