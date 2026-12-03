from pathlib import Path
import loaders

RAIZ = Path(__file__).resolve().parent.parent
MUESTRA = RAIZ / "data" / "sample"


def crear_dataset_sucio(carpeta):
    (carpeta / "nodos.csv").write_text(
        "id,latitud,longitud\n1,19.40,-99.10\n2,19.41,-99.11\n3,19.42,-99.12\n"
        "4,19.43,-99.13\n5,19.44,-99.14\n1,19.40,-99.10\n", encoding="utf-8")
    (carpeta / "calles.csv").write_text(
        "origen_id,destino_id,distancia_metros,es_un_sentido\n"
        "1,2,100,false\n"     # válida, doble sentido
        "2,1,80,false\n"      # duplicada (misma calle, más corta)
        "2,3,-5,false\n"      # distancia negativa
        "3,4,,false\n"        # sin distancia
        "3,3,10,false\n"      # bucle
        "3,99,10,false\n"     # nodo inexistente
        "2,3,50,true\n",      # válida, un solo sentido
        encoding="utf-8")
    (carpeta / "traffic_logs.txt").write_text("VRVRBA\n", encoding="utf-8")


def test_limpieza_reporta_cada_problema(tmp_path):
    crear_dataset_sucio(tmp_path)
    d = loaders.load_dataset(tmp_path)
    assert d["report"] == dict(leidas=7, sin_distancia=1, negativas=1, bucles=1,
                               nodo_inexistente=1, duplicadas=1, nodos_huerfanos=2)
    assert len(d["edges"]) == 2
    assert 4 not in d["nodes"] and 5 not in d["nodes"]


def test_duplicada_conserva_la_mas_corta(tmp_path):
    crear_dataset_sucio(tmp_path)
    d = loaders.load_dataset(tmp_path)
    assert (2, 80.0) in d["adj"][1]


def test_sentido_de_las_calles(tmp_path):
    crear_dataset_sucio(tmp_path)
    adj = loaders.load_dataset(tmp_path)["adj"]
    assert (3, 50.0) in adj[2]       # true = un solo sentido: 2 -> 3
    assert adj[3] == []              # no se puede volver
    assert (1, 80.0) in adj[2]       # false = doble sentido


def test_export_calles_motor_compatible_con_grafo(tmp_path):
    from grafo import leer_calles, lista_adyacencia
    crear_dataset_sucio(tmp_path)
    d = loaders.load_dataset(tmp_path)
    ruta = tmp_path / "calles_motor.csv"
    loaders.export_calles_motor(d["edges"], ruta)
    g = lista_adyacencia(leer_calles(ruta))
    assert ("3", 50.0) in g["2"] and g["3"] == []
    assert ("1", 80.0) in g["2"]


def test_export_dag_no_tiene_ciclos(tmp_path):
    from grafo import leer_calles, lista_adyacencia
    from dag import orden_topologico
    d = loaders.load_dataset(MUESTRA)
    ruta = tmp_path / "dag.csv"
    loaders.export_dag(d["nodes"], d["edges"], ruta)
    assert len(orden_topologico(lista_adyacencia(leer_calles(ruta)))) > 0


def test_muestra_carga_completa():
    d = loaders.load_dataset(MUESTRA)
    assert len(d["nodes"]) == 15 and len(d["edges"]) == 22
    assert len(d["streets"]) == 5
    assert set(d["traffic"]) <= set("VRBA")
    nombres, pesos, valores = d["items"]
    assert len(nombres) == len(pesos) == len(valores) == 10
    assert all(isinstance(p, int) and p > 0 for p in pesos)
    ids, m = d["tsp"]
    assert len(m) == len(ids) == 12
    assert all(m[i][i] == 0 for i in range(len(ids)))
    assert all(abs(m[i][j] - m[j][i]) < 1e-9
               for i in range(len(ids)) for j in range(len(ids)))


def test_json_y_carpeta_dan_lo_mismo():
    a = loaders.load_dataset(MUESTRA)
    b = loaders.load_dataset(RAIZ / "data" / "sample_data.json")
    assert a["edges"] == b["edges"]
    assert a["streets"] == b["streets"] and a["traffic"] == b["traffic"]


def test_muestra_alimenta_a_los_modulos():
    from core2.mochila import mochila
    from core2.trie import Trie
    from dijkstra import dijkstra
    d = loaders.load_dataset(MUESTRA)
    assert mochila(50, list(zip(*d["items"])))["peso_total"] <= 50
    t = Trie()
    for s in d["streets"]:
        t.insertar(s)
    assert t.autocompletar("zar")[0][0].startswith("Zar")
    nodo = next(iter(d["adj"]))
    assert dijkstra(d["adj"], nodo, nodo) == ([nodo], 0)