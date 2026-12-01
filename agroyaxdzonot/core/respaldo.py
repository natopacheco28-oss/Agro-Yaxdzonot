"""Respaldo y restauración completa, 100 % local.

El respaldo es un archivo ZIP que contiene:
- la base de datos completa (con checkpoint WAL antes de copiar),
- toda la carpeta multimedia (fotos, documentos, certificados),
- un manifiesto JSON con versión y fecha.

La restauración guarda una copia previa automática de los datos actuales.
"""
from __future__ import annotations

import json
import shutil
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Optional

from agroyaxdzonot import config
from agroyaxdzonot.db import bd as bd_activa, BaseDatos

NOMBRE_BD_ZIP = "ganadero.sqlite3"


def crear_respaldo(ruta_zip: str, bd: Optional[BaseDatos] = None) -> Path:
    d = bd if bd is not None else bd_activa()
    try:
        d.con.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    except Exception:
        pass
    destino = Path(ruta_zip)
    destino.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(d.ruta, NOMBRE_BD_ZIP)
        media = config.media_dir()
        if media.exists():
            for archivo in media.rglob("*"):
                if archivo.is_file():
                    z.write(archivo, "media/" + archivo.relative_to(media).as_posix())
        manifiesto = {
            "aplicacion": config.APP_NOMBRE,
            "version": config.VERSION,
            "fecha": datetime.now().isoformat(timespec="seconds"),
            "esquema": d.version_esquema(),
            "archivos_media": "incluida carpeta media/",
        }
        z.writestr("manifiesto.json", json.dumps(manifiesto, indent=2, ensure_ascii=False))
    return destino


def restaurar(ruta_zip: str, dir_destino: Optional[Path] = None,
              bd: Optional[BaseDatos] = None) -> Path:
    """Restaura un respaldo en la carpeta de datos.

    Antes de sobreescribir, guarda los datos actuales en
    `respaldo_previo_AAAAMMDD_HHMMSS/`. Tras restaurar, conviene cerrar y
    reabrir la base de datos (la UI lo hace automáticamente).
    """
    d = bd if bd is not None else bd_activa()
    destino = Path(dir_destino) if dir_destino else config.datos_dir()
    with zipfile.ZipFile(ruta_zip) as z:
        nombres = z.namelist()
        if NOMBRE_BD_ZIP not in nombres:
            raise ValueError("El archivo no es un respaldo válido de Agro Yaxdzonot "
                             "(falta la base de datos).")
        previo = destino.parent / f"respaldo_previo_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        previo.mkdir(parents=True, exist_ok=True)
        if d.ruta.exists():
            shutil.copy2(d.ruta, previo / d.ruta.name)
        media = config.media_dir()
        if media.exists():
            try:
                shutil.copytree(media, previo / "media", dirs_exist_ok=True)
            except Exception:
                pass
        d.cerrar()
        z.extract(NOMBRE_BD_ZIP, destino)
        for n in nombres:
            if n.startswith("media/") and not n.endswith("/"):
                ruta_rel = Path(n).relative_to("media")
                arch = destino / "media" / ruta_rel
                arch.parent.mkdir(parents=True, exist_ok=True)
                with z.open(n) as fuente, open(arch, "wb") as salida:
                    shutil.copyfileobj(fuente, salida)
    return destino / NOMBRE_BD_ZIP
