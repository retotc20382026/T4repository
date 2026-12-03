"""Urban OS: menu de consola que integra los 4 modulos.

uso: python main.py                      (usa data/sample)
     python main.py ruta_a_carpeta_o_json
"""
import csv
import json
import math
import sys
import time
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "src"))

from core2.mochila import mochila
from core2.strings_algos import kmp_buscar
from core2.trie import Trie
from core2.tsp import tsp_ramificacion_poda
from dag import camino_critico, ruta_minima
from dijkstra import dijkstra
from flujo_maximo import flujo_maximo
from grafo import leer_calles, lista_adyacencia
from kruskal import kruskal
from loaders import build_distance_matrix, export_capacidades, export_dag, load_dataset

RESULTADOS = RAIZ / "results"


class Motor:
    def __init__(self, ruta, salida=RESULTADOS):
        self.ruta = Path(ruta)
        self.salida = Path(salida)
        self.salida.mkdir(parents=True, exist_ok=True)
        inicio = time.perf_counter()
        self.datos = load_dataset(self.ruta)
        # ids como texto, igual que los entrega grafo.leer_calles
        self.calles = [(str(u), str(v), w, not dirigido)
                       for u, v, w, dirigido in self.datos["edges"]]
        self.grafo = lista_adyacencia(self.calles)
        self.trie = Trie()
        for calle in self.datos["streets"]:
            self.trie.insertar(calle)
        self.trie.finalizar()
        self.tiempo_carga = time.perf_counter() - inicio

    def _archivo_auxiliar(self, nombre, generar):
        """Usa el CSV de la carpeta de datos; si no existe, lo genera en results/."""
        if self.ruta.is_dir() and (self.ruta / nombre).exists():
            return leer_calles(self.ruta / nombre)
        destino = self.salida / nombre
        generar(destino)
        return leer_calles(destino)

    def _grafo_dag(self):
        return lista_adyacencia(self._archivo_auxiliar(
            "dag.csv", lambda d: export_dag(self.datos["nodes"], self.datos["edges"], d)))

    def _medir(self, nombre, entrada, funcion):
        inicio = time.perf_counter()
        resultado = funcion()
        ms = (time.perf_counter() - inicio) * 1000
        registro = {"algoritmo": nombre, "datos": str(self.ruta), "entrada": entrada,
                    "tiempo_ms": round(ms, 4), "resultado": resultado}
        with open(self.salida / f"{nombre}.json", "w", encoding="utf-8") as f:
            json.dump(registro, f, ensure_ascii=False, indent=2)
        tiempos = self.salida / "tiempos.csv"
        nuevo = not tiempos.exists()
        with open(tiempos, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if nuevo:
                w.writerow(["fecha", "algoritmo", "datos", "entrada", "tiempo_ms"])
            w.writerow([datetime.now().isoformat(timespec="seconds"), nombre,
                        str(self.ruta), json.dumps(entrada, ensure_ascii=False),
                        registro["tiempo_ms"]])
        return registro

    # Modulo 1
    def autocompletar(self, prefijo, k=5):
        return self._medir("trie", {"prefijo": prefijo, "k": k},
                           lambda: {"calles": [c for c, _ in self.trie.autocompletar(prefijo, k)]})

    def patron(self, patron):
        def correr():
            indices = kmp_buscar(self.datos["traffic"], patron)
            return {"total": len(indices), "primer_indice": indices[0] if indices else None,
                    "primeros_100": indices[:100]}
        return self._medir("kmp", {"patron": patron}, correr)

    # Modulo 2
    @staticmethod
    def _ruta(par):
        ruta, costo = par
        return {"ruta": ruta, "costo": costo if math.isfinite(costo) else None}

    def ruta_dijkstra(self, origen, destino):
        return self._medir("dijkstra", {"origen": origen, "destino": destino},
                           lambda: self._ruta(dijkstra(self.grafo, origen, destino)))

    def ruta_dag(self, origen="", destino=""):
        g = self._grafo_dag()
        if origen and destino:
            correr = lambda: self._ruta(ruta_minima(g, origen, destino))
        else:
            correr = lambda: self._ruta(camino_critico(g))
        return self._medir("dag", {"origen": origen, "destino": destino}, correr)

    # Modulo 3
    def fibra(self):
        def correr():
            aristas, costo = kruskal(self.calles)
            return {"costo_total": costo, "aristas": aristas}
        return self._medir("kruskal", {}, correr)

    def evacuacion(self, fuente, sumidero):
        capacidades = self._archivo_auxiliar(
            "capacidades.csv", lambda d: export_capacidades(self.datos["edges"], d))

        def correr():
            flujo, cuellos = flujo_maximo(capacidades, fuente, sumidero)
            return {"flujo_maximo": flujo, "cuellos_de_botella": cuellos,
                    "nota": "capacidades sinteticas"}
        return self._medir("flujo_maximo", {"fuente": fuente, "sumidero": sumidero}, correr)

    # Modulo 4
    def carga(self, capacidad):
        items = list(zip(*self.datos["items"]))
        if not items:
            raise ValueError("el dataset no trae suministros")
        return self._medir("mochila", {"capacidad": capacidad},
                           lambda: mochila(capacidad, items))

    def recoleccion(self, k=12):
        if not 2 <= k <= 15:
            raise ValueError("k debe estar entre 2 y 15")
        ids, matriz = build_distance_matrix(self.datos["nodes"], k)

        def correr():
            r = tsp_ramificacion_poda(matriz)
            r["ruta"] = [str(ids[i]) for i in r["ruta"]]
            r["nota"] = "distancia en linea recta (km)"
            return r
        return self._medir("tsp", {"k": k}, correr)


def pedir(texto, defecto=""):
    marca = f" [{defecto}]" if defecto != "" else ""
    return input(f"{texto}{marca}: ").strip() or str(defecto)


MENU = """
=============== URBAN OS ===============
 1. Autocompletar calle        (Trie)
 2. Buscar patron de trafico   (KMP)
 3. Ruta de emergencia         (Dijkstra)
 4. Ruta en un solo sentido    (DAG)
 5. Tendido de fibra optica    (Kruskal)
 6. Evacuacion                 (Flujo maximo)
 7. Carga del camion           (Mochila)
 8. Recoleccion de valores     (TSP)
 0. Salir
"""


def ejecutar(motor, opcion):
    if opcion == "1":
        return motor.autocompletar(pedir("Prefijo"), int(pedir("Cuantas", 5)))
    if opcion == "2":
        return motor.patron(pedir("Patron", "RRVAR").upper())
    if opcion == "3":
        return motor.ruta_dijkstra(pedir("Nodo origen"), pedir("Nodo destino"))
    if opcion == "4":
        print("Deja ambos vacios para calcular el camino critico.")
        origen, destino = pedir("Nodo origen"), pedir("Nodo destino")
        return motor.ruta_dag(origen, destino)
    if opcion == "5":
        return motor.fibra()
    if opcion == "6":
        return motor.evacuacion(pedir("Nodo fuente"), pedir("Nodo sumidero"))
    if opcion == "7":
        return motor.carga(int(pedir("Capacidad del camion", 50)))
    if opcion == "8":
        n = len(motor.datos["nodes"])
        return motor.recoleccion(int(pedir("Numero de nodos (2 a 15)", min(12, n))))
    raise ValueError("opcion no valida")


def main():
    ruta = sys.argv[1] if len(sys.argv) > 1 else RAIZ / "data" / "sample"
    try:
        motor = Motor(ruta)
    except (OSError, ValueError, KeyError) as e:
        sys.exit(f"No se pudieron cargar los datos: {e}")
    print(f"Datos: {len(motor.datos['nodes'])} nodos, {len(motor.calles)} calles "
          f"({motor.tiempo_carga * 1000:.1f} ms)")
    while True:
        try:
            print(MENU)
            opcion = input("Opcion: ").strip()
            if opcion == "0":
                break
            registro = ejecutar(motor, opcion)
            texto = json.dumps(registro["resultado"], ensure_ascii=False)
            print("\nResultado:", texto[:1000] + ("..." if len(texto) > 1000 else ""))
            print(f"Tiempo: {registro['tiempo_ms']} ms")
            print("Guardado en:", motor.salida / f"{registro['algoritmo']}.json")
        except (EOFError, KeyboardInterrupt):
            break
        except (ValueError, KeyError, OSError) as e:
            print("Error:", e)


if __name__ == "__main__":
    main()
