"""Repositorio único de datos: CRUD y consultas derivadas de todas las entidades.

Todas las funciones usan la base de datos activa (`db.bd()`), salvo que se pase
una conexión explícita. Las fechas viajan en formato ISO `YYYY-MM-DD`.

Regla de trazabilidad: ningún evento se elimina automáticamente; la eliminación
de un animal solo es posible si no tiene registros dependientes.
"""
from __future__ import annotations

import shutil
import uuid
from datetime import date, datetime
from pathlib import Path
from typing import Iterable, List, Optional

from agroyaxdzonot import config
from agroyaxdzonot.db import bd as bd_activa, BaseDatos

ESTADOS = ("Activo", "Vendido", "Fallecido", "Trasladado", "Descartado")
ORIGENES = ("Nacido en rancho", "Comprado", "Trasladado", "Otro")
TIPOS_MONTA = ("Monta natural", "Inseminación artificial", "Transferencia de embrión")
RESULTADOS_DIAG = ("Positiva", "Negativa", "Dudosa", "Repetida")
TIPOS_PARTO = ("Normal", "Asistido", "Cesárea", "Distocia")
TIPOS_SANIDAD = (
    "Vacuna", "Desparasitación", "Tratamiento", "Enfermedad",
    "Prueba", "Vitaminas/Suplemento", "Otro",
)
TIPOS_MOVIMIENTO = ("Compra", "Venta", "Traslado", "Muerte", "Robo/Pérdida", "Otro")
TIPOS_MEDIA = ("Fotografía", "Documento", "Certificado", "Otro")


def _db(bd: Optional[BaseDatos]) -> BaseDatos:
    return bd if bd is not None else bd_activa()


def hoy() -> str:
    return date.today().isoformat()


def fTexto(valor) -> str:
    """Fecha ISO → texto dd/mm/aaaa (vacío si no hay)."""
    if not valor:
        return ""
    try:
        d = datetime.strptime(str(valor)[:10], "%Y-%m-%d")
        return d.strftime("%d/%m/%Y")
    except ValueError:
        return str(valor)


def edad_texto(fecha_nac) -> str:
    if not fecha_nac:
        return ""
    try:
        nac = datetime.strptime(str(fecha_nac)[:10], "%Y-%m-%d").date()
    except ValueError:
        return ""
    hoyd = date.today()
    dias = (hoyd - nac).days
    if dias < 0:
        return ""
    meses = int(dias // 30.44)
    if meses < 12:
        return f"{meses} meses" if meses else f"{dias} días"
    anos = dias // 365
    meses_resto = int((dias % 365) // 30.44)
    if meses_resto:
        return f"{anos} a {meses_resto} m"
    return f"{anos} años"


# ===========================================================================
# Animales
# ===========================================================================

_SELECT_ANIMALES = """
SELECT a.*, e.nombre AS especie_nombre, l.nombre AS lote_nombre,
       p.nombre AS potrero_nombre,
       m.arete AS madre_arete, m.nombre AS madre_nombre,
       pa.arete AS padre_arete, pa.nombre AS padre_nombre
FROM animales a
LEFT JOIN especies e ON e.id = a.especie_id
LEFT JOIN lotes l ON l.id = a.lote_id
LEFT JOIN potreros p ON p.id = a.potrero_id
LEFT JOIN animales m ON m.id = a.madre_id
LEFT JOIN animales pa ON pa.id = a.padre_id
"""


def animales(filtros: Optional[dict] = None, bd: Optional[BaseDatos] = None) -> List[dict]:
    """Lista de animales con datos unidos; filtros: texto, especie_id, sexo,
    estado, lote_id, potrero_id, raza, solo_machos, solo_hembras, ids."""
    d = _db(bd)
    filtros = filtros or {}
    where, params = [], []
    if filtros.get("texto"):
        t = f"%{filtros['texto'].strip()}%"
        where.append("(a.arete LIKE ? OR a.nombre LIKE ? OR a.raza LIKE ? OR a.caracteristicas LIKE ?)")
        params += [t, t, t, t]
    if filtros.get("especie_id"):
        where.append("a.especie_id=?"); params.append(filtros["especie_id"])
    if filtros.get("sexo"):
        where.append("a.sexo=?"); params.append(filtros["sexo"])
    if filtros.get("estado"):
        where.append("a.estado=?"); params.append(filtros["estado"])
    if filtros.get("lote_id"):
        where.append("a.lote_id=?"); params.append(filtros["lote_id"])
    if filtros.get("potrero_id"):
        where.append("a.potrero_id=?"); params.append(filtros["potrero_id"])
    if filtros.get("ids"):
        ids = list(filtros["ids"])
        where.append("a.id IN (%s)" % ",".join("?" * len(ids)))
        params += ids
    sql = _SELECT_ANIMALES
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY a.fecha_registro DESC, a.id DESC"
    return d.todos(sql, tuple(params))


def obtener_animal(animal_id: int, bd: Optional[BaseDatos] = None) -> Optional[dict]:
    d = _db(bd)
    a = d.uno(_SELECT_ANIMALES + " WHERE a.id=?", (animal_id,))
    return a


def buscar_animales(texto: str, bd: Optional[BaseDatos] = None) -> List[dict]:
    return animales({"texto": texto}, bd)


def verificar_ciclo_genealogico(animal_id: int, madre_id, padre_id,
                                bd: Optional[BaseDatos] = None) -> None:
    """Impide ciclos: al asignar madre/padre, ninguno puede ser descendiente del animal."""
    d = _db(bd)
    for pid in (madre_id, padre_id):
        if not pid or pid == animal_id:
            continue
        pila, vistos = [pid], set()
        while pila:
            x = pila.pop()
            if x == animal_id:
                raise ValueError("No se puede asignar ese progenitor: el animal es "
                                 "ancestro del progenitor elegido (ciclo genealógico).")
            if x in vistos:
                continue
            vistos.add(x)
            fila = d.uno("SELECT madre_id, padre_id FROM animales WHERE id=?", (x,))
            if fila:
                if fila["madre_id"]:
                    pila.append(fila["madre_id"])
                if fila["padre_id"]:
                    pila.append(fila["padre_id"])


def validar_padres(especie_id: Optional[int], madre_id, padre_id,
                   bd: Optional[BaseDatos] = None) -> None:
    """Verifica que madre/padre existan, sean del sexo correcto y de la misma especie."""
    d = _db(bd)
    for rol, pid, sexo_req in (("madre", madre_id, "H"), ("padre", padre_id, "M")):
        if not pid:
            continue
        p = d.uno("SELECT id, sexo, especie_id FROM animales WHERE id=?", (pid,))
        if p is None:
            raise ValueError(f"El {rol} seleccionado no existe.")
        if p["sexo"] != sexo_req:
            raise ValueError(f"El {rol} debe ser {'hembra' if sexo_req=='H' else 'macho'}.")
        if especie_id and p["especie_id"] != especie_id:
            raise ValueError(f"El {rol} debe ser de la misma especie del animal.")


def crear_animal(datos: dict, bd: Optional[BaseDatos] = None) -> int:
    d = _db(bd)
    especie_id = datos.get("especie_id")
    if not especie_id:
        raise ValueError("La especie es obligatoria.")
    madre, padre = datos.get("madre_id"), datos.get("padre_id")
    if madre and madre == datos.get("id"):
        raise ValueError("Un animal no puede ser su propia madre.")
    validar_padres(especie_id, madre, padre, d)
    with d.transaccion():
        cur = d.ejecutar(
            """INSERT INTO animales (arete, nombre, especie_id, raza, sexo,
                fecha_nacimiento, origen, procedencia, madre_id, padre_id,
                lote_id, potrero_id, estado, fecha_estado, motivo_salida,
                caracteristicas, notas, fecha_registro)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                datos.get("arete") or None, datos.get("nombre") or None,
                especie_id, datos.get("raza") or None, datos.get("sexo"),
                datos.get("fecha_nacimiento") or None, datos.get("origen") or "Nacido en rancho",
                datos.get("procedencia") or None, madre or None, padre or None,
                datos.get("lote_id") or None, datos.get("potrero_id") or None,
                datos.get("estado") or "Activo",
                datos.get("fecha_estado") or hoy() if datos.get("estado") not in (None, "Activo") else None,
                datos.get("motivo_salida") or None,
                datos.get("caracteristicas") or None, datos.get("notas") or None,
                datos.get("fecha_registro") or hoy(),
            ),
        )
        nuevo = cur.lastrowid
        if datos.get("origen") == "Comprado":
            d.ejecutar(
                """INSERT INTO movimientos (animal_id, fecha, tipo, potrero_destino_id,
                       lote_destino_id, contraparte, precio, motivo)
                   VALUES (?,?,?,?,?,?,?,?)""",
                (nuevo, datos.get("fecha_nacimiento") or hoy(), "Compra",
                 datos.get("potrero_id") or None, datos.get("lote_id") or None,
                 datos.get("procedencia") or None, datos.get("precio_compra"), "Compra registrada"),
            )
    return nuevo


def actualizar_animal(animal_id: int, datos: dict, bd: Optional[BaseDatos] = None) -> None:
    d = _db(bd)
    actual = obtener_animal(animal_id, d)
    if actual is None:
        raise ValueError("El animal no existe.")
    especie_id = datos.get("especie_id", actual["especie_id"])
    nueva_madre = datos.get("madre_id", actual["madre_id"])
    nuevo_padre = datos.get("padre_id", actual["padre_id"])
    validar_padres(especie_id, nueva_madre, nuevo_padre, d)
    for pid in ("madre_id", "padre_id"):
        if datos.get(pid) == animal_id:
            raise ValueError("Un animal no puede ser su propio progenitor.")
    verificar_ciclo_genealogico(animal_id, nueva_madre, nuevo_padre, d)
    d.ejecutar(
        """UPDATE animales SET arete=?, nombre=?, especie_id=?, raza=?, sexo=?,
              fecha_nacimiento=?, origen=?, procedencia=?, madre_id=?, padre_id=?,
              lote_id=?, potrero_id=?, estado=?, fecha_estado=?, motivo_salida=?,
              caracteristicas=?, notas=?
           WHERE id=?""",
        (
            datos.get("arete", actual["arete"]) or None,
            datos.get("nombre", actual["nombre"]) or None,
            especie_id,
            datos.get("raza", actual["raza"]) or None,
            datos.get("sexo", actual["sexo"]),
            datos.get("fecha_nacimiento", actual["fecha_nacimiento"]) or None,
            datos.get("origen", actual["origen"]) or None,
            datos.get("procedencia", actual["procedencia"]) or None,
            datos.get("madre_id", actual["madre_id"]) or None,
            datos.get("padre_id", actual["padre_id"]) or None,
            datos.get("lote_id", actual["lote_id"]) or None,
            datos.get("potrero_id", actual["potrero_id"]) or None,
            datos.get("estado", actual["estado"]),
            datos.get("fecha_estado", actual["fecha_estado"]) or None,
            datos.get("motivo_salida", actual["motivo_salida"]) or None,
            datos.get("caracteristicas", actual["caracteristicas"]) or None,
            datos.get("notas", actual["notas"]) or None,
            animal_id,
        ),
    )


def dependencias_de_animal(animal_id: int, bd: Optional[BaseDatos] = None) -> List[str]:
    """Describe los registros dependientes (motivo para no eliminar)."""
    d = _db(bd)
    deps = []
    if d.escalar("SELECT COUNT(*) FROM crias WHERE animal_id=?", (animal_id,)):
        deps.append("cría registrada en partos")
    if d.escalar("SELECT COUNT(*) FROM montas WHERE hembra_id=?", (animal_id,)):
        deps.append("montas como hembra")
    if d.escalar("SELECT COUNT(*) FROM montas WHERE semental_id=?", (animal_id,)):
        deps.append("servicios como semental")
    if d.escalar("SELECT COUNT(*) FROM partos WHERE hembra_id=?", (animal_id,)):
        deps.append("partos como madre")
    if d.escalar("SELECT COUNT(*) FROM partos WHERE semental_id=?", (animal_id,)):
        deps.append("partos como semental")
    if d.escalar("SELECT COUNT(*) FROM animales WHERE madre_id=? OR padre_id=?",
                 (animal_id, animal_id)):
        deps.append("descendientes vinculados")
    return deps


def eliminar_animal(animal_id: int, bd: Optional[BaseDatos] = None) -> None:
    """Elimina SOLO si no hay dependientes (la historia nunca se borra sola)."""
    d = _db(bd)
    deps = dependencias_de_animal(animal_id, d)
    if deps:
        raise ValueError(
            "No se puede eliminar: tiene " + ", ".join(deps) +
            ". Use el estado Vendido/Fallecido/Descartado para conservar la trazabilidad."
        )
    for tabla in ("pesos", "eventos_sanidad", "movimientos"):
        d.ejecutar(f"DELETE FROM {tabla} WHERE animal_id=?", (animal_id,))
    d.ejecutar("DELETE FROM multimedia WHERE animal_id=?", (animal_id,))
    d.ejecutar("DELETE FROM animales WHERE id=?", (animal_id,))


def cambiar_estado(animal_id: int, estado: str, fecha: Optional[str] = None,
                   motivo: str = "", precio: Optional[float] = None,
                   contraparte: str = "", peso: Optional[float] = None,
                   bd: Optional[BaseDatos] = None) -> None:
    """Cambia el estado del animal y deja el movimiento correspondiente."""
    d = _db(bd)
    if estado not in ESTADOS:
        raise ValueError("Estado no válido.")
    fecha = fecha or hoy()
    d.ejecutar(
        "UPDATE animales SET estado=?, fecha_estado=?, motivo_salida=? WHERE id=?",
        (estado, fecha, motivo or None, animal_id),
    )
    tipo_map = {
        "Vendido": "Venta", "Comprado": "Compra", "Fallecido": "Muerte",
        "Trasladado": "Traslado", "Descartado": "Otro",
    }
    if estado in ("Vendido", "Fallecido", "Descartado", "Trasladado"):
        d.ejecutar(
            """INSERT INTO movimientos (animal_id, fecha, tipo, contraparte, precio,
                   peso_venta, motivo)
               VALUES (?,?,?,?,?,?,?)""",
            (animal_id, fecha, tipo_map[estado], contraparte or None, precio,
             peso, motivo or None),
        )


# ===========================================================================
# Catálogos: especies, potreros, lotes
# ===========================================================================

def especies(bd: Optional[BaseDatos] = None) -> List[dict]:
    return _db(bd).todos("SELECT * FROM especies ORDER BY nombre")


def actualizar_especie(especie_id: int, dias_gestacion: int,
                       bd: Optional[BaseDatos] = None) -> None:
    _db(bd).ejecutar("UPDATE especies SET dias_gestacion=? WHERE id=?",
                     (int(dias_gestacion), especie_id))


def especie_de(animal_id: int, bd: Optional[BaseDatos] = None) -> Optional[dict]:
    return _db(bd).uno(
        """SELECT e.* FROM especies e JOIN animales a ON a.especie_id=e.id
           WHERE a.id=?""", (animal_id,))


def potreros(bd: Optional[BaseDatos] = None) -> List[dict]:
    d = _db(bd)
    rows = d.todos(
        """SELECT p.*, (SELECT COUNT(*) FROM animales a
                        WHERE a.potrero_id=p.id AND a.estado='Activo') AS animales_activo
           FROM potreros p ORDER BY p.nombre""")
    return rows


def crear_potrero(datos: dict, bd: Optional[BaseDatos] = None) -> int:
    d = _db(bd)
    cur = d.ejecutar(
        "INSERT INTO potreros (nombre, superficie_ha, tipo, notas) VALUES (?,?,?,?)",
        (datos["nombre"], datos.get("superficie_ha"), datos.get("tipo"),
         datos.get("notas")))
    return cur.lastrowid


def actualizar_potrero(potrero_id: int, datos: dict, bd: Optional[BaseDatos] = None) -> None:
    d = _db(bd)
    d.ejecutar(
        "UPDATE potreros SET nombre=?, superficie_ha=?, tipo=?, notas=?, activo=? WHERE id=?",
        (datos["nombre"], datos.get("superficie_ha"), datos.get("tipo"),
         datos.get("notas"), 1 if datos.get("activo", True) else 0, potrero_id))


def lotes(bd: Optional[BaseDatos] = None) -> List[dict]:
    return _db(bd).todos(
        """SELECT l.*, (SELECT COUNT(*) FROM animales a
                        WHERE a.lote_id=l.id AND a.estado='Activo') AS animales_activo
           FROM lotes l ORDER BY l.nombre""")


def crear_lote(datos: dict, bd: Optional[BaseDatos] = None) -> int:
    d = _db(bd)
    cur = d.ejecutar("INSERT INTO lotes (nombre, descripcion) VALUES (?,?)",
                     (datos["nombre"], datos.get("descripcion")))
    return cur.lastrowid


def actualizar_lote(lote_id: int, datos: dict, bd: Optional[BaseDatos] = None) -> None:
    _db(bd).ejecutar("UPDATE lotes SET nombre=?, descripcion=?, activo=? WHERE id=?",
                     (datos["nombre"], datos.get("descripcion"),
                      1 if datos.get("activo", True) else 0, lote_id))


def trasladar_animales(ids_animales: Iterable[int], fecha: str,
                       potrero_destino_id: Optional[int] = None,
                       lote_destino_id: Optional[int] = None,
                       notas: str = "", bd: Optional[BaseDatos] = None) -> int:
    """Traslado por lotes: actualiza ubicación y registra el movimiento."""
    d = _db(bd)
    n = 0
    for aid in ids_animales:
        a = obtener_animal(aid, d)
        if a is None:
            continue
        d.ejecutar(
            """INSERT INTO movimientos (animal_id, fecha, tipo, potrero_origen_id,
                   potrero_destino_id, lote_destino_id, motivo)
               VALUES (?,?,?,?,?,?,?)""",
            (aid, fecha, "Traslado", a["potrero_id"], potrero_destino_id,
             lote_destino_id, notas or "Traslado de potrero/lote"))
        d.ejecutar(
            "UPDATE animales SET potrero_id=COALESCE(?,potrero_id), lote_id=COALESCE(?,lote_id) WHERE id=?",
            (potrero_destino_id, lote_destino_id, aid))
        n += 1
    return n


# ===========================================================================
# Reproducción: montas, diagnósticos, partos, crías
# ===========================================================================

_SELECT_MONTAS = """
SELECT m.*, a.arete AS hembra_arete, a.nombre AS hembra_nombre,
       a.raza AS hembra_raza, e.nombre AS especie_nombre, e.dias_gestacion,
       s.arete AS semental_arete, s.nombre AS semental_nombre
FROM montas m
JOIN animales a ON a.id = m.hembra_id
LEFT JOIN especies e ON e.id = a.especie_id
LEFT JOIN animales s ON s.id = m.semental_id
"""


def montas(hembra_id=None, semental_id=None, desde=None, hasta=None,
           bd: Optional[BaseDatos] = None) -> List[dict]:
    d = _db(bd)
    where, params = [], []
    if hembra_id:
        where.append("m.hembra_id=?"); params.append(hembra_id)
    if semental_id:
        where.append("m.semental_id=?"); params.append(semental_id)
    if desde:
        where.append("m.fecha_monta>=?"); params.append(desde)
    if hasta:
        where.append("m.fecha_monta<=?"); params.append(hasta)
    sql = _SELECT_MONTAS
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY m.fecha_monta DESC, m.id DESC"
    return d.todos(sql, tuple(params))


def obtener_monta(monta_id: int, bd: Optional[BaseDatos] = None) -> Optional[dict]:
    return _db(bd).uno(_SELECT_MONTAS + " WHERE m.id=?", (monta_id,))


def crear_monta(datos: dict, bd: Optional[BaseDatos] = None) -> int:
    d = _db(bd)
    if not datos.get("hembra_id"):
        raise ValueError("Seleccione la hembra servida.")
    if not datos.get("semental_id") and not datos.get("semental_externo"):
        raise ValueError("Registre el semental del rancho o el nombre del semental externo.")
    cur = d.ejecutar(
        """INSERT INTO montas (hembra_id, semental_id, semental_externo, fecha_monta,
               tipo, pajilla, raza_semen, inseminador, notas)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        (datos["hembra_id"], datos.get("semental_id") or None,
         datos.get("semental_externo") or None, datos["fecha_monta"],
         datos.get("tipo") or "Monta natural", datos.get("pajilla") or None,
         datos.get("raza_semen") or None, datos.get("inseminador") or None,
         datos.get("notas") or None))
    return cur.lastrowid


def diagnosticos(monta_id=None, hembra_id=None, bd: Optional[BaseDatos] = None) -> List[dict]:
    d = _db(bd)
    where, params = [], []
    if monta_id:
        where.append("dg.monta_id=?"); params.append(monta_id)
    if hembra_id:
        where.append("dg.hembra_id=?"); params.append(hembra_id)
    sql = """SELECT dg.*, m.fecha_monta, s.arete AS semental_arete, s.nombre AS semental_nombre,
             m.semental_externo, a.arete AS hembra_arete, a.nombre AS hembra_nombre
             FROM diagnosticos dg
             JOIN montas m ON m.id=dg.monta_id
             LEFT JOIN animales s ON s.id=m.semental_id
             JOIN animales a ON a.id=dg.hembra_id"""
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY dg.fecha DESC, dg.id DESC"
    return d.todos(sql, tuple(params))


def crear_diagnostico(datos: dict, bd: Optional[BaseDatos] = None) -> int:
    d = _db(bd)
    m = obtener_monta(datos["monta_id"], d)
    if m is None:
        raise ValueError("La monta no existe.")
    cur = d.ejecutar(
        """INSERT INTO diagnosticos (monta_id, hembra_id, fecha, resultado, metodo,
               dias_gestacion, notas) VALUES (?,?,?,?,?,?,?)""",
        (m["id"], m["hembra_id"], datos["fecha"], datos["resultado"],
         datos.get("metodo") or None, datos.get("dias_gestacion"),
         datos.get("notas") or None))
    return cur.lastrowid


_SELECT_PARTOS = """
SELECT pt.*, a.arete AS hembra_arete, a.nombre AS hembra_nombre,
       s.arete AS semental_arete, s.nombre AS semental_nombre,
       (SELECT COUNT(*) FROM crias c WHERE c.parto_id=pt.id) AS n_crias,
       (SELECT COUNT(*) FROM crias c WHERE c.parto_id=pt.id AND c.estado='Viva') AS n_vivas,
       (SELECT COUNT(*) FROM crias c WHERE c.parto_id=pt.id AND c.estado='Muerta') AS n_muertas
FROM partos pt
JOIN animales a ON a.id = pt.hembra_id
LEFT JOIN animales s ON s.id = pt.semental_id
"""


def partos(hembra_id=None, desde=None, hasta=None, bd: Optional[BaseDatos] = None) -> List[dict]:
    d = _db(bd)
    where, params = [], []
    if hembra_id:
        where.append("pt.hembra_id=?"); params.append(hembra_id)
    if desde:
        where.append("pt.fecha_parto>=?"); params.append(desde)
    if hasta:
        where.append("pt.fecha_parto<=?"); params.append(hasta)
    sql = _SELECT_PARTOS
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY pt.fecha_parto DESC, pt.id DESC"
    return d.todos(sql, tuple(params))


def obtener_parto(parto_id: int, bd: Optional[BaseDatos] = None) -> Optional[dict]:
    return _db(bd).uno(_SELECT_PARTOS + " WHERE pt.id=?", (parto_id,))


def crear_parto(datos: dict, crias: Optional[List[dict]] = None,
                bd: Optional[BaseDatos] = None) -> int:
    """Registra un parto y sus crías. Una cría con `registrar=True` se da de alta
    como animal (madre/padre y especie heredados, fecha de nacimiento = parto)."""
    d = _db(bd)
    hembra = obtener_animal(datos["hembra_id"], d)
    if hembra is None:
        raise ValueError("La madre no existe.")
    if not datos.get("fecha_parto"):
        raise ValueError("La fecha del parto es obligatoria.")
    monta_id = datos.get("monta_id") or None
    semental_id = datos.get("semental_id")
    if monta_id and not semental_id:
        m = obtener_monta(monta_id, d)
        if m:
            semental_id = m["semental_id"] or None
    with d.transaccion():
        cur = d.ejecutar(
            """INSERT INTO partos (hembra_id, monta_id, semental_id, fecha_parto,
                   tipo_parto, asistencia, notas) VALUES (?,?,?,?,?,?,?)""",
            (datos["hembra_id"], monta_id, semental_id, datos["fecha_parto"],
             datos.get("tipo_parto") or "Normal", datos.get("asistencia") or None,
             datos.get("notas") or None))
        parto_id = cur.lastrowid
        for c in (crias or []):
            animal_cria = None
            if c.get("registrar"):
                animal_cria = d.ejecutar(
                    """INSERT INTO animales (arete, nombre, especie_id, raza, sexo,
                        fecha_nacimiento, origen, madre_id, padre_id, lote_id,
                        potrero_id, estado, fecha_registro)
                       VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (c.get("arete") or None, c.get("nombre") or None,
                     hembra["especie_id"], hembra["raza"], c.get("sexo") or None,
                     datos["fecha_parto"], "Nacido en rancho", hembra["id"],
                     semental_id, hembra["lote_id"], hembra["potrero_id"],
                     "Activo", hoy())).lastrowid
            d.ejecutar(
                """INSERT INTO crias (parto_id, animal_id, arete, nombre, sexo,
                    peso_nacimiento, estado, destino, notas)
                   VALUES (?,?,?,?,?,?,?,?,?)""",
                (parto_id, animal_cria, c.get("arete") or None, c.get("nombre") or None,
                 c.get("sexo") or None, c.get("peso_nacimiento"), c.get("estado") or "Viva",
                 c.get("destino") or None, c.get("notas") or None))
    return parto_id


def crias_de_parto(parto_id: int, bd: Optional[BaseDatos] = None) -> List[dict]:
    return _db(bd).todos(
        "SELECT * FROM crias WHERE parto_id=? ORDER BY id", (parto_id,))


# ===========================================================================
# Pesos y GPD
# ===========================================================================

def pesos(animal_id=None, desde=None, hasta=None, bd: Optional[BaseDatos] = None) -> List[dict]:
    d = _db(bd)
    where, params = [], []
    if animal_id:
        where.append("w.animal_id=?"); params.append(animal_id)
    if desde:
        where.append("w.fecha>=?"); params.append(desde)
    if hasta:
        where.append("w.fecha<=?"); params.append(hasta)
    sql = """SELECT w.*, a.arete, a.nombre FROM pesos w
             JOIN animales a ON a.id=w.animal_id"""
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY w.fecha DESC, w.id DESC"
    return d.todos(sql, tuple(params))


def crear_peso(animal_id: int, fecha: str, peso_kg: float,
               condicion_corporal=None, notas: str = "",
               bd: Optional[BaseDatos] = None) -> int:
    d = _db(bd)
    if peso_kg is None or peso_kg <= 0:
        raise ValueError("El peso debe ser mayor que cero.")
    cur = d.ejecutar(
        "INSERT INTO pesos (animal_id, fecha, peso_kg, condicion_corporal, notas) VALUES (?,?,?,?,?)",
        (animal_id, fecha, float(peso_kg), condicion_corporal, notas or None))
    return cur.lastrowid


# ===========================================================================
# Sanidad
# ===========================================================================

_SELECT_SANIDAD = """
SELECT s.*, a.arete, a.nombre FROM eventos_sanidad s
JOIN animales a ON a.id = s.animal_id
"""


def eventos_sanidad(animal_id=None, tipo=None, desde=None, hasta=None,
                    proximos=None, bd: Optional[BaseDatos] = None) -> List[dict]:
    """`proximos='dias'` filtra eventos con fecha_proxima en los próximos días."""
    d = _db(bd)
    where, params = [], []
    if animal_id:
        where.append("s.animal_id=?"); params.append(animal_id)
    if tipo:
        where.append("s.tipo=?"); params.append(tipo)
    if desde:
        where.append("s.fecha>=?"); params.append(desde)
    if hasta:
        where.append("s.fecha<=?"); params.append(hasta)
    sql = _SELECT_SANIDAD
    if where:
        sql += " WHERE " + " AND ".join(where)
    if proximos:
        dias = int(proximos)
        sql += (" AND s.fecha_proxima IS NOT NULL" if where else
                " WHERE s.fecha_proxima IS NOT NULL")
        sql += " AND s.fecha_proxima <= date(?, ?)"
        params.append(hoy())
        params.append(f"+{dias} days")
        sql += " ORDER BY s.fecha_proxima ASC"
    else:
        sql += " ORDER BY s.fecha DESC, s.id DESC"
    return d.todos(sql, tuple(params))


def crear_evento_sanidad(datos: dict, bd: Optional[BaseDatos] = None) -> int:
    d = _db(bd)
    if not datos.get("animal_id"):
        raise ValueError("Seleccione el animal.")
    if not datos.get("concepto"):
        raise ValueError("Escriba el concepto (vacuna, producto o enfermedad).")
    cur = d.ejecutar(
        """INSERT INTO eventos_sanidad (animal_id, fecha, tipo, concepto, producto,
               dosis, via, lote_producto, veterinario, costo, dias_retiro,
               fecha_proxima, estado, notas)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (datos["animal_id"], datos.get("fecha") or hoy(), datos.get("tipo") or "Vacuna",
         datos["concepto"], datos.get("producto") or None, datos.get("dosis") or None,
         datos.get("via") or None, datos.get("lote_producto") or None,
         datos.get("veterinario") or None, datos.get("costo"),
         datos.get("dias_retiro"), datos.get("fecha_proxima") or None,
         "Programado" if datos.get("estado") == "Programado" else "Completado",
         datos.get("notas") or None))
    return cur.lastrowid


def eventos_sanidad_lote(ids_animales: Iterable[int], datos: dict,
                         bd: Optional[BaseDatos] = None) -> int:
    """Aplica un mismo evento sanitario a varios animales (captura por lotes)."""
    n = 0
    for aid in ids_animales:
        d2 = dict(datos)
        d2["animal_id"] = aid
        crear_evento_sanidad(d2, bd)
        n += 1
    return n


# ===========================================================================
# Movimientos (compras, ventas, traslados, muertes)
# ===========================================================================

def movimientos(animal_id=None, tipo=None, desde=None, hasta=None,
                bd: Optional[BaseDatos] = None) -> List[dict]:
    d = _db(bd)
    where, params = [], []
    if animal_id:
        where.append("mv.animal_id=?"); params.append(animal_id)
    if tipo:
        where.append("mv.tipo=?"); params.append(tipo)
    if desde:
        where.append("mv.fecha>=?"); params.append(desde)
    if hasta:
        where.append("mv.fecha<=?"); params.append(hasta)
    sql = """SELECT mv.*, a.arete, a.nombre, a.raza,
             po.nombre AS potrero_origen, pd.nombre AS potrero_destino
             FROM movimientos mv JOIN animales a ON a.id=mv.animal_id
             LEFT JOIN potreros po ON po.id=mv.potrero_origen_id
             LEFT JOIN potreros pd ON pd.id=mv.potrero_destino_id"""
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY mv.fecha DESC, mv.id DESC"
    return d.todos(sql, tuple(params))


def ventas_del_ano(bd: Optional[BaseDatos] = None) -> dict:
    d = _db(bd)
    ano = date.today().year
    fila = d.uno(
        """SELECT COUNT(*) AS cabezas, COALESCE(SUM(precio),0) AS importe
           FROM movimientos WHERE tipo='Venta' AND strftime('%Y', fecha)=?""",
        (str(ano),))
    return {"cabezas": fila["cabezas"], "importe": fila["importe"], "ano": ano}


# ===========================================================================
# Multimedia local
# ===========================================================================

def agregar_multimedia(animal_id: int, ruta_origen: str, tipo: str = "Fotografía",
                       descripcion: str = "", fecha: Optional[str] = None,
                       bd: Optional[BaseDatos] = None) -> int:
    """Copia el archivo a la carpeta local de datos y registra la referencia."""
    d = _db(bd)
    origen = Path(ruta_origen)
    if not origen.exists():
        raise FileNotFoundError(f"El archivo no existe: {origen}")
    config.asegurar_carpetas()
    destino = config.media_dir() / f"a{animal_id}"
    destino.mkdir(parents=True, exist_ok=True)
    nombre = f"{uuid.uuid4().hex[:12]}{origen.suffix.lower()}"
    shutil.copy2(origen, destino / nombre)
    rel = f"media/a{animal_id}/{nombre}"
    cur = d.ejecutar(
        """INSERT INTO multimedia (animal_id, tipo, archivo, descripcion, fecha, fecha_registro)
           VALUES (?,?,?,?,?,?)""",
        (animal_id, tipo or "Fotografía", rel, descripcion or None,
         fecha or hoy(), hoy()))
    if tipo == "Fotografía" and not obtener_animal(animal_id, d).get("foto"):
        d.ejecutar("UPDATE animales SET foto=? WHERE id=?", (rel, animal_id))
    return cur.lastrowid


def eliminar_multimedia(media_id: int, bd: Optional[BaseDatos] = None) -> None:
    d = _db(bd)
    m = d.uno("SELECT * FROM multimedia WHERE id=?", (media_id,))
    if m is None:
        return
    archivo = config.datos_dir() / m["archivo"]
    try:
        archivo.unlink()
    except OSError:
        pass
    d.ejecutar("DELETE FROM multimedia WHERE id=?", (media_id,))


def multimedia_de(animal_id: int, bd: Optional[BaseDatos] = None) -> List[dict]:
    return _db(bd).todos(
        "SELECT * FROM multimedia WHERE animal_id=? ORDER BY fecha_registro DESC, id DESC",
        (animal_id,))


def ruta_archivo(rel: str) -> Path:
    return config.datos_dir() / rel


# ===========================================================================
# Línea de tiempo (trazabilidad completa del animal)
# ===========================================================================

def linea_de_tiempo(animal_id: int, bd: Optional[BaseDatos] = None) -> List[dict]:
    """Todos los acontecimientos de la vida del animal, cronológicos.
    Nunca se descarta el historial: incluye nacimiento/compra, montas,
    diagnósticos, partos, pesos, sanidad, traslados, venta y muerte."""
    d = _db(bd)
    ev: List[dict] = []
    a = obtener_animal(animal_id, d)
    if a is None:
        return ev
    if a["fecha_nacimiento"]:
        ev.append(dict(fecha=a["fecha_nacimiento"], tipo="Nacimiento",
                       titulo=f"Nació en el rancho ({a.get('especie_nombre') or ''})",
                       detalle=f"Madre: {a.get('madre_nombre') or '—'} · Padre: {a.get('padre_nombre') or '—'}"))
    elif a["origen"]:
        ev.append(dict(fecha=a["fecha_registro"], tipo="Registro",
                       titulo=f"Registrado en el sistema (origen: {a['origen']})",
                       detalle=f"Procedencia: {a.get('procedencia') or '—'}"))
    for m in d.todos(
            """SELECT m.*, s.arete AS s_a, s.nombre AS s_n FROM montas m
               LEFT JOIN animales s ON s.id=m.semental_id
               WHERE m.hembra_id=? OR m.semental_id=?""", (animal_id, animal_id)):
        if m["hembra_id"] == animal_id:
            semental = m["semental_externo"] or (m["s_n"] or m["s_a"] or "semental externo")
            ev.append(dict(fecha=m["fecha_monta"], tipo="Monta",
                           titulo=f"Servicio ({m['tipo']})",
                           detalle=f"Semental: {semental}"))
        else:
            ev.append(dict(fecha=m["fecha_monta"], tipo="Monta",
                           titulo=f"Sirvió a {m['s_a'] or m['s_n']}",
                           detalle=f"Tipo: {m['tipo']}"))
    for dg in d.todos(
            """SELECT dg.*, m.semental_externo, s.nombre AS s_n, s.arete AS s_a
               FROM diagnosticos dg JOIN montas m ON m.id=dg.monta_id
               LEFT JOIN animales s ON s.id=m.semental_id
               WHERE dg.hembra_id=?""", (animal_id,)):
        ev.append(dict(fecha=dg["fecha"], tipo="Diagnóstico",
                       titulo=f"Diagnóstico de gestación: {dg['resultado']}",
                       detalle=f"{dg.get('metodo') or ''} · semental: {dg['semental_externo'] or dg['s_n'] or dg['s_a'] or '—'}"))
    for pt in d.todos(
            """SELECT pt.*, s.nombre AS s_n, s.arete AS s_a FROM partos pt
               LEFT JOIN animales s ON s.id=pt.semental_id
               WHERE pt.hembra_id=? OR pt.semental_id=?""", (animal_id, animal_id)):
        if pt["hembra_id"] == animal_id:
            ev.append(dict(fecha=pt["fecha_parto"], tipo="Parto",
                           titulo=f"Parto {pt['tipo_parto'] or ''}".strip(),
                           detalle=f"{pt['n_crias']} cría(s) · {pt['n_vivas']} vivas"))
        else:
            ev.append(dict(fecha=pt["fecha_parto"], tipo="Parto",
                           titulo=f"Descendencia nacida de {pt['hembra_arete'] or pt['hembra_nombre']}",
                           detalle=f"{pt['n_crias']} cría(s)"))
    for w in d.todos("SELECT * FROM pesos WHERE animal_id=?", (animal_id,)):
        ev.append(dict(fecha=w["fecha"], tipo="Peso",
                       titulo=f"Peso: {w['peso_kg']:.0f} kg",
                       detalle=f"Condición corporal: {w['condicion_corporal'] or '—'}"))
    for s in d.todos("SELECT * FROM eventos_sanidad WHERE animal_id=?", (animal_id,)):
        det = s["producto"] or ""
        ev.append(dict(fecha=s["fecha"], tipo="Sanidad",
                       titulo=f"{s['tipo']}: {s['concepto']}",
                       detalle=det + (f" · próxima: {fTexto(s['fecha_proxima'])}" if s["fecha_proxima"] else "")))
    for mv in d.todos("SELECT * FROM movimientos WHERE animal_id=?", (animal_id,)):
        ev.append(dict(fecha=mv["fecha"], tipo="Movimiento",
                       titulo=f"{mv['tipo']}",
                       detalle=(mv["motivo"] or "") + (f" · {mv['contraparte']}" if mv["contraparte"] else "")))
    ev.sort(key=lambda e: (e["fecha"] or "", e["tipo"]), reverse=True)
    return ev


# ===========================================================================
# Configuración y alertas
# ===========================================================================

def obtener_config(clave: str, default: str = "", bd: Optional[BaseDatos] = None) -> str:
    v = _db(bd).escalar("SELECT valor FROM configuracion WHERE clave=?", (clave,))
    return v if v is not None else default


def fijar_config(clave: str, valor: str, bd: Optional[BaseDatos] = None) -> None:
    _db(bd).ejecutar(
        "INSERT INTO configuracion (clave, valor) VALUES (?,?) "
        "ON CONFLICT(clave) DO UPDATE SET valor=excluded.valor", (clave, str(valor)))


def alertas_config(bd: Optional[BaseDatos] = None) -> List[dict]:
    return _db(bd).todos("SELECT * FROM alertas_config ORDER BY clave")


def actualizar_alerta(clave: str, activa: bool, dias: int,
                      bd: Optional[BaseDatos] = None) -> None:
    _db(bd).ejecutar(
        "UPDATE alertas_config SET activa=?, dias_anticipacion=? WHERE clave=?",
        (1 if activa else 0, int(dias), clave))


def config_alerta(clave: str, bd: Optional[BaseDatos] = None) -> dict:
    fila = _db(bd).uno("SELECT * FROM alertas_config WHERE clave=?", (clave,))
    if fila is None:
        return dict(clave=clave, dias_anticipacion=30, activa=1)
    return fila


# ===========================================================================
# KPIs del panel y búsqueda global
# ===========================================================================

def kpis_panel(bd: Optional[BaseDatos] = None) -> dict:
    d = _db(bd)
    total = d.escalar("SELECT COUNT(*) FROM animales WHERE estado='Activo'")
    hembras = d.escalar("SELECT COUNT(*) FROM animales WHERE estado='Activo' AND sexo='H'")
    machos = d.escalar("SELECT COUNT(*) FROM animales WHERE estado='Activo' AND sexo='M'")
    kpi_partos = d.escalar(
        "SELECT COUNT(*) FROM partos WHERE fecha_parto>=date('now','localtime','-30 days')")
    ventas = ventas_del_ano(d)
    return dict(total=total, hembras=hembras, machos=machos,
                partos_30=kpi_partos, ventas_cabezas=ventas["cabezas"],
                ventas_importe=ventas["importe"], ano=ventas["ano"])


def ultimos_eventos(limite: int = 12, bd: Optional[BaseDatos] = None) -> List[dict]:
    """Actividad reciente global para el panel."""
    d = _db(bd)
    filas = d.todos(
        """SELECT 'Peso' AS fuente, w.fecha AS fecha, a.id AS animal_id, a.arete,
                  a.nombre, w.peso_kg AS dato
           FROM pesos w JOIN animales a ON a.id=w.animal_id
           UNION ALL
           SELECT 'Sanidad', s.fecha, a.id, a.arete, a.nombre, s.concepto
           FROM eventos_sanidad s JOIN animales a ON a.id=s.animal_id
           UNION ALL
           SELECT 'Parto', pt.fecha_parto, pt.hembra_id, a.arete, a.nombre, pt.tipo_parto
           FROM partos pt JOIN animales a ON a.id=pt.hembra_id
           UNION ALL
           SELECT 'Monta', m.fecha_monta, m.hembra_id, a.arete, a.nombre, m.tipo
           FROM montas m JOIN animales a ON a.id=m.hembra_id
           UNION ALL
           SELECT 'Movimiento', mv.fecha, mv.animal_id, a.arete, a.nombre, mv.tipo
           FROM movimientos mv JOIN animales a ON a.id=mv.animal_id
           ORDER BY fecha DESC LIMIT ?""", (limite,))
    return filas


def buscar_global(texto: str, bd: Optional[BaseDatos] = None) -> List[dict]:
    return animales({"texto": texto}, bd)
