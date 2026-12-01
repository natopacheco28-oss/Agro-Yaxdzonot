"""Pruebas del ciclo reproductivo: fechas probables, gestaciones, partos,
resúmenes por vaca y por semental, y GPD."""
from datetime import date, timedelta

from agroyaxdzonot.core import repos, reproduccion


def _hembra(db, arete="H01"):
    return repos.crear_animal(dict(arete=arete, nombre=arete, especie_id=1, sexo="H"), db)


def _toro(db, arete="T01"):
    return repos.crear_animal(dict(arete=arete, especie_id=1, sexo="M"), db)


def test_fecha_probable_parto(db_tmp):
    hace = (date.today() - timedelta(days=10)).isoformat()
    probable = reproduccion.fecha_probable_parto(hace, 1, db_tmp)
    esperada = (date.today() - timedelta(days=10) + timedelta(days=283)).isoformat()
    assert probable == esperada
    caprina = reproduccion.fecha_probable_parto("2026-01-01", 2, db_tmp)
    assert caprina == "2026-05-31"  # caprino: 150 días después del 1 de enero


def test_ciclo_completo(db_tmp):
    h = _hembra(db_tmp, "HC1")
    t = _toro(db_tmp, "TC1")
    hoy = date.today()
    f_monta = (hoy - timedelta(days=50)).isoformat()
    m = repos.crear_monta(dict(hembra_id=h, semental_id=t, fecha_monta=f_monta,
                               tipo="Monta natural"), db_tmp)
    est = reproduccion.estado_hembra(h, db_tmp)
    assert est["estado"] == "Pendiente de diagnóstico"
    repos.crear_diagnostico(dict(monta_id=m, fecha=hoy.isoformat(),
                                 resultado="Positiva", metodo="Palpación rectal"), db_tmp)
    est = reproduccion.estado_hembra(h, db_tmp)
    assert est["estado"] == "Gestante"
    assert est["dias_gestacion"] == 50
    assert est["dias_para_parto"] == 233
    gest = reproduccion.gestaciones_activas(db_tmp)
    assert len(gest) == 1 and gest[0]["hembra_id"] == h
    proximos = reproduccion.proximos_partos(300, db_tmp)
    assert any(g["hembra_id"] == h for g in proximos)
    # diagnóstico negativo vacía la hembra
    repos.crear_diagnostico(dict(monta_id=m, fecha=hoy.isoformat(),
                                 resultado="Negativa"), db_tmp)
    assert reproduccion.estado_hembra(h, db_tmp)["estado"] == "Vacía"
    assert reproduccion.gestaciones_activas(db_tmp) == []


def test_parto_cierra_ciclo_y_registra_cria(db_tmp):
    h = _hembra(db_tmp, "HP1")
    t = _toro(db_tmp, "TP1")
    f = (date.today() - timedelta(days=300)).isoformat()
    m = repos.crear_monta(dict(hembra_id=h, semental_id=t, fecha_monta=f), db_tmp)
    repos.crear_diagnostico(dict(monta_id=m, fecha=(date.today() - timedelta(days=260)).isoformat(),
                                 resultado="Positiva"), db_tmp)
    repos.crear_parto(dict(hembra_id=h, monta_id=m, fecha_parto=date.today().isoformat(),
                           tipo_parto="Normal"),
                      [dict(arete="CRIA01", nombre="Sol", sexo="H", peso_nacimiento=33.5,
                            estado="Viva", registrar=True)], db_tmp)
    est = reproduccion.estado_hembra(h, db_tmp)
    assert est["estado"] == "Parida"
    assert len(reproduccion.gestaciones_activas(db_tmp)) == 0
    resumen = reproduccion.resumen_vaca(h, db_tmp)
    assert resumen["n_partos"] == 1
    assert resumen["crias_vivas"] == 1
    assert abs(resumen["peso_nacimiento_promedio"] - 33.5) < 1e-9
    # la cría quedó en el inventario con madre y padre correctos
    cria = repos.buscar_animales("CRIA01", db_tmp)[0]
    assert cria["madre_arete"] == "HP1" and cria["padre_arete"] == "TP1"
    assert cria["origen"] == "Nacido en rancho"


def test_intervalo_entre_partos(db_tmp):
    h = _hembra(db_tmp, "HI1")
    repos.crear_parto(dict(hembra_id=h, fecha_parto="2024-03-01"), [], db_tmp)
    repos.crear_parto(dict(hembra_id=h, fecha_parto="2025-03-01"), [], db_tmp)
    repos.crear_parto(dict(hembra_id=h, fecha_parto="2026-03-01"), [], db_tmp)
    r = reproduccion.resumen_vaca(h, db_tmp)
    assert r["n_partos"] == 3
    assert abs(r["intervalo_promedio"] - 365.0) < 2.0
    # la tabla cronológica está en orden
    fechas = [p["fecha_parto"] for p in r["partos"]]
    assert fechas == sorted(fechas)


def test_resumen_sementales(db_tmp):
    t = _toro(db_tmp, "TS1")
    h1 = _hembra(db_tmp, "SH1")
    h2 = _hembra(db_tmp, "SH2")
    repos.crear_monta(dict(hembra_id=h1, semental_id=t, fecha_monta="2025-05-01"), db_tmp)
    repos.crear_monta(dict(hembra_id=h2, semental_id=t, fecha_monta="2025-06-01"), db_tmp)
    repos.crear_parto(dict(hembra_id=h1, semental_id=t, fecha_parto="2026-02-10"),
                      [dict(arete="DS1", sexo="M", peso_nacimiento=35, estado="Viva",
                            registrar=False)], db_tmp)
    repos.crear_parto(dict(hembra_id=h2, semental_id=t, fecha_parto="2026-03-10"),
                      [dict(arete="DS2", sexo="H", estado="Muerta", registrar=False)], db_tmp)
    sementales = {s["arete"]: s for s in reproduccion.resumen_sementales(db_tmp)}
    s = sementales["TS1"]
    assert s["servicios"] == 2 and s["hembras_atendidas"] == 2
    assert s["crias_vivas"] == 1 and s["crias_muertas"] == 1


def test_cruzamientos(db_tmp):
    h = _hembra(db_tmp, "CX1")
    repos.actualizar_animal(h, dict(especie_id=1, sexo="H", raza="Brahman"), db_tmp)
    t = repos.crear_animal(dict(arete="TX1", especie_id=1, sexo="M", raza="Suizo"), db_tmp)
    repos.crear_monta(dict(hembra_id=h, semental_id=t, fecha_monta="2025-05-01"), db_tmp)
    cruzas = reproduccion.cruzamientos(db_tmp)
    assert any(c["raza_madre"] == "Brahman" and c["raza_semental"] == "Suizo"
               and c["montas"] == 1 for c in cruzas)


def test_gpd(db_tmp):
    h = _hembra(db_tmp, "GP1")
    repos.crear_peso(h, "2026-01-01", 300.0, bd=db_tmp)
    repos.crear_peso(h, "2026-01-31", 330.0, bd=db_tmp)  # 30 kg en 30 días → 1.0 kg/día
    repos.crear_peso(h, "2026-02-28", 352.4, bd=db_tmp)  # 22.4 kg en 28 días → 0.8 kg/día
    g = reproduccion.gpd_animal(h, db_tmp)
    assert g["n_pesos"] == 3
    assert abs(g["promedio"] - 0.9) < 1e-6
    assert abs(g["ultimo"]["gpd"] - 0.8) < 1e-6
    assert abs(g["ganancia_total"] - 52.4) < 1e-6
    assert reproduccion.gpd_entre(300, 330, 0) is None  # división por cero


def test_diagnosticos_pendientes(db_tmp):
    h = _hembra(db_tmp, "PD1")
    f = (date.today() - timedelta(days=60)).isoformat()
    repos.crear_monta(dict(hembra_id=h, semental_externo="Toro vecino",
                           fecha_monta=f), db_tmp)
    pend = reproduccion.diagnosticos_pendientes(db_tmp)
    assert any(m["hembra_id"] == h for m in pend)
    # un servicio reciente no debe alertar todavía
    h2 = _hembra(db_tmp, "PD2")
    repos.crear_monta(dict(hembra_id=h2, semental_externo="Toro vecino",
                           fecha_monta=date.today().isoformat()), db_tmp)
    pend2 = reproduccion.diagnosticos_pendientes(db_tmp)
    assert not any(m["hembra_id"] == h2 for m in pend2)
