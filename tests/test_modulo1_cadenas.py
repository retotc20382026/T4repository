import random
import re
from pathlib import Path
from core2.trie import Trie
from core2.strings_algos import kmp_buscar, tabla_fallo

RAIZ = Path(__file__).resolve().parent.parent


def trie_ejemplo():
    t = Trie(k_precalculado=2)
    for nombre, f in [("Zaragoza", 5), ("Zapata", 3), ("Zaragoza Norte", 1),
                      ("Reforma", 9), ("Álvaro Obregón", 4)]:
        t.insertar(nombre, f)
    return t


def test_trie_ordena_por_frecuencia():
    assert trie_ejemplo().autocompletar("Zar", k=2) == [("Zaragoza", 5), ("Zaragoza Norte", 1)]


def test_trie_k_mayor_al_precalculado():
    assert trie_ejemplo().autocompletar("za", k=3) == [
        ("Zaragoza", 5), ("Zapata", 3), ("Zaragoza Norte", 1)]


def test_trie_ignora_acentos_y_mayusculas():
    assert trie_ejemplo().autocompletar("ALVARO") == [("Álvaro Obregón", 4)]


def test_trie_prefijo_inexistente():
    assert trie_ejemplo().autocompletar("xyz") == []


def test_trie_prefijo_vacio_da_los_mas_frecuentes():
    assert trie_ejemplo().autocompletar("", k=1) == [("Reforma", 9)]


def test_trie_reinsertar_acumula_frecuencia():
    t = trie_ejemplo()
    t.insertar("Reforma", 2)
    assert t.autocompletar("ref") == [("Reforma", 11)]
    assert t.n_palabras == 5


def test_tabla_fallo():
    assert tabla_fallo("ABABC") == [0, 0, 1, 2, 0]


def test_kmp_ejemplo_del_reto():
    assert kmp_buscar("RRVARRRVAR", "RRVAR") == [0, 5]


def test_kmp_coincidencias_traslapadas():
    assert kmp_buscar("AAAA", "AA") == [0, 1, 2]


def test_kmp_sin_coincidencias():
    assert kmp_buscar("VVVV", "RR") == []


def test_kmp_patron_vacio():
    import pytest
    with pytest.raises(ValueError):
        kmp_buscar("ABC", "")


def test_kmp_vs_busqueda_ingenua():
    rng = random.Random(5)
    for _ in range(200):
        texto = "".join(rng.choice("VRBA") for _ in range(rng.randint(0, 60)))
        patron = "".join(rng.choice("VRBA") for _ in range(rng.randint(1, 4)))
        esperado = [m.start() for m in re.finditer(f"(?={patron})", texto)]
        assert kmp_buscar(texto, patron) == esperado


def test_kmp_en_muestra_real():
    ruta = RAIZ / "data" / "sample" / "traffic_logs.txt"
    texto = ruta.read_text(encoding="utf-8").replace("\n", "").replace("\r", "")
    assert set(texto) <= set("VRBA")           # QA del alfabeto del dataset
    esperado = [m.start() for m in re.finditer("(?=RRVAR)", texto)]
    assert kmp_buscar(texto, "RRVAR") == esperado