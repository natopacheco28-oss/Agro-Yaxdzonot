"""Multimedia local: fotografías, documentos y certificados por animal.

Los archivos se copian a la carpeta de datos (`datos/media/a<id>/`) con nombre
único; el original nunca se modifica. Las referencias viven en la tabla
`multimedia` y se consultan con `repos.multimedia_de`.
"""
from __future__ import annotations

from pathlib import Path
from typing import List, Optional

from agroyaxdzonot.db import bd as bd_activa, BaseDatos
from agroyaxdzonot.core import repos

TIPOS = repos.TIPOS_MEDIA


def _db(bd: Optional[BaseDatos]) -> BaseDatos:
    return bd if bd is not None else bd_activa()


def agregar(animal_id: int, ruta_archivo: str, tipo: str = "Fotografía",
            descripcion: str = "", fecha: Optional[str] = None,
            bd: Optional[BaseDatos] = None) -> int:
    return repos.agregar_multimedia(animal_id, ruta_archivo, tipo, descripcion,
                                    fecha, _db(bd))


def eliminar(media_id: int, bd: Optional[BaseDatos] = None) -> None:
    repos.eliminar_multimedia(media_id, _db(bd))


def listar(animal_id: int, bd: Optional[BaseDatos] = None) -> List[dict]:
    return repos.multimedia_de(animal_id, _db(bd))


def ruta_absoluta(rel: str) -> Path:
    return repos.ruta_archivo(rel)


def es_imagen(ruta: str) -> bool:
    return Path(ruta).suffix.lower() in (".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp")
