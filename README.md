# Urban OS

Motor algorítmico para una Smart City. Aplicación de consola (opción A del reto) en Python, sin librerías que resuelvan los algoritmos.

## Cómo ejecutar

Requiere Python 3.12. No hay dependencias externas.

```bash
python main.py                          # usa data/sample
python main.py data/sample_data.json    # o cualquier carpeta / JSON con el mismo formato
python -m unittest discover -s tests -v # pruebas
```

Cada ejecución guarda `results/<algoritmo>.json` y agrega una línea a `results/tiempos.csv`.

## Módulos elegidos (4 de 5)

| Módulo | Algoritmos | Impacto técnico |
|---|---|---|
| 1. Tráfico y búsqueda | Trie, KMP | Búsqueda de calles y de patrones en registros masivos en tiempo lineal o menor |
| 2. Ruteo de emergencias | Dijkstra, ruteo en DAG | Rutas de ambulancias y camino crítico |
| 3. Infraestructura y evacuación | Kruskal, Edmonds-Karp | Costo mínimo de fibra y cuellos de botella |
| 4. Logística | Mochila 0/1, TSP con ramificación y poda | Optimización con recursos limitados (NP-difícil) |

Se descartó el módulo 5 (Voronoi y ABB óptimo): los módulos 2 y 3 comparten la misma representación de grafo (`grafo.py`), lo que reduce el trabajo de integración.

## Arquitectura EPS

```mermaid
flowchart LR
    A[CSV / TXT / JSON] --> B[src/loaders.py<br/>lectura y limpieza]
    B --> C[main.py<br/>estructuras en memoria y menú]
    C --> D[Algoritmos]
    D --> E[results/*.json<br/>results/tiempos.csv]
```

### Módulo 1
```mermaid
flowchart LR
    A[catalogo_calles.txt] --> B[Trie] --> C[Top k calles por prefijo]
    D[traffic_logs.txt] --> E[Cadena única] --> F[KMP] --> G[Índices del patrón]
```

### Módulo 2
```mermaid
flowchart LR
    A[nodos.csv + calles.csv] --> B[Limpieza] --> C[Lista de adyacencia] --> D[Dijkstra] --> E[Ruta y costo]
    F[dag.csv] --> G[Orden topológico] --> H[Ruta mínima o camino crítico]
```

### Módulo 3
```mermaid
flowchart LR
    A[Calles limpias] --> B[Ordenar por distancia] --> C[Union-Find] --> D[Aristas y presupuesto]
    E[capacidades.csv] --> F[Grafo residual] --> G[BFS aumentante] --> H[Flujo máximo y corte mínimo]
```

### Módulo 4
```mermaid
flowchart LR
    A[suministros.csv] --> B[Tabla DP] --> C[Valor máximo y suministros]
    D[nodos.csv] --> E[Matriz haversine] --> F[Ramificación y poda] --> G[Ruta circular y ramas podadas]
```

## Análisis asintótico

V = nodos, E = aristas.

| Algoritmo | Archivo | Tiempo | Espacio |
|---|---|---|---|
| Trie: insertar | `core2/trie.py` | O(L), L = largo de la palabra | O(L) nuevos nodos como máximo |
| Trie: precálculo (una vez) | `core2/trie.py` | O(N·K log K), N = nodos del trie, alfabeto acotado | O(N·K), K = 10 |
| Trie: consulta (k ≤ 10) | `core2/trie.py` | O(L + k) | O(k) |
| KMP | `core2/strings_algos.py` | O(n + m) | O(m + coincidencias), además del texto |
| Dijkstra (heap propio) | `dijkstra.py` | O((V + E) log V) | O(V + E) |
| DAG (Kahn + relajación) | `dag.py` | O(V + E) | O(V) además del grafo |
| Kruskal (Union-Find) | `kruskal.py` | O(E log E) | O(V + E) |
| Edmonds-Karp | `flujo_maximo.py` | O(V·E²) | O(V + E) |
| Mochila 0/1 | `core2/mochila.py` | O(n·W), pseudopolinomial | O(n·W) |
| TSP ramificación y poda | `core2/tsp.py` | O(n!) en el peor caso | O(n²) |

Una consulta del trie con k > 10 recorre todo el subárbol del prefijo.

## Resultados de estrés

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
- Edmonds-Karp se midió con capacidades sintéticas: ver la subsección «Logística y flujo».

### Logística y flujo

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

## Datos y limitaciones

- La muestra de `data/sample/` es pequeña: 15 nodos, 22 calles, 5 nombres de calle y 10,000 caracteres de tráfico.
- Las capacidades de flujo son **sintéticas**: el dataset no las incluye.
- `dag.csv` es un grafo derivado: orienta cada calle según el orden de los nodos para eliminar ciclos.
- El TSP usa distancia en línea recta (haversine), no distancia por calles.
- Los datasets masivos van en `data/raw/` o `data/full/`, excluidos por `.gitignore`.

## Flujo de trabajo

Una rama por funcionalidad, integración mediante Pull Requests y pruebas automáticas con GitHub Actions en cada PR hacia `main`.

## Pendiente

- [x] Pruebas de estrés con un dataset masivo real (Toluca, OSM) y el log de 1,000,000 de caracteres
- [ ] Capturas de la terminal con los resultados, para el reporte
- [x] Pruebas de estrés de Edmonds-Karp, Mochila y TSP
- [x] Pruebas de los cargadores y de los 4 módulos (103 pruebas, CI con pytest)
- [ ] Repositorio privado en la organización de la clase
