"""Descarga la red vial de una zona desde OpenStreetMap (Overpass API) y la
convierte a nodos.csv y calles.csv, el formato que lee src/loaders.py.

Uso:
    python scripts/descargar_osm.py                       # Toluca por defecto
    python scripts/descargar_osm.py --salida data/full/toluca
    python scripts/descargar_osm.py --desde-json data/raw/toluca.json

Sin dependencias externas.
"""
import argparse
import csv
import json
import math
import time
import urllib.parse
import urllib.request
from pathlib import Path

# Toluca de Lerdo: sur, oeste, norte, este
BBOX_TOLUCA = (19.24, -99.72, 19.33, -99.60)
ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]
TIPOS = ("motorway|trunk|primary|secondary|tertiary|unclassified|residential|"
         "living_street|motorway_link|trunk_link|primary_link|secondary_link|"
         "tertiary_link")


def haversine(lat1, lon1, lat2, lon2):
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = (math.sin((p2 - p1) / 2) ** 2
         + math.cos(p1) * math.cos(p2)
         * math.sin(math.radians(lon2 - lon1) / 2) ** 2)
    return 2 * r * math.asin(math.sqrt(a))


def descargar(bbox, destino_json):
    s, w, n, e = bbox
    consulta = (f'[out:json][timeout:180];'
                f'way["highway"~"^({TIPOS})$"]({s},{w},{n},{e});out geom;')
    datos = urllib.parse.urlencode({"data": consulta}).encode()
    for url in ENDPOINTS:
        try:
            print(f"Descargando de {url} ...")
            req = urllib.request.Request(
                url, data=datos, headers={"User-Agent": "UrbanOS-escuela/1.0"})
            with urllib.request.urlopen(req, timeout=240) as r:
                crudo = r.read()
            destino_json.parent.mkdir(parents=True, exist_ok=True)
            destino_json.write_bytes(crudo)
            return json.loads(crudo)
        except Exception as exc:  # probamos el siguiente servidor
            print(f"  fallo: {exc}")
            time.sleep(2)
    raise SystemExit("No se pudo descargar. Intenta de nuevo en unos minutos "
                     "o usa --desde-json con un archivo bajado a mano.")


def convertir(datos, carpeta):
    nodos = {}
    calles = []
    for via in datos.get("elements", []):
        if via.get("type") != "way" or "geometry" not in via:
            continue
        ids = via.get("nodes", [])
        geo = via["geometry"]
        if len(ids) != len(geo):
            continue
        oneway = str(via.get("tags", {}).get("oneway", "no")).lower()
        junction = str(via.get("tags", {}).get("junction", "")).lower()
        un_sentido = oneway in ("yes", "true", "1", "-1") or junction == "roundabout"
        invertir = oneway == "-1"
        for i, (nid, p) in enumerate(zip(ids, geo)):
            if p is None:
                continue
            nodos[nid] = (p["lat"], p["lon"])
        for i in range(len(ids) - 1):
            a, b = ids[i], ids[i + 1]
            if geo[i] is None or geo[i + 1] is None or a == b:
                continue
            d = haversine(geo[i]["lat"], geo[i]["lon"],
                          geo[i + 1]["lat"], geo[i + 1]["lon"])
            if invertir:
                a, b = b, a
            calles.append((a, b, round(d, 2), "true" if un_sentido else "false"))

    carpeta.mkdir(parents=True, exist_ok=True)
    with open(carpeta / "nodos.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "latitud", "longitud"])
        for nid, (lat, lon) in nodos.items():
            w.writerow([nid, lat, lon])
    with open(carpeta / "calles.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["origen_id", "destino_id", "distancia_metros", "es_un_sentido"])
        w.writerows(calles)
    return len(nodos), len(calles)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida", default="data/full/toluca")
    ap.add_argument("--crudo", default="data/raw/toluca.json")
    ap.add_argument("--desde-json", help="usar un JSON de Overpass ya descargado")
    ap.add_argument("--bbox", nargs=4, type=float, metavar=("S", "W", "N", "E"),
                    default=BBOX_TOLUCA)
    a = ap.parse_args()

    if a.desde_json:
        datos = json.loads(Path(a.desde_json).read_text(encoding="utf-8"))
    else:
        datos = descargar(tuple(a.bbox), Path(a.crudo))
    n, e = convertir(datos, Path(a.salida))
    print(f"Listo: {n} nodos y {e} calles en {a.salida}")


if __name__ == "__main__":
    main()
