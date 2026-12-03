import sys
import time
from grafo import leer_calles


class UnionFind:
    def __init__(self):
        self.padre = {}
        self.rango = {}

    def buscar(self, x):
        if x not in self.padre:
            self.padre[x] = x
            self.rango[x] = 0
        # compresion de caminos: x queda apuntando directo a la raiz
        if self.padre[x] != x:
            self.padre[x] = self.buscar(self.padre[x])
        return self.padre[x]

    def unir(self, a, b):
        raiz_a = self.buscar(a)
        raiz_b = self.buscar(b)
        if raiz_a == raiz_b:
            return False
        # el arbol mas bajo se cuelga del mas alto
        if self.rango[raiz_a] < self.rango[raiz_b]:
            raiz_a, raiz_b = raiz_b, raiz_a
        self.padre[raiz_b] = raiz_a
        if self.rango[raiz_a] == self.rango[raiz_b]:
            self.rango[raiz_a] += 1
        return True


def kruskal(calles):
    conjuntos = UnionFind()
    aristas = []
    costo = 0
    for origen, destino, peso, _ in sorted(calles, key=lambda c: c[2]):
        # si ya estaban conectados, esta arista formaria un ciclo
        if conjuntos.unir(origen, destino):
            aristas.append((origen, destino, peso))
            costo += peso
    return aristas, costo


# uso: python kruskal.py calles.csv
if __name__ == "__main__":
    calles = leer_calles(sys.argv[1])
    inicio = time.perf_counter()
    aristas, costo = kruskal(calles)
    tiempo = time.perf_counter() - inicio
    print("aristas:", aristas)
    print("costo total:", costo)
    print("tiempo (s):", tiempo)
