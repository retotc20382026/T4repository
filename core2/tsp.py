import math


def tsp_ramificacion_poda(dist, inicio=0):
    n = len(dist)
    if n < 2:
        raise ValueError("Se necesitan al menos 2 nodos")
    if any(len(f) != n for f in dist):
        raise ValueError("La matriz debe ser cuadrada")
    if any(d < 0 for f in dist for d in f):
        raise ValueError('distancia negativa')
    if not 0 <= inicio < n:
        raise ValueError("Nodo de inicio fuera de rango")

    min_out = [min(dist[i][j] for j in range(n) if j != i) for i in range(n)]
    vecinos = [sorted((j for j in range(n) if j != i), key=lambda j, i=i: dist[i][j])
               for i in range(n)]
    fact = [math.factorial(i) for i in range(n + 1)]

    vis = {inicio}
    ruta_nn, actual, costo_nn = [inicio], inicio, 0.0
    while len(vis) < n:
        sig = next(j for j in vecinos[actual] if j not in vis)
        costo_nn += dist[actual][sig]
        vis.add(sig)
        ruta_nn.append(sig)
        actual = sig
    costo_nn += dist[actual][inicio]

    mejor = {"costo": costo_nn, "ruta": ruta_nn[:]}
    stats = {"nodos": 0, "podadas": 0, "descartadas": 0}
    ruta = [inicio]
    suma_min = sum(min_out[i] for i in range(n) if i != inicio)

    def rec(actual, visitados, costo, restantes, suma_min):
        stats["nodos"] += 1
        if restantes == 0:
            total = costo + dist[actual][inicio]
            if total < mejor["costo"]:
                mejor["costo"] = total
                mejor["ruta"] = ruta[:]
            return
        fila = dist[actual]
        for j in vecinos[actual]:
            if visitados >> j & 1:
                continue
            nuevo = costo + fila[j]
            if nuevo + suma_min >= mejor["costo"]:       
                stats["podadas"] += 1
                stats["descartadas"] += fact[restantes - 1]
                continue
            ruta.append(j)
            rec(j, visitados | (1 << j), nuevo, restantes - 1, suma_min - min_out[j])
            ruta.pop()

    rec(inicio, 1 << inicio, 0.0, n - 1, suma_min)

    total_rutas = fact[n - 1]
    return {
        "ruta": mejor["ruta"] + [inicio],
        "costo": mejor["costo"],
        "nodos_explorados": stats["nodos"],
        "ramas_podadas": stats["podadas"],
        "rutas_descartadas": stats["descartadas"],
        "rutas_totales": total_rutas,
        "ahorro_pct": round(100.0 * stats["descartadas"] / total_rutas, 8),
    }