"""Sanidad: historial cronológico y próximas aplicaciones."""
from __future__ import annotations

from typing import List, Optional

from agroyaxdzonot.db import bd as bd_activa, BaseDatos
from agroyaxdzonot.core import repos


def _db(bd: Optional[BaseDatos]) -> BaseDatos:
    return bd if bd is not None else bd_activa()


def historial(animal_id: int, bd: Optional[BaseDatos] = None) -> List[dict]:
    """Historial sanitario cronológico completo de un animal."""
    return repos.eventos_sanidad(animal_id=animal_id, bd=_db(bd))


def proximas_aplicaciones(dias: int = 21, bd: Optional[BaseDatos] = None) -> List[dict]:
    """Eventos cuya próxima aplicación vence dentro de `dias` (o ya venció)."""
    return repos.eventos_sanidad(proximos=dias, bd=_db(bd))


def aplicar_a_lote(ids_animales: List[int], datos: dict,
                   bd: Optional[BaseDatos] = None) -> int:
    """Registra el mismo evento sanitario (vacuna/desparasitación/…) en varios animales."""
    return repos.eventos_sanidad_lote(ids_animales, datos, _db(bd))
