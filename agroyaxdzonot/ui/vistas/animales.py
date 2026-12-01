"""Vista Animales: tabla filtrable, captura individual y por lotes,
edición, eventos rápidos y accesos a Excel.
"""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QComboBox, QFrame, QHBoxLayout, QLabel, QLineEdit,
                               QMessageBox, QPushButton, QVBoxLayout, QWidget)

from agroyaxdzonot.core import repos
from agroyaxdzonot.db import bd
from agroyaxdzonot.ui import iconos, tema
from agroyaxdzonot.ui.dialogos import (DialogoAnimal, DialogoCapturaLotes, DialogoPeso,
                                       DialogoSanidad, DialogoTrasladarLote)
from agroyaxdzonot.ui.widgets import TablaBase

COLUMNAS = [
    dict(clave="arete", titulo="Arete", ancho=110),
    dict(clave="nombre", titulo="Nombre", ancho=130),
    dict(clave="especie_nombre", titulo="Especie", ancho=80),
    dict(clave="raza", titulo="Raza", ancho=100),
    dict(clave="sexo", titulo="Sexo", ancho=56, fmt="sexo" if False else "texto"),
    dict(clave="fecha_nacimiento", titulo="Nacimiento", ancho=96, fmt="fecha"),
    dict(clave="edad", titulo="Edad", ancho=90),
    dict(clave="estado", titulo="Estado", ancho=90),
    dict(clave="lote_nombre", titulo="Lote", ancho=100),
    dict(clave="potrero_nombre", titulo="Potrero", ancho=110),
    dict(clave="madre_arete", titulo="Madre", ancho=90),
    dict(clave="padre_arete", titulo="Padre", ancho=90),
]


class VistaAnimales(QWidget):
    def __init__(self, principal=None):
        super().__init__()
        self.principal = principal
        v = QVBoxLayout(self)
        v.setContentsMargins(22, 20, 22, 14)
        v.setSpacing(10)

        t = QLabel("Animales")
        t.setObjectName("tituloVista")
        v.addWidget(t)

        # Filtros
        f = QFrame()
        f.setObjectName("tarjeta")
        fl = QHBoxLayout(f)
        fl.setContentsMargins(10, 8, 10, 8)
        self.txt_buscar = QLineEdit()
        self.txt_buscar.setPlaceholderText("Buscar por arete, nombre, raza o señas…")
        self.txt_buscar.textChanged.connect(self.refrescar)
        fl.addWidget(self.txt_buscar, 2)
        self.cmb_especie = QComboBox()
        self.cmb_especie.addItem("— Toda especie —", None)
        for e in repos.especies(bd()):
            self.cmb_especie.addItem(e["nombre"], e["id"])
        self.cmb_especie.currentIndexChanged.connect(self.refrescar)
        fl.addWidget(self.cmb_especie, 1)
        self.cmb_sexo = QComboBox()
        self.cmb_sexo.addItem("— Ambos sexos —", None)
        self.cmb_sexo.addItem("Hembras", "H")
        self.cmb_sexo.addItem("Machos", "M")
        self.cmb_sexo.currentIndexChanged.connect(self.refrescar)
        fl.addWidget(self.cmb_sexo, 1)
        self.cmb_estado = QComboBox()
        self.cmb_estado.addItem("— Todos los estados —", None)
        for e in repos.ESTADOS:
            self.cmb_estado.addItem(e, e)
        self.cmb_estado.currentIndexChanged.connect(self.refrescar)
        fl.addWidget(self.cmb_estado, 1)
        self.cmb_potrero = QComboBox()
        self.cmb_potrero.addItem("— Todo potrero —", None)
        for p in repos.potreros(bd()):
            self.cmb_potrero.addItem(p["nombre"], p["id"])
        self.cmb_potrero.currentIndexChanged.connect(self.refrescar)
        fl.addWidget(self.cmb_potrero, 1)
        v.addWidget(f)

        self.tabla = TablaBase(COLUMNAS)
        self.tabla.doubleClicked.connect(self._abrir_ficha)
        v.addWidget(self.tabla, 1)

        # Acciones
        acc = QHBoxLayout()
        self.lbl_contador = QLabel("")
        self.lbl_contador.setStyleSheet(f"color: {tema.MUTED};")
        acc.addWidget(self.lbl_contador)
        acc.addStretch(1)
        btn_nuevo = QPushButton(iconos.icono("mas", "#FFFFFF"), "Nuevo animal")
        btn_nuevo.setObjectName("primario")
        btn_nuevo.clicked.connect(self._nuevo)
        btn_lotes = QPushButton(iconos.icono("lote"), "Captura por lotes")
        btn_lotes.clicked.connect(self._captura_lotes)
        btn_editar = QPushButton(iconos.icono("editar"), "Editar")
        btn_editar.clicked.connect(self._editar)
        btn_peso = QPushButton(iconos.icono("peso"), "Registrar peso")
        btn_peso.clicked.connect(lambda: self._evento(DialogoPeso))
        btn_sanidad = QPushButton(iconos.icono("sanidad"), "Sanidad")
        btn_sanidad.clicked.connect(lambda: self._evento(DialogoSanidad))
        btn_traslado = QPushButton(iconos.icono("potreros"), "Trasladar")
        btn_traslado.clicked.connect(self._trasladar)
        for b in (btn_nuevo, btn_lotes, btn_editar, btn_peso, btn_sanidad, btn_traslado):
            acc.addWidget(b)
        v.addLayout(acc)

    def refrescar(self):
        d = bd()
        filtros = dict(
            texto=self.txt_buscar.text() or None,
            especie_id=self.cmb_especie.currentData(),
            sexo=self.cmb_sexo.currentData(),
            estado=self.cmb_estado.currentData(),
            potrero_id=self.cmb_potrero.currentData(),
        )
        filas = repos.animales(filtros, d)
        for f2 in filas:
            f2["edad"] = repos.edad_texto(f2["fecha_nacimiento"])
            f2["sexo"] = "Hembra" if f2["sexo"] == "H" else "Macho"
        self.tabla.set_datos(filas)
        self.lbl_contador.setText(f"{len(filas)} animal(es) · doble clic para abrir la ficha")

    def _filtros_vigentes(self) -> dict:
        return dict(
            texto=self.txt_buscar.text() or None,
            especie_id=self.cmb_especie.currentData(),
            sexo=self.cmb_sexo.currentData(),
            estado=self.cmb_estado.currentData(),
        )

    def _nuevo(self):
        dlg = DialogoAnimal(padre=self)
        if dlg.exec():
            repos.crear_animal(dlg.datos(), bd())
            self.refrescar()
            if self.principal:
                self.principal.refrescar_todo()

    def _captura_lotes(self):
        dlg = DialogoCapturaLotes(padre=self)
        if dlg.exec():
            datos = dlg.animales_parseados()
            n = 0
            for d2 in datos:
                repos.crear_animal(d2, bd())
                n += 1
            QMessageBox.information(self, "Captura por lotes",
                                    f"Se registraron {n} animales correctamente.")
            self.refrescar()
            if self.principal:
                self.principal.refrescar_todo()

    def _abrir_ficha(self):
        fila = self.tabla.fila_actual()
        if fila and self.principal:
            self.principal.abrir_ficha(fila["id"])

    def _editar(self):
        fila = self.tabla.fila_actual()
        if not fila:
            QMessageBox.information(self, "Animales", "Seleccione un animal de la tabla.")
            return
        dlg = DialogoAnimal(fila["id"], padre=self)
        if dlg.exec():
            repos.actualizar_animal(fila["id"], dlg.datos(), bd())
            self.refrescar()
            if self.principal:
                self.principal.refrescar_todo()

    def _evento(self, clase_dialogo):
        sel = [f["id"] for f in self.tabla.seleccionadas()]
        if clase_dialogo is DialogoSanidad and len(sel) > 1:
            dlg = DialogoSanidad(animales_lote=sel, padre=self)
            if dlg.exec():
                repos.eventos_sanidad_lote(sel, dlg.datos(), bd())
                self.refrescar()
            return
        dlg = clase_dialogo(animal_id=sel[0] if sel else None, padre=self)
        if dlg.exec():
            d = dlg.datos()
            if clase_dialogo is DialogoPeso:
                repos.crear_peso(d["animal_id"], d["fecha"], d["peso_kg"],
                                 d.get("condicion_corporal"), d.get("notas") or "", bd())
            else:
                repos.eventos_sanidad_lote([d["animal_id"]], d, bd())
            self.refrescar()
            if self.principal:
                self.principal.refrescar_todo()

    def _trasladar(self):
        sel = [f["id"] for f in self.tabla.seleccionadas()]
        if not sel:
            QMessageBox.information(self, "Animales",
                                    "Seleccione uno o más animales de la tabla.")
            return
        dlg = DialogoTrasladarLote(sel, padre=self)
        if dlg.exec():
            d = dlg.datos()
            repos.trasladar_animales(sel, d["fecha"], d["potrero_destino_id"],
                                     d["lote_destino_id"], d["notas"] or "", bd())
            self.refrescar()
            if self.principal:
                self.principal.refrescar_todo()
