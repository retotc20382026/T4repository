import itertools
import random
import unittest

from core2.tsp import tsp_ramificacion_poda


def costo(d, ruta):
    return sum(d[a][b] for a, b in zip(ruta, ruta[1:]))


def matriz(n, semilla):
    rng = random.Random(semilla)
    return [[0 if i == j else rng.randint(1, 100) for j in range(n)]
            for i in range(n)]


class TestTSP(unittest.TestCase):
    def test_contra_fuerza_bruta(self):
        for semilla in range(30):
            d = matriz(7, semilla)
            mejor = min(costo(d, (0,) + p + (0,))
                        for p in itertools.permutations(range(1, 7)))
            r = tsp_ramificacion_poda(d)
            self.assertEqual(r['costo'], mejor)
            self.assertEqual(costo(d, r['ruta']), mejor)

    def test_ruta_circular(self):
        r = tsp_ramificacion_poda(matriz(8, 1), inicio=3)
        self.assertEqual((r['ruta'][0], r['ruta'][-1]), (3, 3))
        self.assertEqual(sorted(r['ruta'][:-1]), list(range(8)))

    def test_hay_poda(self):
        r = tsp_ramificacion_poda(matriz(10, 2))
        self.assertGreater(r['ramas_podadas'], 0)

    def test_matriz_no_cuadrada(self):
        with self.assertRaises(ValueError):
            tsp_ramificacion_poda([[0, 1], [1]])

    def test_distancia_negativa(self):
        with self.assertRaises(ValueError):
            tsp_ramificacion_poda([[0, -1], [1, 0]])
