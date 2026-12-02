import unicodedata
from heapq import nsmallest


def normalizar(texto):
    t = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


class _Nodo:
    __slots__ = ("hijos", "freq", "palabra", "top")

    def __init__(self):
        self.hijos = {}
        self.freq = 0
        self.palabra = None  
        self.top = None      


class Trie:
    def __init__(self, k_precalculado=10):
        self.raiz = _Nodo()
        self.k = k_precalculado
        self.n_palabras = 0
        self.n_nodos = 1
        self._listo = False

    def insertar(self, palabra, frecuencia=1):
        palabra = palabra.strip()
        clave = normalizar(palabra)
        if not clave:
            return
        nodo = self.raiz
        for c in clave:
            sig = nodo.hijos.get(c)
            if sig is None:
                sig = _Nodo()
                nodo.hijos[c] = sig
                self.n_nodos += 1
            nodo = sig
        if nodo.palabra is None:
            nodo.palabra = palabra
            self.n_palabras += 1
        nodo.freq += frecuencia
        self._listo = False

    def finalizar(self):
        pila = [(self.raiz, False)]
        while pila:
            nodo, visitado = pila.pop()
            if not visitado:
                pila.append((nodo, True))
                for h in nodo.hijos.values():
                    pila.append((h, False))
            else:
                cand = []
                if nodo.palabra is not None:
                    cand.append((-nodo.freq, nodo.palabra))
                for h in nodo.hijos.values():
                    cand.extend(h.top)
                nodo.top = nsmallest(self.k, cand)
        self._listo = True

    def _nodo_prefijo(self, prefijo):
        nodo = self.raiz
        for c in normalizar(prefijo):
            nodo = nodo.hijos.get(c)
            if nodo is None:
                return None
        return nodo

    def autocompletar(self, prefijo, k=5):
        if not self._listo:
            self.finalizar()
        nodo = self._nodo_prefijo(prefijo)
        if nodo is None:
            return []
        if k <= self.k:
            return [(p, -f) for f, p in nodo.top[:k]]
        return self._top_por_dfs(nodo, k) 

    @staticmethod
    def _top_por_dfs(nodo, k):
        cand, pila = [], [nodo]
        while pila:
            n = pila.pop()
            if n.palabra is not None:
                cand.append((-n.freq, n.palabra))
            pila.extend(n.hijos.values())
        return [(p, -f) for f, p in nsmallest(k, cand)]
