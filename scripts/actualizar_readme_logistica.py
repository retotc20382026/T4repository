"""Agrega al README los resultados reales de Mochila, TSP y Edmonds-Karp.

Cambia solo estas partes del README:
  - la subseccion "Pruebas sinteticas (entorno en la nube)" (o, si ya se corrio
    este script, la subseccion "Logistica y flujo")
  - una linea de observaciones sobre Edmonds-Karp
  - los pendientes de estres y de pruebas de los cargadores

Uso, desde la raiz del repositorio:
    python scripts/actualizar_readme_logistica.py
"""
import re
import sys
from pathlib import Path

RUTA = Path(__file__).resolve().parent.parent / "README.md"

NUEVO = """### Logística y flujo

Medido en el mismo equipo local, semilla 42. Comandos:

```
python scripts/estres_logistica_flujo.py --mochila --tsp
python scripts/estres_logistica_flujo.py --evacuacion --k 20
```

**Mochila 0/1** (suministros aleatorios, sintéticos): el tiempo crece casi en proporción a n·W, como indica O(n·W).

| n | W | Celdas (n·W) | Tiempo | Valor máximo |
| - | - | ------------ | ------ | ------------ |
| 100 | 1,000 | 100,000 | 0.009 s | 3,933 |
| 500 | 2,000 | 1,000,000 | 0.148 s | 11,573 |
| 1,000 | 5,000 | 5,000,000 | 0.684 s | 25,385 |
| 2,000 | 5,000 | 10,000,000 | 1.459 s | 35,903 |

**TSP con ramificación y poda** (nodos reales de Toluca elegidos al azar, distancia en línea recta):

| Nodos | Tiempo | Nodos explorados | Rutas posibles | Rutas descartadas |
| ----- | ------ | ---------------- | -------------- | ----------------- |
| 10 | 0.024 s | 15,799 | 362,880 | 99.87 % |
| 12 | 0.416 s | 181,854 | 39,916,800 | 99.99 % |
| 14 | 1.104 s | 420,808 | 6,227,020,800 | más de 99.9999 % |
| 15 | 4.004 s | 1,263,721 | 87,178,291,200 | más de 99.9999 % |

El tiempo no crece de forma pareja con n: la eficacia de la poda depende de cómo queden repartidos los puntos elegidos.

**Edmonds-Karp** sobre el grafo completo de Toluca (46,801 nodos). Las capacidades son **sintéticas** (100 a 2,000 vehículos/hora por calle), porque el dataset no las incluye. Escenario de evacuación: la fuente virtual se conecta con las k intersecciones más cercanas al centro (19.2826, -99.6557) y el sumidero virtual con las k más al este, rumbo a la autopista.

| k | Tiempo | Flujo máximo (veh/h) | Calles en el corte mínimo |
| - | ------ | -------------------- | ------------------------- |
| 5 | 1.04 s | 337 | 2 |
| 20 | 3.79 s | 1,828 | 7 |
| 50 | 6.35 s | 2,314 | 8 |

- El tiempo crece mucho menos que la cota de peor caso O(V·E²): en un grafo vial disperso casi nunca se alcanza.
- El flujo se satura al crecer k, porque la salida este queda limitada por unas 8 calles: esos son los cuellos de botella.
- Un par de nodos al azar da un flujo de solo 188 veh/h con una calle de corte (0.48 s). OSM guarda un nodo por cada vértice de la calle, casi todos de grado 2, y por eso un solo tramo limita el flujo. Por eso se usa el escenario de evacuación.

**Prueba sintética en la nube:** KMP con patrón `RRVAR` sobre 10 millones de caracteres tardó 0.59 s.

"""

LINEA_EK_VIEJA = "- Edmonds-Karp no se midió con este grafo: las capacidades serían sintéticas."
LINEA_EK_NUEVA = "- Edmonds-Karp se midió con capacidades sintéticas: ver la subsección «Logística y flujo»."

CAMBIOS_PENDIENTES = [
    ("- [ ] Pruebas de estrés de Edmonds-Karp, Mochila y TSP",
     "- [x] Pruebas de estrés de Edmonds-Karp, Mochila y TSP"),
    ("- [ ] Pruebas de los cargadores (PR de QA)",
     "- [x] Pruebas de los cargadores y de los 4 módulos (103 pruebas, CI con pytest)"),
]


def main():
    ruta = Path(sys.argv[1]) if len(sys.argv) > 1 else RUTA
    texto = ruta.read_text(encoding="utf-8")

    # Reemplaza la subseccion vieja o la que ya puso este script
    m = re.search(r"^### (Pruebas sintéticas \(entorno en la nube\)|Logística y flujo)\s*$",
                  texto, re.M)
    if not m:
        raise SystemExit("No encontre la subseccion de pruebas sinteticas ni la de "
                         "Logistica y flujo. Corre antes scripts/actualizar_readme.py.")
    fin = re.search(r"^## ", texto[m.end():], re.M)
    corte = m.end() + fin.start() if fin else len(texto)
    texto = texto[:m.start()] + NUEVO + texto[corte:]

    if LINEA_EK_VIEJA in texto:
        texto = texto.replace(LINEA_EK_VIEJA, LINEA_EK_NUEVA)
    for viejo, nuevo in CAMBIOS_PENDIENTES:
        texto = texto.replace(viejo, nuevo)

    ruta.write_text(texto, encoding="utf-8")
    print("README actualizado.")


if __name__ == "__main__":
    main()
