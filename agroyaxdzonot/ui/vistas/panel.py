"""Panel de inicio: KPIs del rancho, alertas unificadas y últimos eventos."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QFrame, QGridLayout, QHBoxLayout, QLabel,
                               QListWidget, QListWidgetItem, QPushButton, QScrollArea,
                               QVBoxLayout, QWidget)

from agroyaxdzonot.core import alertas, repos, reproduccion
from agroyaxdzonot.db import bd
from agroyaxdzonot.ui import iconos, tema
from agroyaxdzonot.ui.widgets import LineaTiempo, TarjetaKPI

COLOR_NIVEL = {"rojo": tema.ROJO, "ambar": tema.AMBAR, "verde": tema.VERDE}


class VistaPanel(QWidget):
    def __init__(self, principal=None):
        super().__init__()
        self.principal = principal
        v = QVBoxLayout(self)
        v.setContentsMargins(22, 20, 22, 14)
        v.setSpacing(12)

        t = QLabel("Panel de inicio")
        t.setObjectName("tituloVista")
        sub = QLabel("El estado de su rancho en un vistazo")
        sub.setObjectName("subtituloVista")
        v.addWidget(t)
        v.addWidget(sub)

        fila_kpi = QGridLayout()
        fila_kpi.setSpacing(10)
        self.kpis = {
            "total": TarjetaKPI("Animales activos"),
            "hembras": TarjetaKPI("Hembras activas"),
            "machos": TarjetaKPI("Machos activos"),
            "gestantes": TarjetaKPI("Gestaciones activas", color=tema.ROSA),
            "partos_30": TarjetaKPI("Partos (últimos 30 días)", color=tema.AZUL),
            "ventas": TarjetaKPI("Ventas del año (cabezas)", color=tema.AMBAR),
        }
        for i, k in enumerate(["total", "hembras", "machos", "gestantes", "partos_30", "ventas"]):
            fila_kpi.addWidget(self.kpis[k], i // 3, i % 3)
        v.addLayout(fila_kpi)

        fila = QHBoxLayout()
        fila.setSpacing(12)

        # Alertas
        tarjeta_a = QFrame()
        tarjeta_a.setObjectName("tarjeta")
        va = QVBoxLayout(tarjeta_a)
        enc_a = QHBoxLayout()
        lbl_a = QLabel("Alertas del rancho")
        lbl_a.setObjectName("seccion")
        enc_a.addWidget(lbl_a)
        enc_a.addStretch(1)
        va.addLayout(enc_a)
        self.lista_alertas = QListWidget()
        self.lista_alertas.setFrameShape(QFrame.NoFrame)
        self.lista_alertas.itemDoubleClicked.connect(self._abrir_alerta)
        va.addWidget(self.lista_alertas, 1)
        fila.addWidget(tarjeta_a, 3)

        # Últimos eventos
        tarjeta_b = QFrame()
        tarjeta_b.setObjectName("tarjeta")
        vb = QVBoxLayout(tarjeta_b)
        lbl_b = QLabel("Últimos eventos registrados")
        lbl_b.setObjectName("seccion")
        vb.addWidget(lbl_b)
        self.ultimos = LineaTiempo()
        self.ultimos.itemDoubleClicked.connect(self._abrir_evento)
        vb.addWidget(self.ultimos, 1)
        fila.addWidget(tarjeta_b, 2)

        v.addLayout(fila, 1)

    def refrescar(self):
        d = bd()
        kpis = repos.kpis_panel(d)
        kpis["gestantes"] = len(reproduccion.gestaciones_activas(d))
        ventas = f"{kpis['ventas_cabezas']}"
        self.kpis["total"].set_valor(kpis["total"])
        self.kpis["hembras"].set_valor(kpis["hembras"])
        self.kpis["machos"].set_valor(kpis["machos"])
        self.kpis["gestantes"].set_valor(kpis["gestantes"])
        self.kpis["partos_30"].set_valor(kpis["partos_30"])
        self.kpis["ventas"].set_valor(ventas)

        self.lista_alertas.clear()
        lista = alertas.alertas(d)
        if not lista:
            item = QListWidgetItem("Todo en orden: no hay alertas pendientes.")
            item.setForeground(iconos.pixmap("aceptar", tema.VERDE, 12))
            item.setIcon(iconos.icono("aceptar", tema.VERDE))
            self.lista_alertas.addItem(item)
        for a in lista[:15]:
            item = QListWidgetItem(f"{a['titulo']}\n{a['detalle']}")
            item.setIcon(iconos.icono("alerta", COLOR_NIVEL[a["nivel"]]))
            item.setData(Qt.UserRole, a)
            self.lista_alertas.addItem(item)

        self.ultimos.clear()
        for ev in repos.ultimos_eventos(10, d):
            item = QListWidgetItem(
                f"{repos.fTexto(ev['fecha'])} · {ev['fuente']} — {ev['arete'] or ev['nombre'] or '—'}"
                + (f" · {ev['dato']}" if ev["dato"] else ""))
            item.setData(Qt.UserRole, ev["animal_id"])
            self.ultimos.addItem(item)

    def _abrir_alerta(self, item):
        a = item.data(Qt.UserRole)
        if a and a.get("animal_id") and self.principal:
            self.principal.abrir_ficha(a["animal_id"])

    def _abrir_evento(self, item):
        aid = item.data(Qt.UserRole)
        if aid and self.principal:
            self.principal.abrir_ficha(aid)
