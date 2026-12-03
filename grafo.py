import csv

# valores de la columna Sentido que cuentan como calle de doble sentido
# "false" es para el csv original, donde la columna es Es_Un_Sentido
DOBLE_SENTIDO = ("doble", "bidireccional", "ambos", "2", "false")


def leer_calles(ruta):
    # cada fila del csv: origen, destino, peso, sentido
    calles = []
    with open(ruta, newline="", encoding="utf-8-sig") as archivo:
        lector = csv.reader(archivo)
        next(lector)
        for fila in lector:
            if not fila:
                continue
            doble = len(fila) > 3 and fila[3].strip().lower() in DOBLE_SENTIDO
            calles.append((fila[0], fila[1], float(fila[2]), doble))
    return calles


def lista_adyacencia(calles):
    grafo = {}
    for origen, destino, peso, doble in calles:
        grafo.setdefault(origen, []).append((destino, peso))
        grafo.setdefault(destino, [])
        if doble:
            grafo[destino].append((origen, peso))
    return grafo


def armar_ruta(previo, fin):
    ruta = [fin]
    while ruta[-1] in previo:
        ruta.append(previo[ruta[-1]])
    ruta.reverse()
    return ruta
