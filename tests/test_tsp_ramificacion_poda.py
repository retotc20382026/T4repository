import pytest
from core2.tsp import tsp_ramificacion_poda


def test_tsp_ejemplo_clasico():
    matriz = [
        [0, 10, 15, 20],
        [10, 0, 35, 25],
        [15, 35, 0, 30],
        [20, 25, 30, 0],
    ]

    r = tsp_ramificacion_poda(matriz)

    assert r["costo"] == 80
    assert r["ruta"][0] == 0
    assert r["ruta"][-1] == 0
    assert len(r["ruta"]) == 5


def test_tsp_visita_todos_los_nodos_una_vez():
    matriz = [
        [0, 10, 15, 20],
        [10, 0, 35, 25],
        [15, 35, 0, 30],
        [20, 25, 30, 0],
    ]

    r = tsp_ramificacion_poda(matriz)

    visitados = r["ruta"][:-1]

    assert set(visitados) == {0, 1, 2, 3}
    assert len(visitados) == len(set(visitados))


def test_tsp_costo_consistente():
    matriz = [
        [0, 4, 1, 9],
        [4, 0, 6, 3],
        [1, 6, 0, 7],
        [9, 3, 7, 0],
    ]

    r = tsp_ramificacion_poda(matriz)

    costo = 0
    ruta = r["ruta"]

    for i in range(len(ruta) - 1):
        costo += matriz[ruta[i]][ruta[i + 1]]

    assert costo == r["costo"]


def test_tsp_inicio_personalizado():
    matriz = [
        [0, 10, 15],
        [10, 0, 20],
        [15, 20, 0],
    ]

    r = tsp_ramificacion_poda(matriz, inicio=1)

    assert r["ruta"][0] == 1
    assert r["ruta"][-1] == 1


def test_tsp_matriz_no_cuadrada():
    with pytest.raises(ValueError):
        tsp_ramificacion_poda([
            [0, 1],
            [1, 0],
            [2, 3],
        ])


def test_tsp_inicio_fuera_de_rango():
    with pytest.raises(ValueError):
        tsp_ramificacion_poda([
            [0, 1],
            [1, 0],
        ], inicio=5)


def test_tsp_requiere_al_menos_dos_nodos():
    with pytest.raises(ValueError):
        tsp_ramificacion_poda([
            [0],
        ])


def test_tsp_reporta_metricas():
    matriz = [
        [0, 10, 15, 20],
        [10, 0, 35, 25],
        [15, 35, 0, 30],
        [20, 25, 30, 0],
    ]

    r = tsp_ramificacion_poda(matriz)

    assert "nodos_explorados" in r
    assert "ramas_podadas" in r
    assert "rutas_descartadas" in r
    assert "rutas_totales" in r
    assert "ahorro_pct" in r

    assert r["nodos_explorados"] > 0
    assert r["rutas_totales"] > 0


def test_tsp_metricas_son_consistentes():
    matriz = [
        [0, 12, 10, 19],
        [12, 0, 3, 7],
        [10, 3, 0, 6],
        [19, 7, 6, 0],
    ]

    r = tsp_ramificacion_poda(matriz)

    assert r["ramas_podadas"] >= 0
    assert r["rutas_descartadas"] >= 0
    assert 0 <= r["ahorro_pct"] <= 100