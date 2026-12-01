"""Reportes PDF generados localmente con Qt (QPdfWriter + QTextDocument).

No usa servicios web ni impresoras virtuales: el PDF se escribe en disco.
Incluye la ficha individual completa, inventario y reporte reproductivo.

Los módulos Qt se importan dentro de las funciones para que el núcleo
(core) pueda usarse en entornos sin bibliotecas gráficas.
"""
from __future__ import annotations

from datetime import date, datetime
from pathlib import Path
from typing import List, Optional

from agroyaxdzonot import config
from agroyaxdzonot.db import bd as bd_activa, BaseDatos
from agroyaxdzonot.core import genealogia, repos, reproduccion


def _db(bd: Optional[BaseDatos]) -> BaseDatos:
    return bd if bd is not None else bd_activa()


# --------------------------------------------------------------------------
# HTML base
# --------------------------------------------------------------------------

ESTILO = """
<style>
body { font-family: 'Segoe UI', Arial, sans-serif; font-size: 10pt; color: #1c2833; }
h1 { font-size: 16pt; color: #1e5631; margin-bottom: 2px; }
h2 { font-size: 12pt; color: #1e5631; margin-top: 14px; margin-bottom: 4px;
     border-bottom: 1px solid #b7c9b7; }
p  { margin: 2px 0; }
table { border: 1px solid #9aa79a; cellspacing: 0; width: 100%; }
th { background-color: #1e5631; color: white; font-size: 9pt; padding: 4px; }
td { font-size: 9pt; padding: 3px 5px; border: 0.5px solid #b9c4b9; }
.mut  { color: #5d6d7e; font-size: 8.5pt; }
.kpi  { font-size: 10pt; }
</style>
"""


def _encabezado(titulo: str, subtitulo: str = "") -> str:
    sub = f'<p class="mut">{subtitulo}</p>' if subtitulo else ""
    return (f"<h1>{titulo}</h1>{sub}"
            f"<p class='mut'>{config.APP_NOMBRE} · generado localmente el "
            f"{repos.fTexto(repos.hoy())}</p><hr>")


def _tabla(headers: List[str], filas: List[List[str]]) -> str:
    th = "".join(f"<th>{h}</th>" for h in headers)
    cuerpo = ""
    for f in filas:
        cuerpo += "<tr>" + "".join(f"<td>{v}</td>" for v in f) + "</tr>"
    if not filas:
        return f"<table><tr>{th}</tr></table><p class='mut'>Sin registros.</p>"
    return f"<table><tr>{th}</tr>{cuerpo}</table>"


def _escribir_pdf(html: str, ruta: str, recursos: Optional[dict] = None) -> Path:
    from PySide6.QtCore import QMarginsF, QUrl
    from PySide6.QtGui import QPageLayout, QPageSize, QPdfWriter, QTextDocument
    writer = QPdfWriter(str(ruta))
    writer.setPageSize(QPageSize(QPageSize.Letter))
    writer.setPageMargins(QMarginsF(15, 15, 15, 15), QPageLayout.Millimeter)
    writer.setResolution(150)
    doc = QTextDocument()
    doc.setDocumentMargin(0)
    if recursos:
        for clave, imagen in recursos.items():
            doc.addResource(QTextDocument.ImageResource, QUrl(clave), imagen)
    doc.setHtml(html)
    doc.print_(writer)
    return Path(ruta)


# --------------------------------------------------------------------------
# Ficha individual (PDF)
# --------------------------------------------------------------------------

def ficha_pdf(animal_id: int, ruta: str, bd: Optional[BaseDatos] = None) -> Path:
    from PySide6.QtGui import QImage
    d = _db(bd)
    a = repos.obtener_animal(animal_id, d)
    if a is None:
        raise ValueError("El animal no existe.")
    recursos = {}
    foto_html = ""
    if a.get("foto"):
        img = QImage(str(repos.ruta_archivo(a["foto"])))
        if not img.isNull():
            recursos["img://foto"] = img
            foto_html = '<img src="img://foto" width="150"><br>'
    ed = genealogia.ancestros(animal_id, 3, d)
    datos = [
        ("Arete", a["arete"] or "—"), ("Nombre", a["nombre"] or "—"),
        ("Especie", a["especie_nombre"]), ("Raza", a["raza"] or "—"),
        ("Sexo", "Hembra" if a["sexo"] == "H" else "Macho"),
        ("Fecha de nacimiento", repos.fTexto(a["fecha_nacimiento"]) + (f" ({repos.edad_texto(a['fecha_nacimiento'])})" if a["fecha_nacimiento"] else "")),
        ("Origen", a["origen"] or "—"),
        ("Madre", (a["madre_arete"] or "") + " " + (a["madre_nombre"] or "") or "—"),
        ("Padre", (a["padre_arete"] or "") + " " + (a["padre_nombre"] or "") or "—"),
        ("Lote", a["lote_nombre"] or "—"), ("Potrero", a["potrero_nombre"] or "—"),
        ("Estado", a["estado"] + (f" ({repos.fTexto(a['fecha_estado'])})" if a["fecha_estado"] else "")),
        ("Características", a["caracteristicas"] or "—"),
    ]
    tabla_datos = _tabla(["Campo", "Valor"],
                         [[k, str(v)] for k, v in datos if v])
    geneal = _tabla(["Generación", "Arete", "Nombre", "Línea"],
                    [[f"{x['gen']}ª", x["arete"] or "—", x["nombre"] or "—",
                      ("paterna" if x["camino"].endswith("P") else "materna")] for x in ed]) or ""

    rep = reproduccion.resumen_vaca(animal_id, d) if a["sexo"] == "H" else None
    if rep:
        repro = _tabla(
            ["Fecha", "Tipo", "Crías", "Vivas", "Muertas"],
            [[repos.fTexto(p["fecha_parto"]), p["tipo_parto"] or "", p["n_crias"],
              p["n_vivas"], p["n_muertas"]] for p in rep["partos"]]
            ) + (
            f"<p class='kpi'>Partos: <b>{rep['n_partos']}</b> · Crías vivas: "
            f"<b>{rep['crias_vivas']}</b> · Pérdidas: <b>{rep['crias_muertas']}</b> · "
            f"Intervalo entre partos: <b>{rep['intervalo_promedio']:.0f} días</b> · "
            f"Peso al nacer promedio: <b>{rep['peso_nacimiento_promedio']:.1f} kg</b></p>"
            if rep["n_partos"] and rep["intervalo_promedio"] and rep["peso_nacimiento_promedio"]
            else (
                f"<p class='kpi'>Partos: <b>{rep['n_partos']}</b> · Crías vivas: "
                f"<b>{rep['crias_vivas']}</b> · Pérdidas: <b>{rep['crias_muertas']}</b>"
                + (f" · Intervalo entre partos: <b>{rep['intervalo_promedio']:.0f} días</b>"
                   if rep["intervalo_promedio"] else "")
                + (f" · Peso al nacer promedio: <b>{rep['peso_nacimiento_promedio']:.1f} kg</b>"
                   if rep["peso_nacimiento_promedio"] else "") + "</p>"
            ) if rep["n_partos"] else "<p class='mut'>Sin partos registrados.</p>")
    else:
        srv = d.todos("SELECT * FROM montas WHERE semental_id=?", (animal_id,))
        repro = _tabla(["Fecha", "Hembra", "Tipo"],
                       [[repos.fTexto(m["fecha_monta"]),
                         m["hembra_arete"] or m["hembra_nombre"], m["tipo"]]
                        for m in srv]) + "<p class='kpi'>Servicios registrados: " \
                        f"<b>{len(srv)}</b></p>"

    pes = repos.pesos(animal_id=animal_id, bd=d)
    gpd = reproduccion.gpd_animal(animal_id, d)
    tabla_pesos = _tabla(["Fecha", "Peso (kg)", "Cond. corporal", "Notas"],
                         [[repos.fTexto(w["fecha"]), f"{w['peso_kg']:.1f}",
                           w["condicion_corporal"] or "—", w["notas"] or ""] for w in pes])
    kpi_pesos = (f"<p class='kpi'>Pesajes: <b>{gpd['n_pesos']}</b> · GPD promedio: "
                 f"<b>{gpd['promedio']:.3f} kg/día</b> · Último peso: "
                 f"<b>{gpd['ultimo_peso']:.1f} kg</b></p>" if gpd["n_pesos"] >= 2
                 else "<p class='mut'>Se requieren al menos dos pesajes para calcular GPD.</p>")

    san = repos.eventos_sanidad(animal_id=animal_id, bd=d)
    tabla_san = _tabla(["Fecha", "Tipo", "Concepto", "Producto", "Dosis",
                        "Próxima", "Veterinario"],
                       [[repos.fTexto(s["fecha"]), s["tipo"], s["concepto"],
                         s["producto"] or "—", s["dosis"] or "—",
                         repos.fTexto(s["fecha_proxima"]), s["veterinario"] or "—"]
                        for s in san])

    movs = repos.movimientos(animal_id=animal_id, bd=d)
    tabla_movs = _tabla(["Fecha", "Movimiento", "Detalle", "Precio"],
                        [[repos.fTexto(mv["fecha"]), mv["tipo"],
                          (mv["motivo"] or mv["contraparte"] or "—"),
                          f"{mv['precio']:,.0f}" if mv["precio"] else "—"]
                         for mv in movs])

    multi = repos.multimedia_de(animal_id, d)
    tabla_media = _tabla(["Fecha", "Tipo", "Descripción", "Archivo"],
                         [[repos.fTexto(m["fecha"]), m["tipo"], m["descripcion"] or "—",
                           Path(m["archivo"]).name] for m in multi])

    html = (ESTILO + _encabezado(
        f"Ficha individual: {a['nombre'] or a['arete'] or 'ID ' + str(animal_id)}",
        f"Arete {a['arete'] or '—'} · {a['especie_nombre']} · {a['estado']}") +
        f"<table><tr><td>{foto_html}</td><td>{tabla_datos}</td></tr></table>"
        f"<h2>Genealogía ({len(ed)} antepasados registrados)</h2>{geneal}"
        f"<h2>Reproducción</h2>{repro}"
        f"<h2>Pesos y ganancia diaria promedio</h2>{kpi_pesos}{tabla_pesos}"
        f"<h2>Historial sanitario</h2>{tabla_san}"
        f"<h2>Movimientos (compras, ventas, traslados)</h2>{tabla_movs}"
        f"<h2>Fotografías y documentos</h2>{tabla_media}")
    return _escribir_pdf(html, ruta, recursos)


# --------------------------------------------------------------------------
# Inventario
# --------------------------------------------------------------------------

def inventario_pdf(ruta: str, filtros: Optional[dict] = None,
                   bd: Optional[BaseDatos] = None) -> Path:
    d = _db(bd)
    filas = repos.animales(filtros, d)
    por_especie: dict = {}
    por_estado: dict = {}
    cuerpo = []
    for a in filas:
        por_especie[a["especie_nombre"]] = por_especie.get(a["especie_nombre"], 0) + 1
        por_estado[a["estado"]] = por_estado.get(a["estado"], 0) + 1
        cuerpo.append([
            a["arete"] or "—", a["nombre"] or "—", a["especie_nombre"],
            a["raza"] or "—", "H" if a["sexo"] == "H" else "M",
            repos.fTexto(a["fecha_nacimiento"]), a["lote_nombre"] or "—",
            a["potrero_nombre"] or "—", a["estado"],
        ])
    resumen = " · ".join(f"{k}: <b>{v}</b>" for k, v in sorted(por_especie.items()))
    resumen_est = " · ".join(f"{k}: <b>{v}</b>" for k, v in sorted(por_estado.items()))
    html = (ESTILO + _encabezado("Inventario de animales",
                                 f"{len(filas)} animales · {resumen} · {resumen_est}") +
            _tabla(["Arete", "Nombre", "Especie", "Raza", "Sexo", "Nacimiento",
                    "Lote", "Potrero", "Estado"], cuerpo))
    return _escribir_pdf(html, ruta)


# --------------------------------------------------------------------------
# Reproductivo
# --------------------------------------------------------------------------

def reproductivo_pdf(ruta: str, bd: Optional[BaseDatos] = None) -> Path:
    d = _db(bd)
    gest = reproduccion.gestaciones_activas(d)
    tabla_gest = _tabla(["Arete", "Hembra", "Semental", "Servicio", "Días gestación",
                         "Fecha probable"],
                        [[g["arete"] or "—", g["hembra_nombre"] or "—",
                          g["semental"] or "—", repos.fTexto(g["fecha_monta"]),
                          g["dias_gestacion"], repos.fTexto(g["fecha_probable"])]
                         for g in gest])
    hembras = reproduccion.resumen_hembras(d)
    con_partos = [h for h in hembras if h["n_partos"] > 0]
    tabla_hemb = _tabla(["Arete", "Nombre", "Partos", "Vivas", "Pérdidas",
                         "Intervalo (d)", "Peso nac. prom."],
                        [[h["arete"] or "—", h["nombre"] or "—", h["n_partos"],
                          h["crias_vivas"], h["crias_muertas"],
                          f"{h['intervalo_promedio']:.0f}" if h["intervalo_promedio"] else "—",
                          f"{h['peso_nacimiento_promedio']:.1f}" if h["peso_nacimiento_promedio"] else "—"]
                         for h in sorted(con_partos, key=lambda x: -x["n_partos"])])
    sementales = reproduccion.resumen_sementales(d)
    tabla_sem = _tabla(["Arete", "Nombre", "Raza", "Servicios", "Hembras",
                        "Descendientes", "Vivas", "Pérdidas"],
                       [[s["arete"] or "—", s["nombre"] or "—", s["raza"] or "—",
                         s["servicios"], s["hembras_atendidas"], s["descendientes"],
                         s["crias_vivas"], s["crias_muertas"]] for s in sementales])
    pend = reproduccion.diagnosticos_pendientes(d)
    tabla_pend = _tabla(["Arete", "Hembra", "Servicio", "Días sin diagnóstico"],
                        [[m["hembra_arete"] or "—", m["hembra_nombre"] or "—",
                          repos.fTexto(m["fecha_monta"]),
                          (date.today()
                           - datetime.strptime(m["fecha_monta"], "%Y-%m-%d").date()).days]
                         for m in pend]) if pend else "<p class='mut'>Sin diagnósticos pendientes.</p>"
    html = (ESTILO + _encabezado(
        "Reporte reproductivo",
        f"{len(gest)} gestaciones activas · {len(con_partos)} hembras con partos · "
        f"{len(pend)} diagnósticos pendientes") +
        f"<h2>Gestaciones activas</h2>{tabla_gest}"
        f"<h2>Diagnósticos pendientes</h2>{tabla_pend}"
        f"<h2>Rendimiento por hembra</h2>{tabla_hemb}"
        f"<h2>Sementales</h2>{tabla_sem}")
    return _escribir_pdf(html, ruta)
