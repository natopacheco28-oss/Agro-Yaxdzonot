"""Vistas de la aplicación (una por sección de navegación)."""
from agroyaxdzonot.ui.vistas.panel import VistaPanel
from agroyaxdzonot.ui.vistas.animales import VistaAnimales
from agroyaxdzonot.ui.vistas.detalle_animal import VistaDetalleAnimal
from agroyaxdzonot.ui.vistas.genealogia import VistaGenealogia
from agroyaxdzonot.ui.vistas.reproduccion import VistaReproduccion
from agroyaxdzonot.ui.vistas.sementales import VistaSementales
from agroyaxdzonot.ui.vistas.sanidad import VistaSanidad
from agroyaxdzonot.ui.vistas.potreros import VistaPotreros
from agroyaxdzonot.ui.vistas.movimientos import VistaMovimientos
from agroyaxdzonot.ui.vistas.calendario import VistaCalendario
from agroyaxdzonot.ui.vistas.reportes import VistaReportes
from agroyaxdzonot.ui.vistas.ajustes import VistaAjustes

__all__ = [
    "VistaPanel", "VistaAnimales", "VistaDetalleAnimal", "VistaGenealogia",
    "VistaReproduccion", "VistaSementales", "VistaSanidad", "VistaPotreros",
    "VistaMovimientos", "VistaCalendario", "VistaReportes", "VistaAjustes",
]
