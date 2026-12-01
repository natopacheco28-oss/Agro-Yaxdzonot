"""Pruebas de reportes PDF generados localmente con Qt."""
from agroyaxdzonot.core import repos, reportes, reproduccion


def _rancho(db):
    madre = repos.crear_animal(dict(arete="RP01", nombre="Bella", especie_id=1,
                                    sexo="H", raza="Nelore",
                                    fecha_nacimiento="2020-06-15"), db)
    toro = repos.crear_animal(dict(arete="RPT1", nombre="Duke", especie_id=1,
                                   sexo="M", raza="Angus"), db)
    m = repos.crear_monta(dict(hembra_id=madre, semental_id=toro,
                               fecha_monta="2025-05-01"), db)
    repos.crear_diagnostico(dict(monta_id=m, fecha="2025-06-15", resultado="Positiva"), db)
    repos.crear_parto(dict(hembra_id=madre, monta_id=m, fecha_parto="2026-02-10"),
                      [dict(arete="RPC1", sexo="H", peso_nacimiento=32,
                            estado="Viva", registrar=True)], db)
    repos.crear_peso(madre, "2026-01-01", 410, bd=db)
    repos.crear_peso(madre, "2026-03-01", 428, bd=db)
    repos.crear_evento_sanidad(dict(animal_id=madre, fecha="2026-01-05",
                                    tipo="Vacuna", concepto="Trípice",
                                    fecha_proxima="2027-01-05"), db)
    return madre


def test_ficha_pdf(db_tmp, tmp_path, qapp):
    aid = _rancho(db_tmp)
    ruta = tmp_path / "ficha.pdf"
    reportes.ficha_pdf(aid, str(ruta), db_tmp)
    assert ruta.exists() and ruta.stat().st_size > 100
    assert ruta.read_bytes()[:4] == b"%PDF"


def test_inventario_pdf(db_tmp, tmp_path, qapp):
    _rancho(db_tmp)
    ruta = tmp_path / "inventario.pdf"
    reportes.inventario_pdf(str(ruta), {"estado": "Activo"}, db_tmp)
    assert ruta.exists() and ruta.read_bytes()[:4] == b"%PDF"


def test_reproductivo_pdf(db_tmp, tmp_path, qapp):
    _rancho(db_tmp)
    ruta = tmp_path / "reproductivo.pdf"
    reportes.reproductivo_pdf(str(ruta), db_tmp)
    assert ruta.exists() and ruta.read_bytes()[:4] == b"%PDF"
