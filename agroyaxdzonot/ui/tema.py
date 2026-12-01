"""Tema visual moderno (QSS): tema claro con barra lateral oscura y acento agro.

Los paneles y visores usan fondos semitransparentes para que la marca de agua
del fondo se aprecie sin comprometer la legibilidad de tablas y formularios.

Las flechas de los spinboxes se dibujan como PNG generados en el arranque
(`preparar_flechas`) y se referencian con `image: url(...)` en el QSS: es el
método determinista para que las flechas se vean a 100 %, 125 % y 150 % de
escala en Windows. Si la generación no es posible, se usa un respaldo con
bordes CSS.
"""
from __future__ import annotations

import tempfile
from pathlib import Path

_RUTA_FLECHA_ARRIBA = ""
_RUTA_FLECHA_ABAJO = ""


def preparar_flechas() -> None:
    """Genera los PNG de las flechas de los spinboxes (una vez por sesión)."""
    global _RUTA_FLECHA_ARRIBA, _RUTA_FLECHA_ABAJO
    try:
        from PySide6.QtCore import QPointF, Qt
        from PySide6.QtGui import QColor, QImage, QPainter, QPolygonF
        base = Path(tempfile.gettempdir()) / "kaanan_flechas"
        base.mkdir(parents=True, exist_ok=True)
        w, h = 12, 8
        for nombre, hacia_arriba in (("arriba", True), ("abajo", False)):
            img = QImage(w, h, QImage.Format_ARGB32)
            img.fill(0)
            p = QPainter(img)
            p.setRenderHint(QPainter.Antialiasing)
            p.setBrush(QColor(VERDE_OSCURO))
            p.setPen(Qt.NoPen)
            if hacia_arriba:
                poly = QPolygonF([QPointF(w / 2, 1.5), QPointF(w - 1.5, h - 1.5),
                                  QPointF(1.5, h - 1.5)])
            else:
                poly = QPolygonF([QPointF(1.5, 1.5), QPointF(w - 1.5, 1.5),
                                  QPointF(w / 2, h - 1.5)])
            p.drawPolygon(poly)
            p.end()
            ruta = base / f"flecha_{nombre}.png"
            img.save(str(ruta))
            if hacia_arriba:
                _RUTA_FLECHA_ARRIBA = str(ruta)
            else:
                _RUTA_FLECHA_ABAJO = str(ruta)
    except Exception:
        pass  # respaldo: flechas con bordes CSS


def _flechas_qss() -> tuple:
    if _RUTA_FLECHA_ARRIBA and _RUTA_FLECHA_ABAJO:
        up = f"image: url('{_RUTA_FLECHA_ARRIBA}');"
        down = f"image: url('{_RUTA_FLECHA_ABAJO}');"
    else:
        up = ("border-left: 5px solid transparent; border-right: 5px solid transparent; "
              f"border-bottom: 6px solid {VERDE_OSCURO};")
        down = ("border-left: 5px solid transparent; border-right: 5px solid transparent; "
                f"border-top: 6px solid {VERDE_OSCURO};")
    return up, down


VERDE = "#2E7D32"
VERDE_OSCURO = "#1E5631"
VERDE_CLARO = "#E8F3E9"
SIDEBAR = "#1C2521"
SIDEBAR_SEL = "#2E7D32"
FONDO = "#F3F5F4"
TARJETA = "rgba(255, 255, 255, 0.86)"
TARJETA_OPACA = "#FFFFFF"
BORDE = "#D9E1DA"
TEXTO = "#1D2723"
MUTED = "#64716A"
AMBAR = "#EF6C00"
ROJO = "#C62828"
AZUL = "#1565C0"
ROSA = "#AD1457"
ORO = "#B98A3A"

HOJA_ESTILOS_PLANTILLA = f"""
* {{ font-family: 'Segoe UI', 'Noto Sans', Arial, sans-serif; font-size: 10pt; color: {TEXTO}; }}
QMainWindow {{ background: {FONDO}; }}
QWidget#sidebar {{ background: {SIDEBAR}; }}
QLabel#marca {{ color: #F3EFE6; font-size: 14pt; font-weight: 800; padding: 4px 4px 0 2px; }}
QLabel#marcaSub {{ color: #9DB5A6; font-size: 8.5pt; padding: 0 4px 10px 4px; }}
QListWidget#menu {{ background: transparent; border: none; outline: 0; padding: 4px 6px; }}
QListWidget#menu::item {{ color: #D8E4DC; padding: 10px 12px; margin: 2px 4px; border-radius: 8px; }}
QListWidget#menu::item:hover {{ background: rgba(255,255,255,0.08); }}
QListWidget#menu::item:selected {{ background: {SIDEBAR_SEL}; color: white; font-weight: 600; }}
QLabel#tituloVista {{ font-size: 17pt; font-weight: 800; color: {VERDE_OSCURO}; }}
QLabel#subtituloVista {{ color: {MUTED}; }}
QFrame#tarjeta {{ background: {TARJETA}; border: 1px solid {BORDE}; border-radius: 10px; }}
QFrame#tarjetaKpi {{ background: rgba(255, 255, 255, 0.92); border: 1px solid {BORDE}; border-radius: 10px; }}
QFrame#tarjetaKpi:hover {{ border-color: {VERDE}; }}
QLabel#kpiTitulo {{ color: {MUTED}; font-size: 9pt; }}
QLabel#kpiValor {{ font-size: 20pt; font-weight: 800; color: {VERDE_OSCURO}; }}
QLabel#seccion {{ font-size: 11pt; font-weight: 700; color: {VERDE_OSCURO}; }}
QPushButton {{ background: white; border: 1px solid {BORDE}; border-radius: 7px;
               padding: 7px 14px; min-height: 18px; }}
QPushButton:hover {{ border-color: {VERDE}; color: {VERDE_OSCURO}; }}
QPushButton#primario {{ background: {VERDE}; color: white; border: none; font-weight: 600; }}
QPushButton#primario:hover {{ background: {VERDE_OSCURO}; }}
QPushButton#peligro {{ background: white; color: {ROJO}; border: 1px solid #E4B6B6; }}
QPushButton#peligro:hover {{ background: #FBEDED; }}
QPushButton#compacto {{ min-height: 34px; min-width: 84px; padding: 4px 12px;
                        border-radius: 7px; font-weight: 600; }}
QPushButton#fondoTexto {{ background: transparent; border: none; color: {MUTED}; }}
QLineEdit, QComboBox, QDateEdit, QSpinBox, QDoubleSpinBox, QTextEdit {{
  background: white; border: 1px solid {BORDE}; border-radius: 7px;
  padding: 5px 8px; min-height: 26px;
  selection-background-color: {VERDE}; }}
QLineEdit:focus, QComboBox:focus, QDateEdit:focus, QSpinBox:focus,
QDoubleSpinBox:focus, QTextEdit:focus {{ border-color: {VERDE}; }}
QComboBox::drop-down {{ border: none; width: 22px; }}
QComboBox QAbstractItemView {{ background: white; border: 1px solid {BORDE};
  selection-background-color: {VERDE_CLARO}; selection-color: {TEXTO}; }}

/* Spinboxes: flechas siempre visibles, área numérica completa */
QSpinBox, QDoubleSpinBox {{ padding: 3px 28px 3px 10px; min-height: 30px; }}
QSpinBox::up-button, QDoubleSpinBox::up-button {{
  subcontrol-origin: border; subcontrol-position: top right;
  width: 24px; height: 14px; background: {VERDE_CLARO};
  border-left: 1px solid {BORDE}; border-top-right-radius: 6px; }}
QSpinBox::down-button, QDoubleSpinBox::down-button {{
  subcontrol-origin: border; subcontrol-position: bottom right;
  width: 24px; height: 14px; background: {VERDE_CLARO};
  border-left: 1px solid {BORDE}; border-bottom-right-radius: 6px; }}
QSpinBox::up-button:hover, QDoubleSpinBox::up-button:hover,
QSpinBox::down-button:hover, QDoubleSpinBox::down-button:hover {{
  background: #D7E8D8; }}
QSpinBox::up-arrow {{ {{flecha_arriba}} }}
QSpinBox::down-arrow {{ {{flecha_abajo}} }}
QDoubleSpinBox::up-arrow {{ {{flecha_arriba}} }}
QDoubleSpinBox::down-arrow {{ {{flecha_abajo}} }}

/* Tablas y visores semitransparentes para dejar ver la marca de agua,
   con contraste suficiente para leer sin esfuerzo */
QTableView {{ background: rgba(255, 255, 255, 0.88); border: 1px solid {BORDE};
  border-radius: 8px; gridline-color: #EDF1ED;
  selection-background-color: {VERDE_CLARO};
  selection-color: {TEXTO}; alternate-background-color: rgba(250, 252, 250, 0.92); }}
QTableWidget {{ background: rgba(255, 255, 255, 0.88);
  alternate-background-color: rgba(250, 252, 250, 0.92); }}
QTableView::item, QTableWidget::item {{ padding: 4px 6px; }}
QHeaderView::section {{ background: #E7EEE8; color: {VERDE_OSCURO}; font-weight: 700;
  border: none; border-bottom: 1px solid {BORDE}; padding: 7px 8px; }}
QTabWidget::pane {{ border: 1px solid {BORDE}; border-radius: 8px;
  background: rgba(255, 255, 255, 0.90); top: -1px; }}
QTabBar::tab {{ background: transparent; padding: 8px 16px; color: {MUTED};
  border-bottom: 2px solid transparent; }}
QTabBar::tab:selected {{ color: {VERDE_OSCURO}; font-weight: 700;
  border-bottom: 2px solid {VERDE}; }}
QTabBar::tab:hover {{ color: {VERDE_OSCURO}; }}
QListWidget {{ background: rgba(255, 255, 255, 0.90); border: 1px solid {BORDE};
  border-radius: 8px; }}
QListWidget#tiempo::item {{ padding: 6px 8px; border-bottom: 1px solid #F0F4F0; }}
QLabel#chip {{ background: {VERDE_CLARO}; color: {VERDE_OSCURO}; border-radius: 10px;
  padding: 3px 10px; font-weight: 600; }}
QLabel#chipRojo {{ background: #FBEDED; color: {ROJO}; border-radius: 10px;
  padding: 3px 10px; font-weight: 600; }}
QLabel#chipAmbar {{ background: #FFF3E0; color: {AMBAR}; border-radius: 10px;
  padding: 3px 10px; font-weight: 600; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: #C6D1C7; border-radius: 5px; min-height: 30px; }}
QScrollBar::handle:vertical:hover {{ background: {VERDE}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; width: 0; }}
QStatusBar {{ background: {SIDEBAR}; color: #D8E4DC; }}
QToolTip {{ background: white; border: 1px solid {BORDE}; padding: 4px; }}
"""


def hoja_estilos() -> str:
    """Hoja de estilos completa con las flechas de spinbox resueltas."""
    up, down = _flechas_qss()
    return (HOJA_ESTILOS_PLANTILLA
            .replace("{flecha_arriba}", up)
            .replace("{flecha_abajo}", down))


# Hoja de estilos lista para usar sin preparar flechas (respaldo con bordes)
HOJA_ESTILOS = hoja_estilos()
