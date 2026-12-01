"""Arranque de la aplicación: ícono, splash de marca, fuentes y ventana principal.

Secuencia (todo local, sin internet):
1. Fija el AppUserModelID de Windows (barra de tareas con el ícono de Kaanan).
2. Crea QApplication y aplica el ícono (lo heredan todas las ventanas y diálogos).
3. Registra las fuentes Space Grotesk e Inter para el logo de arranque.
4. Muestra el splash (logo.svg) mientras abre la base de datos y construye la UI,
   con un mínimo de 1.5 s de visibilidad, y lo cierra con splash.finish(ventana).
"""
from __future__ import annotations

import os
import sys


def _fijar_id_barra_tareas() -> None:
    """Asocia el proceso al AppUserModelID de Kaanan para que la barra de
    tareas de Windows muestre el ícono de la marca y no el de Python."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            "abcell.kaanan.geneticaycontrol")
    except Exception:
        pass  # nunca romper el arranque por el ícono


def _icono_aplicacion():
    """Ícono de la app desde kaanan.ico; alternativa vectorial si falla."""
    from PySide6.QtGui import QIcon
    from agroyaxdzonot import config
    ico = config.branding_dir() / "kaanan.ico"
    icon = QIcon(str(ico)) if ico.exists() else QIcon()
    if icon.isNull():
        svg = config.branding_dir() / "icono.svg"
        if svg.exists():
            icon = QIcon(str(svg))
    return icon


def _registrar_fuentes() -> list:
    """Registra Space Grotesk e Inter para el logo de arranque. Si algo falla,
    el render usa Segoe UI sin romper el programa."""
    from PySide6.QtGui import QFontDatabase
    from agroyaxdzonot import config
    familias = []
    for nombre in ("SpaceGrotesk-VF.ttf", "Inter-VF.ttf"):
        try:
            ruta = config.fonts_dir() / nombre
            if not ruta.exists():
                continue
            fuente_id = QFontDatabase.addApplicationFont(str(ruta))
            if fuente_id >= 0:
                familias += QFontDatabase.applicationFontFamilies(fuente_id)
        except Exception:
            continue
    return familias


def _crear_splash(app) -> "object":
    """Splash con el logo de Kaanan: 680×240 px lógicos, nítido por dpr."""
    from PySide6.QtCore import QRectF
    from PySide6.QtGui import QPainter, QPixmap
    from PySide6.QtWidgets import QSplashScreen
    from agroyaxdzonot import config
    ruta = config.branding_dir() / "logo.svg"
    if not ruta.exists():
        return None
    try:
        from PySide6.QtSvg import QSvgRenderer
        renderer = QSvgRenderer(str(ruta))
        if not renderer.isValid():
            return None
        pantalla = app.primaryScreen()
        dpr = pantalla.devicePixelRatio() if pantalla else 1.0
        ancho, alto = 680, 240
        pm = QPixmap(int(ancho * dpr), int(alto * dpr))
        pm.fill(0)
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing)
        renderer.render(p, QRectF(0, 0, ancho * dpr, alto * dpr))
        p.end()
        pm.setDevicePixelRatio(dpr)
        return QSplashScreen(pm)
    except Exception:
        return None


def main() -> int:
    os.environ.setdefault("QT_AUTO_SCREEN_SCALE_FACTOR", "1")
    _fijar_id_barra_tareas()

    from PySide6.QtCore import QElapsedTimer, QThread
    from PySide6.QtWidgets import QApplication

    from agroyaxdzonot import config
    from agroyaxdzonot.db import bd
    from agroyaxdzonot.ui import tema
    from agroyaxdzonot.ui.ventana import VentanaPrincipal

    app = QApplication([])
    app.setApplicationName(config.APP_NOMBRE)
    app.setApplicationDisplayName(config.APP_CORTO)
    app.setOrganizationName(config.APP_ORG)
    app.setWindowIcon(_icono_aplicacion())
    tema.preparar_flechas()
    app.setStyleSheet(tema.hoja_estilos())

    _registrar_fuentes()
    config.asegurar_carpetas()

    splash = _crear_splash(app)
    cronometro = QElapsedTimer()
    if splash is not None:
        splash.show()
        app.processEvents()
    cronometro.start()

    bd()  # abre (y crea si hace falta) la base de datos local
    ventana = VentanaPrincipal()

    # garantiza que el logo de arranque alcance a verse (mínimo 1.5 s)
    while cronometro.elapsed() < 1500:
        app.processEvents()
        QThread.msleep(min(30, 1500 - cronometro.elapsed()))

    ventana.show()
    if splash is not None:
        splash.finish(ventana)
    return app.exec()
