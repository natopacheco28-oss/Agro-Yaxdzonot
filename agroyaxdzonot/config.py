"""Identidad, rutas de datos y recursos de la aplicación.

La información vive en una carpeta local del usuario (fácil de localizar y
respaldar). Se puede sobreescribir con la variable de entorno AGRO_DATA_DIR
(útil para pruebas y para mantener los datos en una unidad externa).

Los recursos de marca (ícono, logo, fuentes) se resuelven con resource_path(),
que funciona tanto en desarrollo como empaquetado con PyInstaller (sys._MEIPASS).
"""
import os
import sys
from pathlib import Path

APP_NOMBRE = "Kaanan Genética y Control"
APP_CORTO = "Kaanan"
APP_ORG = "Kaanan"
APP_ID_TAREA = "abcell.kaanan.geneticaycontrol"
VERSION = "1.1.0"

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


def resource_path(rel: str) -> Path:
    """Resuelve un recurso de solo lectura (assets) tanto en desarrollo como
    dentro del ejecutable de PyInstaller (carpeta temporal sys._MEIPASS)."""
    rel_n = rel.replace("\\", "/")
    if getattr(sys, "frozen", False):
        base = Path(getattr(sys, "_MEIPASS", "")) if getattr(sys, "_MEIPASS", "") \
            else Path(sys.executable).parent
        candidato = base / rel_n
        if candidato.exists():
            return candidato
        return Path(sys.executable).parent / rel_n
    # desarrollo: raíz del proyecto (carpeta que contiene el paquete agroyaxdzonot)
    return Path(__file__).resolve().parents[1] / rel_n


def branding_dir() -> Path:
    return resource_path("assets/branding")


def fonts_dir() -> Path:
    return resource_path("assets/fonts")
