import unittest

from kruskal import UnionFind, kruskal


def calles(*aristas):
    return [(a, b, w, True) for a, b, w in aristas]


class TestKruskal(unittest.TestCase):
    def test_arbol_minimo(self):
        aristas, costo = kruskal(calles(('A', 'B', 1), ('B', 'C', 2),
                                        ('A', 'C', 3), ('C', 'D', 4)))
        self.assertEqual(aristas, [('A', 'B', 1), ('B', 'C', 2), ('C', 'D', 4)])
        self.assertEqual(costo, 7)

    def test_grafo_desconectado_da_bosque(self):
        aristas, costo = kruskal(calles(('A', 'B', 1), ('C', 'D', 2)))
        self.assertEqual((len(aristas), costo), (2, 3))

    def test_sin_calles(self):
        self.assertEqual(kruskal([]), ([], 0))

    def test_union_find_detecta_ciclo(self):
        u = UnionFind()
        self.assertTrue(u.unir('A', 'B'))
        self.assertTrue(u.unir('B', 'C'))
        self.assertFalse(u.unir('A', 'C'))
