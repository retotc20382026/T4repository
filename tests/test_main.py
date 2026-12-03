import tempfile
import unittest

from main import RAIZ, Motor


class TestIntegracion(unittest.TestCase):
    def probar(self, ruta):
        with tempfile.TemporaryDirectory() as salida:
            m = Motor(ruta, salida)
            self.assertTrue(m.autocompletar('Zar')['resultado']['calles'])
            self.assertIn('total', m.patron('RRVAR')['resultado'])
            self.assertEqual(m.ruta_dijkstra('1', '2')['resultado']['ruta'][-1], '2')
            self.assertTrue(m.ruta_dag()['resultado']['ruta'])
            self.assertTrue(m.fibra()['resultado']['aristas'])
            self.assertGreater(m.evacuacion('1', '9')['resultado']['flujo_maximo'], 0)
            self.assertLessEqual(m.carga(50)['resultado']['peso_total'], 50)
            self.assertEqual(len(m.recoleccion(10)['resultado']['ruta']), 11)
            self.assertTrue((m.salida / 'tiempos.csv').exists())

    def test_desde_carpeta_csv(self):
        self.probar(RAIZ / 'data' / 'sample')

    def test_desde_json(self):
        self.probar(RAIZ / 'data' / 'sample_data.json')


if __name__ == '__main__':
    unittest.main()
