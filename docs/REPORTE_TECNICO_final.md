# Urban OS: Reporte técnico

Motor algorítmico para una Smart City · Periodo 3 · Entrega final (semana 5)

**Equipo:** Alan (Lead Algorithm Engineer, módulos 2 y 3) · Alexandra (Lead Algorithm Engineer, módulos 1 y 4) · Alessandro (Integration Architect) · Tabata (Data & QA Engineer)

**Módulos elegidos (4 de 5):** 1 Cadenas · 2 Caminos mínimos · 3 Árboles y flujo · 4 Programación dinámica y poda  
**Módulo descartado:** 5 Sectorización (Voronoi y ABB óptimo)

---

## 1. Instrucciones de ejecución

**Requisitos:** Python 3.12 o superior y `pytest`. El motor no usa librerías que resuelvan los problemas (ni `networkx` ni `scipy`).

```bash
git clone https://github.com/retotc20382026/T4repository.git
cd T4repository
python -m pip install pytest
```

| Qué | Comando |
|---|---|
| Motor (CLI con menú de los 4 módulos) | `py main.py` |
| Cargar y limpiar el dataset de muestra | `py src/loaders.py data/sample` |
| Cargar desde JSON | `py src/loaders.py data/sample_data.json` |
| Regenerar la muestra desde `data/raw/` | `py scripts/make_sample.py` |
| Generar los CSV compatibles con los módulos | `py scripts/export_motor.py` |
| Pruebas unitarias y de integración | `py -m pytest -v` |
| Benchmarks sintéticos (`--rapido` omite los tamaños grandes) | `py benchmarks/run_benchmarks.py` |
| Descargar la red vial de Toluca (OpenStreetMap, Overpass API) | `py scripts/descargar_osm.py` (salida en `data/full/toluca`; opciones `--salida`, `--bbox S W N E` y `--desde-json`) |
| Pruebas de estrés con la red de Toluca | `py scripts/estres_toluca.py` (opciones `--carpeta`, `--pares`, `--flujo`; guarda `results/estres_toluca.csv`) |
| Estrés de evacuación con Edmonds-Karp | `py scripts/estres_logistica_flujo.py --evacuacion --k 20` |

Las demás pruebas de estrés de logística (mochila y TSP) están documentadas en el `README.md`. Los datasets masivos (`data/raw/`, `data/full/`) están en `.gitignore`: solo se versiona la muestra pequeña (`data/sample/` y `data/sample_data.json`).

---

## 2. Arquitectura y flujo de datos (EPS)

### 2.1 Flujo general

```mermaid
flowchart LR
    A["CSV / TXT / JSON"] --> B["src/loaders.py<br/>lectura y limpieza"]
    B --> C["main.py<br/>estructuras en memoria y menú"]
    C --> D["Algoritmos"]
    D --> E["results/*.json<br/>results/tiempos.csv"]
```

### 2.2 Módulo 1: cadenas

```mermaid
flowchart LR
    A1["catalogo_calles.txt"] --> A2["Trie"] --> A3["Top k calles por prefijo"]
    B1["traffic_logs.txt"] --> B2["Cadena única"] --> B3["KMP"] --> B4["Índices del patrón"]
```

### 2.3 Módulo 2: caminos mínimos

```mermaid
flowchart LR
    A1["nodos.csv + calles.csv"] --> A2["Limpieza"] --> A3["Lista de adyacencia"] --> A4["Dijkstra"] --> A5["Ruta y costo"]
    B1["dag.csv"] --> B2["Orden topológico"] --> B3["Ruta mínima o camino crítico"]
```

### 2.4 Módulo 3: árboles y flujo

```mermaid
flowchart LR
    A1["Calles limpias"] --> A2["Ordenar por distancia"] --> A3["Union-Find"] --> A4["Aristas y presupuesto"]
    B1["capacidades.csv"] --> B2["Grafo residual"] --> B3["BFS aumentante"] --> B4["Flujo máximo y corte mínimo"]
```

### 2.5 Módulo 4: programación dinámica y poda

```mermaid
flowchart LR
    A1["suministros.csv"] --> A2["Tabla DP"] --> A3["Valor máximo y suministros"]
    B1["nodos.csv"] --> B2["Matriz haversine"] --> B3["Ramificación y poda"] --> B4["Ruta circular y ramas podadas"]
```

### 2.6 Entradas, procesos y salidas

| Módulo | Entrada | Proceso | Salida |
|---|---|---|---|
| 1. Trie | prefijo de texto | recorrido del Trie con top-k precalculado por nodo | top-k calles por frecuencia |
| 1. KMP | historial de tráfico (cadena larga) y patrón | tabla de fallos y búsqueda lineal | índices de todas las coincidencias |
| 2. Dijkstra | grafo, origen, destino | min-heap propio | ruta y costo total |
| 2. DAG | grafo acíclico dirigido | orden topológico (Kahn) y relajación | ruta mínima o camino crítico |
| 3. Kruskal | aristas con costo | Union-Find (compresión de caminos y rangos) | aristas del árbol y presupuesto |
| 3. Flujo máximo | grafo con capacidades, fuente y sumidero | Edmonds-Karp (BFS) | flujo máximo y cuellos de botella (corte mínimo) |
| 4. Mochila 0/1 | capacidad y suministros | DP por tabulación con reconstrucción | valor máximo y suministros elegidos |
| 4. TSP | matriz de distancias (10 a 15 nodos) | ramificación y poda | ruta óptima y métricas de poda |

---

## 3. Ingesta y limpieza de datos (Data & QA)

### 3.1 Fuentes

| Fuente | Contenido | Uso |
|---|---|---|
| `urban_data_sample.zip` (Canvas) | `nodos.csv`, `calles.csv`, `traffic_logs.txt` | muestra de desarrollo y pruebas unitarias |
| OpenStreetMap (Overpass API) | red vial real de Toluca de Lerdo: 46,801 nodos y 52,691 aristas | pruebas de estrés con un grafo real |
| Archivos de apoyo creados por QA | `suministros.csv`, `catalogo_calles.txt` | mochila y Trie (el zip no los trae) |

La red de Toluca se descargó de la Overpass API (`https://overpass-api.de/api/interpreter`) con `scripts/descargar_osm.py`, en el recuadro de latitud 19.24 a 19.33 y longitud −99.72 a −99.60. El script descarga las vías `highway` (de autopista a calle residencial, con sus enlaces), las divide en segmentos entre nodos consecutivos y calcula la distancia de cada segmento con la fórmula de haversine (en metros). Marca como un solo sentido las vías con `oneway` igual a `yes`, `true`, `1` o `-1` (esta última se invierte) y las rotondas. La salida son `nodos.csv` y `calles.csv` en el formato que lee `src/loaders.py`, de modo que el motor no necesita ningún cambio para usar datos reales.

Esquema del dataset: `nodos.csv` (`id, latitud, longitud`) y `calles.csv` (`origen_id, destino_id, distancia_metros, es_un_sentido`). En `es_un_sentido`, `true` significa calle de un solo sentido.

### 3.2 `src/loaders.py`

`load_dataset(ruta)` acepta una **carpeta con CSV** o un archivo **`.json`** y devuelve, sin ningún dato escrito en el código fuente:

| Clave | Contenido | Consumidor |
|---|---|---|
| `adj` | `{u: [(v, peso)]}` | Dijkstra, DAG, Kruskal, flujo |
| `streets` | nombres únicos y ordenados | Trie |
| `traffic` | una sola cadena (alfabeto V, R, B, A) | KMP |
| `items` | `(nombres, pesos, valores)` | Mochila |
| `tsp` | `(ids, matriz k×k)` con distancia haversine | TSP |
| `report` | contadores de limpieza | evidencia de QA |

### 3.3 Reglas de limpieza

| Problema detectado | Acción |
|---|---|
| Distancia vacía o no numérica | se descarta la arista |
| Distancia negativa | se descarta la arista |
| Bucle (origen igual a destino) | se descarta |
| Arista con un nodo inexistente | se descarta |
| Calle duplicada | se conserva la de menor distancia |
| Nodo huérfano (sin aristas) | se elimina del conjunto de nodos |
| `es_un_sentido = true` | arista dirigida; en otro caso, aristas en ambos sentidos |

Tanto el dataset del profesor como la red de Toluca llegaron sin problemas: el reporte de limpieza salió en ceros en los dos casos (en Toluca, con 52,691 filas leídas). Por eso la limpieza se valida con **datos sucios inyectados a propósito** en `tests/test_loaders.py`.

### 3.4 Datos de muestra

La muestra tiene 15 nodos, 22 calles, 5 calles en el catálogo, 10 suministros y 10,000 caracteres de tráfico. El archivo original de tráfico tiene 1,000,000 de caracteres en una sola línea, y el alfabeto observado es V, R, B y A.

![Ejecución de benchmarks/real_data.py sobre la muestra y tráfico real](img/real_data_sample.png)

### 3.5 Complejidad del pipeline de datos

| Operación | Tiempo | Espacio |
|---|---|---|
| Lectura y limpieza de $V$ nodos y $E$ aristas | $O(V + E)$ | $O(V + E)$ |
| Construcción de la lista de adyacencia | $O(E)$ | $O(V + E)$ |
| Eliminación de duplicados (diccionario por clave) | $O(E)$ | $O(E)$ |
| Matriz de distancias para TSP ($k$ nodos) | $O(k^2)$ | $O(k^2)$ |

Se usa **lista de adyacencia** y no matriz: ocupa $O(V + E)$ frente a $O(V^2)$. Con 46,801 nodos, una matriz necesitaría más de 2,100 millones de celdas.

---

## 4. Análisis asintótico

$V$ = vértices, $E$ = aristas, $L$ = longitud de una palabra o prefijo, $N$ = nodos del Trie, $k$ = tamaño del top-k, $n$ y $m$ = tamaños de texto y patrón, $W$ = capacidad de la mochila.

| Algoritmo | Tiempo | Espacio | Observación |
|---|---|---|---|
| Trie: insertar | $O(L)$ | $O(\text{caracteres totales})$ | |
| Trie: precalcular top-k (`finalizar`) | $O(N \cdot k \log k)$ | $O(N \cdot k)$ | cada nodo combina los top-k de sus hijos |
| Trie: autocompletar | $O(L + k)$ | $O(k)$ de salida | top-k precalculado en cada nodo; para $k$ mayor se recorre el subárbol |
| KMP | $O(n + m)$ | $O(m)$ | tabla de fallos de tamaño $m$, más la lista de coincidencias |
| Dijkstra con min-heap | $O((V + E) \log V)$ | $O(V + E)$ | min-heap implementado a mano |
| DAG (Kahn y relajación) | $O(V + E)$ | $O(V + E)$ | lanza error si hay ciclos |
| Kruskal con Union-Find | $O(E \log E)$ | $O(V + E)$ | el ordenamiento domina; Union-Find es casi $O(\alpha(V))$ |
| Edmonds-Karp | $O(V \cdot E^2)$ | $O(V + E)$ | BFS en el grafo residual |
| Mochila 0/1 (DP) | $O(n \cdot W)$ | $O(n \cdot W)$ | arreglo `dp` de tamaño $W$ y matriz de decisiones $n \times W$ para reconstruir |
| TSP, ramificación y poda | $O(n!)$ en el peor caso | $O(n^2)$ | cota inferior con el mínimo de salida de cada nodo pendiente; solución inicial por vecino más cercano |

**Poda del TSP.** Una rama se descarta cuando `costo parcial + suma de mínimos de salida de los nodos pendientes` ya no mejora la mejor solución. Esa cota nunca sobreestima, por lo que no descarta el óptimo. El código reporta ramas podadas, rutas descartadas y porcentaje de ahorro.

---

## 5. Aseguramiento de calidad (QA)

### 5.1 Estrategia

| Tipo de prueba | Qué valida |
|---|---|
| Casos con resultado calculado a mano | ejemplos clásicos de cada algoritmo |
| Casos borde | grafo desconectado, origen igual a destino, capacidad 0, prefijo inexistente, patrón vacío, matriz no cuadrada |
| Verificación cruzada con un método independiente | Dijkstra vs Floyd-Warshall, Kruskal vs Prim, KMP vs búsqueda ingenua con expresiones regulares, mochila vs fuerza bruta |
| Propiedades | el flujo máximo iguala la capacidad del corte mínimo; el orden topológico respeta cada dependencia |
| Datos sucios | el loader reporta y elimina cada tipo de problema |
| Integración | la muestra real alimenta Trie, mochila y Dijkstra; pruebas del CLI |

### 5.2 Resultados

**103 pruebas, 0 fallos y 0 omitidas.** La suite combina las pruebas de integración por módulo del equipo y las 54 pruebas de verificación cruzada y de datos de QA.

![Resultado de pytest](img/pytest_103.png)

### 5.3 Integración continua

Un flujo de GitHub Actions (`.github/workflows/tests.yml`) ejecuta toda la suite automáticamente en cada Pull Request hacia `main`. El job `pytest` hace checkout del código (`actions/checkout@v5`), instala Python (`actions/setup-python@v6`), instala `pytest` y corre `python -m pytest tests -v`. Las versiones de las acciones se actualizaron a Node 24 en el PR #20, por lo que la ejecución ya no muestra advertencias.

![GitHub Actions en verde](img/github_actions_success.png)

### 5.4 Hallazgos de QA

| # | Hallazgo | Impacto | Solución |
|---|---|---|---|
| 1 | `grafo.leer_calles` solo reconocía `doble`, `bidireccional`, `ambos` y `2` como doble sentido; el dataset usa `es_un_sentido` (`true`/`false`) | todas las calles se habrían tratado como de un solo sentido, con rutas y flujos incorrectos | primero, un exportador compatible desde el loader; después se corrigió `grafo.py` para aceptar `Es_Un_Sentido` (`True`/`False`) |
| 2 | `leer_calles` falla con `float('')` si una distancia viene vacía | el motor se caería con datos reales incompletos | el loader limpia antes de exportar |
| 3 | El dataset no trae capacidades para el flujo máximo | no se puede ejecutar el módulo | `capacidades.csv` con valores sintéticos reproducibles (semilla fija, 500 a 3000 autos/hora) |
| 4 | La red de calles tiene ciclos y el DAG lanza `ValueError` | no hay entrada válida para el DAG | `dag.csv` con aristas dirigidas de menor a mayor rango |
| 5 | `grafo.py` aparecía idéntico en cuatro ramas | posibles conflictos de fusión | se verificó que el contenido fuera idéntico; las fusiones de `grafo.py` no generaron conflicto |
| 6 | El módulo 4 no tenía TSP al revisar las ramas | módulo incompleto frente al reto | reportado al equipo; entregado en el PR #9 |
| 7 | Dijkstra, DAG y flujo máximo no validaban nodos inexistentes, pesos negativos ni capacidades inválidas | resultados silenciosamente incorrectos con entradas malas | corregido en `main` (commits `fix(dijkstra)`, `fix(dag)` y `fix(flujo)`) con pruebas |

---

## 6. Pruebas de estrés

Tiempos reales con `time.perf_counter()`. Las entradas sintéticas se generan con semilla fija (42), así que son reproducibles; los grafos son conexos y tienen alrededor de 4 aristas por nodo.

### 6.1 Datos sintéticos

![Corrida de benchmarks sintéticos](img/benchmarks_sinteticos.png)

**Grafos (módulos 2 y 3)**

| Algoritmo | 1,000 nodos | 10,000 nodos | 100,000 nodos |
|---|---|---|---|
| Dijkstra | 0.0067 s | 0.0946 s | 1.0769 s |
| Kruskal | 0.0060 s | 0.0873 s | 1.2140 s |
| DAG, ruta mínima | 0.0028 s | 0.0529 s | 1.6588 s |

El grafo más grande tiene 399,998 aristas. Edmonds-Karp (grafos dirigidos): 0.0013 s con 100 nodos, 0.0173 s con 1,000 y 0.1194 s con 5,000 (flujos de 181, 163 y 139).

**Cadenas (módulo 1)**

| Prueba | Tamaño | Tiempo | Detalle |
|---|---|---|---|
| KMP | 10,000 caracteres | 0.0016 s | 11 coincidencias |
| KMP | 100,000 | 0.0186 s | 86 |
| KMP | 1,000,000 | 0.1250 s | 986 |
| KMP | 10,000,000 | 1.0302 s | 9,773 |
| Trie, construcción | 1,000 palabras | 0.0202 s | 7,055 nodos |
| Trie, construcción | 10,000 | 0.2725 s | 63,063 nodos |
| Trie, construcción | 100,000 | 2.9912 s | 557,679 nodos |
| Trie, consulta (prefijo de 3 letras) | cualquiera | menos de 0.05 ms | el benchmark redondea a 4 decimales |

**Logística (módulo 4)**

| Mochila 0/1 | Capacidad | Tiempo | Valor |
|---|---|---|---|
| 100 objetos | 1,000 | 0.0150 s | 3,775 |
| 1,000 objetos | 10,000 | 1.0139 s | 36,222 |
| 2,000 objetos | 20,000 | 3.7361 s | 71,946 |

| TSP | Tiempo | Ramas podadas | Nodos explorados | Rutas posibles $(n-1)!$ | Ahorro |
|---|---|---|---|---|---|
| 8 nodos | 0.0013 s | 1,544 | 1,153 | 5,040 | 98.63895238 % |
| 10 | 0.0055 s | 7,162 | 3,385 | 362,880 | 99.96334877 % |
| 12 | 0.0490 s | 95,381 | 28,478 | 39,916,800 | 99.9995215 % |
| 13 | 0.6370 s | 1,175,067 | 358,504 | 479,001,600 | 99.99994697 % |
| 14 | 1.0310 s | 2,005,413 | 494,114 | 6,227,020,800 | 99.99997959 % |
| 15 | 0.3468 s | 740,692 | 157,059 | 87,178,291,200 | 99.99999993 % |

**Crecimiento observado.** Al multiplicar el tamaño por 10, el tiempo debería crecer según la complejidad teórica:

| Algoritmo | Paso | Factor observado | Factor esperado |
|---|---|---|---|
| Dijkstra | 1,000 $\to$ 10,000 | 14.1 | $\approx 13.3$ ($V + E$ por 10, más el factor $\log V$) |
| Dijkstra | 10,000 $\to$ 100,000 | 11.4 | $\approx 12.5$ |
| Kruskal | 1,000 $\to$ 10,000 | 14.6 | $\approx 12.8$ ($E \log E$) |
| Kruskal | 10,000 $\to$ 100,000 | 13.9 | $\approx 12.2$ |
| DAG | 1,000 $\to$ 10,000 | 18.9 | 10 ($O(V + E)$) |
| DAG | 10,000 $\to$ 100,000 | 31.4 | 10 |
| KMP | $10^4 \to 10^5$ | 11.6 | 10 |
| KMP | $10^5 \to 10^6$ | 6.7 | 10 |
| KMP | $10^6 \to 10^7$ | 8.2 | 10 |
| Trie (construcción) | 1,000 $\to$ 10,000 palabras | 13.5 | $\approx 8.9$ (crecimiento de los nodos del Trie) |
| Trie (construcción) | 10,000 $\to$ 100,000 palabras | 11.0 | $\approx 8.8$ |
| Mochila | $100 \times 1,000 \to 1,000 \times 10,000$ ($n \cdot W \times 100$) | 67.6 | 100 |
| Mochila | $1,000 \times 10,000 \to 2,000 \times 20,000$ ($n \cdot W \times 4$) | 3.7 | 4 |

### 6.2 Datos reales: red vial de Toluca de Lerdo (OpenStreetMap)

Se usó la red vial real de Toluca, descargada de OpenStreetMap con `scripts/descargar_osm.py` y procesada con `src/loaders.py`. Las mediciones las hace `scripts/estres_toluca.py` con semilla fija (42): 10 pares de nodos aleatorios para Dijkstra y el log de tráfico de 1,000,000 de caracteres (`data/full/traffic_logs.txt`) para KMP.

- **46,801 nodos** y **52,691 aristas**
- Reporte de limpieza: 52,691 filas leídas, sin ninguna arista descartada (OpenStreetMap ya entrega los datos depurados; el valor de la limpieza se demuestra con las pruebas de datos sucios)

| Prueba | Tamaño | Tiempo |
|---|---|---|
| Ingesta y limpieza (loaders) | 52,691 filas de calles | 0.4389 s |
| Exportar a formato del motor | 46,801 nodos, 52,691 aristas | 0.0841 s |
| Leer calles del motor | 46,801 nodos, 52,691 aristas | 0.0719 s |
| Lista de adyacencia | 46,801 nodos, 52,691 aristas | 0.0558 s |
| Dijkstra (promedio) | 10 pares, los 10 con ruta | 0.0660 s |
| Dijkstra (máximo) | 10 pares | 0.1024 s |
| Kruskal (árbol de expansión) | 46,801 nodos, 52,691 aristas | 0.0946 s |
| KMP, patrón `RRVAR` | 1,000,000 de caracteres | 0.0788 s |

Kruskal devolvió 46,774 aristas con costo total de 1,353,893.7 m. Un árbol de expansión de 46,801 nodos tendría 46,800 aristas; como $46,801 - 46,774 = 27$, la red tiene **27 componentes conexas** y el resultado es un bosque de expansión, no un error. La explicación más probable es que el recuadro de descarga corta algunas calles en las orillas y deja tramos aislados (no se verificó componente por componente). KMP encontró 364 coincidencias.

![Pruebas de estrés con la red de Toluca](img/estres_toluca.png)

### 6.2.1 Logística y evacuación sobre Toluca (pruebas de estrés del equipo)

Resultados de `scripts/estres_logistica_flujo.py`, ejecutado por el Integration Architect sobre la misma red de Toluca. Las capacidades del flujo máximo son sintéticas.

**Mochila 0/1**

| Objetos ($n$) | Capacidad ($W$) | Celdas ($n \cdot W$) | Tiempo |
|---|---|---|---|
| 100 | 1,000 | 100,000 | 0.009 s |
| 500 | 2,000 | 1,000,000 | 0.148 s |
| 1,000 | 5,000 | 5,000,000 | 0.684 s |
| 2,000 | 5,000 | 10,000,000 | 1.459 s |

**TSP con ramificación y poda, sobre intersecciones reales de Toluca**

| Nodos | Tiempo | Nodos explorados | Rutas posibles | Ahorro |
|---|---|---|---|---|
| 10 | 0.024 s | 15,799 | 362,880 | 99.87 % |
| 12 | 0.416 s | 181,854 | 39,916,800 | 99.99 % |
| 15 | 4.0 s | 1,263,721 | 87,178,291,200 | $\approx 100\ \%$ |

**Evacuación con Edmonds-Karp** (centro hacia el extremo este, 46,801 nodos; `k` es el número de nodos en la fuente y en el sumidero)

| $k$ | Tiempo | Flujo máximo | Calles en el corte mínimo |
|---|---|---|---|
| 5 | 1.04 s | 337 veh/h | 2 |
| 20 | 3.79 s | 1,828 veh/h | 7 |
| 50 | 6.35 s | 2,314 veh/h | 8 |

### 6.3 Análisis

- **Escalabilidad con datos reales.** Sobre 46,801 nodos y 52,691 aristas, Dijkstra tardó 0.066 s en promedio (máximo 0.102 s) y Kruskal 0.095 s. La ingesta y limpieza completa costó 0.44 s, una fracción pequeña del flujo de trabajo.
- **Coherencia con los datos sintéticos.** Kruskal con 52,691 aristas reales tardó 0.0946 s, y con 39,995 aristas sintéticas (10,000 nodos) tardó 0.0873 s: el tiempo sigue el número de aristas.
- **Dijkstra y Kruskal** crecieron con factores de 11 a 15 por cada multiplicación por 10 del tamaño, consistentes con $O((V + E) \log V)$ y $O(E \log E)$. Con 100,000 nodos y casi 400,000 aristas tardaron entre 1.1 y 1.2 s.
- **KMP** procesó 10,000,000 de caracteres en 1.03 s y su crecimiento (6.7 a 11.6 por paso) es aproximadamente lineal; el tráfico real de 1,000,000 de caracteres tardó 0.079 s.
- **DAG** creció más rápido de lo esperado para $O(V + E)$: 31.4 veces entre 10,000 y 100,000 nodos. No se investigó la causa; una hipótesis es la presión de memoria de Python con estructuras grandes. Aun así tardó 1.66 s con 399,998 aristas.
- **Trie.** Construir el índice con 100,000 palabras tomó 2.99 s, porque cada nodo calcula su top-k; la consulta tarda menos de 0.05 ms. El costo se paga una sola vez y se amortiza en las consultas.
- **Mochila.** Fue el algoritmo más costoso en tiempo y memoria: con 2,000 objetos y capacidad de 20,000 tardó 3.74 s, y su matriz de decisiones ocupa unos 40 MB ($2,000 \times 20,001$ bytes). El crecimiento es compatible con $O(n \cdot W)$: cada celda cuesta entre 93 y 150 ns.
- **TSP.** La poda descartó entre 98.6 % ($n = 8$) y 99.99999993 % ($n = 15$) de las rutas. Para $n = 15$ se exploraron 157,059 nodos del árbol frente a $14! = 87,178,291,200$ rutas posibles. El tiempo **no crece de forma monótona**: $n = 14$ tardó 1.031 s y $n = 15$ solo 0.347 s, porque la eficacia de la ramificación y poda depende de la distribución de los puntos, no solo de $n$.
- **Edmonds-Karp** tardó 0.12 s con 5,000 nodos en los grafos sintéticos. En la evacuación sobre los 46,801 nodos de Toluca tardó entre 1.04 s ($k = 5$) y 6.35 s ($k = 50$): con 10 veces más nodos en la fuente, el tiempo solo se multiplicó por 6. $O(V \cdot E^2)$ es una cota de peor caso que un grafo vial disperso casi nunca alcanza. Por su complejidad, sigue siendo el candidato a cuello de botella con grafos mucho más grandes.
- **Saturación del flujo.** De $k = 20$ a $k = 50$ el flujo máximo sube solo 27 % (de 1,828 a 2,314 veh/h), porque la salida este queda limitada por unas 8 calles en el corte mínimo. Esas calles son los cuellos de botella que el módulo debe detectar.
- **Mochila sobre los datos de Toluca.** El tiempo es casi proporcional a $n \cdot W$: cada 5 millones de celdas cuestan alrededor de 0.7 s (0.684 s con 5,000,000 y 1.459 s con 10,000,000), lo que confirma el $O(n \cdot W)$ pseudopolinomial.
- **TSP sobre intersecciones reales.** Con 15 nodos se exploraron 1,263,721 nodos del árbol frente a 87,178,291,200 rutas posibles, y tardó 4.0 s, más que los 0.35 s de la matriz sintética de 15 nodos: la poda depende de la geometría de los puntos elegidos.

### 6.4 Ejecución del sistema integrado

El CLI (`main.py`) carga la muestra en 60.1 ms y ofrece los 8 algoritmos de los 4 módulos en un solo menú.

![Menú del CLI](img/cli_menu.png)

---

## 7. Control de versiones y flujo de trabajo

- Repositorio en la organización de la clase, con cada algoritmo en su propia rama y sin push directo a `main`: todo entra por Pull Request y el Integration Architect hace la fusión.
- Commits semánticos (`feat:`, `fix:`, `test:`, `ci:`, `docs:`, `chore:`) que muestran el trabajo de cada rol.
- Datasets masivos excluidos con `.gitignore`.

| Pull Requests | Contenido |
|---|---|
| #1 a #4 (Alan) | Dijkstra, DAG, Kruskal y flujo máximo |
| #5 a #7 y #9 (Alexandra) | Trie, KMP, mochila y TSP |
| #8 (Tabata) | loaders, limpieza y dataset de muestra |
| #10 a #18 | pruebas de integración por módulo (`integration/*-tests`) |
| #19 | CLI que integra los 4 módulos |
| #20 | CI con GitHub Actions |
| #21 (Tabata) | pruebas de QA y CI |
| #22 | README con instrucciones, diagramas EPS y análisis Big O |
| #23 a #25 | descarga de OSM de Toluca y pruebas de estrés |

![Flujo de integración mediante Pull Request hacia main](img/pull_request_github.png)

---

## 8. Conclusiones

Urban OS integró cuatro módulos algorítmicos para una Smart City: procesamiento de cadenas, caminos mínimos, infraestructura y evacuación, y logística operativa, todos accesibles desde un solo CLI.

El sistema carga datos dinámicamente desde archivos CSV y JSON, valida su integridad y construye las estructuras en memoria. Se probó con la muestra del profesor y con una red vial real de Toluca de Lerdo (46,801 nodos y 52,691 aristas), que se procesó en menos de medio segundo en la etapa de ingesta y limpieza.

Desde QA, se validó el sistema con 103 pruebas automatizadas, sin fallos ni omisiones, y se configuró integración continua con GitHub Actions para verificar cada Pull Request hacia `main`. El hallazgo más importante fue la incompatibilidad entre la representación de calles de doble sentido que esperaba `grafo.py` y la del dataset (`es_un_sentido`), que habría dado rutas y flujos incorrectos. Se resolvió con un exportador de compatibilidad y con la corrección posterior de `grafo.py`.

En la prueba de evacuación sobre Toluca, el flujo máximo se satura con unas 8 calles en el corte mínimo de la salida este, que son los cuellos de botella que el módulo debe señalar. Los tiempos de ejecución se mantuvieron por debajo de 7 segundos en todos los escenarios con 46,801 nodos.

Como trabajo futuro se propone usar capacidades reales para el flujo máximo (hoy son sintéticas), ampliar las pruebas de estrés a otras ciudades y a datos de INEGI, e implementar el módulo 5 (Voronoi y ABB óptimo), que quedó fuera del alcance de esta entrega.