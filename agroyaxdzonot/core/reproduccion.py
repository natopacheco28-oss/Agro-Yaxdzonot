"""Control reproductivo: estados de las hembras, fechas probables de parto,
gestaciones activas, resúmenes consolidados y ganancia diaria de peso.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import List, Optional

from agroyaxdzonot.db import bd as bd_activa, BaseDatos
from agroyaxdzonot.core import repos


def _db(bd: Optional[BaseDatos]) -> BaseDatos:
    return bd if bd is not None else bd_activa()


def _fecha(valor: str) -> date:
    return datetime.strptime(str(valor)[:10], "%Y-%m-%d").date()


def dias_gestacion(especie_id: int, bd: Optional[BaseDatos] = None) -> int:
    fila = _db(bd).uno("SELECT dias_gestacion FROM especies WHERE id=?", (especie_id,))
    return fila["dias_gestacion"] if fila else 283


def fecha_probable_parto(fecha_monta: str, especie_id: int,
                         bd: Optional[BaseDatos] = None) -> str:
    """Fecha estimada de parto = monta + días de gestación de la especie."""
    return (_fecha(fecha_monta) + timedelta(days=dias_gestacion(especie_id, bd))).isoformat()


def ultima_monta(hembra_id: int, bd: Optional[BaseDatos] = None) -> Optional[dict]:
    return _db(bd).uno(
        "SELECT * FROM montas WHERE hembra_id=? ORDER BY fecha_monta DESC, id DESC LIMIT 1",
        (hembra_id,))


def estado_hembra(hembra_id: int, bd: Optional[BaseDatos] = None) -> dict:
    """Estado del ciclo reproductivo actual de una hembra (deriva de las tablas).

    Devuelve: estado, monta, diagnostico, fecha_probable, dias_gestacion,
    dias_para_parto y especie.
    """
    d = _db(bd)
    hembra = repos.obtener_animal(hembra_id, d)
    if hembra is None:
        raise ValueError("La hembra no existe.")
    base = dict(estado="Sin servicio", monta=None, diagnostico=None,
                fecha_probable=None, dias_gestacion=None, dias_para_parto=None,
                especie=hembra["especie_nombre"])
    if hembra["sexo"] != "H":
        base["estado"] = "Macho"
        return base
    m = ultima_monta(hembra_id, d)
    if m is None:
        return base
    base["monta"] = m
    parto = d.uno(
        "SELECT * FROM partos WHERE hembra_id=? AND fecha_parto>=? "
        "ORDER BY fecha_parto DESC LIMIT 1", (hembra_id, m["fecha_monta"]))
    if parto is not None:
        base["estado"] = "Parida"
        base["fecha_probable"] = None
        return base
    diag = d.uno(
        "SELECT * FROM diagnosticos WHERE monta_id=? ORDER BY fecha DESC, id DESC LIMIT 1",
        (m["id"],))
    base["diagnostico"] = diag
    hoyd = date.today()
    monta_fecha = _fecha(m["fecha_monta"])
    dias = (hoyd - monta_fecha).days
    if diag is not None and diag["resultado"] == "Positiva":
        probable = fecha_probable_parto(m["fecha_monta"], hembra["especie_id"], d)
        base["estado"] = "Gestante"
        base["fecha_probable"] = probable
        base["dias_gestacion"] = min(dias, dias_gestacion(hembra["especie_id"], d))
        base["dias_para_parto"] = (_fecha(probable) - hoyd).days
    elif diag is not None and diag["resultado"] == "Dudosa":
        base["estado"] = "Por confirmar"
        base["fecha_probable"] = fecha_probable_parto(m["fecha_monta"], hembra["especie_id"], d)
        base["dias_gestacion"] = dias
    elif diag is not None and diag["resultado"] in ("Negativa", "Repetida"):
        base["estado"] = "Vacía"
    else:
        base["estado"] = "Pendiente de diagnóstico"
        base["dias_gestacion"] = dias
    return base


def gestaciones_activas(bd: Optional[BaseDatos] = None) -> List[dict]:
    """Hembras activas gestantes, con días y fecha probable."""
    d = _db(bd)
    hembras = d.todos(
        """SELECT id FROM animales WHERE sexo='H' AND estado='Activo'
           ORDER BY arete, nombre""")
    salida = []
    for h in hembras:
        e = estado_hembra(h["id"], d)
        if e["estado"] == "Gestante":
            m = e["monta"]
            semental = (m["semental_externo"] or "").strip()
            if m["semental_id"]:
                s = repos.obtener_animal(m["semental_id"], d)
                etiqueta = (s["arete"] or "").strip()
                nombre = (s["nombre"] or "").strip()
                semental = " ".join(x for x in (etiqueta, nombre) if x) or "Semental del rancho"
            salida.append(dict(
                hembra_id=h["id"], hembra=repos.obtener_animal(h["id"], d),
                semental=semental,
                semental_id=m["semental_id"], fecha_monta=m["fecha_monta"],
                dias_gestacion=e["dias_gestacion"],
                fecha_probable=e["fecha_probable"],
                dias_para_parto=e["dias_para_parto"]))
    salida.sort(key=lambda g: g["fecha_probable"])
    for g in salida:
        a = g["hembra"]
        g["arete"] = a["arete"]
        g["hembra_nombre"] = a["nombre"]
    return salida


def proximos_partos(dias: int = 30, bd: Optional[BaseDatos] = None) -> List[dict]:
    return [g for g in gestaciones_activas(bd)
            if g["dias_para_parto"] is not None and g["dias_para_parto"] <= dias]


def diagnosticos_pendientes(bd: Optional[BaseDatos] = None) -> List[dict]:
    """Montas sin diagnóstico cuyo tiempo mínimo de palpación ya pasó (45 días)."""
    d = _db(bd)
    config_diag = repos.config_alerta("diagnostico_pendiente", d)
    dias_min = config_diag["dias_anticipacion"]
    filas = d.todos(
        """SELECT m.*, a.arete AS hembra_arete, a.nombre AS hembra_nombre,
                  (SELECT COUNT(*) FROM diagnosticos dg WHERE dg.monta_id=m.id) AS n_diag
           FROM montas m JOIN animales a ON a.id=m.hembra_id
           WHERE a.estado='Activo'
             AND NOT EXISTS (SELECT 1 FROM diagnosticos dg WHERE dg.monta_id=m.id
                             AND dg.resultado IN ('Positiva','Negativa'))
             AND NOT EXISTS (SELECT 1 FROM partos pt WHERE pt.hembra_id=m.hembra_id
                             AND pt.fecha_parto>=m.fecha_monta)
             AND m.fecha_monta <= date(?, '-{} days')""".format(dias_min),
        (repos.hoy(),))
    salida = []
    for m in filas:
        e = estado_hembra(m["hembra_id"], d)
        if e["estado"] in ("Pendiente de diagnóstico", "Por confirmar"):
            salida.append(m)
    return salida


# ---------------------------------------------------------------------------
# Historial reproductivo consolidado
# ---------------------------------------------------------------------------

def partos_de_vaca(hembra_id: int, bd: Optional[BaseDatos] = None) -> List[dict]:
    """Tabla cronológica de partos de una vaca con sus crías."""
    d = _db(bd)
    lista = repos.partos(hembra_id=hembra_id, bd=d)
    for p in lista:
        p["crias"] = repos.crias_de_parto(p["id"], d)
    lista.sort(key=lambda p: p["fecha_parto"])
    return lista


def resumen_vaca(hembra_id: int, bd: Optional[BaseDatos] = None) -> dict:
    """Rendimiento reproductivo consolidado de una vaca."""
    d = _db(bd)
    partos_lista = partos_de_vaca(hembra_id, d)
    n = len(partos_lista)
    vivas = muertas = 0
    pesos_nac = []
    for p in partos_lista:
        for c in p["crias"]:
            if c["estado"] == "Viva":
                vivas += 1
            elif c["estado"] == "Muerta":
                muertas += 1
            if c["peso_nacimiento"]:
                pesos_nac.append(c["peso_nacimiento"])
    intervalos = []
    for i in range(1, n):
        try:
            dias = (_fecha(partos_lista[i]["fecha_parto"])
                    - _fecha(partos_lista[i - 1]["fecha_parto"])).days
            intervalos.append(dias)
        except ValueError:
            pass
    est = estado_hembra(hembra_id, d)
    return dict(
        n_partos=n, crias_vivas=vivas, crias_muertas=muertas,
        total_crias=vivas + muertas,
        intervalo_promedio=(sum(intervalos) / len(intervalos)) if intervalos else None,
        ultimo_intervalo=intervalos[-1] if intervalos else None,
        peso_nacimiento_promedio=(sum(pesos_nac) / len(pesos_nac)) if pesos_nac else None,
        estado=est["estado"], fecha_probable=est["fecha_probable"],
        partos=partos_lista,
    )


def resumen_hembras(bd: Optional[BaseDatos] = None) -> List[dict]:
    """Resumen comparable de todas las hembras activas."""
    d = _db(bd)
    salida = []
    for h in d.todos("SELECT id, arete, nombre, raza FROM animales WHERE sexo='H' AND estado='Activo'"):
        r = resumen_vaca(h["id"], d)
        r["arete"] = h["arete"]
        r["nombre"] = h["nombre"]
        r["raza"] = h["raza"]
        r["id"] = h["id"]
        salida.append(r)
    return salida


def resumen_sementales(bd: Optional[BaseDatos] = None) -> List[dict]:
    """Estadísticas por semental del rancho (machos)."""
    d = _db(bd)
    salida = []
    machos = d.todos(
        "SELECT id, arete, nombre, raza, estado FROM animales WHERE sexo='M' ORDER BY arete")
    for m in machos:
        servicios = d.escalar(
            "SELECT COUNT(*) FROM montas WHERE semental_id=?", (m["id"],))
        hembras = d.escalar(
            "SELECT COUNT(DISTINCT hembra_id) FROM montas WHERE semental_id=?", (m["id"],))
        partos_f = d.todos(
            "SELECT id, hembra_id FROM partos WHERE semental_id=?", (m["id"],))
        descendientes = d.escalar(
            "SELECT COUNT(*) FROM animales WHERE madre_id=? OR padre_id=?",
            (m["id"], m["id"]))
        crias_vivas = crias_muertas = 0
        for pt in partos_f:
            fila = d.uno(
                """SELECT
                     SUM(CASE WHEN estado='Viva' THEN 1 ELSE 0 END) AS vivas,
                     SUM(CASE WHEN estado='Muerta' THEN 1 ELSE 0 END) AS muertas
                   FROM crias WHERE parto_id=?""", (pt["id"],))
            crias_vivas += fila["vivas"] or 0
            crias_muertas += fila["muertas"] or 0
        salida.append(dict(
            id=m["id"], arete=m["arete"], nombre=m["nombre"], raza=m["raza"],
            estado=m["estado"], servicios=servicios, hembras_atendidas=hembras,
            descendientes=descendientes, crias_vivas=crias_vivas,
            crias_muertas=crias_muertas))
    salida.sort(key=lambda s: -(s["servicios"] or 0))
    return salida


def cruzamientos(bd: Optional[BaseDatos] = None) -> List[dict]:
    """Registro de cruzamientos: combinaciones raza de la madre × raza/semen del semental."""
    d = _db(bd)
    filas = d.todos(
        """SELECT a.raza AS raza_madre,
                  COALESCE(s.raza, m.raza_semen, 'Externo sin raza') AS raza_semental,
                  COUNT(*) AS montas,
                  SUM(CASE WHEN pt.id IS NOT NULL THEN 1 ELSE 0 END) AS partos
           FROM montas m
           JOIN animales a ON a.id=m.hembra_id
           LEFT JOIN animales s ON s.id=m.semental_id
           LEFT JOIN partos pt ON pt.monta_id=m.id
           GROUP BY a.raza, raza_semental
           ORDER BY montas DESC""")
    return filas


# ---------------------------------------------------------------------------
# Pesos: ganancia diaria promedio (GPD)
# ---------------------------------------------------------------------------

def gpd_entre(peso1: float, peso2: float, dias: int) -> Optional[float]:
    if dias <= 0:
        return None
    return (peso2 - peso1) / dias


def gpd_animal(animal_id: int, bd: Optional[BaseDatos] = None) -> dict:
    """GPD entre pesajes consecutivos y promedio del animal.
    Devuelve: lista, promedio (kg/día), último gpd, ultimo_peso, ganancia_total."""
    d = _db(bd)
    filas = repos.pesos(animal_id=animal_id, bd=d)
    filas.sort(key=lambda w: w["fecha"])
    lista = []
    total = 0.0
    for i in range(1, len(filas)):
        dias = (_fecha(filas[i]["fecha"]) - _fecha(filas[i - 1]["fecha"])).days
        g = gpd_entre(filas[i - 1]["peso_kg"], filas[i]["peso_kg"], dias)
        if g is not None:
            lista.append(dict(desde=filas[i - 1]["fecha"], hasta=filas[i]["fecha"],
                              dias=dias, gpd=g))
            total += g
    ultimo = lista[-1] if lista else None
    ultimo_peso = filas[-1]["peso_kg"] if filas else None
    ganancia_total = (filas[-1]["peso_kg"] - filas[0]["peso_kg"]) if len(filas) >= 2 else None
    return dict(lista=lista, promedio=(total / len(lista)) if lista else None,
                ultimo=ultimo, ultimo_peso=ultimo_peso,
                n_pesos=len(filas), ganancia_total=ganancia_total)


def gpd_lote(ids_animales: List[int], bd: Optional[BaseDatos] = None) -> float:
    """GPD promedio de un conjunto de animales (para comparar lotes)."""
    valores = []
    for aid in ids_animales:
        g = gpd_animal(aid, bd)
        if g["promedio"] is not None:
            valores.append(g["promedio"])
    return (sum(valores) / len(valores)) if valores else 0.0
