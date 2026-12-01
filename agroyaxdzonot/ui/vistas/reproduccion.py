"""Vista Reproducción: gestaciones activas, servicios, diagnósticos,
partos, crías y diagnósticos pendientes.
"""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QHBoxLayout, QLabel, QMessageBox, QPushButton,
                               QTabWidget, QVBoxLayout, QWidget)

from agroyaxdzonot.core import repos, reproduccion
from agroyaxdzonot.db import bd
from agroyaxdzonot.ui import iconos, tema
from agroyaxdzonot.ui.dialogos import DialogoDiagnostico, DialogoMonta, DialogoParto
from agroyaxdzonot.ui.widgets import TablaBase

COL_GEST = [
    dict(clave="arete", titulo="Arete", ancho=100),
    dict(clave="hembra_nombre", titulo="Hembra", ancho=140),
    dict(clave="semental", titulo="Semental", ancho=160),
    dict(clave="fecha_monta", titulo="Servicio", ancho=100, fmt="fecha"),
    dict(clave="dias_gestacion", titulo="Días gestación", ancho=110, alinear="cen"),
    dict(clave="fecha_probable", titulo="Fecha probable", ancho=110, fmt="fecha"),
    dict(clave="dias_para_parto", titulo="Días para parto", ancho=110, alinear="cen"),
]

COL_MONTAS = [
    dict(clave="fecha_monta", titulo="Fecha", ancho=100, fmt="fecha"),
    dict(clave="hembra_arete", titulo="Hembra", ancho=100),
    dict(clave="hembra_nombre", titulo="Nombre", ancho=130),
    dict(clave="tipo", titulo="Tipo", ancho=150),
    dict(clave="semental", titulo="Semental", ancho=150),
    dict(clave="raza_semen", titulo="Raza semen", ancho=110),
    dict(clave="inseminador", titulo="Inseminador", ancho=120),
]

COL_DIAG = [
    dict(clave="fecha", titulo="Fecha", ancho=100, fmt="fecha"),
    dict(clave="hembra_arete", titulo="Hembra", ancho=100),
    dict(clave="resultado", titulo="Resultado", ancho=110),
    dict(clave="metodo", titulo="Método", ancho=140),
    dict(clave="dias_gestacion", titulo="Días gestación", ancho=110, alinear="cen"),
    dict(clave="semental", titulo="Semental", ancho=150),
    dict(clave="notas", titulo="Notas", ancho=160),
]

COL_PARTOS = [
    dict(clave="fecha_parto", titulo="Fecha", ancho=100, fmt="fecha"),
    dict(clave="hembra_arete", titulo="Madre", ancho=100),
    dict(clave="semental", titulo="Semental", ancho=150),
    dict(clave="tipo_parto", titulo="Tipo", ancho=110),
    dict(clave="n_crias", titulo="Crías", ancho=60, alinear="cen"),
    dict(clave="n_vivas", titulo="Vivas", ancho=60, alinear="cen"),
    dict(clave="n_muertas", titulo="Pérdidas", ancho=70, alinear="cen"),
]

COL_CRIAS = [
    dict(clave="fecha_parto", titulo="Fecha de parto", ancho=100, fmt="fecha"),
    dict(clave="madre", titulo="Madre", ancho=120),
    dict(clave="arete", titulo="Arete cría", ancho=100),
    dict(clave="nombre", titulo="Nombre", ancho=120),
    dict(clave="sexo", titulo="Sexo", ancho=60, alinear="cen"),
    dict(clave="peso_nacimiento", titulo="Peso nac. (kg)", ancho=100, fmt="decimal"),
    dict(clave="estado", titulo="Estado", ancho=90),
    dict(clave="en_inventario", titulo="En inventario", ancho=100, fmt="si_no"),
]

COL_PEND = [
    dict(clave="hembra_arete", titulo="Arete", ancho=100),
    dict(clave="hembra_nombre", titulo="Hembra", ancho=140),
    dict(clave="fecha_monta", titulo="Servicio", ancho=100, fmt="fecha"),
    dict(clave="dias", titulo="Días sin diagnóstico", ancho=140, alinear="cen"),
    dict(clave="tipo", titulo="Tipo de servicio", ancho=150),
]


def _semental_de_monta(m):
    if m.get("semental_externo"):
        return m["semental_externo"]
    return " ".join(x for x in (m.get("semental_arete") or "", m.get("semental_nombre") or "") if x) or "—"


class VistaReproduccion(QWidget):
    def __init__(self, principal=None):
        super().__init__()
        self.principal = principal
        v = QVBoxLayout(self)
        v.setContentsMargins(22, 20, 22, 14)
        v.setSpacing(10)
        t = QLabel("Control reproductivo")
        t.setObjectName("tituloVista")
        v.addWidget(t)

        acc = QHBoxLayout()
        btn_monta = QPushButton(iconos.icono("reproduccion"), "Registrar servicio")
        btn_monta.setObjectName("primario")
        btn_monta.clicked.connect(self._nueva_monta)
        btn_diag = QPushButton(iconos.icono("info"), "Registrar diagnóstico")
        btn_diag.clicked.connect(self._nuevo_diagnostico)
        btn_parto = QPushButton(iconos.icono("parto"), "Registrar parto")
        btn_parto.clicked.connect(self._nuevo_parto)
        acc.addWidget(btn_monta)
        acc.addWidget(btn_diag)
        acc.addWidget(btn_parto)
        acc.addStretch(1)
        v.addLayout(acc)

        self.tabs = QTabWidget()
        # Gestaciones activas
        w1 = QWidget(); v1 = QVBoxLayout(w1); v1.setContentsMargins(0, 8, 0, 0)
        self.lbl_gest = QLabel("")
        self.lbl_gest.setStyleSheet(f"color: {tema.VERDE_OSCURO}; font-weight: 700;")
        v1.addWidget(self.lbl_gest)
        self.tabla_gest = TablaBase(COL_GEST)
        self.tabla_gest.doubleClicked.connect(self._abrir_gestacion)
        v1.addWidget(self.tabla_gest, 1)
        self.tabs.addTab(w1, "Gestaciones activas")
        # Servicios
        w2 = QWidget(); v2 = QVBoxLayout(w2); v2.setContentsMargins(0, 8, 0, 0)
        self.tabla_montas = TablaBase(COL_MONTAS)
        self.tabla_montas.doubleClicked.connect(self._abrir_monta)
        v2.addWidget(self.tabla_montas, 1)
        self.tabs.addTab(w2, "Servicios")
        # Diagnósticos
        w3 = QWidget(); v3 = QVBoxLayout(w3); v3.setContentsMargins(0, 8, 0, 0)
        self.tabla_diag = TablaBase(COL_DIAG)
        v3.addWidget(self.tabla_diag, 1)
        self.tabs.addTab(w3, "Diagnósticos")
        # Partos
        w4 = QWidget(); v4 = QVBoxLayout(w4); v4.setContentsMargins(0, 8, 0, 0)
        self.tabla_partos = TablaBase(COL_PARTOS)
        self.tabla_partos.doubleClicked.connect(self._abrir_parto)
        v4.addWidget(self.tabla_partos, 1)
        self.tabs.addTab(w4, "Partos")
        # Crías
        w5 = QWidget(); v5 = QVBoxLayout(w5); v5.setContentsMargins(0, 8, 0, 0)
        self.tabla_crias = TablaBase(COL_CRIAS)
        v5.addWidget(self.tabla_crias, 1)
        self.tabs.addTab(w5, "Crías")
        # Diagnósticos pendientes
        w6 = QWidget(); v6 = QVBoxLayout(w6); v6.setContentsMargins(0, 8, 0, 0)
        self.lbl_pend = QLabel("")
        self.lbl_pend.setStyleSheet(f"color: {tema.AMBAR}; font-weight: 700;")
        v6.addWidget(self.lbl_pend)
        self.tabla_pend = TablaBase(COL_PEND)
        v6.addWidget(self.tabla_pend, 1)
        self.tabs.addTab(w6, "Diagnósticos pendientes")
        v.addWidget(self.tabs, 1)

    def refrescar(self):
        d = bd()
        gest = reproduccion.gestaciones_activas(d)
        self.tabla_gest.set_datos(gest)
        proximos = [g for g in gest if (g["dias_para_parto"] or 999) <= 30]
        self.lbl_gest.setText(
            f"{len(gest)} gestación(es) activa(s) · {len(proximos)} con parto en los próximos 30 días")

        montas = repos.montas(bd=d)
        for m in montas:
            m["semental"] = _semental_de_monta(m)
        self.tabla_montas.set_datos(montas)

        diag = repos.diagnosticos(bd=d)
        for g in diag:
            g["semental"] = g["semental_externo"] or \
                ((g["semental_arete"] or "") + " " + (g["semental_nombre"] or "")).strip() or "—"
        self.tabla_diag.set_datos(diag)

        partos = repos.partos(bd=d)
        for p in partos:
            p["semental"] = ((p["semental_arete"] or "") + " " +
                             (p["semental_nombre"] or "")).strip() or "—"
        self.tabla_partos.set_datos(partos)

        crias = []
        for p in partos:
            for c in repos.crias_de_parto(p["id"], d):
                c["fecha_parto"] = p["fecha_parto"]
                c["madre"] = p["hembra_arete"] or p["hembra_nombre"]
                c["en_inventario"] = bool(c["animal_id"])
                crias.append(c)
        self.tabla_crias.set_datos(crias)

        pend = []
        for m in reproduccion.diagnosticos_pendientes(d):
            from datetime import date, datetime
            dias = (date.today() - datetime.strptime(m["fecha_monta"], "%Y-%m-%d").date()).days
            m["dias"] = dias
            pend.append(m)
        self.tabla_pend.set_datos(pend)
        self.lbl_pend.setText(f"{len(pend)} servicio(s) requieren diagnóstico de gestación")

    def _abrir_gestacion(self):
        f = self.tabla_gest.fila_actual()
        if f and self.principal:
            self.principal.abrir_ficha(f["hembra_id"])

    def _abrir_monta(self):
        f = self.tabla_montas.fila_actual()
        if f and self.principal:
            self.principal.abrir_ficha(f["hembra_id"])

    def _abrir_parto(self):
        f = self.tabla_partos.fila_actual()
        if f and self.principal:
            self.principal.abrir_ficha(f["hembra_id"])

    def _nueva_monta(self):
        dlg = DialogoMonta(padre=self)
        if dlg.exec():
            repos.crear_monta(dlg.datos(), bd())
            self.refrescar()
            if self.principal:
                self.principal.refrescar_todo()

    def _nuevo_diagnostico(self):
        dlg = DialogoDiagnostico(padre=self)
        if dlg.exec():
            repos.crear_diagnostico(dlg.datos(), bd())
            self.refrescar()
            if self.principal:
                self.principal.refrescar_todo()

    def _nuevo_parto(self):
        dlg = DialogoParto(padre=self)
        if dlg.exec():
            repos.crear_parto(dlg.datos(), dlg.crias(), bd())
            self.refrescar()
            if self.principal:
                self.principal.refrescar_todo()
