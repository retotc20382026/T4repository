import unittest

from flujo_maximo import flujo_maximo


class TestFlujoMaximo(unittest.TestCase):
    def setUp(self):
        self.red = [('S', 'A', 10, False), ('S', 'B', 5, False),
                    ('A', 'B', 15, False), ('A', 'T', 5, False),
                    ('B', 'T', 10, False)]

    def test_flujo_y_corte_minimo(self):
        flujo, cuellos = flujo_maximo(self.red, 'S', 'T')
        self.assertEqual(flujo, 15)
        self.assertEqual(sum(c for _, _, c in cuellos), flujo)

    def test_doble_sentido(self):
        self.assertEqual(flujo_maximo([('A', 'B', 7, True)], 'B', 'A')[0], 7)

    def test_sin_camino(self):
        self.assertEqual(flujo_maximo([('A', 'B', 5, False)], 'B', 'A'), (0, []))

    def test_fuente_igual_sumidero(self):
        self.assertEqual(flujo_maximo(self.red, 'S', 'S'), (0, []))

    def test_nodo_inexistente(self):
        with self.assertRaises(ValueError):
            flujo_maximo(self.red, 'S', 'Z')

    def test_capacidad_negativa(self):
        with self.assertRaises(ValueError):
            flujo_maximo([('A', 'B', -1, False)], 'A', 'B')
