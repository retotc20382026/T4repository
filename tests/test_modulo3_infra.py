import random
from kruskal import kruskal
from flujo_maximo import flujo_maximo


def calles(*aristas, doble=True):
    return [(a, b, float(w), doble) for a, b, w in aristas]


def test_kruskal_ejemplo_clasico():
    aristas, costo = kruskal(calles(("A", "B", 1), ("B", "C", 2),
                                    ("A", "C", 3), ("C", "D", 4)))
    assert aristas == [("A", "B", 1.0), ("B", "C", 2.0), ("C", "D", 4.0)]
    assert costo == 7.0


def test_kruskal_grafo_desconectado_da_bosque():
    aristas, costo = kruskal(calles(("A", "B", 1), ("C", "D", 2)))
    assert len(aristas) == 2 and costo == 3.0


def prim_costo(nodos, aristas):
    ady = {n: [] for n in nodos}
    for a, b, w, _ in aristas:
        ady[a].append((w, b))
        ady[b].append((w, a))
    visto, total = {nodos[0]}, 0.0
    while len(visto) < len(nodos):
        w, b = min((w, b) for a in visto for w, b in ady[a] if b not in visto)
        visto.add(b)
        total += w
    return total


def test_kruskal_vs_prim_aleatorio():
    rng = random.Random(3)
    for _ in range(30):
        nodos = [str(i) for i in range(10)]
        aristas = [(nodos[i - 1], nodos[i], float(rng.randint(1, 50)), True)
                   for i in range(1, 10)]
        aristas += [(a, b, float(rng.randint(1, 50)), True)
                    for a in nodos for b in nodos
                    if a < b and rng.random() < 0.3]
        assert kruskal(aristas)[1] == prim_costo(nodos, aristas)


def red_ejemplo():
    return [("S", "A", 10.0, False), ("S", "B", 5.0, False),
            ("A", "B", 15.0, False), ("A", "T", 5.0, False),
            ("B", "T", 10.0, False)]


def test_flujo_maximo_ejemplo():
    flujo, cuellos = flujo_maximo(red_ejemplo(), "S", "T")
    assert flujo == 15.0
    # teorema max-flow min-cut: la capacidad del corte iguala al flujo
    assert sum(c for _, _, c in cuellos) == flujo


def test_flujo_doble_sentido():
    assert flujo_maximo([("A", "B", 7.0, True)], "B", "A")[0] == 7.0


def test_flujo_sin_camino():
    assert flujo_maximo([("A", "B", 5.0, False)], "B", "A") == (0, [])


def test_flujo_fuente_igual_sumidero():
    assert flujo_maximo(red_ejemplo(), "S", "S") == (0, [])