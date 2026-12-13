import numpy as np
import pytest

from vicsek import VicsekSimulation, barrido_ruido


@pytest.fixture(autouse=True)
def semilla():
    np.random.seed(1234)


def test_estado_inicial():
    sim = VicsekSimulation(num_agentes=50, tamano_mundo=10.0)
    assert sim.posiciones.shape == (50, 2)
    assert sim.angulos.shape == (50,)
    assert np.all((sim.posiciones >= 0) & (sim.posiciones < 10.0))
    assert np.all((sim.angulos >= -np.pi) & (sim.angulos < np.pi))
    assert sim.densidad == pytest.approx(0.5)


def test_posiciones_permanecen_en_el_dominio():
    sim = VicsekSimulation(num_agentes=100, tamano_mundo=5.0, velocidad=0.7, ruido=2.0)
    for _ in range(50):
        sim.paso_simulacion()
        assert np.all((sim.posiciones >= 0) & (sim.posiciones < sim.L))


def test_velocidad_constante():
    sim = VicsekSimulation(num_agentes=30, tamano_mundo=100.0, velocidad=0.3)
    antes = sim.posiciones.copy()
    sim.paso_simulacion()
    paso = sim.posiciones - antes
    paso -= sim.L * np.round(paso / sim.L)
    assert np.allclose(np.hypot(paso[:, 0], paso[:, 1]), 0.3)


def test_orden_alineado_y_aleatorio():
    sim = VicsekSimulation(num_agentes=2000)
    sim.angulos[:] = 0.7
    assert sim.calcular_orden_global() == pytest.approx(1.0)
    sim.angulos = np.random.rand(sim.N) * 2 * np.pi - np.pi
    assert sim.calcular_orden_global() < 0.1


def test_sin_ruido_el_orden_alineado_se_conserva():
    sim = VicsekSimulation(num_agentes=100, ruido=0.0)
    sim.angulos[:] = 1.0
    for _ in range(20):
        sim.paso_simulacion()
    assert sim.calcular_orden_global() == pytest.approx(1.0)


def test_vecinos_a_traves_de_la_frontera():
    """Convención de mínima imagen: dos partículas a ambos lados del borde son vecinas."""
    sim = VicsekSimulation(num_agentes=2, tamano_mundo=10.0, velocidad=0.0, radio=1.0, ruido=0.0)
    sim.posiciones = np.array([[0.1, 5.0], [9.9, 5.0]])
    sim.angulos = np.array([0.0, np.pi / 2])
    sim.paso_simulacion()
    assert np.allclose(sim.angulos, np.pi / 4)


def test_particulas_lejanas_no_interactuan():
    sim = VicsekSimulation(num_agentes=2, tamano_mundo=10.0, velocidad=0.0, radio=1.0, ruido=0.0)
    sim.posiciones = np.array([[2.0, 5.0], [7.0, 5.0]])
    sim.angulos = np.array([0.0, np.pi / 2])
    sim.paso_simulacion()
    assert np.allclose(sim.angulos, [0.0, np.pi / 2])


def test_transicion_de_fase():
    """Con alta densidad, poco ruido da orden y mucho ruido da desorden."""
    res = barrido_ruido(N=200, L=8.0, niveles_ruido=[0.2, 5.0],
                        pasos_calentamiento=100, pasos_medicion=50, verbose=False)
    assert res.orden_medio[0] > 0.9
    assert res.orden_medio[1] < 0.3
    assert res.ruido_critico in (0.2, 5.0)
