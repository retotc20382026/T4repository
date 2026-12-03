import itertools
import random
import unittest

from core2.mochila import mochila


def fuerza_bruta(capacidad, items):
    return max(sum(v for _, _, v in c)
               for r in range(len(items) + 1)
               for c in itertools.combinations(items, r)
               if sum(p for _, p, _ in c) <= capacidad)


class TestMochila(unittest.TestCase):
    def test_ejemplo(self):
        items = [('a', 5, 10), ('b', 4, 40), ('c', 6, 30), ('d', 3, 50)]
        r = mochila(10, items)
        self.assertEqual(r['valor_maximo'], 90)
        self.assertEqual(r['peso_total'], 7)
        self.assertEqual(r['seleccionados'], [('b', 4, 40), ('d', 3, 50)])

    def test_capacidad_cero(self):
        r = mochila(0, [('a', 1, 5)])
        self.assertEqual((r['valor_maximo'], r['seleccionados']), (0, []))

    def test_capacidad_negativa(self):
        with self.assertRaises(ValueError):
            mochila(-1, [])

    def test_item_invalido(self):
        for item in [('a', 0, 1), ('a', 1, -1)]:
            with self.assertRaises(ValueError):
                mochila(5, [item])

    def test_contra_fuerza_bruta(self):
        rng = random.Random(11)
        for _ in range(100):
            items = [(str(k), rng.randint(1, 12), rng.randint(0, 50))
                     for k in range(rng.randint(0, 8))]
            capacidad = rng.randint(0, 30)
            r = mochila(capacidad, items)
            self.assertEqual(r['valor_maximo'], fuerza_bruta(capacidad, items))
            self.assertLessEqual(r['peso_total'], capacidad)
