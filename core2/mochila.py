
def mochila(capacidad, items):
    if capacidad < 0:
        raise ValueError("La capacidad no puede ser negativa")
    for nombre, peso, valor in items:
        if peso <= 0:
            raise ValueError(f"Peso invalido en '{nombre}': debe ser > 0")
        if valor < 0:
            raise ValueError(f"Valor invalido en '{nombre}': debe ser >= 0")

    W = capacidad
    dp = [0] * (W + 1)                        
    tomo = [bytearray(W + 1) for _ in items]  

    for i, (_, p, v) in enumerate(items):
        fila = tomo[i]
        for w in range(W, p - 1, -1):     
            cand = dp[w - p] + v
            if cand > dp[w]:
                dp[w] = cand
                fila[w] = 1

    elegidos = []
    w = W
    for i in range(len(items) - 1, -1, -1):
        if tomo[i][w]:
            elegidos.append(items[i])
            w -= items[i][1]
    elegidos.reverse()

    return {
        "valor_maximo": dp[W],
        "peso_total": sum(p for _, p, _ in elegidos),
        "seleccionados": elegidos,
    }
