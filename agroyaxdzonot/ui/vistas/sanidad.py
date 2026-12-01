"""Vista Sanidad: eventos por animal o por lotes, próximas aplicaciones
y recordatorios.
"""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QComboBox, QHBoxLayout, QLabel, QMessageBox, QPushButton,
                               QVBoxLayout, QWidget)

from agroyaxdzonot.core import repos
from agroyaxdzonot.db import bd
from agroyaxdzonot.ui import iconos, tema
from agroyaxdzonot.ui.dialogos import DialogoSanidad
from agroyaxdzonot.ui.widgets import TablaBase

COL_EVENTOS = [
    dict(clave="fecha", titulo="Fecha", ancho=100, fmt="fecha"),
    dict(clave="arete", titulo="Arete", ancho=100),
    dict(clave="nombre", titulo="Animal", ancho=130),
    dict(clave="tipo", titulo="Tipo", ancho=120),
    dict(clave="concepto", titulo="Concepto", ancho=170),
    dict(clave="producto", titulo="Producto", ancho=130),
    dict(clave="dosis", titulo="Dosis", ancho=90),
    dict(clave="via", titulo="Vía", ancho=100),
    dict(clave="fecha_proxima", titulo="Próxima", ancho=100, fmt="fecha"),
    dict(clave="dias_retiro", titulo="Retiro (d)", ancho=80, alinear="cen"),
    dict(clave="veterinario", titulo="Veterinario", ancho=120),
    dict(clave="costo", titulo="Costo", ancho=90, fmt="decimal", alinear="der"),
]

COL_PROXIMAS = [
    dict(clave="fecha_proxima", titulo="Vence", ancho=100, fmt="fecha"),
    dict(clave="arete", titulo="Arete", ancho=100),
    dict(clave="nombre", titulo="Animal", ancho=130),
    dict(clave="tipo", titulo="Tipo", ancho=120),
    dict(clave="concepto", titulo="Concepto", ancho=170),
    dict(clave="fecha", titulo="Aplicado", ancho=100, fmt="fecha"),
    dict(clave="dias_retiro", titulo="Retiro (d)", ancho=80, alinear="cen"),
]


class VistaSanidad(QWidget):
    def __init__(self, principal=None):
        super().__init__()
        self.principal = principal
        v = QVBoxLayout(self)
        v.setContentsMargins(22, 20, 22, 14)
        v.setSpacing(10)
        t = QLabel("Sanidad")
        t.setObjectName("tituloVista")
        v.addWidget(t)

        acc = QHBoxLayout()
        btn = QPushButton(iconos.icono("sanidad"), "Registrar evento (un animal)")
        btn.setObjectName("primario")
        btn.clicked.connect(self._nuevo)
        btn_lote = QPushButton(iconos.icono("lote"), "Aplicar a varios animales")
        btn_lote.clicked.connect(self._nuevo_lote)
        acc.addWidget(btn)
        acc.addWidget(btn_lote)
        acc.addStretch(1)
        self.cmb_tipo = QComboBox()
        self.cmb_tipo.addItem("— Todos los tipos —", None)
        for tp in repos.TIPOS_SANIDAD:
            self.cmb_tipo.addItem(tp, tp)
        self.cmb_tipo.currentIndexChanged.connect(self.refrescar)
        acc.addWidget(QLabel("Tipo:"))
        acc.addWidget(self.cmb_tipo)
        v.addLayout(acc)

        self.lbl_proximas = QLabel("")
        self.lbl_proximas.setStyleSheet(f"color: {tema.AMBAR}; font-weight: 700;")
        v.addWidget(self.lbl_proximas)

        self.tabla_prox = TablaBase(COL_PROXIMAS)
        self.tabla_prox.doubleClicked.connect(self._abrir_proxima)
        v.addWidget(QLabel("Próximas aplicaciones (vencimientos y recordatorios)"))
        v.addWidget(self.tabla_prox, 1)
        self.tabla = TablaBase(COL_EVENTOS)
        self.tabla.doubleClicked.connect(self._abrir_evento)
        v.addWidget(QLabel("Historial sanitario completo"))
        v.addWidget(self.tabla, 2)

    def refrescar(self):
        d = bd()
        cfg = repos.config_alerta("sanidad_proxima", d)
        prox = repos.eventos_sanidad(proximos=cfg["dias_anticipacion"], bd=d)
        self.tabla_prox.set_datos(prox)
        self.lbl_proximas.setText(
            f"{len(prox)} aplicación(es) vencen en los próximos {cfg['dias_anticipacion']} días "
            "o ya vencieron (revise los retiros de leche y carne)")
        filas = repos.eventos_sanidad(tipo=self.cmb_tipo.currentData(), bd=d)
        self.tabla.set_datos(filas)

    def _abrir_evento(self):
        f = self.tabla.fila_actual()
        if f and self.principal:
            self.principal.abrir_ficha(f["animal_id"])

    def _abrir_proxima(self):
        f = self.tabla_prox.fila_actual()
        if f and self.principal:
            self.principal.abrir_ficha(f["animal_id"])

    def _nuevo(self):
        dlg = DialogoSanidad(padre=self)
        if dlg.exec():
            d = dlg.datos()
            repos.eventos_sanidad_lote([d["animal_id"]], d, bd())
            self.refrescar()
            if self.principal:
                self.principal.refrescar_todo()

    def _nuevo_lote(self):
        """Aplica un evento a los animales de un lote o potrero completo."""
        from PySide6.QtWidgets import QInputDialog, QCheckBox, QDialog, QDialogButtonBox
        d = bd()
        grupos = []
        for p in repos.potreros(d):
            grupos.append(("Potrero", p["nombre"], p["id"]))
        for l in repos.lotes(d):
            grupos.append(("Lote", l["nombre"], l["id"]))
        opciones = []
        for tipo, nombre, gid in grupos:
            n = len(repos.animales({("potrero_id" if tipo == "Potrero" else "lote_id"): gid,
                                    "estado": "Activo"}, d))
            opciones.append(f"{tipo}: {nombre} ({n} activos)")
        elegido, ok = QInputDialog.getItem(
            self, "Aplicar a varios animales", "Elija el potrero o lote:",
            opciones, 0, False)
        if not ok:
            return
        idx = opciones.index(elegido)
        tipo, nombre, gid = grupos[idx]
        if tipo == "Potrero":
            animales = repos.animales({"potrero_id": gid, "estado": "Activo"}, d)
        else:
            animales = repos.animales({"lote_id": gid, "estado": "Activo"}, d)
        if not animales:
            QMessageBox.information(self, "Sanidad",
                                    "No hay animales activos en esa selección.")
            return
        dlg = DialogoSanidad(animales_lote=[a["id"] for a in animales], padre=self)
        if dlg.exec():
            datos = dlg.datos()
            n = repos.eventos_sanidad_lote([a["id"] for a in animales], datos, d)
            QMessageBox.information(self, "Sanidad",
                                    f"Se registró el evento en {n} animales.")
            self.refrescar()
            if self.principal:
                self.principal.refrescar_todo()
