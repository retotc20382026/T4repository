import itertools
import random
import pytest
from core2.mochila import mochila


def test_mochila_ejemplo():
    items = [("a", 5, 10), ("b", 4, 40), ("c", 6, 30), ("d", 3, 50)]
    r = mochila(10, items)
    assert r["valor_maximo"] == 90
    assert r["peso_total"] == 7
    assert r["seleccionados"] == [("b", 4, 40), ("d", 3, 50)]


def test_mochila_capacidad_cero():
    r = mochila(0, [("a", 1, 5)])
    assert r["valor_maximo"] == 0 and r["seleccionados"] == []


def test_mochila_ignora_lo_que_no_cabe():
    r = mochila(5, [("x", 10, 100), ("y", 5, 1)])
    assert r["valor_maximo"] == 1 and r["seleccionados"] == [("y", 5, 1)]


def test_mochila_validaciones():
    with pytest.raises(ValueError):
        mochila(-1, [])
    with pytest.raises(ValueError):
        mochila(5, [("a", 0, 1)])
    with pytest.raises(ValueError):
        mochila(5, [("a", 1, -1)])


def fuerza_bruta(cap, items):
    mejor = 0
    for r in range(len(items) + 1):
        for comb in itertools.combinations(items, r):
            if sum(p for _, p, _ in comb) <= cap:
                mejor = max(mejor, sum(v for _, _, v in comb))
    return mejor


def test_mochila_vs_fuerza_bruta():
    rng = random.Random(11)
    for _ in range(100):
        items = [(f"i{k}", rng.randint(1, 12), rng.randint(0, 50))
                 for k in range(rng.randint(0, 8))]
        cap = rng.randint(0, 30)
        r = mochila(cap, items)
        assert r["valor_maximo"] == fuerza_bruta(cap, items)
        assert r["peso_total"] <= cap
        assert sum(v for _, _, v in r["seleccionados"]) == r["valor_maximo"]


@pytest.mark.skip(reason="El TSP con ramificación y poda aún no está en ninguna rama")
def test_tsp_pendiente():
    pass