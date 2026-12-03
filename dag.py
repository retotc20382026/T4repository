import sys
import time
from collections import deque
from grafo import leer_calles, lista_adyacencia, armar_ruta


def orden_topologico(grafo):
    # algoritmo de Kahn: se van sacando los nodos sin aristas de entrada
    entradas = {nodo: 0 for nodo in grafo}
    for nodo in grafo:
        for vecino, _ in grafo[nodo]:
            entradas[vecino] += 1

    cola = deque(nodo for nodo in grafo if entradas[nodo] == 0)
    orden = []
    while cola:
        nodo = cola.popleft()
        orden.append(nodo)
        for vecino, _ in grafo[nodo]:
            entradas[vecino] -= 1
            if entradas[vecino] == 0:
                cola.append(vecino)

    if len(orden) != len(grafo):
        raise ValueError("el grafo tiene ciclos, no es un DAG")
    return orden


def ruta_minima(grafo, origen, destino):
    if origen not in grafo or destino not in grafo:
        raise ValueError('nodo inexistente en el grafo')
    dist = {origen: 0}
    previo = {}
    for nodo in orden_topologico(grafo):
        if nodo not in dist:
            continue
        for vecino, peso in grafo[nodo]:
            nueva = dist[nodo] + peso
            if nueva < dist.get(vecino, float("inf")):
                dist[vecino] = nueva
                previo[vecino] = nodo

    if destino not in dist:
        return None, float("inf")
    return armar_ruta(previo, destino), dist[destino]


def camino_critico(grafo):
    # el camino mas largo de todo el DAG
    dist = {nodo: 0 for nodo in grafo}
    previo = {}
    for nodo in orden_topologico(grafo):
        for vecino, peso in grafo[nodo]:
            nueva = dist[nodo] + peso
            if nueva > dist[vecino]:
                dist[vecino] = nueva
                previo[vecino] = nodo

    fin = max(dist, key=dist.get)
    return armar_ruta(previo, fin), dist[fin]


# uso: python dag.py dag.csv                  -> camino critico
#      python dag.py dag.csv origen destino   -> ruta minima
if __name__ == "__main__":
    grafo = lista_adyacencia(leer_calles(sys.argv[1]))
    inicio = time.perf_counter()
    if len(sys.argv) > 3:
        ruta, costo = ruta_minima(grafo, sys.argv[2], sys.argv[3])
    else:
        ruta, costo = camino_critico(grafo)
    tiempo = time.perf_counter() - inicio
    print("ruta:", ruta)
    print("costo:", costo)
    print("tiempo (s):", tiempo)
