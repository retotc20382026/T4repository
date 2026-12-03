import random
import unittest

from core2.strings_algos import kmp_buscar, tabla_fallo


def busqueda_ingenua(texto, patron):
    return [i for i in range(len(texto) - len(patron) + 1)
            if texto.startswith(patron, i)]


class TestKMP(unittest.TestCase):
    def test_tabla_fallo(self):
        self.assertEqual(tabla_fallo('ABABC'), [0, 0, 1, 2, 0])

    def test_patron_del_reto(self):
        self.assertEqual(kmp_buscar('RRVARRRVAR', 'RRVAR'), [0, 5])

    def test_coincidencias_traslapadas(self):
        self.assertEqual(kmp_buscar('AAAA', 'AA'), [0, 1, 2])

    def test_sin_coincidencias(self):
        self.assertEqual(kmp_buscar('VVVV', 'RR'), [])

    def test_patron_mas_largo_que_texto(self):
        self.assertEqual(kmp_buscar('RR', 'RRVAR'), [])

    def test_texto_vacio(self):
        self.assertEqual(kmp_buscar('', 'R'), [])

    def test_patron_vacio(self):
        with self.assertRaises(ValueError):
            kmp_buscar('RRVAR', '')

    def test_contra_busqueda_ingenua(self):
        rng = random.Random(5)
        for _ in range(500):
            texto = ''.join(rng.choice('VRBA') for _ in range(rng.randint(0, 60)))
            patron = ''.join(rng.choice('VRBA') for _ in range(rng.randint(1, 4)))
            self.assertEqual(kmp_buscar(texto, patron),
                             busqueda_ingenua(texto, patron))

    def test_texto_grande(self):
        texto = 'V' * 1_000_000 + 'RRVAR'
        self.assertEqual(kmp_buscar(texto, 'RRVAR'), [1_000_000])
