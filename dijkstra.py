import sys
import time
from grafo import leer_calles, lista_adyacencia, armar_ruta


class MinHeap:
    def __init__(self):
        self.datos = []

    def vacio(self):
        return len(self.datos) == 0

    def push(self, elemento):
        d = self.datos
        d.append(elemento)
        i = len(d) - 1
        # sube mientras sea menor que su padre
        while i > 0:
            padre = (i - 1) // 2
            if d[i] >= d[padre]:
                break
            d[i], d[padre] = d[padre], d[i]
            i = padre

    def pop(self):
        d = self.datos
        d[0], d[-1] = d[-1], d[0]
        menor = d.pop()
        i = 0
        # baja cambiando con el hijo mas chico
        while True:
            izq = 2 * i + 1
            der = 2 * i + 2
            chico = i
            if izq < len(d) and d[izq] < d[chico]:
                chico = izq
            if der < len(d) and d[der] < d[chico]:
                chico = der
            if chico == i:
                break
            d[i], d[chico] = d[chico], d[i]
            i = chico
        return menor


def dijkstra(grafo, origen, destino):
    if origen not in grafo or destino not in grafo:
        raise ValueError('nodo inexistente en el grafo')
    dist = {origen: 0}
    previo = {}
    heap = MinHeap()
    heap.push((0, origen))

    while not heap.vacio():
        d, nodo = heap.pop()
        if nodo == destino:
            break
        # entrada vieja del heap, ya habia un camino mejor
        if d > dist[nodo]:
            continue
        for vecino, peso in grafo.get(nodo, []):
            if peso < 0:
                raise ValueError('Dijkstra no admite pesos negativos')
            nueva = d + peso
            if nueva < dist.get(vecino, float("inf")):
                dist[vecino] = nueva
                previo[vecino] = nodo
                heap.push((nueva, vecino))

    if destino not in dist:
        return None, float("inf")
    return armar_ruta(previo, destino), dist[destino]


# uso: python dijkstra.py calles.csv origen destino
if __name__ == "__main__":
    grafo = lista_adyacencia(leer_calles(sys.argv[1]))
    inicio = time.perf_counter()
    ruta, costo = dijkstra(grafo, sys.argv[2], sys.argv[3])
    tiempo = time.perf_counter() - inicio
    print("ruta:", ruta)
    print("costo:", costo)
    print("tiempo (s):", tiempo)
