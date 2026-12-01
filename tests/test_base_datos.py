"""Pruebas del esquema, semillas y CRUD de animales."""
import pytest

from agroyaxdzonot.core import repos


def test_semillas(db_tmp):
    especies = {e["nombre"]: e["dias_gestacion"] for e in repos.especies(db_tmp)}
    assert especies["Bovino"] == 283
    assert especies["Porcino"] == 114
    claves = {a["clave"] for a in repos.alertas_config(db_tmp)}
    assert {"parto_proximo", "sanidad_proxima", "diagnostico_pendiente"} <= claves
    assert repos.obtener_config("umbral_consanguinidad", "", db_tmp) == "0.03125"


def test_alta_y_busqueda(db_tmp):
    aid = repos.crear_animal(dict(arete="SIN001", nombre="Estrella", especie_id=1,
                                  sexo="H", fecha_nacimiento="2022-03-15"), db_tmp)
    a = repos.obtener_animal(aid, db_tmp)
    assert a["arete"] == "SIN001"
    assert a["especie_nombre"] == "Bovino"
    assert a["estado"] == "Activo"
    hallados = repos.buscar_animales("estrella", db_tmp)
    assert any(x["id"] == aid for x in hallados)
    hallados2 = repos.buscar_animales("SIN001", db_tmp)
    assert len(hallados2) == 1


def test_arete_unico(db_tmp):
    repos.crear_animal(dict(arete="SIN100", especie_id=1, sexo="H"), db_tmp)
    with pytest.raises(Exception):
        repos.crear_animal(dict(arete="SIN100", especie_id=1, sexo="H"), db_tmp)


def test_validacion_padres(db_tmp):
    madre = repos.crear_animal(dict(arete="M01", especie_id=1, sexo="H"), db_tmp)
    toro = repos.crear_animal(dict(arete="P01", especie_id=1, sexo="M"), db_tmp)
    # madre no puede ser macho
    with pytest.raises(ValueError):
        repos.crear_animal(dict(arete="X", especie_id=1, sexo="H",
                                madre_id=toro), db_tmp)
    ok = repos.crear_animal(dict(arete="H01", nombre="Cria", especie_id=1, sexo="H",
                                 madre_id=madre, padre_id=toro), db_tmp)
    assert repos.obtener_animal(ok, db_tmp)["madre_arete"] == "M01"


def test_cambio_estado_genera_movimiento(db_tmp):
    aid = repos.crear_animal(dict(arete="V01", especie_id=1, sexo="H"), db_tmp)
    repos.cambiar_estado(aid, "Vendido", "2026-01-15", "Venta en subasta",
                         precio=25000.0, contraparte="Comprador SA",
                         peso=420.0, bd=db_tmp)
    a = repos.obtener_animal(aid, db_tmp)
    assert a["estado"] == "Vendido"
    movs = repos.movimientos(animal_id=aid, bd=db_tmp)
    assert movs[0]["tipo"] == "Venta" and movs[0]["precio"] == 25000.0
    ventas = repos.ventas_del_ano(db_tmp)
    assert ventas["cabezas"] >= 1


def test_no_eliminar_con_dependientes(db_tmp):
    madre = repos.crear_animal(dict(arete="MD1", especie_id=1, sexo="H"), db_tmp)
    repos.crear_animal(dict(arete="HD1", especie_id=1, sexo="H",
                            madre_id=madre), db_tmp)
    with pytest.raises(ValueError):
        repos.eliminar_animal(madre, db_tmp)
    # uno sin dependencias sí se elimina
    libre = repos.crear_animal(dict(arete="LB1", especie_id=1, sexo="M"), db_tmp)
    repos.eliminar_animal(libre, db_tmp)
    assert repos.obtener_animal(libre, db_tmp) is None


def test_potreros_lotes_traslado(db_tmp):
    pid = repos.crear_potrero(dict(nombre="Potrero Norte"), db_tmp)
    pid2 = repos.crear_potrero(dict(nombre="Potrero Sur"), db_tmp)
    lid = repos.crear_lote(dict(nombre="Vacas flacas"), db_tmp)
    aid = repos.crear_animal(dict(arete="T01", especie_id=1, sexo="H",
                                  potrero_id=pid), db_tmp)
    n = repos.trasladar_animales([aid], "2026-02-01", potrero_destino_id=pid2,
                                 lote_destino_id=lid, notas="Rotación", bd=db_tmp)
    assert n == 1
    a = repos.obtener_animal(aid, db_tmp)
    assert a["potrero_nombre"] == "Potrero Sur"
    assert a["lote_nombre"] == "Vacas flacas"
    movs = repos.movimientos(animal_id=aid, tipo="Traslado", bd=db_tmp)
    assert len(movs) == 1


def test_multimedia_local(db_tmp, tmp_path):
    aid = repos.crear_animal(dict(arete="MM1", especie_id=1, sexo="H"), db_tmp)
    origen = tmp_path / "foto_vaca.jpg"
    origen.write_bytes(b"\x89PNG-fake")
    mid = repos.agregar_multimedia(aid, str(origen), "Fotografía", "Perfil", bd=db_tmp)
    items = repos.multimedia_de(aid, db_tmp)
    assert len(items) == 1
    assert items[0]["archivo"].startswith("media/a")
    # la foto pasa a ser la del animal
    assert repos.obtener_animal(aid, db_tmp)["foto"] == items[0]["archivo"]
    repos.eliminar_multimedia(mid, db_tmp)
    assert repos.multimedia_de(aid, db_tmp) == []


def test_kpis(db_tmp):
    repos.crear_animal(dict(arete="K1", especie_id=1, sexo="H"), db_tmp)
    repos.crear_animal(dict(arete="K2", especie_id=1, sexo="M"), db_tmp)
    k = repos.kpis_panel(db_tmp)
    assert k["total"] == 2 and k["hembras"] == 1 and k["machos"] == 1
