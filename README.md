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

## Resultados de estrés (preliminares)

Datos aleatorios sintéticos, medidos en un entorno en la nube. Deben repetirse en el equipo de entrega y con un dataset de fuente oficial.

| Prueba | Tamaño | Tiempo |
|---|---|---|
| KMP, patrón `RRVAR` | 1 millón de caracteres | 0.06 s |
| KMP, patrón `RRVAR` | 10 millones de caracteres | 0.59 s |
| TSP | 10 nodos | 0.002 s |
| TSP | 12 nodos | 0.077 s |
| TSP | 15 nodos | 0.77 s |

## Datos y limitaciones

- La muestra de `data/sample/` es pequeña: 15 nodos, 22 calles, 5 nombres de calle y 10,000 caracteres de tráfico.
- Las capacidades de flujo son **sintéticas**: el dataset no las incluye.
- `dag.csv` es un grafo derivado: orienta cada calle según el orden de los nodos para eliminar ciclos.
- El TSP usa distancia en línea recta (haversine), no distancia por calles.
- Los datasets masivos van en `data/raw/` o `data/full/`, excluidos por `.gitignore`.

## Flujo de trabajo

Una rama por funcionalidad, integración mediante Pull Requests y pruebas automáticas con GitHub Actions en cada PR hacia `main`.

## Pendiente

- [ ] Pruebas de estrés con un dataset masivo (OSM, INEGI o Kaggle) y capturas
- [ ] Regresar las pruebas de los cargadores
