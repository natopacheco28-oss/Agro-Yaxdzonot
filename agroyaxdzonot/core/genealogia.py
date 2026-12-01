"""Genealogía avanzada: ancestros, descendientes, hermanos, líneas, parentesco,
consanguinidad exacta (método tabular de Wright/Kinship) y evaluación de cruces.

La profundidad es ilimitada según los registros disponibles: las funciones de
búsqueda suben o bajan por el árbol hasta llegar a animales sin progenitores.
"""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from agroyaxdzonot.db import bd as bd_activa, BaseDatos
from agroyaxdzonot.core import repos


def _db(bd: Optional[BaseDatos]) -> BaseDatos:
    return bd if bd is not None else bd_activa()


def padres(animal_id: int, d: BaseDatos) -> Tuple[Optional[int], Optional[int]]:
    fila = d.uno("SELECT madre_id, padre_id FROM animales WHERE id=?", (animal_id,))
    if fila is None:
        return None, None
    return fila["madre_id"], fila["padre_id"]


# ---------------------------------------------------------------------------
# Estructuras del árbol
# ---------------------------------------------------------------------------

def arbol_ancestros(animal_id: int, profundidad: int = 4,
                    bd: Optional[BaseDatos] = None) -> Optional[dict]:
    """Árbol anidado de ancestros: {'animal', 'madre', 'padre', 'gen'}."""
    d = _db(bd)
    a = repos.obtener_animal(animal_id, d)
    if a is None:
        return None

    def construir(aid: int, gen: int) -> Optional[dict]:
        if gen > profundidad:
            return None
        nodo = repos.obtener_animal(aid, d)
        if nodo is None:
            return None
        madre_id, padre_id = padres(aid, d)
        return {
            "animal": nodo,
            "gen": gen,
            "madre": construir(madre_id, gen + 1) if madre_id else None,
            "padre": construir(padre_id, gen + 1) if padre_id else None,
        }

    return construir(animal_id, 0)


def ancestros(animal_id: int, max_gen: Optional[int] = None,
              bd: Optional[BaseDatos] = None) -> List[dict]:
    """Lista plana de ancestros (id, nombre, arete, sexo, gen, camino P/M)."""
    d = _db(bd)
    salida: Dict[int, dict] = {}

    def subir(aid: int, gen: int, camino: str) -> None:
        if max_gen is not None and gen > max_gen:
            return
        madre_id, padre_id = padres(aid, d)
        for pid, ch in ((madre_id, "M"), (padre_id, "P")):
            if pid is None:
                continue
            reg = salida.get(pid)
            if reg is None or gen < reg["gen"]:
                a = repos.obtener_animal(pid, d)
                salida[pid] = dict(id=pid, nombre=a["nombre"], arete=a["arete"],
                                   sexo=a["sexo"], estado=a["estado"],
                                   gen=gen, camino=camino + ch)
            subir(pid, gen + 1, camino + ch)

    subir(animal_id, 1, "")
    return sorted(salida.values(), key=lambda x: (x["gen"], x["camino"]))


def descendientes(animal_id: int, max_gen: Optional[int] = None,
                  bd: Optional[BaseDatos] = None) -> List[dict]:
    """Lista plana de descendientes (hijos, nietos, bisnietos…)."""
    d = _db(bd)
    salida: Dict[int, dict] = {}

    def bajar(aid: int, gen: int) -> None:
        if max_gen is not None and gen > max_gen:
            return
        hijos = d.todos(
            "SELECT id FROM animales WHERE madre_id=? OR padre_id=? ORDER BY fecha_nacimiento",
            (aid, aid))
        for h in hijos:
            hid = h["id"]
            reg = salida.get(hid)
            if reg is None or gen < reg["gen"]:
                a = repos.obtener_animal(hid, d)
                salida[hid] = dict(id=hid, nombre=a["nombre"], arete=a["arete"],
                                   sexo=a["sexo"], estado=a["estado"], gen=gen)
            bajar(hid, gen + 1)

    bajar(animal_id, 1)
    return sorted(salida.values(), key=lambda x: (x["gen"], x["arete"] or ""))


def hermanos(animal_id: int, bd: Optional[BaseDatos] = None) -> dict:
    """Hermanos completos (misma madre y mismo padre) y medios (uno en común)."""
    d = _db(bd)
    madre_id, padre_id = padres(animal_id, d)
    completos, medios = [], []
    if madre_id is not None or padre_id is not None:
        filas = d.todos(
            """SELECT id, arete, nombre, sexo, estado, madre_id, padre_id
               FROM animales WHERE id != ?
                 AND (madre_id = ? OR padre_id = ?)""",
            (animal_id, madre_id, padre_id))
        for f in filas:
            f["misma_madre"] = madre_id is not None and f["madre_id"] == madre_id
            f["mismo_padre"] = padre_id is not None and f["padre_id"] == padre_id
            if f["misma_madre"] and f["mismo_padre"]:
                completos.append(f)
            else:
                medios.append(f)
    return dict(completos=completos, medios=medios)


def linea_paterna(animal_id: int, max_gen: Optional[int] = None,
                  bd: Optional[BaseDatos] = None) -> List[dict]:
    """Antepasados solo por la línea del padre: padre, abuelo paterno…"""
    d = _db(bd)
    salida = []
    aid = animal_id
    gen = 0
    while True:
        _, padre_id = padres(aid, d)
        if padre_id is None:
            break
        gen += 1
        if max_gen is not None and gen > max_gen:
            break
        a = repos.obtener_animal(padre_id, d)
        salida.append(dict(id=padre_id, nombre=a["nombre"], arete=a["arete"], gen=gen))
        aid = padre_id
    return salida


def linea_materna(animal_id: int, max_gen: Optional[int] = None,
                  bd: Optional[BaseDatos] = None) -> List[dict]:
    d = _db(bd)
    salida = []
    aid = animal_id
    gen = 0
    while True:
        madre_id, _ = padres(aid, d)
        if madre_id is None:
            break
        gen += 1
        if max_gen is not None and gen > max_gen:
            break
        a = repos.obtener_animal(madre_id, d)
        salida.append(dict(id=madre_id, nombre=a["nombre"], arete=a["arete"], gen=gen))
        aid = madre_id
    return salida


# ---------------------------------------------------------------------------
# Consanguinidad (coeficiente exacto, método tabular con memoización)
# ---------------------------------------------------------------------------

def consanguinidad(animal_id: int, bd: Optional[BaseDatos] = None,
                   memo: Optional[dict] = None) -> float:
    """Coeficiente de consanguinidad F de un animal = φ(padre, madre)."""
    d = _db(bd)
    m, p = padres(animal_id, d)
    if m is None or p is None:
        return 0.0
    return parentesco_phi(m, p, d, memo if memo is not None else {})


def parentesco_phi(a: int, b: int, d: BaseDatos, memo: dict) -> float:
    """Coeficiente de parentesco (kinship) φ(a,b).

    Regla: siempre se recurre por los progenitores del animal registrado más
    recientemente (id mayor). Como los progenitores deben existir antes que el
    descendiente, los id son monótonos y la recursión siempre termina.
    """
    if a is None or b is None:
        return 0.0
    if a == b:
        return 0.5 * (1.0 + consanguinidad(a, d, memo))
    joven, viejo = (a, b) if a > b else (b, a)
    clave = (viejo, joven)
    if clave in memo:
        return memo[clave]
    madre_j, padre_j = padres(joven, d)
    valor = 0.5 * (parentesco_phi(viejo, madre_j, d, memo)
                   + parentesco_phi(viejo, padre_j, d, memo))
    memo[clave] = valor
    return valor


def ancestros_comunes(a: int, b: int, max_gen: int = 12,
                      bd: Optional[BaseDatos] = None) -> List[dict]:
    """Ancestros compartidos por dos animales con sus distancias generacionales."""
    d = _db(bd)
    ra = ancestros(a, max_gen, d)
    rb = ancestros(b, max_gen, d)
    db = {x["id"]: x for x in rb}
    comunes = []
    for x in ra:
        if x["id"] in db:
            y = db[x["id"]]
            comunes.append(dict(id=x["id"], nombre=x["nombre"], arete=x["arete"],
                                gen_a=x["gen"], gen_b=y["gen"]))
    comunes.sort(key=lambda c: c["gen_a"] + c["gen_b"])
    return comunes


def evaluar_cruzamiento(semental_id: int, hembra_id: int,
                        bd: Optional[BaseDatos] = None) -> dict:
    """Evalúa un cruzamiento propuesto: consanguinidad esperada de la progenie,
    ancestros comunes y advertencia según el umbral configurado."""
    d = _db(bd)
    memo: dict = {}
    f = parentesco_phi(semental_id, hembra_id, d, memo)
    comunes = ancestros_comunes(semental_id, hembra_id, 12, d)
    umbral = float(repos.obtener_config("umbral_consanguinidad", "0.03125", d))
    if f <= 0.0 and not comunes:
        nivel = "sin_riesgo"
        mensaje = "Sin ancestros comunes detectados. Cruzamiento permitido."
    elif f <= umbral:
        nivel = "bajo"
        mensaje = (f"Consanguinidad esperada {f*100:.2f}% (umbral {umbral*100:.2f}%). "
                   "Verifique los ancestros comunes antes de decidir.")
    else:
        nivel = "alto"
        mensaje = (f"ADVERTENCIA: consanguinidad esperada {f*100:.2f}% supera el "
                   f"umbral de {umbral*100:.2f}%. Se recomienda elegir otro semental.")
    return dict(F=f, porcentaje=f * 100, comunes=comunes, nivel=nivel,
                mensaje=mensaje, umbral=umbral)


# ---------------------------------------------------------------------------
# Descripción de parentescos (búsqueda rápida)
# ---------------------------------------------------------------------------

_ETIQUETAS = {1: ("padre", "madre"), 2: ("abuelo", "abuela"),
              3: ("bisabuelo", "bisabuela"), 4: ("tatarabuelo", "tatarabuela")}


def _etiqueta_ancestro(gen: int, sexo: str) -> str:
    masc = sexo == "M"
    if gen in _ETIQUETAS:
        return _ETIQUETAS[gen][0 if masc else 1]
    return f"ancestro en {gen}ª generación"


def parentesco(a: int, b: int, bd: Optional[BaseDatos] = None) -> dict:
    """Describe el parentesco entre dos animales."""
    d = _db(bd)
    aa = repos.obtener_animal(a, d)
    bb = repos.obtener_animal(b, d)
    if aa is None or bb is None:
        return dict(texto="No encontrado", detalle="", comunes=[])
    # ancestro directo
    ancestros_a = {x["id"]: x["gen"] for x in ancestros(a, 30, d)}
    ancestros_b = {x["id"]: x["gen"] for x in ancestros(b, 30, d)}
    if b in ancestros_a:
        gen = ancestros_a[b]
        texto = _etiqueta_ancestro(gen, bb["sexo"])
        return dict(texto=f"{bb['nombre'] or bb['arete']} es {texto} de {aa['nombre'] or aa['arete']}",
                    detalle=f"distancia: {gen} generación(es)", comunes=[])
    if a in ancestros_b:
        gen = ancestros_b[a]
        texto = _etiqueta_ancestro(gen, aa["sexo"])
        return dict(texto=f"{aa['nombre'] or aa['arete']} es {texto} de {bb['nombre'] or bb['arete']}",
                    detalle=f"distancia: {gen} generación(es)", comunes=[])
    # hermanos
    ma, pa = padres(a, d)
    mb, pb = padres(b, d)
    if ma and ma == mb:
        texto = "hermano(a) completo(a)" if pa and pa == pb else "medio hermano(a) por la madre"
        return dict(texto=texto, detalle="comparten progenitor(es)", comunes=[])
    if pa and pa == pb:
        return dict(texto="medio hermano(a) por el padre",
                    detalle="comparten el mismo padre", comunes=[])
    comunes = ancestros_comunes(a, b, 12, d)
    if not comunes:
        return dict(texto="Sin parentesco detectado",
                    detalle="no se encontraron ancestros comunes en 12 generaciones",
                    comunes=[])
    c = comunes[0]
    ga, gb = c["gen_a"], c["gen_b"]
    if ga == gb == 2:
        texto = "primo(a) hermano(a)"
    elif ga == gb == 3:
        texto = "primo(a) segundo(a)"
    elif {ga, gb} == {1, 2}:
        texto = "tío(a) / sobrino(a)"
    elif {ga, gb} == {2, 3}:
        texto = "tío(a) segundo(a) / sobrino(a) político"
    else:
        texto = f"parientes por ancestro común ({ga} y {gb} generaciones)"
    detalle = (f"Comparten a {c['nombre'] or c['arete'] or 'ID ' + str(c['id'])} "
               f"({ga}ª generación de uno y {gb}ª del otro). "
               f"{len(comunes)} ancestro(s) común(es) en total.")
    return dict(texto=texto, detalle=detalle, comunes=comunes)


def validar_asignacion_padres(animal_id: int, madre_id, padre_id,
                              bd: Optional[BaseDatos] = None) -> None:
    """Evita ciclos: ni madre ni padre pueden ser el propio animal ni sus descendientes."""
    d = _db(bd)
    for pid in (madre_id, padre_id):
        if pid is None:
            continue
        if pid == animal_id:
            raise ValueError("Un animal no puede ser su propio progenitor.")
        if any(x["id"] == animal_id for x in ancestros(pid, 50, d)):
            raise ValueError("No se puede asignar: el animal es ancestro del progenitor "
                             "elegido (ciclo genealógico).")
