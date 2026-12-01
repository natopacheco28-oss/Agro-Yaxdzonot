"""Ventana principal: barra lateral de navegación, búsqueda global y pila de vistas."""
from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QLineEdit, QListWidget,
                               QListWidgetItem, QMainWindow, QStackedWidget,
                               QVBoxLayout, QWidget)

from agroyaxdzonot import config
from agroyaxdzonot.core import repos
from agroyaxdzonot.db import bd
from agroyaxdzonot.ui import iconos, tema
from agroyaxdzonot.ui.widgets import MarcoConMarcaAgua
from agroyaxdzonot.ui.vistas import (VistaAjustes, VistaAnimales, VistaCalendario,
                                     VistaDetalleAnimal, VistaGenealogia,
                                     VistaMovimientos, VistaPanel, VistaPotreros,
                                     VistaReproduccion, VistaReportes, VistaSanidad,
                                     VistaSementales)

SECCIONES = [
    ("panel", "Panel de inicio", "panel"),
    ("animales", "Animales", "animales"),
    ("genealogia", "Genealogía", "genealogia"),
    ("reproduccion", "Reproducción", "reproduccion"),
    ("sementales", "Sementales", "sementales"),
    ("sanidad", "Sanidad", "sanidad"),
    ("potreros", "Potreros y lotes", "potreros"),
    ("movimientos", "Compras y ventas", "movimientos"),
    ("calendario", "Calendario", "calendario"),
    ("reportes", "Reportes", "reportes"),
    ("ajustes", "Ajustes y datos", "ajustes"),
]


class VentanaPrincipal(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{config.APP_NOMBRE} — Control de hato local")
        self.resize(1280, 800)
        self.setMinimumSize(1024, 660)

        central = QWidget()
        h = QHBoxLayout(central)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(0)

        # --- Barra lateral con la marca ---
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(238)
        vs = QVBoxLayout(sidebar)
        vs.setContentsMargins(0, 0, 0, 8)
        vs.setSpacing(0)
        marca_fila = QHBoxLayout()
        marca_fila.setContentsMargins(16, 16, 8, 0)
        lbl_icono = QLabel()
        ruta_icono = config.branding_dir() / "icono.svg"
        if ruta_icono.exists():
            lbl_icono.setPixmap(iconos.pixmap_svg_ruta(
                ruta_icono, 44, self.devicePixelRatioF()))
        lbl_icono.setFixedSize(46, 46)
        marca_fila.addWidget(lbl_icono)
        col_marca = QVBoxLayout()
        col_marca.setSpacing(0)
        marca = QLabel(config.APP_CORTO.upper())
        marca.setObjectName("marca")
        marca_sub = QLabel("Genética y Control")
        marca_sub.setObjectName("marcaSub")
        col_marca.addWidget(marca)
        col_marca.addWidget(marca_sub)
        marca_fila.addLayout(col_marca, 1)
        vs.addLayout(marca_fila)
        sub = QLabel("Control de hato local · sin internet")
        sub.setObjectName("marcaSub")
        vs.addWidget(sub)
        self.menu = QListWidget()
        self.menu.setObjectName("menu")
        self.menu.setIconSize(QSize(22, 22))
        for clave, titulo, icono in SECCIONES:
            it = QListWidgetItem(iconos.icono(icono, "#E8F3E9"), titulo)
            it.setData(Qt.UserRole, clave)
            self.menu.addItem(it)
        vs.addWidget(self.menu, 1)
        pie = QLabel(f"v{config.VERSION} · datos 100 % locales")
        pie.setObjectName("marcaSub")
        vs.addWidget(pie)
        h.addWidget(sidebar)

        # --- Área central ---
        vcentral = QVBoxLayout()
        vcentral.setContentsMargins(0, 0, 0, 0)
        vcentral.setSpacing(0)

        barra = QWidget()
        barra.setFixedHeight(56)
        barra.setStyleSheet(f"background: {tema.FONDO}; border-bottom: 1px solid {tema.BORDE};")
        hb = QHBoxLayout(barra)
        hb.setContentsMargins(22, 8, 22, 8)
        self.lbl_titulo = QLabel("")
        self.lbl_titulo.setStyleSheet(f"font-size: 12pt; font-weight: 700; color: {tema.VERDE_OSCURO};")
        hb.addWidget(self.lbl_titulo)
        hb.addStretch(1)
        self.buscar = QLineEdit()
        self.buscar.setPlaceholderText("Búsqueda global: arete o nombre…")
        self.buscar.setFixedWidth(300)
        self.buscar.addAction(iconos.icono("buscar", tema.MUTED), QLineEdit.LeadingPosition)
        self.buscar.returnPressed.connect(self._buscar)
        hb.addWidget(self.buscar)
        vcentral.addWidget(barra)

        self.pila = QStackedWidget()
        self.vista_panel = VistaPanel(self)
        self.vista_animales = VistaAnimales(self)
        self.vista_genealogia = VistaGenealogia(self)
        self.vista_reproduccion = VistaReproduccion(self)
        self.vista_sementales = VistaSementales(self)
        self.vista_sanidad = VistaSanidad(self)
        self.vista_potreros = VistaPotreros(self)
        self.vista_movimientos = VistaMovimientos(self)
        self.vista_calendario = VistaCalendario(self)
        self.vista_reportes = VistaReportes(self)
        self.vista_ajustes = VistaAjustes(self)
        self.vista_detalle = VistaDetalleAnimal(self)

        self.vistas_por_clave = {
            "panel": self.vista_panel, "animales": self.vista_animales,
            "genealogia": self.vista_genealogia, "reproduccion": self.vista_reproduccion,
            "sementales": self.vista_sementales, "sanidad": self.vista_sanidad,
            "potreros": self.vista_potreros, "movimientos": self.vista_movimientos,
            "calendario": self.vista_calendario, "reportes": self.vista_reportes,
            "ajustes": self.vista_ajustes,
        }
        self._indice_detalle = self.pila.addWidget(self.vista_detalle)
        for clave, _titulo, _i in SECCIONES:
            self.pila.addWidget(self.vistas_por_clave[clave])

        vcentral.addWidget(self.pila, 1)
        marco = MarcoConMarcaAgua()
        marco.setLayout(vcentral)
        h.addWidget(marco, 1)
        self.setCentralWidget(central)

        self.menu.currentRowChanged.connect(self._navegar_menu)
        self.menu.setCurrentRow(0)

    # ------------------------------------------------------------------ navegación
    def _navegar_menu(self, fila):
        if fila < 0:
            return
        clave = self.menu.item(fila).data(Qt.UserRole)
        self.navegar(clave)

    def navegar(self, clave: str, parametro=None):
        vista = self.vistas_por_clave.get(clave)
        if vista is None:
            return
        self.lbl_titulo.setText(dict((c, t) for c, t, _i in SECCIONES).get(clave, ""))
        idx = self.pila.indexOf(vista)
        self.pila.setCurrentIndex(idx)
        if hasattr(vista, "refrescar"):
            vista.refrescar()
        if parametro is not None and hasattr(vista, "mostrar"):
            vista.mostrar(parametro)

    def abrir_ficha(self, animal_id: int):
        self.lbl_titulo.setText("Ficha del animal")
        self.pila.setCurrentIndex(self._indice_detalle)
        self.vista_detalle.mostrar(animal_id)

    def regresar(self):
        # regresa a la vista del menú actualmente seleccionada
        clave = None
        if self.menu.currentItem() is not None:
            clave = self.menu.currentItem().data(Qt.UserRole)
        vista = self.vistas_por_clave.get(clave or "animales", self.vista_animales)
        self.pila.setCurrentIndex(self.pila.indexOf(vista))
        if hasattr(vista, "refrescar"):
            vista.refrescar()

    def _buscar(self):
        texto = self.buscar.text().strip()
        if not texto:
            return
        resultados = repos.buscar_global(texto, bd())
        if len(resultados) == 1:
            self.abrir_ficha(resultados[0]["id"])
        elif len(resultados) == 0:
            self.statusBar().showMessage(
                f"Sin coincidencias para '{texto}' por 4 segundos", 4000)
        else:
            self.navegar("animales")
            self.vista_animales.txt_buscar.setText(texto)

    def refrescar_todo(self):
        for vista in self.vistas_por_clave.values():
            if hasattr(vista, "refrescar"):
                vista.refrescar()
