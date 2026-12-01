"""Pruebas de identidad de marca, recursos empaquetados y tabla de gestación."""
import pytest

pytest.importorskip("PySide6.QtWidgets")

from agroyaxdzonot import config  # noqa: E402


def test_recursos_de_marca_presentes():
    for rel in ("assets/branding/icono.svg", "assets/branding/kaanan.ico",
                "assets/branding/logo.svg", "assets/branding/logo_marca_agua.svg",
                "assets/fonts/SpaceGrotesk-VF.ttf", "assets/fonts/Inter-VF.ttf"):
        ruta = config.resource_path(rel)
        assert ruta.exists(), f"falta el recurso {rel}"


def test_identidad():
    assert config.APP_NOMBRE == "Kaanan Genética y Control"
    assert config.APP_CORTO == "Kaanan"


def test_tabla_especies_corregida(ventana):
    w = ventana
    w.navegar("ajustes")
    tabla = w.vista_ajustes.tabla_especies
    assert tabla.rowCount() == 5  # especies sembradas
    # altura de fila holgada (>= 40 px)
    assert tabla.verticalHeader().defaultSectionSize() >= 40
    # sin barra vertical con pocas filas
    assert tabla.verticalScrollBar().maximum() == 0
    # columnas: días y guardar con ancho fijo suficiente; la sobrante va a Especie
    assert tabla.columnWidth(1) >= 170
    assert 110 <= tabla.columnWidth(2) <= 140
    cabecera = tabla.horizontalHeader()
    from PySide6.QtWidgets import QHeaderView
    assert cabecera.sectionResizeMode(2) == QHeaderView.Fixed
    # la tabla mide su contenido (sin área muerta gigante)
    assert tabla.minimumHeight() >= tabla.horizontalHeader().sizeHint().height() + 5 * 40


def test_marca_de_agua_en_ventana(ventana):
    w = ventana
    marco = w.centralWidget().layout().itemAt(1).widget()
    from agroyaxdzonot.ui.widgets import MarcoConMarcaAgua
    assert isinstance(marco, MarcoConMarcaAgua)
    assert marco._renderer is not None
    assert not marco.grab().isNull()


def test_titulo_y_marca_lateral(ventana):
    w = ventana
    assert "Kaanan" in w.windowTitle()


def test_splash_se_puede_crear(qapp):
    from agroyaxdzonot.app import _crear_splash, _registrar_fuentes, _icono_aplicacion
    _registrar_fuentes()
    splash = _crear_splash(qapp)
    assert splash is not None
    assert not splash.pixmap().isNull()
    icono = _icono_aplicacion()
    assert not icono.isNull()
