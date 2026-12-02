import csv, json
from pathlib import Path

RAW, OUT = Path("data/raw"), Path("data/sample")
N_EDGES, N_TRAFFIC_LINES = 300, 10_000
OUT.mkdir(parents=True, exist_ok=True)

def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        r = csv.reader(f)
        header = next(r)
        return header, list(r)

eh, edges = read(RAW / "calles.csv")
nh, nodes = read(RAW / "nodos.csv")
edges = edges[:N_EDGES]
used = {row[0].strip() for row in edges} | {row[1].strip() for row in edges}
nodes = [row for row in nodes if row[0].strip() in used]

for name, header, rows in [("calles.csv", eh, edges), ("nodos.csv", nh, nodes)]:
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)

N_TRAFFIC_CHARS = 10_000
with open(RAW / "traffic_logs.txt", encoding="utf-8") as src:
    chunk = src.read(N_TRAFFIC_CHARS)
(OUT / "traffic_logs.txt").write_text(chunk, encoding="utf-8")
traffic = [chunk]

# sample_data.json con todo junto
sample = {
    "nodes": [dict(zip(nh, r)) for r in nodes],
    "edges": [dict(zip(eh, r)) for r in edges],
    "traffic": "".join(l.strip() for l in traffic),
}
extra = OUT / "suministros.csv"
if extra.exists():
    with open(extra, newline="", encoding="utf-8") as f:
        sample["items"] = list(csv.DictReader(f))
cat = OUT / "catalogo_calles.txt"
if cat.exists():
    sample["streets"] = [l.strip() for l in
                         cat.read_text(encoding="utf-8").splitlines() if l.strip()]
Path("data/sample_data.json").write_text(
    json.dumps(sample, ensure_ascii=False, indent=2), encoding="utf-8")
print("Muestra lista:", len(nodes), "nodos,", len(edges), "calles")