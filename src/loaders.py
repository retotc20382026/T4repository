"""Ingesta y limpieza de datos para Urban OS (Data & QA)."""
import argparse, csv, json, math, random
from pathlib import Path

# --- Configuración de columnas (ajustar a los encabezados reales) ---
COLS = dict(
    id="id",
    lat="latitud",
    lon="longitud",
    u="origen_id",
    v="destino_id",
    w="distancia_metros",
    s="es_un_sentido",
    name="nombre",
)
# Valores de "Sentido" que significan UN SOLO SENDIDO (ajustar tras el paso 1)
DIRIGIDO = {"true"}


def _norm(s):
    return str(s).strip().lower()

def _id(x):
    x = str(x).strip()
    return int(x) if x.lstrip("-").isdigit() else x

def _float(x):
    try:
        f = float(x)
        return f if math.isfinite(f) else None
    except (TypeError, ValueError):
        return None

def _read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        r = csv.reader(f)
        header = [_norm(h) for h in next(r)]
        return [dict(zip(header, row)) for row in r]


# ---------------- Nodos y aristas (limpieza) ----------------
def _parse_nodes(rows):
    nodes = {}
    for r in rows:
        nid = _id(r.get(COLS["id"], ""))
        lat, lon = _float(r.get(COLS["lat"])), _float(r.get(COLS["lon"]))
        if nid == "" or lat is None or lon is None:
            continue
        nodes.setdefault(nid, (lat, lon))      # duplicado: se queda el primero
    return nodes


def _clean_edges(rows, nodes):
    rep = dict(leidas=0, sin_distancia=0, negativas=0, bucles=0,
               nodo_inexistente=0, duplicadas=0, nodos_huerfanos=0)
    best = {}
    for r in rows:
        rep["leidas"] += 1
        u, v = _id(r.get(COLS["u"], "")), _id(r.get(COLS["v"], ""))
        w = _float(r.get(COLS["w"]))
        if w is None:
            rep["sin_distancia"] += 1; continue
        if w < 0:
            rep["negativas"] += 1; continue
        if u == v:
            rep["bucles"] += 1; continue
        if u not in nodes or v not in nodes:
            rep["nodo_inexistente"] += 1; continue
        dirigido = _norm(r.get(COLS["s"], "")) in DIRIGIDO
        a, b = (u, v) if dirigido else tuple(sorted((u, v), key=str))
        key = (a, b, dirigido)
        if key in best:
            rep["duplicadas"] += 1
            if w >= best[key]:
                continue                       # nos quedamos con la más corta
        best[key] = w
    edges = [(a, b, w, d) for (a, b, d), w in best.items()]
    usados = {e[0] for e in edges} | {e[1] for e in edges}
    huerfanos = [n for n in nodes if n not in usados]
    rep["nodos_huerfanos"] = len(huerfanos)
    for n in huerfanos:
        del nodes[n]
    return edges, rep


def build_adjacency(edges):
    """Lista de adyacencia {u: [(v, peso), ...]}. Sentido no dirigido => ambos lados."""
    adj = {}
    for u, v, w, dirigido in edges:
        adj.setdefault(u, []).append((v, w))
        adj.setdefault(v, [])
        if not dirigido:
            adj[v].append((u, w))
    return adj


# ---------------- Otros datos ----------------
def _parse_streets(names):
    return sorted({n.strip() for n in names if n and n.strip()}, key=str.lower)

def load_traffic(path):
    """Devuelve el historial como UNA sola cadena (para KMP / Manacher)."""
    with open(path, encoding="utf-8") as f:
        return "".join(line.strip() for line in f)

def _parse_items(rows):
    names, weights, values = [], [], []
    for r in rows:
        w, v = _float(r.get("peso")), _float(r.get("valor"))
        if w is None or v is None or w <= 0 or v < 0:
            continue
        names.append(str(r.get("nombre", "")).strip())
        weights.append(int(round(w)))
        values.append(int(round(v)))
    return names, weights, values

def _haversine_km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    h = (math.sin((la2 - la1) / 2) ** 2
         + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2)
    return 6371.0 * 2 * math.asin(math.sqrt(h))

def build_distance_matrix(nodes, k=12, seed=42):
    """Matriz k x k (10 a 15 nodos) para TSP, con distancia haversine en km."""
    if not 2 <= k <= len(nodes):
        raise ValueError(f"k={k} fuera de rango (nodos disponibles: {len(nodes)})")
    rng = random.Random(seed)                  # semilla fija => reproducible
    ids = sorted(rng.sample(sorted(nodes, key=str), k), key=str)
    return ids, [[_haversine_km(nodes[a], nodes[b]) for b in ids] for a in ids]


# ---------------- Exportación para los módulos del equipo ----------------
def export_calles_motor(edges, ruta):
    """CSV para grafo.leer_calles: origen_id,destino_id,distancia,sentido."""
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["origen_id", "destino_id", "distancia", "sentido"])
        for u, v, peso, dirigido in edges:
            w.writerow([u, v, peso, "unico" if dirigido else "doble"])


def export_capacidades(edges, ruta, seed=42):
    """Capacidades SINTÉTICAS (autos/hora) para flujo máximo: el dataset no las trae."""
    rng = random.Random(seed)
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["origen_id", "destino_id", "capacidad", "sentido"])
        for u, v, _, dirigido in edges:
            w.writerow([u, v, rng.randrange(500, 3001, 100),
                        "unico" if dirigido else "doble"])


def export_dag(nodes, edges, ruta):
    """Subgrafo SIN ciclos: cada arista va del nodo de menor al de mayor rango."""
    rango = {n: i for i, n in enumerate(sorted(nodes, key=str))}
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["origen_id", "destino_id", "distancia", "sentido"])
        for u, v, peso, _ in edges:
            a, b = (u, v) if rango[u] < rango[v] else (v, u)
            w.writerow([a, b, peso, "unico"])

# ---------------- Punto de entrada ----------------
def load_dataset(path, k=12):
    """Carga un directorio con CSVs o un .json y devuelve todo lo que necesitan los módulos."""
    p = Path(path)
    if p.is_dir():
        node_rows = _read_csv(p / "nodos.csv")
        edge_rows = _read_csv(p / "calles.csv")
        traffic = load_traffic(p / "traffic_logs.txt")
        cat = p / "catalogo_calles.txt"
        names = (cat.read_text(encoding="utf-8").splitlines() if cat.exists()
                 else [r.get(COLS["name"], "") for r in edge_rows])
        sup = p / "suministros.csv"
        item_rows = _read_csv(sup) if sup.exists() else []
    else:
        data = json.loads(p.read_text(encoding="utf-8"))
        norm = lambda rows: [{_norm(a): str(b) for a, b in r.items()} for r in rows]
        node_rows, edge_rows = norm(data["nodes"]), norm(data["edges"])
        traffic = data.get("traffic", "")
        names = data.get("streets") or [r.get(COLS["name"], "") for r in edge_rows]
        item_rows = norm(data.get("items", []))

    nodes = _parse_nodes(node_rows)
    edges, report = _clean_edges(edge_rows, nodes)
    adj = build_adjacency(edges)
    items = _parse_items(item_rows)
    out = dict(nodes=nodes, edges=edges, adj=adj, streets=_parse_streets(names),
               traffic=traffic, items=items, report=report)
    if len(nodes) >= 2:
        out["tsp"] = build_distance_matrix(nodes, min(k, len(nodes)))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("ruta", help="carpeta con CSVs o archivo .json")
    ap.add_argument("--k", type=int, default=12)
    d = load_dataset(ap.parse_args().ruta, ap.parse_args().k)
    print("Reporte de limpieza:", d["report"])
    print("Nodos:", len(d["nodes"]), "| Aristas:", len(d["edges"]),
          "| Calles (Trie):", len(d["streets"]), "| Largo tráfico:", len(d["traffic"]),
          "| Suministros:", len(d["items"][0]))