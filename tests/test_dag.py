import unittest

from dag import camino_critico, orden_topologico, ruta_minima
from grafo import lista_adyacencia


def grafo(*aristas):
    return lista_adyacencia([(a, b, w, False) for a, b, w in aristas])


class TestDAG(unittest.TestCase):
    def setUp(self):
        self.g = grafo(('A', 'B', 2), ('A', 'C', 4), ('B', 'D', 3),
                       ('C', 'D', 2), ('D', 'E', 5))

    def test_orden_topologico(self):
        pos = {n: i for i, n in enumerate(orden_topologico(self.g))}
        for u in self.g:
            for v, _ in self.g[u]:
                self.assertLess(pos[u], pos[v])

    def test_detecta_ciclos(self):
        with self.assertRaises(ValueError):
            orden_topologico(grafo(('A', 'B', 1), ('B', 'A', 1)))

    def test_ruta_minima(self):
        self.assertEqual(ruta_minima(self.g, 'A', 'E'), (['A', 'B', 'D', 'E'], 10))

    def test_camino_critico(self):
        self.assertEqual(camino_critico(self.g), (['A', 'C', 'D', 'E'], 11))

    def test_sin_camino(self):
        self.assertEqual(ruta_minima(self.g, 'E', 'A'), (None, float('inf')))

    def test_nodo_inexistente(self):
        with self.assertRaises(ValueError):
            ruta_minima(self.g, 'Z', 'Z')
