"""Actualiza el README con los resultados reales de estres (Toluca + 1M de log).

Solo reemplaza las secciones "Resultados de estres" y "Pendiente". El resto
del README queda igual. Uso, desde la raiz del repositorio:

    python scripts/actualizar_readme.py
"""
import re
import sys
from pathlib import Path

RUTA = Path(__file__).resolve().parent.parent / "README.md"

RESULTADOS = """## Resultados de estrés

Dataset real: red vial de Toluca de Lerdo descargada de OpenStreetMap (Overpass API) con `scripts/descargar_osm.py`, y el registro de tráfico de 1,000,000 de caracteres que entregó el profesor. Medido con `scripts/estres_toluca.py` en un equipo local (Windows), semilla 42.

| Prueba | Tamaño | Tiempo |
| ------ | ------ | ------ |
| Ingesta y limpieza (`loaders.py`) | 46,801 nodos, 52,691 aristas | 0.44 s |
| Lista de adyacencia | 46,801 nodos, 52,691 aristas | 0.06 s |
| Dijkstra, 10 pares aleatorios (promedio) | 46,801 nodos, 52,691 aristas | 0.066 s |
| Dijkstra, 10 pares aleatorios (máximo) | 46,801 nodos, 52,691 aristas | 0.102 s |
| Kruskal | 46,801 nodos, 52,691 aristas | 0.095 s |
| KMP, patrón `RRVAR` (364 coincidencias) | 1,000,000 de caracteres | 0.079 s |

Para reproducirlo:

```
python scripts/descargar_osm.py
python scripts/estres_toluca.py
```

Los tiempos quedan en `results/estres_toluca.csv`.

Observaciones:

- El árbol de expansión de Kruskal tiene 46,774 aristas, no 46,800: el recuadro de descarga corta calles en las orillas y el grafo queda en 27 componentes conexos, así que el resultado es un bosque.
- El reporte de limpieza sale en ceros porque OSM ya viene limpio. La limpieza se prueba con datos sucios en las pruebas de los cargadores.
- Edmonds-Karp no se midió con este grafo: las capacidades serían sintéticas.

### Pruebas sintéticas (entorno en la nube)

| Prueba | Tamaño | Tiempo |
| ------ | ------ | ------ |
| KMP, patrón `RRVAR` | 10 millones de caracteres | 0.59 s |
| TSP | 10 nodos | 0.002 s |
| TSP | 12 nodos | 0.077 s |
| TSP | 15 nodos | 0.77 s |

"""

PENDIENTE = """## Pendiente

- [x] Pruebas de estrés con un dataset masivo real (Toluca, OSM) y el log de 1,000,000 de caracteres
- [ ] Capturas de la terminal con los resultados, para el reporte
- [ ] Pruebas de estrés de Edmonds-Karp, Mochila y TSP
- [ ] Pruebas de los cargadores (PR de QA)
- [ ] Repositorio privado en la organización de la clase
"""


def reemplazar(texto, titulo_inicio, titulo_fin, nuevo):
    """Cambia desde '## titulo_inicio' hasta antes de '## titulo_fin'
    (o hasta el final si titulo_fin es None)."""
    ini = re.search(rf"^## {re.escape(titulo_inicio)}.*$", texto, re.M)
    if not ini:
        raise SystemExit(f"No encontre la seccion '{titulo_inicio}' en el README.")
    if titulo_fin:
        fin = re.search(rf"^## {re.escape(titulo_fin)}.*$", texto[ini.end():], re.M)
        if not fin:
            raise SystemExit(f"No encontre la seccion '{titulo_fin}' en el README.")
        corte = ini.end() + fin.start()
        return texto[:ini.start()] + nuevo + texto[corte:]
    return texto[:ini.start()] + nuevo


def main():
    ruta = Path(sys.argv[1]) if len(sys.argv) > 1 else RUTA
    texto = ruta.read_text(encoding="utf-8")
    texto = reemplazar(texto, "Resultados de estrés", "Datos y limitaciones", RESULTADOS)
    texto = reemplazar(texto, "Pendiente", None, PENDIENTE)
    ruta.write_text(texto, encoding="utf-8")
    print("README actualizado.")


if __name__ == "__main__":
    main()
