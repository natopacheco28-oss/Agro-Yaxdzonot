"""Rutas de datos y constantes de la aplicación.

La información vive en una carpeta local del usuario (fácil de localizar y
respaldar). Se puede sobreescribir con la variable de entorno AGRO_DATA_DIR
(útil para pruebas y para mantener los datos en una unidad externa).
"""
import os
from pathlib import Path

APP_NOMBRE = "Agro Yaxdzonot"
APP_ORG = "Agro Yaxdzonot"
VERSION = "1.0.0"

RUTA_BD_NOMBRE = "ganadero.sqlite3"


def datos_dir() -> Path:
    """Carpeta raíz de datos locales (base de datos + multimedia)."""
    env = os.environ.get("AGRO_DATA_DIR", "").strip()
    if env:
        return Path(env).expanduser()
    return Path.home() / "AgroYaxdzonot" / "datos"


def ruta_bd() -> Path:
    return datos_dir() / RUTA_BD_NOMBRE


def media_dir() -> Path:
    return datos_dir() / "media"


def asegurar_carpetas() -> None:
    media_dir().mkdir(parents=True, exist_ok=True)


def fecha_hoy():
    """Fecha local de hoy como texto ISO (YYYY-MM-DD)."""
    from datetime import date
    return date.today().isoformat()
