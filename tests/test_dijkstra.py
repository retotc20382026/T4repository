import random
import unittest

from dijkstra import MinHeap, dijkstra
from grafo import lista_adyacencia


class TestDijkstra(unittest.TestCase):
    def setUp(self):
        self.g = lista_adyacencia([('A', 'B', 4, False), ('A', 'C', 1, False),
                                   ('C', 'B', 1, False), ('B', 'D', 5, True),
                                   ('E', 'A', 1, False)])

    def test_ruta_mas_corta(self):
        self.assertEqual(dijkstra(self.g, 'A', 'D'), (['A', 'C', 'B', 'D'], 7))

    def test_doble_sentido(self):
        self.assertEqual(dijkstra(self.g, 'D', 'B'), (['D', 'B'], 5))

    def test_sin_camino(self):
        self.assertEqual(dijkstra(self.g, 'A', 'E'), (None, float('inf')))

    def test_origen_igual_destino(self):
        self.assertEqual(dijkstra(self.g, 'A', 'A'), (['A'], 0))

    def test_nodo_inexistente(self):
        with self.assertRaises(ValueError):
            dijkstra(self.g, 'Z', 'Z')

    def test_peso_negativo(self):
        g = lista_adyacencia([('A', 'B', -1, False)])
        with self.assertRaises(ValueError):
            dijkstra(g, 'A', 'B')

    def test_min_heap(self):
        datos = [random.Random(i).randint(0, 100) for i in range(300)]
        h = MinHeap()
        for x in datos:
            h.push(x)
        self.assertEqual([h.pop() for _ in datos], sorted(datos))
