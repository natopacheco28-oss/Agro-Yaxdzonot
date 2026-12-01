"""Vista Genealogía: árbol navegable, evaluador de cruzamientos y
búsqueda rápida de parentescos.
"""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QPushButton, QSpinBox,
                               QVBoxLayout, QWidget)

from agroyaxdzonot.core import genealogia, repos
from agroyaxdzonot.db import bd
from agroyaxdzonot.ui import tema
from agroyaxdzonot.ui.widgets import ArbolGenealogico, SelectorAnimal


def _tarjeta() -> tuple:
    t = QFrame()
    t.setObjectName("tarjeta")
    return t, QVBoxLayout(t)


class VistaGenealogia(QWidget):
    def __init__(self, principal=None):
        super().__init__()
        self.principal = principal
        v = QVBoxLayout(self)
        v.setContentsMargins(22, 20, 22, 14)
        v.setSpacing(10)
        t = QLabel("Genealogía")
        t.setObjectName("tituloVista")
        sub = QLabel("Árboles con profundidad ilimitada según sus registros · "
                     "consanguinidad exacta · búsqueda de parentescos")
        sub.setObjectName("subtituloVista")
        v.addWidget(t)
        v.addWidget(sub)

        fila = QHBoxLayout()
        fila.addWidget(QLabel("Animal raíz:"))
        self.sel = SelectorAnimal(estado=None)
        self.sel.currentIndexChanged.connect(self._mostrar)
        fila.addWidget(self.sel, 2)
        fila.addWidget(QLabel("Generaciones visibles:"))
        self.prof = QSpinBox()
        self.prof.setRange(1, 8)
        self.prof.setValue(4)
        self.prof.valueChanged.connect(self._mostrar)
        fila.addWidget(self.prof)
        self.btn_desc = QPushButton("Ver descendientes")
        self.btn_desc.setCheckable(True)
        self.btn_desc.toggled.connect(lambda _: self._mostrar())
        fila.addWidget(self.btn_desc)
        v.addLayout(fila)

        h = QHBoxLayout()
        ar, var = _tarjeta()
        self.arbol = ArbolGenealogico()
        self.arbol.nodoDobleClic.connect(self._centrar)
        var.addWidget(self.arbol)
        h.addWidget(ar, 3)

        der, vd = _tarjeta()
        vd.addWidget(QLabel("Búsqueda de parentescos"))
        self.sel_b = SelectorAnimal(estado=None)
        self.sel_b.currentIndexChanged.connect(self._parentesco)
        vd.addWidget(self.sel_b)
        self.sel_a = SelectorAnimal(estado=None)
        self.sel_a.currentIndexChanged.connect(self._parentesco)
        vd.addWidget(self.sel_a)
        self.lbl_par = QLabel("Seleccione dos animales para describir su parentesco.")
        self.lbl_par.setWordWrap(True)
        self.lbl_par.setStyleSheet("font-size: 10.5pt;")
        vd.addWidget(self.lbl_par)
        vd.addSpacing(10)
        vd.addWidget(QLabel("Evaluador de cruzamientos (consanguinidad)"))
        self.sel_sem = SelectorAnimal()
        self.sel_sem.currentIndexChanged.connect(self._cruza)
        vd.addWidget(self.sel_sem)
        self.sel_hem = SelectorAnimal()
        self.sel_hem.currentIndexChanged.connect(self._cruza)
        vd.addWidget(self.sel_hem)
        self.lbl_cruza = QLabel("")
        self.lbl_cruza.setWordWrap(True)
        vd.addWidget(self.lbl_cruza)
        vd.addStretch(1)
        h.addWidget(der, 2)
        v.addLayout(h, 1)

    def refrescar(self):
        actual = self.sel.id_actual()
        self.sel.cargar(estado=None)
        self.sel_b.cargar(estado=None)
        self.sel_a.cargar(estado=None)
        self.sel_sem.cargar(sexo="M")
        self.sel_hem.cargar(sexo="H")
        if actual:
            self.sel.fijar(actual)
            self.sel_b.fijar(actual)

    def _mostrar(self):
        aid = self.sel.id_actual()
        if aid is None:
            return
        prof = int(self.prof.value())
        if self.btn_desc.isChecked():
            self.arbol.mostrar_descendientes(aid, prof)
        else:
            self.arbol.mostrar_ancestros(aid, prof)

    def _centrar(self, animal_id: int):
        self.sel.fijar(animal_id)
        self._mostrar()

    def _parentesco(self):
        a, b = self.sel_a.id_actual(), self.sel_b.id_actual()
        if not a or not b or a == b:
            self.lbl_par.setText("Seleccione dos animales distintos.")
            return
        r = genealogia.parentesco(a, b, bd())
        self.lbl_par.setText(f"<b>{r['texto']}</b><br>{r['detalle']}")

    def _cruza(self):
        s, h = self.sel_sem.id_actual(), self.sel_hem.id_actual()
        if not s or not h:
            self.lbl_cruza.setText("")
            return
        r = genealogia.evaluar_cruzamiento(s, h, bd())
        color = {"sin_riesgo": tema.VERDE_OSCURO, "bajo": tema.AMBAR,
                 "alto": tema.ROJO}[r["nivel"]]
        self.lbl_cruza.setStyleSheet(f"color: {color}; font-weight: 700;")
        self.lbl_cruza.setText(f"{r['porcentaje']:.2f}% de consanguinidad esperada. {r['mensaje']}")

    def mostrar(self, animal_id=None):
        if animal_id:
            self.sel.fijar(animal_id)
            self.sel_a.fijar(animal_id)
            self._mostrar()
            self._parentesco()
