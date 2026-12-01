"""Vista Sementales: expedientes de machos con estadísticas reproductivas
y registro de cruzamientos raciales.
"""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QHBoxLayout, QLabel, QPushButton, QTabWidget,
                               QVBoxLayout, QWidget)

from agroyaxdzonot.core import genealogia, repos, reproduccion
from agroyaxdzonot.db import bd
from agroyaxdzonot.ui import iconos, tema
from agroyaxdzonot.ui.widgets import TablaBase

COL_SEM = [
    dict(clave="arete", titulo="Arete", ancho=110),
    dict(clave="nombre", titulo="Nombre", ancho=140),
    dict(clave="raza", titulo="Raza", ancho=110),
    dict(clave="estado", titulo="Estado", ancho=90),
    dict(clave="servicios", titulo="Servicios", ancho=90, alinear="cen"),
    dict(clave="hembras_atendidas", titulo="Hembras", ancho=80, alinear="cen"),
    dict(clave="descendientes", titulo="Descendientes", ancho=110, alinear="cen"),
    dict(clave="crias_vivas", titulo="Crías vivas", ancho=90, alinear="cen"),
    dict(clave="crias_muertas", titulo="Pérdidas", ancho=80, alinear="cen"),
]

COL_CRUZAS = [
    dict(clave="raza_madre", titulo="Raza de la madre", ancho=170),
    dict(clave="raza_semental", titulo="Raza del semental / semen", ancho=190),
    dict(clave="montas", titulo="Servicios", ancho=90, alinear="cen"),
    dict(clave="partos", titulo="Partos derivados", ancho=120, alinear="cen"),
]


class VistaSementales(QWidget):
    def __init__(self, principal=None):
        super().__init__()
        self.principal = principal
        v = QVBoxLayout(self)
        v.setContentsMargins(22, 20, 22, 14)
        v.setSpacing(10)
        t = QLabel("Sementales y genética")
        t.setObjectName("tituloVista")
        sub = QLabel("Expedientes individuales, resultados reproductivos y cruzamientos raciales")
        sub.setObjectName("subtituloVista")
        v.addWidget(t)
        v.addWidget(sub)

        fila = QHBoxLayout()
        btn = QPushButton(iconos.icono("info"), "Ver genealogía del semental")
        btn.clicked.connect(self._ver_genealogia)
        fila.addWidget(btn)
        btn_cruza = QPushButton(iconos.icono("reproduccion"), "Evaluar cruzamiento")
        btn_cruza.clicked.connect(self._evaluar)
        fila.addWidget(btn_cruza)
        fila.addStretch(1)
        self.lbl_info = QLabel("")
        self.lbl_info.setStyleSheet(f"color: {tema.MUTED};")
        fila.addWidget(self.lbl_info, 1)
        v.addLayout(fila)

        self.tabs = QTabWidget()
        w1 = QWidget(); v1 = QVBoxLayout(w1); v1.setContentsMargins(0, 8, 0, 0)
        self.tabla = TablaBase(COL_SEM)
        self.tabla.doubleClicked.connect(self._abrir_ficha)
        v1.addWidget(self.tabla, 1)
        self.tabs.addTab(w1, "Sementales")
        w2 = QWidget(); v2 = QVBoxLayout(w2); v2.setContentsMargins(0, 8, 0, 0)
        v2.addWidget(QLabel("Registro de cruzamientos: combinaciones de raza de la madre × "
                            "raza del semental (o del semen usado en inseminación)."))
        self.tabla_cruzas = TablaBase(COL_CRUZAS)
        v2.addWidget(self.tabla_cruzas, 1)
        self.tabs.addTab(w2, "Cruzamientos")
        v.addWidget(self.tabs, 1)

    def refrescar(self):
        d = bd()
        self.tabla.set_datos(reproduccion.resumen_sementales(d))
        self.tabla_cruzas.set_datos(reproduccion.cruzamientos(d))
        n = len(reproduccion.resumen_sementales(d))
        self.lbl_info.setText(f"{n} macho(s) en el sistema · doble clic para abrir su expediente")

    def _abrir_ficha(self):
        f = self.tabla.fila_actual()
        if f and self.principal:
            self.principal.abrir_ficha(f["id"])

    def _ver_genealogia(self):
        f = self.tabla.fila_actual()
        if f and self.principal:
            self.principal.navegar("genealogia", f["id"])

    def _evaluar(self):
        f = self.tabla.fila_actual()
        dlg = None
        from agroyaxdzonot.ui.dialogos import DialogoCruzamiento
        if f:
            dlg = DialogoCruzamiento(semental_id=f["id"], padre=self)
        else:
            dlg = DialogoCruzamiento(padre=self)
        dlg.exec()
