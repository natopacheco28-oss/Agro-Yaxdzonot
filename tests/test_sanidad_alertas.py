"""Pruebas de sanidad y del motor de alertas configurable."""
from datetime import date, timedelta

from agroyaxdzonot.core import alertas, repos


def _hembra(db, arete):
    return repos.crear_animal(dict(arete=arete, especie_id=1, sexo="H"), db)


def test_eventos_y_proximas(db_tmp):
    h = _hembra(db_tmp, "S01")
    repos.crear_evento_sanidad(dict(
        animal_id=h, fecha=date.today().isoformat(), tipo="Vacuna",
        concepto="Trípice bovino", producto="Biovac", dosis="5 ml",
        via="Subcutánea", dias_retiro=21,
        fecha_proxima=(date.today() + timedelta(days=10)).isoformat()), db_tmp)
    prox = repos.eventos_sanidad(proximos=30, bd=db_tmp)
    assert len(prox) == 1 and prox[0]["concepto"] == "Trípice bovino"
    hist = repos.eventos_sanidad(animal_id=h, bd=db_tmp)
    assert hist[0]["dias_retiro"] == 21


def test_aplicacion_a_lote(db_tmp):
    ids = [_hembra(db_tmp, f"L{i}") for i in range(5)]
    n = repos.eventos_sanidad_lote(
        ids, dict(fecha=date.today().isoformat(), tipo="Desparasitación",
                  concepto="Ivermectina 1 %", producto="Ivomec"), db_tmp)
    assert n == 5
    for aid in ids:
        hist = repos.eventos_sanidad(animal_id=aid, bd=db_tmp)
        assert hist[0]["concepto"] == "Ivermectina 1 %"


def test_alerta_parto_proximo(db_tmp):
    h = _hembra(db_tmp, "AP1")
    t = repos.crear_animal(dict(arete="AT1", especie_id=1, sexo="M"), db_tmp)
    f = (date.today() - timedelta(days=270)).isoformat()
    m = repos.crear_monta(dict(hembra_id=h, semental_id=t, fecha_monta=f), db_tmp)
    repos.crear_diagnostico(dict(monta_id=m, fecha=date.today().isoformat(),
                                 resultado="Positiva"), db_tmp)
    lista = alertas.alertas(db_tmp)
    partos = [a for a in lista if a["tipo"] == "parto_proximo"]
    assert len(partos) == 1
    # faltan 13 días → nivel ámbar (umbral por defecto 30)
    assert partos[0]["nivel"] in ("ambar", "rojo")


def test_alerta_sanidad_vencida(db_tmp):
    h = _hembra(db_tmp, "AV1")
    vencida = (date.today() - timedelta(days=3)).isoformat()
    repos.crear_evento_sanidad(dict(
        animal_id=h, fecha=(date.today() - timedelta(days=184)).isoformat(),
        tipo="Vacuna", concepto="Anual",
        fecha_proxima=vencida), db_tmp)
    lista = alertas.alertas(db_tmp)
    san = [a for a in lista if a["tipo"] == "sanidad_proxima"]
    assert len(san) == 1 and san[0]["nivel"] == "rojo"


def test_alertas_configurables(db_tmp):
    h = _hembra(db_tmp, "AC1")
    repos.crear_evento_sanidad(dict(
        animal_id=h, fecha=date.today().isoformat(), tipo="Vacuna", concepto="X",
        fecha_proxima=(date.today() + timedelta(days=100)).isoformat()), db_tmp)
    assert alertas.alertas(db_tmp) == []
    # ampliar la anticipación a 120 días hace aparecer la alerta
    repos.actualizar_alerta("sanidad_proxima", True, 120, db_tmp)
    san = [a for a in alertas.alertas(db_tmp) if a["tipo"] == "sanidad_proxima"]
    assert len(san) == 1
    # desactivarla la oculta
    repos.actualizar_alerta("sanidad_proxima", False, 120, db_tmp)
    assert [a for a in alertas.alertas(db_tmp) if a["tipo"] == "sanidad_proxima"] == []


def test_alerta_diagnostico_pendiente(db_tmp):
    h = _hembra(db_tmp, "AD1")
    f = (date.today() - timedelta(days=50)).isoformat()
    repos.crear_monta(dict(hembra_id=h, semental_externo="Toro ajeno",
                           fecha_monta=f), db_tmp)
    pend = [a for a in alertas.alertas(db_tmp) if a["tipo"] == "diagnostico_pendiente"]
    assert len(pend) == 1
