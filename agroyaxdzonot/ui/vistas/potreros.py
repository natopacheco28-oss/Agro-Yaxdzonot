"""Vista Potreros y lotes: gestión de potreros/lotes y ubicación de animales."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QHBoxLayout, QLabel, QMessageBox, QPushButton,
                               QTabWidget, QVBoxLayout, QWidget)

from agroyaxdzonot.core import repos
from agroyaxdzonot.db import bd
from agroyaxdzonot.ui import iconos, tema
from agroyaxdzonot.ui.dialogos import DialogoLote, DialogoPotrero
from agroyaxdzonot.ui.widgets import TablaBase

COL_POTREROS = [
    dict(clave="nombre", titulo="Nombre", ancho=170),
    dict(clave="tipo", titulo="Tipo", ancho=150),
    dict(clave="superficie_ha", titulo="Superficie (ha)", ancho=110, fmt="decimal"),
    dict(clave="animales_activo", titulo="Animales activos", ancho=120, alinear="cen"),
    dict(clave="notas", titulo="Notas", ancho=220),
]

COL_LOTES = [
    dict(clave="nombre", titulo="Nombre", ancho=170),
    dict(clave="descripcion", titulo="Descripción", ancho=250),
    dict(clave="animales_activo", titulo="Animales activos", ancho=120, alinear="cen"),
]

COL_ANIMALES_UB = [
    dict(clave="arete", titulo="Arete", ancho=110),
    dict(clave="nombre", titulo="Nombre", ancho=130),
    dict(clave="especie_nombre", titulo="Especie", ancho=90),
    dict(clave="sexo_t", titulo="Sexo", ancho=70, alinear="cen"),
    dict(clave="lote_nombre", titulo="Lote", ancho=110),
    dict(clave="potrero_nombre", titulo="Potrero", ancho=120),
    dict(clave="estado", titulo="Estado", ancho=90),
]


class VistaPotreros(QWidget):
    def __init__(self, principal=None):
        super().__init__()
        self.principal = principal
        v = QVBoxLayout(self)
        v.setContentsMargins(22, 20, 22, 14)
        v.setSpacing(10)
        t = QLabel("Potreros y lotes")
        t.setObjectName("tituloVista")
        v.addWidget(t)

        acc = QHBoxLayout()
        btn_p = QPushButton(iconos.icono("mas"), "Nuevo potrero")
        btn_p.setObjectName("primario")
        btn_p.clicked.connect(self._nuevo_potrero)
        btn_pe = QPushButton(iconos.icono("editar"), "Editar potrero")
        btn_pe.clicked.connect(self._editar_potrero)
        btn_l = QPushButton(iconos.icono("lote"), "Nuevo lote")
        btn_l.clicked.connect(self._nuevo_lote)
        btn_le = QPushButton(iconos.icono("editar"), "Editar lote")
        btn_le.clicked.connect(self._editar_lote)
        acc.addWidget(btn_p)
        acc.addWidget(btn_pe)
        acc.addWidget(btn_l)
        acc.addWidget(btn_le)
        acc.addStretch(1)
        self.lbl_info = QLabel("")
        self.lbl_info.setStyleSheet(f"color: {tema.MUTED};")
        acc.addWidget(self.lbl_info, 1)
        v.addLayout(acc)

        self.tabs = QTabWidget()
        w0 = QWidget(); v0 = QVBoxLayout(w0); v0.setContentsMargins(0, 8, 0, 0)
        self.tabla_animales = TablaBase(COL_ANIMALES_UB)
        self.tabla_animales.doubleClicked.connect(self._abrir_animal)
        v0.addWidget(self.tabla_animales, 1)
        self.tabs.addTab(w0, "Animales por ubicación")
        w1 = QWidget(); v1 = QVBoxLayout(w1); v1.setContentsMargins(0, 8, 0, 0)
        self.tabla_potreros = TablaBase(COL_POTREROS)
        v1.addWidget(self.tabla_potreros, 1)
        self.tabs.addTab(w1, "Potreros")
        w2 = QWidget(); v2 = QVBoxLayout(w2); v2.setContentsMargins(0, 8, 0, 0)
        self.tabla_lotes = TablaBase(COL_LOTES)
        v2.addWidget(self.tabla_lotes, 1)
        self.tabs.addTab(w2, "Lotes")
        v.addWidget(self.tabs, 1)

    def refrescar(self):
        d = bd()
        potreros = repos.potreros(d)
        self.tabla_potreros.set_datos(potreros)
        self.tabla_lotes.set_datos(repos.lotes(d))
        filas = repos.animales(bd=d)
        for f in filas:
            f["sexo_t"] = "Hembra" if f["sexo"] == "H" else "Macho"
        self.tabla_animales.set_datos(filas)
        activos = sum(1 for f in filas if f["estado"] == "Activo")
        self.lbl_info.setText(f"{len(potreros)} potrero(s) · {len(repos.lotes(d))} lote(s) · "
                              f"{activos} animales activos")

    def _abrir_animal(self):
        f = self.tabla_animales.fila_actual()
        if f and self.principal:
            self.principal.abrir_ficha(f["id"])

    def _nuevo_potrero(self):
        dlg = DialogoPotrero(padre=self)
        if dlg.exec():
            repos.crear_potrero(dlg.datos(), bd())
            self.refrescar()

    def _editar_potrero(self):
        f = self.tabla_potreros.fila_actual()
        if not f:
            QMessageBox.information(self, "Potreros", "Seleccione un potrero.")
            return
        dlg = DialogoPotrero(f, padre=self)
        if dlg.exec():
            repos.actualizar_potrero(f["id"], dlg.datos(), bd())
            self.refrescar()

    def _nuevo_lote(self):
        dlg = DialogoLote(padre=self)
        if dlg.exec():
            repos.crear_lote(dlg.datos(), bd())
            self.refrescar()

    def _editar_lote(self):
        f = self.tabla_lotes.fila_actual()
        if not f:
            QMessageBox.information(self, "Lotes", "Seleccione un lote.")
            return
        dlg = DialogoLote(f, padre=self)
        if dlg.exec():
            repos.actualizar_lote(f["id"], dlg.datos(), bd())
            self.refrescar()
