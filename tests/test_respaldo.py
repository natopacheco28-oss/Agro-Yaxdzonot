"""Pruebas de respaldo y restauración completa (ZIP local)."""
import zipfile

import pytest

from agroyaxdzonot.core import repos, respaldo


def _rancho(db):
    aid = repos.crear_animal(dict(arete="RB01", nombre="Con datos", especie_id=1,
                                  sexo="H"), db)
    repos.crear_peso(aid, "2026-01-01", 380, bd=db)
    repos.crear_evento_sanidad(dict(animal_id=aid, fecha="2026-01-05", tipo="Vacuna",
                                    concepto="Prueba"), db)
    return aid


def test_respaldo_y_restauracion(db_tmp, tmp_path, monkeypatch):
    aid = _rancho(db_tmp)
    # multimedia local
    origen = tmp_path / "doc.pdf"
    origen.write_bytes(b"%PDF-fake")
    repos.agregar_multimedia(aid, str(origen), "Certificado", "Guía", bd=db_tmp)

    ruta_zip = tmp_path / "respaldos" / "respaldo.zip"
    respaldo.crear_respaldo(str(ruta_zip), db_tmp)
    with zipfile.ZipFile(ruta_zip) as z:
        nombres = z.namelist()
        assert "ganadero.sqlite3" in nombres
        assert "manifiesto.json" in nombres
        assert any(n.startswith("media/") for n in nombres)

    # restaurar en una carpeta distinta (simula otra computadora)
    destino = tmp_path / "restaurado"
    db_tmp.cerrar()
    ruta_bd = respaldo.restaurar(str(ruta_zip), destino)
    assert ruta_bd.exists()

    from agroyaxdzonot.db import abrir
    base2 = abrir(ruta_bd)
    a = repos.obtener_animal(aid, base2)
    assert a["arete"] == "RB01"
    assert len(repos.pesos(animal_id=aid, bd=base2)) == 1
    media = repos.multimedia_de(aid, base2)
    assert len(media) == 1
    assert repos.ruta_archivo(media[0]["archivo"]).exists()
    base2.cerrar()


def test_respaldo_invalido(db_tmp, tmp_path):
    ruta = tmp_path / "vacio.zip"
    import zipfile
    with zipfile.ZipFile(ruta, "w") as z:
        z.writestr("otra_cosa.txt", "hola")
    db_tmp.cerrar()
    try:
        with pytest.raises(ValueError):
            respaldo.restaurar(str(ruta), tmp_path / "x")
    finally:
        from agroyaxdzonot.db import abrir
        abrir(tmp_path / "datos" / "prueba.sqlite3")
