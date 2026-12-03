import sys
import time
from collections import deque
from grafo import leer_calles


def bfs(residual, fuente):
    # regresa de donde se llego a cada nodo alcanzable
    previo = {fuente: None}
    cola = deque([fuente])
    while cola:
        nodo = cola.popleft()
        for vecino, capacidad in residual[nodo].items():
            if capacidad > 0 and vecino not in previo:
                previo[vecino] = nodo
                cola.append(vecino)
    return previo


def flujo_maximo(calles, fuente, sumidero):
    # la tercera columna del csv se toma como capacidad
    arcos = []
    for origen, destino, capacidad, doble in calles:
        arcos.append((origen, destino, capacidad))
        if doble:
            arcos.append((destino, origen, capacidad))

    if any(c < 0 for _, _, c in arcos):
        raise ValueError('capacidad negativa')

    residual = {}
    for origen, destino, capacidad in arcos:
        residual.setdefault(origen, {})
        residual.setdefault(destino, {})
        residual[origen][destino] = residual[origen].get(destino, 0) + capacidad
        residual[destino].setdefault(origen, 0)

    if fuente not in residual or sumidero not in residual:
        raise ValueError('nodo inexistente en el grafo')
    if fuente == sumidero:
        return 0, []

    # Edmonds-Karp: siempre se aumenta por el camino mas corto (BFS)
    flujo = 0
    while True:
        previo = bfs(residual, fuente)
        if sumidero not in previo:
            break

        cuello = float("inf")
        nodo = sumidero
        while previo[nodo] is not None:
            cuello = min(cuello, residual[previo[nodo]][nodo])
            nodo = previo[nodo]

        nodo = sumidero
        while previo[nodo] is not None:
            residual[previo[nodo]][nodo] -= cuello
            residual[nodo][previo[nodo]] += cuello
            nodo = previo[nodo]
        flujo += cuello

    # cuellos de botella: calles llenas que separan la fuente del sumidero (corte minimo)
    alcanzables = bfs(residual, fuente)
    cuellos = []
    for origen, destino, capacidad in arcos:
        if origen in alcanzables and destino not in alcanzables:
            cuellos.append((origen, destino, capacidad))
    return flujo, cuellos


# uso: python flujo_maximo.py capacidades.csv fuente sumidero
if __name__ == "__main__":
    calles = leer_calles(sys.argv[1])
    inicio = time.perf_counter()
    flujo, cuellos = flujo_maximo(calles, sys.argv[2], sys.argv[3])
    tiempo = time.perf_counter() - inicio
    print("flujo maximo:", flujo)
    print("cuellos de botella:", cuellos)
    print("tiempo (s):", tiempo)
