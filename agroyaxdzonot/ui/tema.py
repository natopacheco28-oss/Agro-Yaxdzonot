"""Tema visual moderno (QSS): tema claro con barra lateral oscura y acento agro."""
from __future__ import annotations

VERDE = "#2E7D32"
VERDE_OSCURO = "#1E5631"
VERDE_CLARO = "#E8F3E9"
SIDEBAR = "#1C312A"
SIDEBAR_SEL = "#2E7D32"
FONDO = "#F3F5F4"
TARJETA = "#FFFFFF"
BORDE = "#D9E1DA"
TEXTO = "#1D2723"
MUTED = "#64716A"
AMBAR = "#EF6C00"
ROJO = "#C62828"
AZUL = "#1565C0"
ROSA = "#AD1457"

HOJA_ESTILOS = f"""
* {{ font-family: 'Segoe UI', 'Noto Sans', Arial, sans-serif; font-size: 10pt; color: {TEXTO}; }}
QMainWindow, QWidget#contenido {{ background: {FONDO}; }}
QWidget#sidebar {{ background: {SIDEBAR}; }}
QLabel#marca {{ color: #FFFFFF; font-size: 15pt; font-weight: 800; padding: 18px 14px 4px 14px; }}
QLabel#marcaSub {{ color: #9DB5A6; font-size: 8.5pt; padding: 0 14px 12px 16px; }}
QListWidget#menu {{ background: transparent; border: none; outline: 0; padding: 4px 6px; }}
QListWidget#menu::item {{ color: #D8E4DC; padding: 10px 12px; margin: 2px 4px; border-radius: 8px; }}
QListWidget#menu::item:hover {{ background: rgba(255,255,255,0.08); }}
QListWidget#menu::item:selected {{ background: {SIDEBAR_SEL}; color: white; font-weight: 600; }}
QLabel#tituloVista {{ font-size: 17pt; font-weight: 800; color: {VERDE_OSCURO}; }}
QLabel#subtituloVista {{ color: {MUTED}; }}
QFrame#tarjeta {{ background: {TARJETA}; border: 1px solid {BORDE}; border-radius: 10px; }}
QFrame#tarjetaKpi {{ background: {TARJETA}; border: 1px solid {BORDE}; border-radius: 10px; }}
QFrame#tarjetaKpi:hover {{ border-color: {VERDE}; }}
QLabel#kpiTitulo {{ color: {MUTED}; font-size: 9pt; }}
QLabel#kpiValor {{ font-size: 20pt; font-weight: 800; color: {VERDE_OSCURO}; }}
QLabel#seccion {{ font-size: 11pt; font-weight: 700; color: {VERDE_OSCURO}; }}
QPushButton {{ background: white; border: 1px solid {BORDE}; border-radius: 7px;
               padding: 7px 14px; }}
QPushButton:hover {{ border-color: {VERDE}; color: {VERDE_OSCURO}; }}
QPushButton#primario {{ background: {VERDE}; color: white; border: none; font-weight: 600; }}
QPushButton#primario:hover {{ background: {VERDE_OSCURO}; }}
QPushButton#peligro {{ background: white; color: {ROJO}; border: 1px solid #E4B6B6; }}
QPushButton#peligro:hover {{ background: #FBEDED; }}
QPushButton#fondoTexto {{ background: transparent; border: none; color: {MUTED}; }}
QLineEdit, QComboBox, QDateEdit, QSpinBox, QDoubleSpinBox, QTextEdit {{
  background: white; border: 1px solid {BORDE}; border-radius: 7px; padding: 6px 8px;
  selection-background-color: {VERDE}; }}
QLineEdit:focus, QComboBox:focus, QDateEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus,
QTextEdit:focus {{ border-color: {VERDE}; }}
QComboBox::drop-down {{ border: none; width: 22px; }}
QComboBox QAbstractItemView {{ background: white; border: 1px solid {BORDE};
  selection-background-color: {VERDE_CLARO}; selection-color: {TEXTO}; }}
QTableView {{ background: white; border: 1px solid {BORDE}; border-radius: 8px;
  gridline-color: #EDF1ED; selection-background-color: {VERDE_CLARO};
  selection-color: {TEXTO}; alternate-background-color: #FAFCFA; }}
QTableView::item {{ padding: 4px 6px; }}
QHeaderView::section {{ background: #E7EEE8; color: {VERDE_OSCURO}; font-weight: 700;
  border: none; border-bottom: 1px solid {BORDE}; padding: 6px 8px; }}
QTabWidget::pane {{ border: 1px solid {BORDE}; border-radius: 8px; background: white; top: -1px; }}
QTabBar::tab {{ background: transparent; padding: 8px 16px; color: {MUTED};
  border-bottom: 2px solid transparent; }}
QTabBar::tab:selected {{ color: {VERDE_OSCURO}; font-weight: 700;
  border-bottom: 2px solid {VERDE}; }}
QTabBar::tab:hover {{ color: {VERDE_OSCURO}; }}
QListWidget#tiempo {{ background: white; border: 1px solid {BORDE}; border-radius: 8px; }}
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
