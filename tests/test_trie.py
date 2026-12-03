import unittest
from core2.trie import Trie


class TestTrie(unittest.TestCase):
    def setUp(self):
        self.t = Trie()
        for p, f in [('México', 10), ('Mexicali', 5), ('Metepec', 8), ('mexico', 3)]:
            self.t.insertar(p, f)

    def test_orden_y_acentos(self):
        self.assertEqual(self.t.autocompletar('me', 5), [('México', 13), ('Metepec', 8), ('Mexicali', 5)])

    def test_cero_resultados(self):
        self.assertEqual(self.t.autocompletar("me", 0), [])

    def test_prefijo_inexistente(self):
        self.assertEqual(self.t.autocompletar('zz'), [])

    def test_enie_distinta_de_n(self):
        self.t.insertar('Peña')
        self.t.insertar('Pena')
        self.assertEqual(self.t.autocompletar('peñ'), [('Peña', 1)])

    def test_valores_invalidos(self):
        with self.assertRaises(ValueError):
            self.t.autocompletar('me', -1)
        with self.assertRaises(ValueError):
            self.t.insertar('Toluca', 0)
