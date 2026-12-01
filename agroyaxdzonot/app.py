"""Arranque de la aplicación (QApplication, tema, base de datos y ventana)."""
from __future__ import annotations

import os


def main() -> int:
    os.environ.setdefault("QT_AUTO_SCREEN_SCALE_FACTOR", "1")
    from PySide6.QtWidgets import QApplication

    from agroyaxdzonot import config
    from agroyaxdzonot.db import bd
    from agroyaxdzonot.ui import tema
    from agroyaxdzonot.ui.ventana import VentanaPrincipal

    app = QApplication([])
    app.setApplicationName(config.APP_NOMBRE)
    app.setOrganizationName(config.APP_ORG)
    app.setStyleSheet(tema.HOJA_ESTILOS)

    config.asegurar_carpetas()
    bd()  # abre (y crea si hace falta) la base de datos local

    ventana = VentanaPrincipal()
    ventana.show()
    return app.exec()
