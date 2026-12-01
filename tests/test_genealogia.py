"""Pruebas de genealogía: estructura del árbol, parentescos y consanguinidad exacta."""
import pytest

from agroyaxdzonot.core import genealogia, repos

#abuelos: S1,D1 (padres del padre) y S2,D2 (padres de la madre)

def _arbol_base(db):
    """Construye un árbol de 3 generaciones:
    S1×D1 → AB; S2×D2 → AM; AB×AM → X; además Y hijo de AM con otro padre S3."""
    ids = {}
    for clave, sexo in (("S1", "M"), ("D1", "H"), ("S2", "M"), ("D2", "H"), ("S3", "M")):
        ids[clave] = repos.crear_animal(dict(arete=clave, especie_id=1, sexo=sexo), db)
    ids["AB"] = repos.crear_animal(dict(arete="AB", especie_id=1, sexo="M",
                                        madre_id=ids["D1"], padre_id=ids["S1"]), db)
    ids["AM"] = repos.crear_animal(dict(arete="AM", especie_id=1, sexo="H",
                                        madre_id=ids["D2"], padre_id=ids["S2"]), db)
    ids["X"] = repos.crear_animal(dict(arete="X", especie_id=1, sexo="H",
                                       madre_id=ids["AM"], padre_id=ids["AB"]), db)
    ids["Y"] = repos.crear_animal(dict(arete="Y", especie_id=1, sexo="H",
                                       madre_id=ids["AM"], padre_id=ids["S3"]), db)
    return ids


def test_ancestros_y_descendientes(db_tmp):
    ids = _arbol_base(db_tmp)
    anc = {x["id"]: x["gen"] for x in genealogia.ancestros(ids["X"], None, db_tmp)}
    assert anc[ids["AM"]] == 1 and anc[ids["AB"]] == 1
    assert anc[ids["D1"]] == 2 and anc[ids["S1"]] == 2
    assert anc[ids["D2"]] == 2 and anc[ids["S2"]] == 2
    desc = {x["id"]: x["gen"] for x in genealogia.descendientes(ids["AM"], None, db_tmp)}
    assert desc[ids["X"]] == 1 and desc[ids["Y"]] == 1
    assert len(desc) == 2


def test_arbol_anidado_bisabuelos(db_tmp):
    ids = _arbol_base(db_tmp)
    # agregamos bisabuelos del lado paterno: S0,D0 padres de S1
    s0 = repos.crear_animal(dict(arete="S0", especie_id=1, sexo="M"), db_tmp)
    d0 = repos.crear_animal(dict(arete="D0", especie_id=1, sexo="H"), db_tmp)
    repos.actualizar_animal(ids["S1"], dict(especie_id=1, sexo="M", madre_id=d0,
                                            padre_id=s0), db_tmp)
    arbol = genealogia.arbol_ancestros(ids["X"], 4, db_tmp)
    abuelo_paterno = arbol["padre"]["padre"]  # S1
    assert abuelo_paterno["animal"]["id"] == ids["S1"]
    assert abuelo_paterno["madre"]["animal"]["id"] == d0  # bisabuela
    # profundidad ilimitada: subir desde el bisabuelo sigue funcionando
    anc = {x["id"]: x["gen"] for x in genealogia.ancestros(ids["X"], None, db_tmp)}
    assert anc[d0] == 3


def test_hermanos(db_tmp):
    ids = _arbol_base(db_tmp)
    herm = genealogia.hermanos(ids["X"], db_tmp)
    # X e Y comparten madre (AM) pero no padre → medios hermanos
    ids_medios = [f["id"] for f in herm["medios"]]
    assert ids["Y"] in ids_medios
    assert [f["id"] for f in herm["completos"]] == []
    # hermanos completos: dos hijos de AB×AM
    z = repos.crear_animal(dict(arete="Z", especie_id=1, sexo="M",
                                madre_id=ids["AM"], padre_id=ids["AB"]), db_tmp)
    herm2 = genealogia.hermanos(ids["X"], db_tmp)
    assert z in [f["id"] for f in herm2["completos"]]


def test_lineas(db_tmp):
    ids = _arbol_base(db_tmp)
    pat = [x["id"] for x in genealogia.linea_paterna(ids["X"], None, db_tmp)]
    assert pat[0] == ids["AB"] and ids["S1"] in pat
    mat = [x["id"] for x in genealogia.linea_materna(ids["X"], None, db_tmp)]
    assert mat[0] == ids["AM"] and ids["D2"] in mat


def test_consanguinidad_cero(db_tmp):
    ids = _arbol_base(db_tmp)
    # X no tiene ancestros comunes por ambas líneas → F = 0
    f = genealogia.consanguinidad(ids["X"], db_tmp)
    assert f == 0.0


def test_consanguinidad_medios_hermanos(db_tmp):
    # Cruzar medio hermano con media hermana → F = 0.125
    s = repos.crear_animal(dict(arete="TORO", especie_id=1, sexo="M"), db_tmp)
    m1 = repos.crear_animal(dict(arete="M1", especie_id=1, sexo="H"), db_tmp)
    m2 = repos.crear_animal(dict(arete="M2", especie_id=1, sexo="H"), db_tmp)
    h1 = repos.crear_animal(dict(arete="MH1", especie_id=1, sexo="H",
                                 madre_id=m1, padre_id=s), db_tmp)
    h2 = repos.crear_animal(dict(arete="MH2", especie_id=1, sexo="H",
                                 madre_id=m2, padre_id=s), db_tmp)
    r = genealogia.evaluar_cruzamiento(h1, h2, db_tmp)
    assert abs(r["F"] - 0.125) < 1e-9
    assert r["nivel"] == "alto"  # 12.5% > umbral 3.125%
    assert len(r["comunes"]) >= 1


def test_consanguinidad_hermanos_completos(db_tmp):
    s = repos.crear_animal(dict(arete="T2", especie_id=1, sexo="M"), db_tmp)
    d2 = repos.crear_animal(dict(arete="D2c", especie_id=1, sexo="H"), db_tmp)
    h1 = repos.crear_animal(dict(arete="HC1", especie_id=1, sexo="H",
                                 madre_id=d2, padre_id=s), db_tmp)
    h2 = repos.crear_animal(dict(arete="HC2", especie_id=1, sexo="M",
                                 madre_id=d2, padre_id=s), db_tmp)
    r = genealogia.evaluar_cruzamiento(h1, h2, db_tmp)
    assert abs(r["F"] - 0.25) < 1e-9  # hermanos completos → 25 %


def test_parentesco_descripcion(db_tmp):
    ids = _arbol_base(db_tmp)
    # X e Y son medios hermanos por la madre
    r = genealogia.parentesco(ids["X"], ids["Y"], db_tmp)
    assert "medio hermano" in r["texto"]
    # S2 es abuelo materno de X
    r2 = genealogia.parentesco(ids["X"], ids["S2"], db_tmp)
    assert "abuelo" in r2["texto"]
    # sin parentesco: S3 y D1
    r3 = genealogia.parentesco(ids["S3"], ids["D1"], db_tmp)
    assert "Sin parentesco" in r3["texto"]


def test_validacion_ciclo(db_tmp):
    ids = _arbol_base(db_tmp)
    # X no puede ser madre de AM (AM es ancestro de X): generaría un ciclo
    with pytest.raises(ValueError):
        genealogia.validar_asignacion_padres(ids["AM"], ids["X"], None, db_tmp)
    # actualizar un animal asignándose a sí mismo como madre también falla
    with pytest.raises(ValueError):
        repos.actualizar_animal(ids["X"], dict(especie_id=1, sexo="H",
                                               madre_id=ids["X"]), db_tmp)
