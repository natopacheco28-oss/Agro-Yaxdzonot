"""Configuración de pruebas: datos en carpeta temporal y QApplication offscreen."""
import os
import sys
from pathlib import Path

import pytest

# Carpeta de datos temporal para TODO el proceso de pruebas
_TMP_DATOS = Path(__file__).resolve().parent / ".tmp_datos"
os.environ["AGRO_DATA_DIR"] = str(_TMP_DATOS)

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture()
def db_tmp(tmp_path, monkeypatch):
    """Base de datos aislada por prueba."""
    from agroyaxdzonot import db
    ruta = tmp_path / "datos" / "prueba.sqlite3"
    monkeypatch.setenv("AGRO_DATA_DIR", str(tmp_path / "datos"))
    base = db.abrir(ruta)
    yield base
    db.cerrar()


@pytest.fixture(scope="session")
def qapp():
    """QApplication en modo offscreen para pruebas de UI y PDF.
    Se omite si PySide6/Qt no puede cargar (p. ej. sandbox sin libGL)."""
    try:
        import PySide6.QtWidgets  # noqa: F401
    except ImportError:
        pytest.skip("Qt no disponible en este entorno", allow_module_level=False)
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    try:
        from agroyaxdzonot.ui import tema
        tema.preparar_flechas()
        app.setStyleSheet(tema.hoja_estilos())
    except Exception:
        pass
    yield app


@pytest.fixture()
def ventana(db_tmp, qapp):
    """Ventana principal con base de datos aislada."""
    from agroyaxdzonot.ui.ventana import VentanaPrincipal
    w = VentanaPrincipal()
    yield w
