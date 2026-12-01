"""Motor de alertas unificado y configurable.

Genera la lista de avisos del rancho (panel de inicio y calendario):
- Partos próximos (gestaciones activas con fecha probable dentro del umbral).
- Aplicaciones sanitarias próximas o vencidas.
- Diagnósticos de gestación pendientes (montas sin palpación a tiempo).

Cada tipo se puede activar/desactivar y configurar su anticipación en días
(tabla `alertas_config`, editable desde Ajustes).
"""
from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import List, Optional

from agroyaxdzonot.db import bd as bd_activa, BaseDatos
from agroyaxdzonot.core import repos, reproduccion

NIVEL_ROJO = "rojo"
NIVEL_AMBAR = "ambar"
NIVEL_VERDE = "verde"


def _db(bd: Optional[BaseDatos]) -> BaseDatos:
    return bd if bd is not None else bd_activa()


def _f(valor: str) -> date:
    return datetime.strptime(str(valor)[:10], "%Y-%m-%d").date()


def alertas(bd: Optional[BaseDatos] = None) -> List[dict]:
    d = _db(bd)
    salida: List[dict] = []
    hoyd = date.today()

    # 1) Partos próximos
    cfg = repos.config_alerta("parto_proximo", d)
    if cfg["activa"]:
        for g in reproduccion.gestaciones_activas(d):
            dias = g["dias_para_parto"]
            if dias is None or dias > cfg["dias_anticipacion"]:
                continue
            nivel = NIVEL_ROJO if dias <= 7 else NIVEL_AMBAR
            salida.append(dict(
                tipo="parto_proximo",
                fecha=g["fecha_probable"],
                nivel=nivel,
                titulo=f"Parto probable de {g['arete'] or g['hembra_nombre'] or 'ID ' + str(g['hembra_id'])}",
                detalle=(f"Hoy: {g['dias_gestacion']} días de gestación · "
                         f"fecha estimada: {repos.fTexto(g['fecha_probable'])} "
                         f"({dias} días) · Semental: {g['semental'] or '—'}"),
                animal_id=g["hembra_id"]))

    # 2) Aplicaciones sanitarias próximas o vencidas
    cfg = repos.config_alerta("sanidad_proxima", d)
    if cfg["activa"]:
        for ev in repos.eventos_sanidad(proximos=cfg["dias_anticipacion"], bd=d):
            fp = ev["fecha_proxima"]
            if not fp:
                continue
            dias = (_f(fp) - hoyd).days
            nivel = NIVEL_ROJO if dias < 0 else (NIVEL_AMBAR if dias <= 7 else NIVEL_VERDE)
            titulo = (f"{ev['tipo']}: {ev['concepto']} vencido" if dias < 0
                      else f"{ev['tipo']}: {ev['concepto']} próximo")
            salida.append(dict(
                tipo="sanidad_proxima",
                fecha=fp,
                nivel=nivel,
                titulo=f"{titulo} — {ev['arete'] or ev['nombre'] or 'ID ' + str(ev['animal_id'])}",
                detalle=(f"Aplicado el {repos.fTexto(ev['fecha'])} · "
                         + (f"vence hace {-dias} día(s)" if dias < 0 else f"faltan {dias} día(s)")
                         + (f" · retiro: {ev['dias_retiro']} días" if ev["dias_retiro"] else "")),
                animal_id=ev["animal_id"]))

    # 3) Diagnósticos de gestación pendientes
    cfg = repos.config_alerta("diagnostico_pendiente", d)
    if cfg["activa"]:
        for m in reproduccion.diagnosticos_pendientes(d):
            dias = (hoyd - _f(m["fecha_monta"])).days
            salida.append(dict(
                tipo="diagnostico_pendiente",
                fecha=m["fecha_monta"],
                nivel=NIVEL_AMBAR,
                titulo=f"Diagnóstico de gestación pendiente — {m['hembra_arete'] or m['hembra_nombre'] or 'ID ' + str(m['hembra_id'])}",
                detalle=f"Servicio del {repos.fTexto(m['fecha_monta'])} ({dias} días sin diagnóstico). "
                        "Programe la palpación o registre el resultado.",
                animal_id=m["hembra_id"]))

    orden = {NIVEL_ROJO: 0, NIVEL_AMBAR: 1, NIVEL_VERDE: 2}
    salida.sort(key=lambda a: (orden.get(a["nivel"], 3), a["fecha"]))
    return salida
