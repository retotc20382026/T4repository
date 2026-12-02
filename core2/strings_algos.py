def tabla_fallo(patron):
    m = len(patron)
    pi = [0] * m
    k = 0
    for i in range(1, m):
        while k and patron[i] != patron[k]:
            k = pi[k - 1]
        if patron[i] == patron[k]:
            k += 1
        pi[i] = k
    return pi


def kmp_buscar(texto, patron):
    if not patron:
        raise ValueError("El patron no puede estar vacio")
    pi = tabla_fallo(patron)
    m = len(patron)
    k = 0
    res = []
    for i, c in enumerate(texto):
        while k and c != patron[k]:
            k = pi[k - 1]
        if c == patron[k]:
            k += 1
        if k == m:
            res.append(i - m + 1)
            k = pi[k - 1]
    return res
