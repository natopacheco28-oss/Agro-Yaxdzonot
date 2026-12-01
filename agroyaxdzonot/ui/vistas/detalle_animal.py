"""Ficha individual del animal: resumen con línea de tiempo, genealogía,
reproducción, sanidad, pesos, multimedia y trazabilidad.
"""
from __future__ import annotations

import os
from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (QFileDialog, QFrame, QGridLayout, QHBoxLayout, QLabel,
                               QListWidget, QListWidgetItem, QMessageBox, QPushButton,
                               QScrollArea, QTabWidget, QTableWidget, QTableWidgetItem,
                               QVBoxLayout, QWidget, QDoubleSpinBox, QComboBox,
                               QLineEdit, QHeaderView, QAbstractItemView)

from agroyaxdzonot.core import genealogia, multimedia, repos, reproduccion
from agroyaxdzonot.core.reportes import ficha_pdf
from agroyaxdzonot.db import bd
from agroyaxdzonot.ui import iconos, tema
from agroyaxdzonot.ui.dialogos import (DialogoCruzamiento, DialogoDiagnostico, DialogoMonta,
                                       DialogoMultimedia, DialogoParto, DialogoPeso,
                                       DialogoSanidad)
from agroyaxdzonot.ui.widgets import (ArbolGenealogico, GraficoPesos, LineaTiempo,
                                      SelectorAnimal, TarjetaKPI)


def _tarjeta(titulo: str = "") -> tuple:
    t = QFrame()
    t.setObjectName("tarjeta")
    v = QVBoxLayout(t)
    v.setContentsMargins(14, 12, 14, 12)
    v.setSpacing(8)
    if titulo:
        lbl = QLabel(titulo)
        lbl.setObjectName("seccion")
        v.addWidget(lbl)
    return t, v


def _tabla_simple(headers, filas, anchos=None) -> QTableWidget:
    tb = QTableWidget(0, len(headers))
    tb.setHorizontalHeaderLabels(headers)
    tb.verticalHeader().setVisible(False)
    tb.setEditTriggers(QTableWidget.NoEditTriggers)
    tb.setSelectionBehavior(QAbstractItemView.SelectRows)
    tb.horizontalHeader().setStretchLastSection(True)
    tb.setAlternatingRowColors(True)
    for f in filas:
        r = tb.rowCount()
        tb.insertRow(r)
        for c, valor in enumerate(f):
            tb.setItem(r, c, QTableWidgetItem(str(valor) if valor is not None else "—"))
    if anchos:
        for c, a in enumerate(anchos):
            tb.setColumnWidth(c, a)
    return tb


class VistaDetalleAnimal(QWidget):
    """Ficha con 7 pestañas; se navega desde Animales/Panel/Calendario."""

    def __init__(self, principal=None):
        super().__init__()
        self.principal = principal
        self.animal_id = None
        v = QVBoxLayout(self)
        v.setContentsMargins(22, 16, 22, 12)
        v.setSpacing(10)

        enc = QHBoxLayout()
        btn_regresar = QPushButton(iconos.icono("regresar"), "Regresar")
        btn_regresar.setObjectName("fondoTexto")
        btn_regresar.clicked.connect(self._regresar)
        enc.addWidget(btn_regresar)
        enc.addStretch(1)
        self.btn_pdf = QPushButton(iconos.icono("pdf"), "Ficha en PDF")
        self.btn_pdf.clicked.connect(self._generar_pdf)
        enc.addWidget(self.btn_pdf)
        v.addLayout(enc)

        self.lbl_titulo = QLabel("")
        self.lbl_titulo.setObjectName("tituloVista")
        self.lbl_sub = QLabel("")
        self.lbl_sub.setObjectName("subtituloVista")
        v.addWidget(self.lbl_titulo)
        v.addWidget(self.lbl_sub)

        self.tabs = QTabWidget()
        self.tabs.addTab(self._construir_resumen(), "Resumen")
        self.tabs.addTab(self._construir_genealogia(), "Genealogía")
        self.tabs.addTab(self._construir_reproduccion(), "Reproducción")
        self.tabs.addTab(self._construir_sanidad(), "Sanidad")
        self.tabs.addTab(self._construir_pesos(), "Pesos")
        self.tabs.addTab(self._construir_multimedia(), "Multimedia")
        self.tabs.addTab(self._construir_trazabilidad(), "Trazabilidad")
        v.addWidget(self.tabs, 1)

    # ------------------------------------------------------------------ pestañas
    def _construir_resumen(self) -> QWidget:
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(0, 8, 0, 0)

        # Foto + datos
        tar, vt = _tarjeta()
        self.foto = QLabel("Sin foto")
        self.foto.setFixedSize(150, 150)
        self.foto.setAlignment(Qt.AlignCenter)
        self.foto.setStyleSheet("border: 1px dashed #B9C4B9; border-radius: 8px; color: #64716A;")
        vt.addWidget(self.foto)
        btn_foto = QPushButton(iconos.icono("foto"), "Agregar foto")
        btn_foto.clicked.connect(self._agregar_foto)
        vt.addWidget(btn_foto)
        self.kpi_gpd = TarjetaKPI("GPD promedio")
        self.kpi_partos = TarjetaKPI("Partos")
        self.kpi_crias = TarjetaKPI("Crías vivas")
        for k in (self.kpi_gpd, self.kpi_partos, self.kpi_crias):
            vt.addWidget(k)
        vt.addStretch(1)
        h.addWidget(tar)

        tar2, v2 = _tarjeta("Datos del animal")
        self.tabla_datos = QTableWidget(0, 2)
        self.tabla_datos.horizontalHeader().setVisible(False)
        self.tabla_datos.verticalHeader().setVisible(False)
        self.tabla_datos.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tabla_datos.horizontalHeader().setStretchLastSection(True)
        self.tabla_datos.setColumnWidth(0, 200)
        v2.addWidget(self.tabla_datos)
        h.addWidget(tar2, 1)

        tar3, v3 = _tarjeta("Línea de tiempo (todo su historial)")
        self.tiempo = LineaTiempo()
        v3.addWidget(self.tiempo)
        h.addWidget(tar3, 1)
        return w

    def _construir_genealogia(self) -> QWidget:
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(0, 8, 0, 0)
        izq, vz = _tarjeta()
        vz.addWidget(QLabel("Árbol de ancestros (doble clic en un nodo para subir de generación)"))
        self.arbol = ArbolGenealogico()
        self.arbol.nodoDobleClic.connect(self._centrar_arbol)
        vz.addWidget(self.arbol, 1)
        fila_prof = QHBoxLayout()
        fila_prof.addWidget(QLabel("Generaciones visibles:"))
        self.spin_prof = QDoubleSpinBox() if False else None
        from PySide6.QtWidgets import QSpinBox
        self.spin_prof = QSpinBox()
        self.spin_prof.setRange(1, 8)
        self.spin_prof.setValue(4)
        self.spin_prof.valueChanged.connect(lambda _: self._mostrar_genealogia())
        fila_prof.addWidget(self.spin_prof)
        btn_desc = QPushButton("Ver descendientes")
        btn_desc.setCheckable(True)
        btn_desc.toggled.connect(lambda _: self._mostrar_genealogia())
        self.btn_desc = btn_desc
        fila_prof.addWidget(btn_desc)
        fila_prof.addStretch(1)
        vz.addLayout(fila_prof)
        h.addWidget(izq, 3)

        der, vd = _tarjeta()
        vd.addWidget(QLabel("Familiares y parentescos"))
        self.lbl_padres = QLabel("")
        self.lbl_padres.setWordWrap(True)
        vd.addWidget(self.lbl_padres)
        vd.addWidget(QLabel("Hermanos y medios hermanos"))
        self.lista_hermanos = QListWidget()
        self.lista_hermanos.itemDoubleClicked.connect(self._abrir_lista)
        vd.addWidget(self.lista_hermanos, 1)
        vd.addWidget(QLabel("Descendientes"))
        self.lista_desc = QListWidget()
        self.lista_desc.itemDoubleClicked.connect(self._abrir_lista)
        vd.addWidget(self.lista_desc, 1)
        vd.addWidget(QLabel("Línea paterna"))
        self.lbl_paterna = QLabel("")
        self.lbl_paterna.setWordWrap(True)
        vd.addWidget(self.lbl_paterna)
        vd.addWidget(QLabel("Línea materna"))
        self.lbl_materna = QLabel("")
        self.lbl_materna.setWordWrap(True)
        vd.addWidget(self.lbl_materna)
        self.lbl_consang = QLabel("")
        self.lbl_consang.setWordWrap(True)
        self.lbl_consang.setStyleSheet("font-weight: 700;")
        vd.addWidget(self.lbl_consang)
        btn_cruza = QPushButton(iconos.icono("reproduccion"), "Evaluar cruzamiento con este animal")
        btn_cruza.clicked.connect(self._evaluar_cruzamiento)
        vd.addWidget(btn_cruza)
        h.addWidget(der, 2)
        return w

    def _construir_reproduccion(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 8, 0, 0)
        self.kpi_repro = QLabel("")
        self.kpi_repro.setStyleSheet(f"color: {tema.VERDE_OSCURO}; font-weight: 700; font-size: 11pt;")
        v.addWidget(self.kpi_repro)
        fila = QHBoxLayout()
        btn_monta = QPushButton(iconos.icono("reproduccion"), "Registrar servicio")
        btn_monta.clicked.connect(self._nueva_monta)
        btn_diag = QPushButton(iconos.icono("info"), "Registrar diagnóstico")
        btn_diag.clicked.connect(self._nuevo_diagnostico)
        btn_parto = QPushButton(iconos.icono("parto"), "Registrar parto")
        btn_parto.setObjectName("primario")
        btn_parto.clicked.connect(self._nuevo_parto)
        fila.addWidget(btn_monta)
        fila.addWidget(btn_diag)
        fila.addWidget(btn_parto)
        fila.addStretch(1)
        v.addLayout(fila)
        self.tabla_montas = _tabla_simple(
            ["Fecha", "Tipo", "Semental", "Pajilla/raza semen", "Inseminador", "Notas"], [],
            [90, 150, 170, 150, 120, 160])
        v.addWidget(QLabel("Servicios (montas e inseminaciones)"))
        v.addWidget(self.tabla_montas, 1)
        self.tabla_diag = _tabla_simple(
            ["Fecha", "Resultado", "Método", "Días gestación", "Notas"], [],
            [90, 100, 140, 130, 160])
        v.addWidget(QLabel("Diagnósticos de gestación"))
        v.addWidget(self.tabla_diag, 1)
        self.tabla_partos = _tabla_simple(
            ["Fecha", "Tipo de parto", "Semental", "Crías", "Vivas", "Pérdidas", "Crías registradas"],
            [], [90, 110, 170, 60, 60, 70, 220])
        v.addWidget(QLabel("Tabla cronológica de partos"))
        v.addWidget(self.tabla_partos, 1)
        return w

    def _construir_sanidad(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 8, 0, 0)
        fila = QHBoxLayout()
        btn = QPushButton(iconos.icono("sanidad"), "Registrar evento sanitario")
        btn.setObjectName("primario")
        btn.clicked.connect(self._nuevo_sanidad)
        fila.addWidget(btn)
        fila.addStretch(1)
        v.addLayout(fila)
        self.lbl_proxima = QLabel("")
        self.lbl_proxima.setStyleSheet(f"color: {tema.AMBAR}; font-weight: 700;")
        v.addWidget(self.lbl_proxima)
        self.tabla_sanidad = _tabla_simple(
            ["Fecha", "Tipo", "Concepto", "Producto", "Dosis", "Vía", "Próxima",
             "Retiro (d)", "Veterinario", "Notas"], [],
            [90, 110, 160, 130, 80, 100, 90, 70, 120, 150])
        v.addWidget(self.tabla_sanidad, 1)
        return w

    def _construir_pesos(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 8, 0, 0)
        fila = QHBoxLayout()
        btn = QPushButton(iconos.icono("peso"), "Registrar peso")
        btn.setObjectName("primario")
        btn.clicked.connect(self._nuevo_peso)
        fila.addWidget(btn)
        self.lbl_gpd = QLabel("")
        self.lbl_gpd.setStyleSheet(f"color: {tema.VERDE_OSCURO}; font-weight: 700;")
        fila.addWidget(self.lbl_gpd)
        fila.addStretch(1)
        v.addLayout(fila)
        self.grafica = GraficoPesos()
        v.addWidget(self.grafica)
        self.tabla_pesos = _tabla_simple(
            ["Fecha", "Peso (kg)", "Condición corporal", "Notas"], [],
            [100, 90, 140, 200])
        v.addWidget(self.tabla_pesos, 1)
        return w

    def _construir_multimedia(self) -> QWidget:
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(0, 8, 0, 0)
        izq, vz = _tarjeta("Fotografías")
        fila = QHBoxLayout()
        btn_add = QPushButton(iconos.icono("mas"), "Agregar")
        btn_add.setObjectName("primario")
        btn_add.clicked.connect(self._agregar_media)
        btn_del = QPushButton(iconos.icono("eliminar"), "Quitar")
        btn_del.setObjectName("peligro")
        btn_del.clicked.connect(self._quitar_media)
        fila.addWidget(btn_add)
        fila.addWidget(btn_del)
        fila.addStretch(1)
        vz.addLayout(fila)
        self.galeria = QListWidget()
        self.galeria.setViewMode(QListWidget.IconMode)
        self.galeria.setIconSize(QSize(120, 90))
        self.galeria.setResizeMode(QListWidget.Adjust)
        self.galeria.setSpacing(8)
        vz.addWidget(self.galeria, 1)
        h.addWidget(izq, 2)
        der, vd = _tarjeta("Documentos y certificados")
        self.lista_docs = QListWidget()
        self.lista_docs.itemDoubleClicked.connect(self._abrir_doc)
        vd.addWidget(self.lista_docs, 1)
        h.addWidget(der, 1)
        return w

    def _construir_trazabilidad(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 8, 0, 0)
        v.addWidget(QLabel(
            "Trazabilidad completa: todos los acontecimientos desde el nacimiento o compra hasta "
            "la salida del rancho. El sistema nunca elimina este historial de forma automática."))
        self.tabla_traza = _tabla_simple(
            ["Fecha", "Tipo", "Acontecimiento", "Detalle"], [],
            [100, 100, 280, 320])
        v.addWidget(self.tabla_traza, 1)
        return w

    # ------------------------------------------------------------------ carga
    def mostrar(self, animal_id: int):
        self.animal_id = animal_id
        self.refrescar()

    def refrescar(self):
        if self.animal_id is None:
            return
        d = bd()
        a = repos.obtener_animal(self.animal_id, d)
        if a is None:
            return
        nombre = a["nombre"] or a["arete"] or f"ID {a['id']}"
        sexo_t = "Hembra" if a["sexo"] == "H" else "Macho"
        self.lbl_titulo.setText(f"{nombre}")
        self.lbl_sub.setText(
            f"Arete {a['arete'] or '—'} · {sexo_t} · {a['especie_nombre']}"
            + (f" · {a['raza']}" if a["raza"] else "")
            + f" · Nacimiento {repos.fTexto(a['fecha_nacimiento']) or '—'}"
            + f" · Estado: {a['estado']}")

        # Foto
        self.foto.setText("Sin foto")
        if a.get("foto"):
            pm = QPixmap(str(repos.ruta_archivo(a["foto"])))
            if not pm.isNull():
                self.foto.setPixmap(pm.scaled(150, 150, Qt.KeepAspectRatioByExpanding,
                                              Qt.SmoothTransformation))
        # Datos
        datos = [
            ("Arete", a["arete"]), ("Nombre", a["nombre"]),
            ("Especie", a["especie_nombre"]), ("Raza", a["raza"]),
            ("Sexo", sexo_t),
            ("Nacimiento", repos.fTexto(a["fecha_nacimiento"]) +
             (f" ({repos.edad_texto(a['fecha_nacimiento'])})" if a["fecha_nacimiento"] else "")),
            ("Origen", a["origen"]), ("Procedencia", a["procedencia"]),
            ("Madre", ((a["madre_arete"] or "") + " " + (a["madre_nombre"] or "")).strip() or None),
            ("Padre", ((a["padre_arete"] or "") + " " + (a["padre_nombre"] or "")).strip() or None),
            ("Lote", a["lote_nombre"]), ("Potrero", a["potrero_nombre"]),
            ("Estado", a["estado"] + (f" ({repos.fTexto(a['fecha_estado'])})" if a["fecha_estado"] else "")),
            ("Características", a["caracteristicas"]), ("Notas", a["notas"]),
        ]
        self.tabla_datos.setRowCount(0)
        for k, val in datos:
            r = self.tabla_datos.rowCount()
            self.tabla_datos.insertRow(r)
            self.tabla_datos.setItem(r, 0, QTableWidgetItem(k))
            item = QTableWidgetItem(str(val) if val not in (None, "") else "—")
            item.setData(Qt.UserRole, val)
            self.tabla_datos.setItem(r, 1, item)

        # KPIs y línea de tiempo
        eventos = repos.linea_de_tiempo(self.animal_id, d)
        self.tiempo.cargar(eventos)
        gpd = reproduccion.gpd_animal(self.animal_id, d)
        self.kpi_gpd.set_valor(f"{gpd['promedio']:.3f} kg/d" if gpd["promedio"] is not None else "—")
        if a["sexo"] == "H":
            resumen = reproduccion.resumen_vaca(self.animal_id, d)
            self.kpi_partos.set_valor(resumen["n_partos"])
            self.kpi_crias.set_valor(resumen["crias_vivas"])
        else:
            desc = genealogia.descendientes(self.animal_id, 1, d)
            self.kpi_partos.set_valor("—")
            self.kpi_crias.set_valor(len(desc))

        self._mostrar_genealogia()
        self._mostrar_reproduccion(a)
        self._mostrar_sanidad(d)
        self._mostrar_pesos(d)
        self._mostrar_multimedia(d)
        self._mostrar_trazabilidad(eventos)

    # ------------------------------------------------------------------ genealogía
    def _mostrar_genealogia(self):
        if self.animal_id is None:
            return
        prof = int(self.spin_prof.value())
        if self.btn_desc.isChecked():
            self.arbol.mostrar_descendientes(self.animal_id, prof)
        else:
            self.arbol.mostrar_ancestros(self.animal_id, prof)
        d = bd()
        a = repos.obtener_animal(self.animal_id, d)
        padres_txt = (f"Madre: {a['madre_arete'] or '—'} {a['madre_nombre'] or ''}<br>"
                      f"Padre: {a['padre_arete'] or '—'} {a['padre_nombre'] or ''}")
        self.lbl_padres.setText(padres_txt)
        herm = genealogia.hermanos(self.animal_id, d)
        self.lista_hermanos.clear()
        for f in herm["completos"]:
            it = QListWidgetItem(f"[hermano completo] {f['arete'] or 'ID ' + str(f['id'])} "
                                 f"{f['nombre'] or ''}")
            it.setData(Qt.UserRole, f["id"])
            self.lista_hermanos.addItem(it)
        for f in herm["medios"]:
            lado = "madre" if f["misma_madre"] else "padre"
            it = QListWidgetItem(f"[medio por {lado}] {f['arete'] or 'ID ' + str(f['id'])} "
                                 f"{f['nombre'] or ''}")
            it.setData(Qt.UserRole, f["id"])
            self.lista_hermanos.addItem(it)
        desc = genealogia.descendientes(self.animal_id, 1, d)
        self.lista_desc.clear()
        for x in desc:
            it = QListWidgetItem(f"{x['arete'] or 'ID ' + str(x['id'])} {x['nombre'] or ''}")
            it.setData(Qt.UserRole, x["id"])
            self.lista_desc.addItem(it)
        pat = " → ".join((x["arete"] or x["nombre"] or f"ID {x['id']}") for x in genealogia.linea_paterna(self.animal_id, 4, d)) or "—"
        mat = " → ".join((x["arete"] or x["nombre"] or f"ID {x['id']}") for x in genealogia.linea_materna(self.animal_id, 4, d)) or "—"
        self.lbl_paterna.setText(pat)
        self.lbl_materna.setText(mat)
        if a["madre_id"] and a["padre_id"]:
            f = genealogia.consanguinidad(self.animal_id, d)
            nivel = ("⚠ " if f > 0.0625 else "") if f > 0 else ""
            self.lbl_consang.setText(
                f"Coeficiente de consanguinidad: {f * 100:.2f}%{nivel}")
        else:
            self.lbl_consang.setText("Consanguinidad: sin genealogía completa.")

    def _centrar_arbol(self, animal_id: int):
        self.animal_id = animal_id
        self.refrescar()

    def _evaluar_cruzamiento(self):
        if self.animal_id is None:
            return
        a = repos.obtener_animal(self.animal_id, bd())
        if a["sexo"] == "H":
            dlg = DialogoCruzamiento(hembra_id=self.animal_id, padre=self)
        else:
            dlg = DialogoCruzamiento(semental_id=self.animal_id, padre=self)
        dlg.exec()

    def _abrir_lista(self, item):
        aid = item.data(Qt.UserRole)
        if aid and self.principal:
            self.principal.abrir_ficha(aid)

    # ------------------------------------------------------------------ reproducción
    def _mostrar_reproduccion(self, a):
        d = bd()
        self.tabla_montas.setRowCount(0)
        self.tabla_diag.setRowCount(0)
        self.tabla_partos.setRowCount(0)
        if a["sexo"] == "H":
            resumen = reproduccion.resumen_vaca(self.animal_id, d)
            est = resumen["estado"]
            extra = f" · fecha probable {repos.fTexto(resumen['fecha_probable'])}" \
                if resumen["fecha_probable"] else ""
            intervalo = (f"{resumen['intervalo_promedio']:.0f} días"
                         if resumen["intervalo_promedio"] else "—")
            peso_nac = (f"{resumen['peso_nacimiento_promedio']:.1f} kg"
                        if resumen["peso_nacimiento_promedio"] else "—")
            self.kpi_repro.setText(
                f"Estado: {est}{extra} · Partos: {resumen['n_partos']} · "
                f"Crías vivas: {resumen['crias_vivas']} · Pérdidas: {resumen['crias_muertas']} · "
                f"Intervalo entre partos: {intervalo} · Peso al nacer promedio: {peso_nac}")
            for m in repos.montas(hembra_id=self.animal_id, bd=d):
                semental = m["semental_externo"] or \
                    ((m["semental_arete"] or "") + " " + (m["semental_nombre"] or "")).strip() or "—"
                self._agregar_fila(self.tabla_montas, [
                    repos.fTexto(m["fecha_monta"]), m["tipo"], semental,
                    (m["pajilla"] or "") + (" " + m["raza_semen"] if m["raza_semen"] else ""),
                    m["inseminador"], m["notas"]])
            for dg in repos.diagnosticos(hembra_id=self.animal_id, bd=d):
                self._agregar_fila(self.tabla_diag, [
                    repos.fTexto(dg["fecha"]), dg["resultado"], dg["metodo"],
                    dg["dias_gestacion"], dg["notas"]])
            for p in resumen["partos"]:
                registradas = ", ".join(
                    (c["arete"] or c["nombre"] or f"ID {c['id']}")
                    for c in p["crias"]) or "—"
                self._agregar_fila(self.tabla_partos, [
                    repos.fTexto(p["fecha_parto"]), p["tipo_parto"],
                    ((p["semental_arete"] or "") + " " + (p["semental_nombre"] or "")).strip() or "—",
                    p["n_crias"], p["n_vivas"], p["n_muertas"], registradas])
        else:
            srv = repos.montas(semental_id=self.animal_id, bd=d)
            self.kpi_repro.setText(f"Servicios como semental: {len(srv)} · "
                                   f"Vea la vista Sementales para sus estadísticas completas")
            for m in srv:
                self._agregar_fila(self.tabla_montas, [
                    repos.fTexto(m["fecha_monta"]), m["tipo"],
                    m["hembra_arete"] or m["hembra_nombre"] or "—",
                    m["raza_semen"] or "", m["inseminador"], m["notas"]])
            self.tabla_diag.setRowCount(0)
            self.tabla_partos.setRowCount(0)

    def _agregar_fila(self, tabla: QTableWidget, valores):
        r = tabla.rowCount()
        tabla.insertRow(r)
        for c, val in enumerate(valores):
            tabla.setItem(r, c, QTableWidgetItem(str(val) if val not in (None, "") else "—"))

    def _nueva_monta(self):
        dlg = DialogoMonta(hembra_id=self.animal_id, padre=self)
        if dlg.exec():
            repos.crear_monta(dlg.datos(), bd())
            self.refrescar()

    def _nuevo_diagnostico(self):
        try:
            dlg = DialogoDiagnostico(hembra_id=self.animal_id, padre=self)
        except RuntimeError as exc:
            QMessageBox.information(self, "Reproducción", str(exc))
            return
        if dlg.exec():
            repos.crear_diagnostico(dlg.datos(), bd())
            self.refrescar()

    def _nuevo_parto(self):
        dlg = DialogoParto(hembra_id=self.animal_id, padre=self)
        if dlg.exec():
            repos.crear_parto(dlg.datos(), dlg.crias(), bd())
            self.refrescar()
            if self.principal:
                self.principal.refrescar_todo()

    # ------------------------------------------------------------------ sanidad
    def _mostrar_sanidad(self, d):
        eventos = repos.eventos_sanidad(animal_id=self.animal_id, bd=d)
        self.tabla_sanidad.setRowCount(0)
        for s in eventos:
            self._agregar_fila(self.tabla_sanidad, [
                repos.fTexto(s["fecha"]), s["tipo"], s["concepto"], s["producto"],
                s["dosis"], s["via"], repos.fTexto(s["fecha_proxima"]),
                s["dias_retiro"], s["veterinario"], s["notas"]])
        proximas = [s for s in eventos if s["fecha_proxima"]]
        if proximas:
            s = max(proximas, key=lambda x: x["fecha_proxima"])
            self.lbl_proxima.setText(
                f"Próxima aplicación programada: {s['concepto']} — {repos.fTexto(s['fecha_proxima'])}")
        else:
            self.lbl_proxima.setText("")

    def _nuevo_sanidad(self):
        dlg = DialogoSanidad(animal_id=self.animal_id, padre=self)
        if dlg.exec():
            repos.crear_evento_sanidad(dlg.datos(), bd())
            self.refrescar()

    # ------------------------------------------------------------------ pesos
    def _mostrar_pesos(self, d):
        pesos_l = sorted(repos.pesos(animal_id=self.animal_id, bd=d), key=lambda w: w["fecha"])
        self.tabla_pesos.setRowCount(0)
        for w in reversed(pesos_l):
            self._agregar_fila(self.tabla_pesos, [
                repos.fTexto(w["fecha"]), f"{w['peso_kg']:.1f}",
                w["condicion_corporal"], w["notas"]])
        self.grafica.set_datos([(w["fecha"], w["peso_kg"]) for w in pesos_l])
        gpd = reproduccion.gpd_animal(self.animal_id, d)
        if gpd["promedio"] is not None:
            self.lbl_gpd.setText(
                f"GPD promedio: {gpd['promedio']:.3f} kg/día · Último GPD: "
                f"{gpd['ultimo']['gpd']:.3f} kg/día · Ganancia total: "
                f"{gpd['ganancia_total']:.1f} kg en {gpd['n_pesos']} pesajes")
        else:
            self.lbl_gpd.setText("Se necesitan al menos dos pesajes para calcular la GPD.")

    def _nuevo_peso(self):
        dlg = DialogoPeso(animal_id=self.animal_id, padre=self)
        if dlg.exec():
            d = dlg.datos()
            repos.crear_peso(d["animal_id"], d["fecha"], d["peso_kg"],
                             d.get("condicion_corporal"), d.get("notas") or "", bd())
            self.refrescar()

    # ------------------------------------------------------------------ multimedia
    def _mostrar_multimedia(self, d):
        self.galeria.clear()
        self.lista_docs.clear()
        items = multimedia.listar(self.animal_id, d)
        for m in items:
            ruta = multimedia.ruta_absoluta(m["archivo"])
            if m["tipo"] == "Fotografía" and ruta.suffix.lower() in (
                    ".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp"):
                pm = QPixmap(str(ruta))
                if not pm.isNull():
                    from PySide6.QtGui import QIcon
                    it = QListWidgetItem(QIcon(pm.scaled(120, 90, Qt.KeepAspectRatio,
                                                         Qt.SmoothTransformation)),
                                         m["descripcion"] or ruta.name)
                    it.setData(Qt.UserRole, m["id"])
                    self.galeria.addItem(it)
            else:
                it = QListWidgetItem(iconos.icono("reportes", tema.MUTED),
                                     f"{m['descripcion'] or ruta.name} ({m['tipo']})")
                it.setData(Qt.UserRole, m["id"])
                self.lista_docs.addItem(it)

    def _agregar_foto(self):
        self._agregar_media(tipo="Fotografía")

    def _agregar_media(self, tipo=None):
        dlg = DialogoMultimedia(self.animal_id, padre=self)
        if tipo:
            dlg.c_tipo.setCurrentText(tipo)
        if dlg.exec():
            datos = dlg.datos()
            multimedia.agregar(self.animal_id, datos["ruta"], datos["tipo"],
                               datos["descripcion"], datos["fecha"], bd())
            self.refrescar()

    def _quitar_media(self):
        it = self.galeria.currentItem()
        if it is None:
            it = self.lista_docs.currentItem()
        if it is None:
            return
        media_id = it.data(Qt.UserRole)
        if QMessageBox.question(self, "Multimedia",
                                "¿Quitar este archivo del expediente?") == QMessageBox.Yes:
            multimedia.eliminar(media_id, bd())
            self.refrescar()

    def _abrir_doc(self, item):
        media_id = item.data(Qt.UserRole)
        m = bd().uno("SELECT * FROM multimedia WHERE id=?", (media_id,))
        if m:
            ruta = multimedia.ruta_absoluta(m["archivo"])
            if ruta.exists():
                _abrir_con_sistema(ruta)

    # ------------------------------------------------------------------ trazabilidad
    def _mostrar_trazabilidad(self, eventos):
        self.tabla_traza.setRowCount(0)
        for e in eventos:
            self._agregar_fila(self.tabla_traza, [
                repos.fTexto(e["fecha"]), e["tipo"], e["titulo"], e.get("detalle") or ""])

    # ------------------------------------------------------------------ acciones
    def _regresar(self):
        if self.principal:
            self.principal.regresar()

    def _generar_pdf(self):
        if self.animal_id is None:
            return
        a = repos.obtener_animal(self.animal_id, bd())
        nombre = (a["arete"] or a["nombre"] or f"animal_{self.animal_id}").replace(" ", "_")
        ruta, _ = QFileDialog.getSaveFileName(
            self, "Guardar ficha en PDF", f"Ficha_{nombre}.pdf", "PDF (*.pdf)")
        if ruta:
            ficha_pdf(self.animal_id, ruta, bd())
            QMessageBox.information(self, "PDF", f"Se generó la ficha:\n{ruta}")


def _abrir_con_sistema(ruta: Path):
    import subprocess, sys
    if sys.platform == "win32":
        os.startfile(str(ruta))
    elif sys.platform == "darwin":
        subprocess.run(["open", str(ruta)])
    else:
        subprocess.run(["xdg-open", str(ruta)])
