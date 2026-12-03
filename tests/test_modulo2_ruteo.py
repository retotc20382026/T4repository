import random
import pytest
from dijkstra import dijkstra, MinHeap
from dag import orden_topologico, ruta_minima, camino_critico
from grafo import lista_adyacencia

INF = float("inf")


def grafo(*aristas, doble=False):
    return lista_adyacencia([(a, b, float(w), doble) for a, b, w in aristas])


def test_minheap_saca_en_orden():
    rng = random.Random(1)
    datos = [rng.randint(0, 1000) for _ in range(200)]
    h = MinHeap()
    for x in datos:
        h.push(x)
    assert [h.pop() for _ in datos] == sorted(datos)


def test_dijkstra_prefiere_el_camino_barato():
    g = grafo(("A", "B", 1), ("B", "C", 2), ("A", "C", 10))
    assert dijkstra(g, "A", "C") == (["A", "B", "C"], 3.0)


def test_dijkstra_respeta_un_solo_sentido():
    g = grafo(("A", "B", 1))
    assert dijkstra(g, "A", "B") == (["A", "B"], 1.0)
    assert dijkstra(g, "B", "A") == (None, INF)


def test_dijkstra_doble_sentido():
    g = grafo(("A", "B", 1), doble=True)
    assert dijkstra(g, "B", "A") == (["B", "A"], 1.0)


def test_dijkstra_origen_igual_destino():
    assert dijkstra(grafo(("A", "B", 1)), "A", "A") == (["A"], 0)


def test_dijkstra_sin_camino():
    g = grafo(("A", "B", 1), ("C", "D", 1))
    assert dijkstra(g, "A", "D") == (None, INF)


def test_dijkstra_vs_floyd_warshall():
    rng = random.Random(7)
    for _ in range(30):
        nodos = [str(i) for i in range(8)]
        aristas = [(a, b, rng.randint(1, 20)) for a in nodos for b in nodos
                   if a != b and rng.random() < 0.3]
        g = grafo(*aristas)
        for x in nodos:
            g.setdefault(x, [])
        d = {(a, b): (0 if a == b else INF) for a in nodos for b in nodos}
        for a, b, w in aristas:
            d[(a, b)] = min(d[(a, b)], w)
        for k in nodos:
            for i in nodos:
                for j in nodos:
                    if d[(i, k)] + d[(k, j)] < d[(i, j)]:
                        d[(i, j)] = d[(i, k)] + d[(k, j)]
        for a in nodos:
            for b in nodos:
                assert dijkstra(g, a, b)[1] == d[(a, b)]


def dag_ejemplo():
    return grafo(("A", "B", 2), ("A", "C", 4), ("B", "D", 3),
                 ("C", "D", 2), ("D", "E", 5))


def test_orden_topologico_respeta_dependencias():
    g = dag_ejemplo()
    pos = {n: i for i, n in enumerate(orden_topologico(g))}
    for u in g:
        for v, _ in g[u]:
            assert pos[u] < pos[v]


def test_dag_detecta_ciclos():
    with pytest.raises(ValueError):
        orden_topologico(grafo(("A", "B", 1), ("B", "A", 1)))


def test_dag_ruta_minima():
    assert ruta_minima(dag_ejemplo(), "A", "E") == (["A", "B", "D", "E"], 10.0)


def test_dag_camino_critico():
    assert camino_critico(dag_ejemplo()) == (["A", "C", "D", "E"], 11.0)


def test_dag_ruta_minima_sin_camino():
    assert ruta_minima(dag_ejemplo(), "E", "A") == (None, INF)