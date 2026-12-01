"""Vista Calendario: calendario reproductivo y sanitario unificado."""
from __future__ import annotations

import calendar as calendario_mod
from datetime import date

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QHBoxLayout, QLabel, QListWidget, QListWidgetItem,
                               QPushButton, QVBoxLayout, QWidget)

from agroyaxdzonot.core import alertas, repos, reproduccion
from agroyaxdzonot.db import bd
from agroyaxdzonot.ui import iconos, tema
from agroyaxdzonot.ui.widgets import CalendarioMensual

MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio",
         "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]


class VistaCalendario(QWidget):
    def __init__(self, principal=None):
        super().__init__()
        self.principal = principal
        v = QVBoxLayout(self)
        v.setContentsMargins(22, 20, 22, 14)
        v.setSpacing(10)
        enc = QHBoxLayout()
        t = QLabel("Calendario reproductivo y sanitario")
        t.setObjectName("tituloVista")
        enc.addWidget(t)
        enc.addStretch(1)
        btn_ant = QPushButton("◀ Mes anterior")
        btn_ant.clicked.connect(self._mes_anterior)
        btn_hoy = QPushButton("Hoy")
        btn_hoy.clicked.connect(self._hoy)
        btn_sig = QPushButton("Mes siguiente ▶")
        btn_sig.clicked.connect(self._mes_siguiente)
        enc.addWidget(btn_ant)
        enc.addWidget(btn_hoy)
        enc.addWidget(btn_sig)
        v.addLayout(enc)
        self.lbl_mes = QLabel("")
        self.lbl_mes.setObjectName("subtituloVista")
        v.addWidget(self.lbl_mes)

        h = QHBoxLayout()
        self.cal = CalendarioMensual()
        self.cal.diaClic.connect(self._mostrar_dia)
        h.addWidget(self.cal, 4)

        der = QVBoxLayout()
        self.lbl_dia = QLabel("Seleccione un día")
        self.lbl_dia.setObjectName("seccion")
        der.addWidget(self.lbl_dia)
        self.lista_dia = QListWidget()
        self.lista_dia.itemDoubleClicked.connect(self._abrir)
        der.addWidget(self.lista_dia, 1)
        self.lbl_resumen = QLabel("")
        self.lbl_resumen.setWordWrap(True)
        self.lbl_resumen.setStyleSheet(f"color: {tema.MUTED};")
        der.addWidget(self.lbl_resumen)
        h.addLayout(der, 2)
        v.addLayout(h, 1)

        hoy = date.today()
        self.anio, self.mes = hoy.year, hoy.month

    def _cambiar_mes(self):
        self.cal.set_mes(self.anio, self.mes)
        self.lbl_mes.setText(f"{MESES[self.mes - 1]} {self.anio}")
        self._cargar_eventos()
        self._mostrar_dia(self.cal.dia_sel)

    def refrescar(self):
        self._cambiar_mes()

    def _cargar_eventos(self):
        d = bd()
        eventos = {}
        resumen = {"partos": 0, "sanidad": 0, "diagnosticos": 0}
        # Partos estimados de gestaciones activas
        for g in reproduccion.gestaciones_activas(d):
            try:
                f = date.fromisoformat(g["fecha_probable"])
            except ValueError:
                continue
            etiqueta = f"Parto: {g['arete'] or g['hembra_nombre'] or 'ID ' + str(g['hembra_id'])}"
            eventos.setdefault(f, []).append((etiqueta[:26], tema.ROSA))
            resumen["partos"] += 1
        # Aplicaciones sanitarias próximas o vencidas (mostrar en su mes)
        for ev in repos.eventos_sanidad(proximos=90, bd=d):
            if not ev["fecha_proxima"]:
                continue
            try:
                f = date.fromisoformat(ev["fecha_proxima"])
            except ValueError:
                continue
            etiqueta = f"{ev['tipo']}: {ev['arete'] or ev['nombre']}"
            eventos.setdefault(f, []).append((etiqueta[:26], tema.AZUL))
            resumen["sanidad"] += 1
        # Diagnósticos pendientes (a 45 días del servicio)
        cfg = repos.config_alerta("diagnostico_pendiente", d)
        from datetime import timedelta
        for m in reproduccion.diagnosticos_pendientes(d):
            try:
                f = date.fromisoformat(m["fecha_monta"]) + timedelta(days=cfg["dias_anticipacion"])
            except ValueError:
                continue
            etiqueta = f"Diagnóstico: {m['hembra_arete'] or m['hembra_nombre']}"
            eventos.setdefault(f, []).append((etiqueta[:26], tema.AMBAR))
            resumen["diagnosticos"] += 1
        self.cal.set_eventos(eventos)
        self.lbl_resumen.setText(
            f"{resumen['partos']} parto(s) estimado(s) · "
            f"{resumen['sanidad']} aplicación(es) próxima(s) · "
            f"{resumen['diagnosticos']} diagnóstico(s) pendiente(s)")

    def _mostrar_dia(self, dia: date):
        self.lbl_dia.setText(
            f"{dia.day} de {MESES[dia.month - 1]} de {dia.year}")
        d = bd()
        self.lista_dia.clear()
        # Partos estimados ese día
        for g in reproduccion.gestaciones_activas(d):
            if g["fecha_probable"] == dia.isoformat():
                it = QListWidgetItem(
                    f"Parto probable — {g['arete'] or g['hembra_nombre']} "
                    f"(semental: {g['semental'] or '—'})")
                it.setIcon(iconos.icono("parto", tema.ROSA))
                it.setData(Qt.UserRole, g["hembra_id"])
                self.lista_dia.addItem(it)
        # Aplicaciones sanitarias que vencen ese día
        for ev in repos.eventos_sanidad(proximos=120, bd=d):
            if ev["fecha_proxima"] == dia.isoformat():
                it = QListWidgetItem(f"{ev['tipo']} — {ev['concepto']} · "
                                     f"{ev['arete'] or ev['nombre']}")
                it.setIcon(iconos.icono("sanidad", tema.AZUL))
                it.setData(Qt.UserRole, ev["animal_id"])
                self.lista_dia.addItem(it)
        if self.lista_dia.count() == 0:
            QListWidgetItem("Sin eventos programados para este día.", self.lista_dia)

    def _abrir(self, item):
        aid = item.data(Qt.UserRole)
        if aid and self.principal:
            self.principal.abrir_ficha(aid)

    def _mes_anterior(self):
        self.mes -= 1
        if self.mes == 0:
            self.mes, self.anio = 12, self.anio - 1
        self._cambiar_mes()

    def _mes_siguiente(self):
        self.mes += 1
        if self.mes == 13:
            self.mes, self.anio = 1, self.anio + 1
        self._cambiar_mes()

    def _hoy(self):
        hoy = date.today()
        self.anio, self.mes = hoy.year, hoy.month
        self.cal.dia_sel = hoy
        self._cambiar_mes()
