"""Vista Compras y ventas: movimientos del hato con resumen financiero."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QHBoxLayout, QLabel, QMessageBox, QPushButton,
                               QVBoxLayout, QWidget)

from agroyaxdzonot.core import repos
from agroyaxdzonot.db import bd
from agroyaxdzonot.ui import iconos, tema
from agroyaxdzonot.ui.dialogos import DialogoCompra, DialogoMovimiento
from agroyaxdzonot.ui.widgets import TablaBase

COL_MOV = [
    dict(clave="fecha", titulo="Fecha", ancho=100, fmt="fecha"),
    dict(clave="tipo", titulo="Movimiento", ancho=110),
    dict(clave="arete", titulo="Arete", ancho=100),
    dict(clave="nombre", titulo="Animal", ancho=130),
    dict(clave="raza", titulo="Raza", ancho=100),
    dict(clave="contraparte", titulo="Comprador/Vendedor", ancho=150),
    dict(clave="precio", titulo="Precio", ancho=110, fmt="decimal", alinear="der"),
    dict(clave="peso_venta", titulo="Peso (kg)", ancho=90, fmt="decimal", alinear="der"),
    dict(clave="potrero_origen", titulo="Potrero origen", ancho=120),
    dict(clave="potrero_destino", titulo="Potrero destino", ancho=120),
    dict(clave="motivo", titulo="Motivo", ancho=180),
]


class VistaMovimientos(QWidget):
    def __init__(self, principal=None):
        super().__init__()
        self.principal = principal
        v = QVBoxLayout(self)
        v.setContentsMargins(22, 20, 22, 14)
        v.setSpacing(10)
        t = QLabel("Compras y ventas")
        t.setObjectName("tituloVista")
        v.addWidget(t)

        acc = QHBoxLayout()
        btn_compra = QPushButton(iconos.icono("mas"), "Registrar compra")
        btn_compra.setObjectName("primario")
        btn_compra.clicked.connect(self._compra)
        btn_venta = QPushButton(iconos.icono("movimientos"), "Registrar venta")
        btn_venta.clicked.connect(lambda: self._estado("Venta"))
        btn_traslado = QPushButton(iconos.icono("potreros"), "Traslado individual")
        btn_traslado.clicked.connect(lambda: self._estado("Traslado"))
        btn_muerte = QPushButton(iconos.icono("alerta"), "Registrar muerte")
        btn_muerte.setObjectName("peligro")
        btn_muerte.clicked.connect(lambda: self._estado("Muerte"))
        acc.addWidget(btn_compra)
        acc.addWidget(btn_venta)
        acc.addWidget(btn_traslado)
        acc.addWidget(btn_muerte)
        acc.addStretch(1)
        v.addLayout(acc)

        self.lbl_resumen = QLabel("")
        self.lbl_resumen.setStyleSheet(f"color: {tema.VERDE_OSCURO}; font-weight: 700;")
        v.addWidget(self.lbl_resumen)

        self.tabla = TablaBase(COL_MOV)
        self.tabla.doubleClicked.connect(self._abrir)
        v.addWidget(self.tabla, 1)

    def refrescar(self):
        d = bd()
        filas = repos.movimientos(bd=d)
        self.tabla.set_datos(filas)
        ventas = repos.ventas_del_ano(d)
        compras = d.uno(
            """SELECT COUNT(*) AS cabezas, COALESCE(SUM(precio),0) AS importe
               FROM movimientos WHERE tipo='Compra' AND strftime('%Y', fecha)=?""",
            (str(ventas["ano"]),))
        self.lbl_resumen.setText(
            f"Ventas {ventas['ano']}: {ventas['cabezas']} cabezas por {ventas['importe']:,.2f} · "
            f"Compras {ventas['ano']}: {compras['cabezas']} cabezas por {compras['importe']:,.2f}")

    def _abrir(self):
        f = self.tabla.fila_actual()
        if f and self.principal:
            self.principal.abrir_ficha(f["animal_id"])

    def _compra(self):
        dlg = DialogoCompra(padre=self)
        if dlg.exec():
            repos.crear_animal(dlg.datos(), bd())
            self.refrescar()
            if self.principal:
                self.principal.refrescar_todo()

    def _estado(self, tipo: str):
        d = bd()
        if tipo == "Venta":
            dlg = DialogoMovimiento("Venta", padre=self)
            if dlg.exec():
                dat = dlg.datos()
                if not dat.get("animal_id"):
                    QMessageBox.information(self, "Ventas", "Seleccione el animal vendido.")
                    return
                repos.cambiar_estado(dat["animal_id"], "Vendido", dat["fecha"],
                                     dat.get("motivo") or "", dat.get("precio"),
                                     dat.get("contraparte") or "",
                                     dat.get("peso_venta"), d)
        elif tipo == "Traslado":
            dlg = DialogoMovimiento("Traslado", padre=self)
            if dlg.exec():
                dat = dlg.datos()
                if not dat.get("animal_id"):
                    QMessageBox.information(self, "Traslado", "Seleccione el animal.")
                    return
                repos.trasladar_animales([dat["animal_id"]], dat["fecha"],
                                         dat.get("potrero_destino_id"),
                                         dat.get("lote_destino_id"),
                                         dat.get("motivo") or "", d)
        else:  # Muerte
            dlg = DialogoMovimiento("Muerte", padre=self)
            if dlg.exec():
                dat = dlg.datos()
                if not dat.get("animal_id"):
                    QMessageBox.information(self, "Muerte", "Seleccione el animal.")
                    return
                repos.cambiar_estado(dat["animal_id"], "Fallecido", dat["fecha"],
                                     dat.get("motivo") or "", None, "", None, d)
        self.refrescar()
        if self.principal:
            self.principal.refrescar_todo()
