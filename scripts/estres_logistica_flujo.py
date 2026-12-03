"""Pruebas de estres de Mochila 0/1, TSP (ramificacion y poda) y Edmonds-Karp.

Uso (desde la raiz del repositorio):
    python scripts/estres_logistica_flujo.py --mochila
    python scripts/estres_logistica_flujo.py --tsp
    python scripts/estres_logistica_flujo.py --flujo        # un par de nodos al azar
    python scripts/estres_logistica_flujo.py --evacuacion --k 20   # centro -> este
    python scripts/estres_logistica_flujo.py --mochila --tsp --flujo

Requiere haber corrido antes scripts/descargar_osm.py y scripts/estres_toluca.py
(usa data/full/toluca/nodos.csv y results/calles_motor_toluca.csv).

Notas sobre los datos:
- Mochila: suministros aleatorios (sinteticos), semilla fija.
- TSP: nodos reales de Toluca elegidos al azar, distancia haversine (linea recta).
- Flujo: grafo real de Toluca con capacidades SINTETICAS (autos/hora aleatorios).
"""
import argparse
import csv
import math
import random
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
for p in (RAIZ, RAIZ / "src"):
    sys.path.insert(0, str(p))

FILAS = []


def resumen(r, limite=160):
    """Muestra un resultado sin imprimir listas enormes."""
    def corto(v):
        if isinstance(v, (list, tuple, set, dict)):
            return f"<{type(v).__name__} de {len(v)}>"
        return v
    if isinstance(r, dict):
        txt = ", ".join(f"{k}={corto(v)}" for k, v in r.items())
    elif isinstance(r, tuple):
        txt = ", ".join(str(corto(v)) for v in r)
    else:
        txt = str(corto(r))
    return txt if len(txt) <= limite else txt[:limite] + "..."


def medir(nombre, tamano, fn):
    t0 = time.perf_counter()
    r = fn()
    dt = time.perf_counter() - t0
    FILAS.append((nombre, tamano, round(dt, 4)))
    print(f"  {nombre:<30} {tamano:<30} {dt:9.4f} s")
    print(f"    resultado: {resumen(r)}")
    return r


def haversine(lat1, lon1, lat2, lon2):
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = (math.sin((p2 - p1) / 2) ** 2
         + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2)
    return 2 * r * math.asin(math.sqrt(a))


def prueba_mochila(rng):
    from core2.mochila import mochila
    print("\nMochila 0/1 (suministros sinteticos)")
    print(f"  {'Prueba':<30} {'Tamano':<30} {'Tiempo'}")
    print("  " + "-" * 72)
    for n, cap in [(100, 1000), (500, 2000), (1000, 5000), (2000, 5000)]:
        items = [(f"s{i}", rng.randint(1, 50), rng.randint(1, 100)) for i in range(n)]
        medir("Mochila", f"n={n}, W={cap} (n*W={n * cap:,})", lambda: mochila(cap, items))


def prueba_tsp(rng):
    from core2.tsp import tsp_ramificacion_poda
    ruta = RAIZ / "data" / "full" / "toluca" / "nodos.csv"
    with open(ruta, encoding="utf-8") as f:
        pts = [(float(r["latitud"]), float(r["longitud"])) for r in csv.DictReader(f)]
    print(f"\nTSP con ramificacion y poda ({len(pts):,} intersecciones reales de Toluca disponibles)")
    print(f"  {'Prueba':<30} {'Tamano':<30} {'Tiempo'}")
    print("  " + "-" * 72)
    for n in (10, 12, 14, 15):
        muestra = rng.sample(pts, n)
        dist = [[haversine(*a, *b) for b in muestra] for a in muestra]
        medir("TSP", f"{n} nodos", lambda: tsp_ramificacion_poda(dist, 0))


def prueba_flujo(rng, pares):
    from grafo import leer_calles, lista_adyacencia
    from dijkstra import dijkstra
    from flujo_maximo import flujo_maximo
    ruta = RAIZ / "results" / "calles_motor_toluca.csv"
    calles = leer_calles(ruta)
    # Capacidad sintetica en autos/hora, no viene en el dataset
    cap = [(a, b, float(rng.randint(100, 2000)), doble) for a, b, _, doble in calles]
    g = lista_adyacencia(calles)
    nodos = sorted(g)
    print(f"\nEdmonds-Karp (grafo real de Toluca, CAPACIDADES SINTETICAS)")
    print(f"  {'Prueba':<30} {'Tamano':<30} {'Tiempo'}")
    print("  " + "-" * 72)
    hechos, intentos = 0, 0
    while hechos < pares and intentos < 50:
        intentos += 1
        o, d = rng.choice(nodos), rng.choice(nodos)
        if o == d or dijkstra(g, o, d)[0] is None:
            continue
        hechos += 1
        medir("Flujo maximo", f"{len(nodos)} nodos, par {hechos}", lambda: flujo_maximo(cap, o, d))
    if hechos < pares:
        print("  (no se encontraron suficientes pares conectados)")


def prueba_evacuacion(rng, k):
    """Evacuacion: fuente virtual = k intersecciones mas cercanas al centro de
    Toluca; sumidero virtual = k intersecciones mas al este (rumbo a la autopista).
    Capacidades sinteticas en las calles; las aristas virtuales no limitan."""
    from grafo import leer_calles
    from flujo_maximo import flujo_maximo
    centro = (19.2826, -99.6557)
    with open(RAIZ / "data" / "full" / "toluca" / "nodos.csv", encoding="utf-8") as f:
        nodos = [(str(r["id"]), float(r["latitud"]), float(r["longitud"]))
                 for r in csv.DictReader(f)]
    cercanos = sorted(nodos, key=lambda n: haversine(centro[0], centro[1], n[1], n[2]))[:k]
    este = sorted(nodos, key=lambda n: -n[2])[:k]
    calles = leer_calles(RAIZ / "results" / "calles_motor_toluca.csv")
    cap = [(str(a), str(b), float(rng.randint(100, 2000)), doble) for a, b, _, doble in calles]
    INF = 1e9
    cap += [("FUENTE_VIRTUAL", n[0], INF, False) for n in cercanos]
    cap += [(n[0], "SUMIDERO_VIRTUAL", INF, False) for n in este]
    print("\nEvacuacion con Edmonds-Karp (centro -> extremo este, CAPACIDADES SINTETICAS)")
    print(f"  {'Prueba':<30} {'Tamano':<30} {'Tiempo'}")
    print("  " + "-" * 72)
    medir("Evacuacion", f"{len(nodos)} nodos, k={k}", lambda: flujo_maximo(cap, "FUENTE_VIRTUAL", "SUMIDERO_VIRTUAL"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mochila", action="store_true")
    ap.add_argument("--tsp", action="store_true")
    ap.add_argument("--flujo", action="store_true")
    ap.add_argument("--evacuacion", action="store_true", help="fuente y sumidero virtuales")
    ap.add_argument("--k", type=int, default=20, help="nodos de la fuente y del sumidero virtuales")
    ap.add_argument("--pares", type=int, default=2, help="pares fuente-sumidero para el flujo")
    ap.add_argument("--semilla", type=int, default=42)
    a = ap.parse_args()
    if not (a.mochila or a.tsp or a.flujo or a.evacuacion):
        a.mochila = a.tsp = True
    rng = random.Random(a.semilla)

    if a.mochila:
        prueba_mochila(rng)
    if a.tsp:
        prueba_tsp(rng)
    if a.flujo:
        prueba_flujo(rng, a.pares)
    if a.evacuacion:
        prueba_evacuacion(rng, a.k)

    salida = RAIZ / "results" / "estres_logistica_flujo.csv"
    salida.parent.mkdir(exist_ok=True)
    nuevo = not salida.exists()
    with open(salida, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if nuevo:
            w.writerow(["prueba", "tamano", "segundos"])
        w.writerows(FILAS)
    print(f"\nTiempos agregados a {salida.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
