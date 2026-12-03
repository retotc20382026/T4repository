"""Pruebas de estres de Urban OS con la red vial de Toluca (OpenStreetMap).

Uso (desde la raiz del repositorio):
    python scripts/estres_toluca.py
    python scripts/estres_toluca.py --carpeta data/full/toluca --pares 20
    python scripts/estres_toluca.py --flujo        # agrega Edmonds-Karp (puede tardar)

Guarda los tiempos en results/estres_toluca.csv.
"""
import argparse
import csv
import random
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
for p in (RAIZ, RAIZ / "src"):
    sys.path.insert(0, str(p))

import loaders  # noqa: E402
from grafo import leer_calles, lista_adyacencia  # noqa: E402
from dijkstra import dijkstra  # noqa: E402
from kruskal import kruskal  # noqa: E402
from flujo_maximo import flujo_maximo  # noqa: E402
from core2.strings_algos import kmp_buscar  # noqa: E402

FILAS = []


def medir(nombre, tamano, fn):
    t0 = time.perf_counter()
    r = fn()
    dt = time.perf_counter() - t0
    FILAS.append((nombre, tamano, round(dt, 4)))
    print(f"  {nombre:<34} {tamano:<28} {dt:9.4f} s")
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--carpeta", default="data/full/toluca")
    ap.add_argument("--pares", type=int, default=10)
    ap.add_argument("--flujo", action="store_true")
    ap.add_argument("--semilla", type=int, default=42)
    a = ap.parse_args()
    carpeta = RAIZ / a.carpeta
    rng = random.Random(a.semilla)

    print(f"\nDataset: {carpeta}\n")
    print(f"  {'Prueba':<34} {'Tamano':<28} {'Tiempo'}")
    print("  " + "-" * 74)

    d = medir("Ingesta y limpieza (loaders)", "CSV de calles", lambda: loaders.load_dataset(carpeta))
    print(f"    reporte de limpieza: {d['report']}")
    n_nodos, n_aristas = len(d["nodes"]), len(d["edges"])
    tam = f"{n_nodos} nodos, {n_aristas} aristas"

    ruta_motor = RAIZ / "results" / "calles_motor_toluca.csv"
    ruta_motor.parent.mkdir(exist_ok=True)
    medir("Exportar a formato del motor", tam, lambda: loaders.export_calles_motor(d["edges"], ruta_motor))
    aristas = medir("Leer calles del motor", tam, lambda: leer_calles(ruta_motor))
    g = medir("Lista de adyacencia", tam, lambda: lista_adyacencia(aristas))

    nodos = sorted(g)
    pares = [(rng.choice(nodos), rng.choice(nodos)) for _ in range(a.pares)]
    tiempos, con_ruta = [], 0
    for o, dst in pares:
        t0 = time.perf_counter()
        ruta, costo = dijkstra(g, o, dst)
        tiempos.append(time.perf_counter() - t0)
        con_ruta += ruta is not None
    FILAS.append(("Dijkstra (promedio)", f"{a.pares} pares", round(sum(tiempos) / len(tiempos), 4)))
    FILAS.append(("Dijkstra (maximo)", f"{a.pares} pares", round(max(tiempos), 4)))
    print(f"  {'Dijkstra (promedio)':<34} {a.pares} pares, {con_ruta} con ruta"
          f"    {sum(tiempos) / len(tiempos):9.4f} s")
    print(f"  {'Dijkstra (maximo)':<34} {a.pares} pares{'':<14}  {max(tiempos):9.4f} s")

    res = medir("Kruskal (arbol de expansion)", tam, lambda: kruskal(aristas))
    print(f"    aristas en el arbol: {len(res[0])}, costo total: {res[1]:.1f} m")

    # KMP sobre el log de trafico completo si existe; si no, sobre la muestra
    logs = RAIZ / "data" / "full" / "traffic_logs.txt"
    if not logs.exists():
        logs = RAIZ / "data" / "sample" / "traffic_logs.txt"
    texto = logs.read_text(encoding="utf-8").replace("\n", "").replace("\r", "")
    hits = medir("KMP, patron RRVAR", f"{len(texto):,} caracteres", lambda: kmp_buscar(texto, "RRVAR"))
    print(f"    coincidencias: {len(hits)}  (archivo: {logs.relative_to(RAIZ)})")

    if a.flujo:
        o, dst = pares[0]
        print("  Edmonds-Karp en marcha, puede tardar...")
        medir("Flujo maximo (Edmonds-Karp)", tam, lambda: flujo_maximo(aristas, o, dst))
        print("    nota: la capacidad usada es la distancia (sintetica)")

    salida = RAIZ / "results" / "estres_toluca.csv"
    with open(salida, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["prueba", "tamano", "segundos"])
        w.writerows(FILAS)
    print(f"\nTiempos guardados en {salida.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
