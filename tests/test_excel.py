"""Pruebas de exportación, plantilla e importación Excel (openpyxl)."""
from datetime import date, timedelta

from agroyaxdzonot.core import excel_io, repos, reproduccion


def _rancho(db):
    madre = repos.crear_animal(dict(arete="EXM01", nombre="Estrella", especie_id=1,
                                    sexo="H", raza="Brahman",
                                    fecha_nacimiento="2021-04-10"), db)
    toro = repos.crear_animal(dict(arete="EXT01", nombre="Rex", especie_id=1,
                                   sexo="M", raza="Suizo"), db)
    return madre, toro


def test_exportaciones(db_tmp, tmp_path):
    madre, toro = _rancho(db_tmp)
    repos.crear_peso(madre, "2026-01-01", 400, bd=db_tmp)
    repos.crear_peso(madre, "2026-03-01", 430, bd=db_tmp)
    repos.crear_evento_sanidad(dict(animal_id=madre, fecha="2026-01-05", tipo="Vacuna",
                                    concepto="Trípice", fecha_proxima="2027-01-05"), db_tmp)
    r1 = excel_io.exportar_animales(str(tmp_path / "animales.xlsx"), db_tmp)
    r2 = excel_io.exportar_reproduccion(str(tmp_path / "repro.xlsx"), db_tmp)
    r3 = excel_io.exportar_sanidad(str(tmp_path / "sanidad.xlsx"), db_tmp)
    r4 = excel_io.exportar_pesos(str(tmp_path / "pesos.xlsx"), db_tmp)
    for r in (r1, r2, r3, r4):
        assert r.exists() and r.stat().st_size > 0
    # el libro de pesos contiene GPD calculado
    from openpyxl import load_workbook
    wb = load_workbook(r4)
    ws = wb["Pesos"]
    filas = list(ws.iter_rows(min_row=2, values_only=True))
    assert len(filas) == 2
    assert filas[1][5] is not None  # GPD de la segunda fila


def test_importacion_idempotente(db_tmp, tmp_path):
    plantilla = excel_io.plantilla_importacion(str(tmp_path / "plantilla.xlsx"))
    assert plantilla.exists()
    # primera importación: inserta 1 animal + ejemplo de peso/sanidad/monta/parto
    inf1 = excel_io.importar_excel(str(plantilla), db_tmp)
    assert inf1["insertados"] >= 4
    assert inf1["errores"] == []
    # segunda importación: actualiza en lugar de duplicar
    inf2 = excel_io.importar_excel(str(plantilla), db_tmp)
    animales = repos.buscar_animales("SIN001", db_tmp)
    assert len(animales) == 1
    assert inf2["actualizados"] >= 1
    # verificaciones del contenido importado
    a = animales[0]
    assert a["nombre"] == "Estrella" and a["raza"] == "Brahman"
    assert repos.buscar_animales("SIN010", db_tmp)  # madre creada
    assert repos.buscar_animales("SIN020", db_tmp)  # padre creado
    pesos = repos.pesos(animal_id=a["id"], bd=db_tmp)
    assert any(abs(w["peso_kg"] - 385) < 1e-6 for w in pesos)
    san = repos.eventos_sanidad(animal_id=a["id"], bd=db_tmp)
    assert any(s["concepto"] == "Trípice" for s in san)


def test_importacion_con_errores(db_tmp, tmp_path):
    from openpyxl import Workbook
    ruta = tmp_path / "malos.xlsx"
    wb = Workbook()
    ws = wb.active
    ws.title = "Animales"
    ws.append(["arete", "nombre", "especie", "raza", "sexo", "fecha_nacimiento"])
    ws.append(["X01", "Ok", "Bovino", "", "H", "2022-01-01"])
    ws.append(["X02", "Especie inexistente", "Dragón", "", "H", "2022-01-01"])
    ws.append(["X03", "Sexo mal", "Bovino", "", "Z", "2022-01-01"])
    wb.save(ruta)
    inf = excel_io.importar_excel(str(ruta), db_tmp)
    assert inf["insertados"] == 1
    assert len(inf["errores"]) == 2
