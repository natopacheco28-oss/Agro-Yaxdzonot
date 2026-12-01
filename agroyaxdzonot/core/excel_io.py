"""Importación y exportación de registros mediante Excel (XLSX), 100 % local.

Exporta animales, reproducción, sanidad y pesos; genera una plantilla con
instrucciones e importa datos haciendo coincidencia por arete (nunca duplica).
"""
from __future__ import annotations

from datetime import date, datetime, timedelta
from pathlib import Path
from typing import List, Optional

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from agroyaxdzonot.db import bd as bd_activa, BaseDatos
from agroyaxdzonot.core import repos, reproduccion

VERDE = "1E5631"


def _db(bd: Optional[BaseDatos]) -> BaseDatos:
    return bd if bd is not None else bd_activa()


def _estilo_hoja(ws, anchos: List[int]) -> None:
    fill = PatternFill("solid", fgColor=VERDE)
    font = Font(color="FFFFFF", bold=True)
    borde = Border(*[Side(style="thin", color="B9C4B9")] * 4)
    for celda in ws[1]:
        celda.fill = fill
        celda.font = font
        celda.border = borde
        celda.alignment = Alignment(horizontal="center", vertical="center")
    ws.freeze_panes = "A2"
    for i, ancho in enumerate(anchos, start=1):
        ws.column_dimensions[get_column_letter(i)].width = ancho


def _filas(ws) -> List[dict]:
    encabezados = [c.value for c in ws[1]]
    salida = []
    for fila in ws.iter_rows(min_row=2, values_only=True):
        if all(v is None or str(v).strip() == "" for v in fila):
            continue
        salida.append({k: v for k, v in zip(encabezados, fila) if k})
    return salida


def _a_fecha(v) -> Optional[str]:
    if v is None or v == "":
        return None
    if isinstance(v, datetime):
        return v.date().isoformat()
    if isinstance(v, date):
        return v.isoformat()
    s = str(v).strip()[:10]
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(s, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def _a_num(v):
    if v is None or v == "":
        return None
    try:
        return float(str(v).replace(",", ""))
    except ValueError:
        return None


# ===========================================================================
# Exportaciones
# ===========================================================================

def exportar_animales(ruta: str, bd: Optional[BaseDatos] = None) -> Path:
    d = _db(bd)
    wb = Workbook()
    ws = wb.active
    ws.title = "Animales"
    cols = ["arete", "nombre", "especie", "raza", "sexo", "fecha_nacimiento", "origen",
            "procedencia", "madre", "padre", "lote", "potrero", "estado",
            "fecha_estado", "motivo_salida", "caracteristicas", "notas"]
    ws.append([c.replace("_", " ").title() for c in cols])
    for a in repos.animales(bd=d):
        ws.append([a["arete"], a["nombre"], a["especie_nombre"], a["raza"], a["sexo"],
                   a["fecha_nacimiento"], a["origen"], a["procedencia"],
                   a["madre_arete"], a["padre_arete"], a["lote_nombre"],
                   a["potrero_nombre"], a["estado"], a["fecha_estado"],
                   a["motivo_salida"], a["caracteristicas"], a["notas"]])
    _estilo_hoja(ws, [14, 22, 12, 14, 7, 13, 14, 18, 14, 14, 14, 14, 10, 13, 18, 22, 26])
    for hoja, datos in (("Potreros", repos.potreros(d)),
                        ("Lotes", repos.lotes(d)),
                        ("Especies", repos.especies(d))):
        s = wb.create_sheet(hoja)
        claves = list(datos[0].keys()) if datos else ["nombre"]
        s.append([c.replace("_", " ").title() for c in claves])
        for fila in datos:
            s.append([fila[c] for c in claves])
        _estilo_hoja(s, [20] * len(claves))
    wb.save(ruta)
    return Path(ruta)


def exportar_reproduccion(ruta: str, bd: Optional[BaseDatos] = None) -> Path:
    d = _db(bd)
    wb = Workbook()
    ws = wb.active
    ws.title = "Montas"
    ws.append(["Folio", "Arete hembra", "Hembra", "Semental", "Semental externo",
               "Fecha monta", "Tipo", "Pajilla", "Raza semen", "Inseminador", "Notas"])
    for m in d.todos(
            """SELECT m.*, a.arete AS ha, a.nombre AS hn, s.arete AS sa, s.nombre AS sn
               FROM montas m JOIN animales a ON a.id=m.hembra_id
               LEFT JOIN animales s ON s.id=m.semental_id
               ORDER BY m.fecha_monta"""):
        ws.append([m["id"], m["ha"], m["hn"], m["sa"], m["sn"], m["fecha_monta"],
                   m["tipo"], m["pajilla"], m["raza_semen"], m["inseminador"], m["notas"]])
    _estilo_hoja(ws, [8, 14, 20, 14, 18, 13, 20, 14, 14, 16, 26])
    s2 = wb.create_sheet("Diagnósticos")
    s2.append(["Folio monta", "Arete hembra", "Fecha", "Resultado", "Método",
               "Días gestación", "Notas"])
    for g in d.todos(
            """SELECT dg.*, a.arete AS ha FROM diagnosticos dg
               JOIN animales a ON a.id=dg.hembra_id ORDER BY dg.fecha"""):
        s2.append([g["monta_id"], g["ha"], g["fecha"], g["resultado"], g["metodo"],
                   g["dias_gestacion"], g["notas"]])
    _estilo_hoja(s2, [12, 14, 13, 12, 14, 14, 26])
    s3 = wb.create_sheet("Partos")
    s3.append(["Folio", "Arete hembra", "Hembra", "Semental", "Fecha parto",
               "Tipo parto", "Crías", "Vivas", "Muertas", "Notas"])
    for p in repos.partos(bd=d):
        s3.append([p["id"], p["hembra_arete"], p["hembra_nombre"], p["semental_arete"],
                   p["fecha_parto"], p["tipo_parto"], p["n_crias"], p["n_vivas"],
                   p["n_muertas"], p["notas"]])
    _estilo_hoja(s3, [8, 14, 20, 14, 13, 14, 8, 8, 9, 26])
    s4 = wb.create_sheet("Crías")
    s4.append(["Folio parto", "Arete cría", "Nombre", "Sexo", "Peso nacimiento",
               "Estado", "Destino", "Notas"])
    for pt in repos.partos(bd=d):
        for c in repos.crias_de_parto(pt["id"], d):
            s4.append([pt["id"], c["arete"], c["nombre"], c["sexo"],
                       c["peso_nacimiento"], c["estado"], c["destino"], c["notas"]])
    _estilo_hoja(s4, [12, 14, 20, 7, 15, 12, 16, 26])
    s5 = wb.create_sheet("Resumen hembras")
    s5.append(["Arete", "Nombre", "Raza", "Partos", "Crías vivas", "Pérdidas",
               "Intervalo entre partos (d)", "Peso nacimiento promedio", "Estado actual"])
    for h in reproduccion.resumen_hembras(d):
        s5.append([h["arete"], h["nombre"], h["raza"], h["n_partos"], h["crias_vivas"],
                   h["crias_muertas"],
                   round(h["intervalo_promedio"], 1) if h["intervalo_promedio"] else None,
                   round(h["peso_nacimiento_promedio"], 2) if h["peso_nacimiento_promedio"] else None,
                   h["estado"]])
    _estilo_hoja(s5, [14, 20, 14, 9, 12, 10, 24, 24, 20])
    wb.save(ruta)
    return Path(ruta)


_FILA_PARTO = "SELECT 1"  # (no utilizada, se deja para compatibilidad)


def exportar_sanidad(ruta: str, bd: Optional[BaseDatos] = None) -> Path:
    d = _db(bd)
    wb = Workbook()
    ws = wb.active
    ws.title = "Sanidad"
    ws.append(["Folio", "Arete", "Animal", "Fecha", "Tipo", "Concepto", "Producto",
               "Dosis", "Vía", "Lote producto", "Veterinario", "Costo", "Días retiro",
               "Próxima aplicación", "Estado", "Notas"])
    for s in repos.eventos_sanidad(bd=d):
        ws.append([s["id"], s["arete"], s["nombre"], s["fecha"], s["tipo"], s["concepto"],
                   s["producto"], s["dosis"], s["via"], s["lote_producto"],
                   s["veterinario"], s["costo"], s["dias_retiro"], s["fecha_proxima"],
                   s["estado"], s["notas"]])
    _estilo_hoja(ws, [8, 14, 20, 13, 16, 20, 18, 9, 10, 14, 16, 10, 12, 17, 12, 26])
    wb.save(ruta)
    return Path(ruta)


def exportar_pesos(ruta: str, bd: Optional[BaseDatos] = None) -> Path:
    d = _db(bd)
    wb = Workbook()
    ws = wb.active
    ws.title = "Pesos"
    ws.append(["Arete", "Animal", "Fecha", "Peso (kg)", "Condición corporal",
               "GPD hasta este pesaje (kg/día)", "Notas"])
    for a in repos.animales(bd=d):
        g = reproduccion.gpd_animal(a["id"], d)
        pesos_l = sorted(repos.pesos(animal_id=a["id"], bd=d), key=lambda w: w["fecha"])
        gpd_map = {x["hasta"]: x["gpd"] for x in g["lista"]}
        for w in pesos_l:
            gpd = gpd_map.get(w["fecha"])
            ws.append([a["arete"], a["nombre"], w["fecha"], w["peso_kg"],
                       w["condicion_corporal"],
                       round(gpd, 4) if gpd is not None else None, w["notas"]])
    _estilo_hoja(ws, [14, 22, 13, 11, 17, 27, 26])
    wb.save(ruta)
    return Path(ruta)


# ===========================================================================
# Plantilla e importación
# ===========================================================================

def plantilla_importacion(ruta: str) -> Path:
    wb = Workbook()
    ws = wb.active
    ws.title = "Instrucciones"
    instrucciones = [
        "PLANTILLA DE IMPORTACIÓN — AGRO YAXDZONOT",
        "",
        "1. Llene las hojas Animales, Pesos, Sanidad, Montas y Partos (elimine las filas de ejemplo).",
        "2. Fechas en formato AAAA-MM-DD o DD/MM/AAAA.",
        "3. Sexo: H (hembra) o M (macho).",
        "4. En Animales, la especie debe existir en el sistema (Bovino, Caprino, Ovino, Porcino, Equino).",
        "5. Madre y Padre se escriben por ARETE de otro animal de la plantilla o del sistema.",
        "6. La importación hace coincidencia por arete: si el arete ya existe, actualiza el animal en lugar de duplicarlo.",
        "7. Al terminar, use Ajustes y datos → Importar Excel y revise el informe de importación.",
    ]
    for fila in instrucciones:
        ws.append([fila])
    ws["A1"].font = Font(bold=True, size=14, color=VERDE)
    ws.column_dimensions["A"].width = 110

    wsA = wb.create_sheet("Animales")
    wsA.append(["arete", "nombre", "especie", "raza", "sexo", "fecha_nacimiento",
                "origen", "procedencia", "madre", "padre", "lote", "potrero",
                "caracteristicas", "notas"])
    wsA.append(["SIN010", "Reina", "Bovino", "Brahman", "H", "2018-05-20",
                "Nacido en rancho", "", "", "", "Vacas", "Potrero 1", "",
                "Ejemplo — elimine esta fila"])
    wsA.append(["SIN020", "Emperador", "Bovino", "Suizo", "M", "2017-01-10",
                "Comprado", "Rancho Los Álamos", "", "", "Toros", "Potrero 1", "",
                "Ejemplo — elimine esta fila"])
    wsA.append(["SIN001", "Estrella", "Bovino", "Brahman", "H", "2022-03-15",
                "Nacido en rancho", "", "SIN010", "SIN020", "Vacas", "Potrero 1",
                "Manchas blancas", "Ejemplo — elimine esta fila"])
    _estilo_hoja(wsA, [12, 18, 11, 12, 7, 16, 16, 16, 12, 12, 12, 14, 18, 24])

    wsP = wb.create_sheet("Pesos")
    wsP.append(["arete", "fecha", "peso_kg", "condicion_corporal", "notas"])
    wsP.append(["SIN001", "2025-01-10", 385, 3, "Ejemplo — elimine esta fila"])
    _estilo_hoja(wsP, [12, 14, 10, 18, 24])

    wsS = wb.create_sheet("Sanidad")
    wsS.append(["arete", "fecha", "tipo", "concepto", "producto", "dosis", "via",
                "veterinario", "costo", "dias_retiro", "fecha_proxima", "notas"])
    wsS.append(["SIN001", "2025-02-01", "Vacuna", "Trípice", "Biovac", "5 ml",
                "Subcutánea", "Dr. López", 150, 21, "2026-02-01", "Ejemplo — elimine esta fila"])
    _estilo_hoja(wsS, [12, 14, 14, 16, 14, 8, 13, 14, 9, 12, 15, 24])

    wsM = wb.create_sheet("Montas")
    wsM.append(["arete hembra", "fecha monta", "tipo", "arete semental",
                "semental externo", "pajilla", "raza semen", "inseminador", "notas"])
    wsM.append(["SIN001", "2025-05-01", "Monta natural", "SIN020", "", "", "",
                "", "Ejemplo — elimine esta fila"])
    _estilo_hoja(wsM, [13, 14, 18, 15, 18, 12, 12, 14, 24])

    wsT = wb.create_sheet("Partos")
    wsT.append(["arete hembra", "fecha parto", "tipo parto", "arete semental",
                "arete cría", "nombre cría", "sexo cría", "peso nacimiento",
                "estado cría", "registrar cría (Sí/No)", "notas"])
    wsT.append(["SIN001", "2026-02-05", "Normal", "SIN020", "SIN101", "Sol", "H",
                32, "Viva", "Sí", "Ejemplo — elimine esta fila"])
    _estilo_hoja(wsT, [13, 14, 12, 15, 12, 14, 9, 15, 12, 18, 24])
    wb.save(ruta)
    return Path(ruta)


def importar_excel(ruta: str, bd: Optional[BaseDatos] = None) -> dict:
    """Importa animales/pesos/sanidad/montas/partos de una hoja Excel.

    Coincidencia por arete: actualiza si existe, inserta si no. Devuelve un
    informe con insertados, actualizados y errores por hoja.
    """
    d = _db(bd)
    informe = {"insertados": 0, "actualizados": 0, "errores": [], "hojas": []}
    wb = load_workbook(ruta, data_only=True)

    especies_map = {e["nombre"].lower(): e["id"] for e in repos.especies(d)}
    arete_map: dict = {a["arete"]: a["id"] for a in repos.animales(bd=d) if a["arete"]}

    def error(hoja, fila, msg):
        informe["errores"].append(f"[{hoja} · fila {fila}] {msg}")

    def asegurar_arete(aid, fila, hoja):
        if aid["arete"]:
            arete_map[aid["arete"]] = aid["id"]
        return aid

    # ---------------- Animales ----------------
    if "Animales" in wb.sheetnames:
        ws = wb["Animales"]
        informe["hojas"].append("Animales")
        for i, r in enumerate(_filas(ws), start=2):
            try:
                arete = str(r.get("arete") or "").strip() or None
                especie = str(r.get("especie") or "").strip()
                especie_id = especies_map.get(especie.lower())
                if especie_id is None:
                    raise ValueError(f"especie '{especie}' no existe en el sistema")
                sexo = str(r.get("sexo") or "").strip().upper()[:1]
                if sexo not in ("H", "M"):
                    raise ValueError("sexo debe ser H o M")
                madre_id = arete_map.get(str(r.get("madre") or "").strip()) or None
                padre_id = arete_map.get(str(r.get("padre") or "").strip()) or None
                lote_nombre = str(r.get("lote") or "").strip()
                potrero_nombre = str(r.get("potrero") or "").strip()
                lote_id = potrero_id = None
                if lote_nombre:
                    f = d.uno("SELECT id FROM lotes WHERE nombre=?", (lote_nombre,))
                    lote_id = f["id"] if f else repos.crear_lote({"nombre": lote_nombre}, d)
                if potrero_nombre:
                    f = d.uno("SELECT id FROM potreros WHERE nombre=?", (potrero_nombre,))
                    potrero_id = f["id"] if f else repos.crear_potrero(
                        {"nombre": potrero_nombre}, d)
                datos = dict(
                    arete=arete, nombre=str(r.get("nombre") or "").strip() or None,
                    especie_id=especie_id,
                    raza=str(r.get("raza") or "").strip() or None,
                    sexo=sexo,
                    fecha_nacimiento=_a_fecha(r.get("fecha_nacimiento")),
                    origen=str(r.get("origen") or "").strip() or "Nacido en rancho",
                    procedencia=str(r.get("procedencia") or "").strip() or None,
                    madre_id=madre_id, padre_id=padre_id,
                    lote_id=lote_id, potrero_id=potrero_id,
                    caracteristicas=str(r.get("caracteristicas") or "").strip() or None,
                    notas=str(r.get("notas") or "").strip() or None,
                )
                existente = d.uno("SELECT id, arete FROM animales WHERE arete=?", (arete,)) \
                    if arete else None
                if existente:
                    datos["id"] = existente["id"]
                    repos.actualizar_animal(existente["id"], datos, d)
                    informe["actualizados"] += 1
                else:
                    aid = repos.crear_animal(datos, d)
                    asegurar_arete({"id": aid, "arete": arete}, r, "Animales")
                    informe["insertados"] += 1
            except Exception as exc:
                error("Animales", i, str(exc))

    # ---------------- Pesos ----------------
    if "Pesos" in wb.sheetnames:
        ws = wb["Pesos"]
        informe["hojas"].append("Pesos")
        for i, r in enumerate(_filas(ws), start=2):
            try:
                aid = arete_map.get(str(r.get("arete") or "").strip())
                if aid is None:
                    raise ValueError("arete no encontrado (importa primero la hoja Animales)")
                peso = _a_num(r.get("peso_kg"))
                if not peso:
                    raise ValueError("peso_kg inválido")
                repos.crear_peso(aid, _a_fecha(r.get("fecha")) or repos.hoy(), peso,
                                 _a_num(r.get("condicion_corporal")),
                                 str(r.get("notas") or ""), d)
                informe["insertados"] += 1
            except Exception as exc:
                error("Pesos", i, str(exc))

    # ---------------- Sanidad ----------------
    if "Sanidad" in wb.sheetnames:
        ws = wb["Sanidad"]
        informe["hojas"].append("Sanidad")
        for i, r in enumerate(_filas(ws), start=2):
            try:
                aid = arete_map.get(str(r.get("arete") or "").strip())
                if aid is None:
                    raise ValueError("arete no encontrado")
                repos.crear_evento_sanidad(dict(
                    animal_id=aid,
                    fecha=_a_fecha(r.get("fecha")) or repos.hoy(),
                    tipo=str(r.get("tipo") or "Vacuna").strip(),
                    concepto=str(r.get("concepto") or "").strip(),
                    producto=str(r.get("producto") or "").strip() or None,
                    dosis=str(r.get("dosis") or "").strip() or None,
                    via=str(r.get("via") or "").strip() or None,
                    veterinario=str(r.get("veterinario") or "").strip() or None,
                    costo=_a_num(r.get("costo")),
                    dias_retiro=int(_a_num(r.get("dias_retiro")) or 0) or None,
                    fecha_proxima=_a_fecha(r.get("fecha_proxima")),
                    notas=str(r.get("notas") or "").strip() or None,
                ), d)
                informe["insertados"] += 1
            except Exception as exc:
                error("Sanidad", i, str(exc))

    # ---------------- Montas ----------------
    if "Montas" in wb.sheetnames:
        ws = wb["Montas"]
        informe["hojas"].append("Montas")
        for i, r in enumerate(_filas(ws), start=2):
            try:
                hembra_id = arete_map.get(str(r.get("arete hembra") or "").strip())
                if hembra_id is None:
                    raise ValueError("arete de la hembra no encontrado")
                repos.crear_monta(dict(
                    hembra_id=hembra_id,
                    semental_id=arete_map.get(str(r.get("arete semental") or "").strip()),
                    semental_externo=str(r.get("semental externo") or "").strip() or None,
                    fecha_monta=_a_fecha(r.get("fecha monta")) or repos.hoy(),
                    tipo=str(r.get("tipo") or "Monta natural").strip(),
                    pajilla=str(r.get("pajilla") or "").strip() or None,
                    raza_semen=str(r.get("raza semen") or "").strip() or None,
                    inseminador=str(r.get("inseminador") or "").strip() or None,
                    notas=str(r.get("notas") or "").strip() or None,
                ), d)
                informe["insertados"] += 1
            except Exception as exc:
                error("Montas", i, str(exc))

    # ---------------- Partos ----------------
    if "Partos" in wb.sheetnames:
        ws = wb["Partos"]
        informe["hojas"].append("Partos")
        for i, r in enumerate(_filas(ws), start=2):
            try:
                hembra_id = arete_map.get(str(r.get("arete hembra") or "").strip())
                if hembra_id is None:
                    raise ValueError("arete de la hembra no encontrado")
                registrar = str(r.get("registrar cría (Sí/No)") or "").strip().upper() == "SÍ" \
                    or str(r.get("registrar cría (Sí/No)") or "").strip().upper() == "SI"
                cria_arete = str(r.get("arete cría") or "").strip() or None
                cria = dict(
                    arete=cria_arete,
                    nombre=str(r.get("nombre cría") or "").strip() or None,
                    sexo=str(r.get("sexo cría") or "").strip().upper()[:1] or None,
                    peso_nacimiento=_a_num(r.get("peso nacimiento")),
                    estado=str(r.get("estado cría") or "Viva").strip() or "Viva",
                    registrar=registrar and bool(cria_arete),
                )
                repos.crear_parto(dict(
                    hembra_id=hembra_id,
                    fecha_parto=_a_fecha(r.get("fecha parto")) or repos.hoy(),
                    tipo_parto=str(r.get("tipo parto") or "Normal").strip(),
                    semental_id=arete_map.get(str(r.get("arete semental") or "").strip()),
                    notas=str(r.get("notas") or "").strip() or None,
                ), [cria], d)
                informe["insertados"] += 1
            except Exception as exc:
                error("Partos", i, str(exc))

    return informe
