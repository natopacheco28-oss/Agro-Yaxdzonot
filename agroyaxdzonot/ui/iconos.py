"""Íconos SVG originales dibujados para Agro Yaxdzonot (sin recursos de terceros).

Cada ícono es una pieza vectorial de 24×24 de trazo simple, coloreable.
"""
from __future__ import annotations

from PySide6.QtCore import QByteArray, QSize, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

_C = {}

# Plantilla base: trazo redondeado, sin relleno
def _svg(cuerpo: str, color: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
            f'stroke="{color}" stroke-width="1.9" stroke-linecap="round" '
            f'stroke-linejoin="round">{cuerpo}</svg>')


_TRAZOS = {
    # Panel: cuatro tarjetas
    "panel": '<rect x="3" y="3" width="8" height="8" rx="2"/><rect x="13" y="3" width="8" height="5" rx="2"/>'
             '<rect x="13" y="11" width="8" height="10" rx="2"/><rect x="3" y="14" width="8" height="7" rx="2"/>',
    # Animales: cabeza de vaca estilizada
    "animales": '<path d="M5 4c2 1.6 3.5 2 7 2s5-.4 7-2c1.5 2.6 1 5-1 6.5 1 1.2 1.5 2.6 1.5 4C19.5 18 16.5 21 12 21s-7.5-3-7.5-6.5c0-1.4.5-2.8 1.5-4C4 9 3.5 6.6 5 4z"/>'
                '<circle cx="9" cy="13.5" r="0.6" fill="currentColor"/><circle cx="15" cy="13.5" r="0.6" fill="currentColor"/>'
                '<path d="M10.5 16.5h3"/>',
    # Genealogía: tres generaciones
    "genealogia": '<circle cx="12" cy="4.5" r="2.3"/><circle cx="5.5" cy="16" r="2.3"/>'
                  '<circle cx="18.5" cy="16" r="2.3"/><path d="M12 6.8v4.2"/>'
                  '<path d="M12 11H7.8a2.3 2.3 0 0 0-2.3 2.3v.2"/><path d="M12 11h4.2a2.3 2.3 0 0 1 2.3 2.3v.2"/>',
    # Reproducción: corazón
    "reproduccion": '<path d="M12 20s-7.5-4.6-9.2-9.4C1.6 7 4 4.5 6.8 4.5c2 0 3.7 1.2 5.2 3.2 1.5-2 3.2-3.2 5.2-3.2 2.8 0 5.2 2.5 4 6.1C19.5 15.4 12 20 12 20z"/>',
    # Sementales: toro con cuernos
    "sementales": '<path d="M4 5c1 3 2.5 4.5 5 5"/><path d="M20 5c-1 3-2.5 4.5-5 5"/>'
                  '<ellipse cx="12" cy="14" rx="4.6" ry="5.2"/><circle cx="10.3" cy="13.5" r="0.6" fill="currentColor"/>'
                  '<circle cx="13.7" cy="13.5" r="0.6" fill="currentColor"/><path d="M10.8 16.6c.7.8 1.7.8 2.4 0"/>',
    # Sanidad: cruz
    "sanidad": '<circle cx="12" cy="12" r="9"/><path d="M12 8v8M8 12h8"/>',
    # Potreros: cerca
    "potreros": '<path d="M3 20V9l2-3 2 3v11"/><path d="M9 20V9l2-3 2 3v11"/>'
                '<path d="M15 20V9l2-3 2 3v11"/><path d="M3 12h18M3 16h18"/>',
    # Movimientos: flecha de intercambio con moneda
    "movimientos": '<path d="M4 8h13l-3-3"/><path d="M20 16H7l3 3"/>'
                   '<circle cx="19" cy="8" r="1.6"/><circle cx="5" cy="16" r="1.6"/>',
    # Calendario
    "calendario": '<rect x="3.5" y="5" width="17" height="16" rx="2.5"/>'
                  '<path d="M3.5 10h17"/><path d="M8 3v4M16 3v4"/>',
    # Reportes: documento con gráfica
    "reportes": '<path d="M6 3h9l4 4v14H6z"/><path d="M15 3v4h4"/>'
                '<path d="M9 17v-4M12 17v-6M15 17v-3"/>',
    # Ajustes: deslizador
    "ajustes": '<path d="M4 7h16M4 12h16M4 17h16"/>'
               '<circle cx="9" cy="7" r="2.2" fill="white"/><circle cx="15" cy="12" r="2.2" fill="white"/>'
               '<circle cx="8" cy="17" r="2.2" fill="white"/>',
    "mas": '<circle cx="12" cy="12" r="9"/><path d="M12 8v8M8 12h8"/>',
    "editar": '<path d="M4 20h4L20 8l-4-4L4 16v4z"/><path d="M14 6l4 4"/>',
    "eliminar": '<path d="M4 7h16"/><path d="M9 7V4h6v3"/><path d="M6 7l1 13h10l1-13"/>'
                '<path d="M10 11v5M14 11v5"/>',
    "buscar": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/>',
    "regresar": '<path d="M19 12H5"/><path d="M11 6l-6 6 6 6"/>',
    "alerta": '<path d="M12 3L2.5 20h19L12 3z"/><path d="M12 10v4.5"/><circle cx="12" cy="17.2" r="0.7" fill="currentColor"/>',
    "foto": '<rect x="3" y="6.5" width="18" height="13" rx="2.5"/><circle cx="12" cy="13" r="3.6"/>'
            '<path d="M8 6.5L9.5 4h5L16 6.5"/>',
    "peso": '<rect x="4" y="4" width="16" height="16" rx="3"/><path d="M8 15c0-2.8 1.8-4 4-4s4 1.2 4 4"/>'
            '<circle cx="12" cy="9" r="1.4"/>',
    "excel": '<rect x="3.5" y="4" width="17" height="16" rx="2.5"/><path d="M3.5 9.3h17M3.5 14.7h17M9.5 4v16M15 4v16"/>',
    "pdf": '<path d="M6 3h9l4 4v14H6z"/><path d="M15 3v4h4"/>'
           '<path d="M8.5 15v3M8.5 15h1.2a1.3 1.3 0 0 0 0-2.6H8.5v2.6M14 12.5v5.5h1.3"/>',
    "respaldo": '<path d="M12 3v10"/><path d="M8 9l4 4 4-4"/>'
                '<path d="M4 15v3.5A2.5 2.5 0 0 0 6.5 21h11a2.5 2.5 0 0 0 2.5-2.5V15"/>',
    "importar": '<path d="M12 13V3"/><path d="M8 9l4 4 4-4"/>'
                '<path d="M4 15v3.5A2.5 2.5 0 0 0 6.5 21h11a2.5 2.5 0 0 0 2.5-2.5V15"/>',
    "parto": '<circle cx="9.5" cy="14" r="4.5"/><path d="M13 14h7M17 11l3 3-3 3"/>'
             '<path d="M7.5 13.5c.6-1.2 3.4-1.2 4 0"/>',
    "vaca": '<circle cx="12" cy="13" r="6"/><path d="M6.5 8C5 6 4.5 4.5 5 3"/><path d="M17.5 8c1.5-2 2-3.5 1.5-5"/>'
            '<circle cx="10" cy="12.5" r="0.6" fill="currentColor"/><circle cx="14" cy="12.5" r="0.6" fill="currentColor"/>',
    "aceptar": '<path d="M4 12.5l5 5L20 6.5"/>',
    "lote": '<rect x="3" y="8" width="7" height="7" rx="1.5"/><rect x="14" y="8" width="7" height="7" rx="1.5"/>'
            '<path d="M6.5 15v4M17.5 15v4M3 21h18"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 10.5V16"/><circle cx="12" cy="7.8" r="0.7" fill="currentColor"/>',
}


def icono(nombre: str, color: str = "#1D2723", tam: int = 24) -> QIcon:
    clave = (nombre, color, tam)
    if clave not in _C:
        cuerpo = _TRAZOS.get(nombre, _TRAZOS["info"]).replace("currentColor", color)
        renderer = QSvgRenderer(QByteArray(_svg(cuerpo, color).encode()))
        pm = QPixmap(tam, tam)
        pm.fill(Qt.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing)
        renderer.render(p)
        p.end()
        _C[clave] = QIcon(pm)
    return _C[clave]


def pixmap(nombre: str, color: str, tam: int = 14) -> QPixmap:
    return icono(nombre, color, tam).pixmap(QSize(tam, tam))


def pixmap_svg_ruta(ruta, tam: int, dpr: float = 1.0) -> QPixmap:
    """Renderiza un archivo SVG de marca (icono/logo) a un pixmap nítido:
    dibuja a tam*dpr píxeles reales y marca devicePixelRatio para pantallas
    de alta densidad (100 %, 125 % y 150 % en Windows)."""
    renderer = QSvgRenderer(str(ruta))
    pm = QPixmap(int(tam * dpr), int(tam * dpr))
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    renderer.render(p)
    p.end()
    pm.setDevicePixelRatio(dpr)
    return pm
