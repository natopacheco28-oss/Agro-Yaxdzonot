"""Vista Ajustes y datos: períodos de gestación, alertas, respaldo/restauración,
importación/exportación y carpeta de datos.
"""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QCheckBox, QFileDialog, QFrame, QGridLayout, QHBoxLayout,
                               QHeaderView, QLabel, QMessageBox, QPushButton, QSpinBox,
                               QTabWidget, QTableWidget, QTableWidgetItem, QVBoxLayout,
                               QWidget)

from agroyaxdzonot import config
from agroyaxdzonot.core import excel_io, repos, respaldo
from agroyaxdzonot.db import bd, cerrar, abrir
from agroyaxdzonot.ui import iconos, tema

# Altura (px lógicos) de cada fila de la tabla de especies: holgada para
# spinbox y botón, correcta a escalas 100 %, 125 % y 150 % de Windows.
FILA_ESPECIE = 46


def _tarjeta(titulo: str) -> tuple:
    t = QFrame()
    t.setObjectName("tarjeta")
    v = QVBoxLayout(t)
    v.setContentsMargins(14, 12, 14, 12)
    lbl = QLabel(titulo)
    lbl.setObjectName("seccion")
    v.addWidget(lbl)
    return t, v


class VistaAjustes(QWidget):
    def __init__(self, principal=None):
        super().__init__()
        self.principal = principal
        v = QVBoxLayout(self)
        v.setContentsMargins(22, 20, 22, 14)
        v.setSpacing(10)
        t = QLabel("Ajustes y datos")
        t.setObjectName("tituloVista")
        sub = QLabel("Períodos de gestación, alertas, respaldos e importación/exportación")
        sub.setObjectName("subtituloVista")
        v.addWidget(t)
        v.addWidget(sub)

        tabs = QTabWidget()

        # --- Reproducción y alertas ---
        w1 = QWidget(); v1 = QVBoxLayout(w1); v1.setContentsMargins(4, 8, 4, 4)
        tar1, vt1 = _tarjeta("Períodos de gestación por especie (días)")
        self.tabla_especies = QTableWidget(0, 3)
        self.tabla_especies.setHorizontalHeaderLabels(
            ["Especie", "Días de gestación", "Guardar"])
        cabecera = self.tabla_especies.horizontalHeader()
        cabecera.setStretchLastSection(False)
        cabecera.setMinimumSectionSize(60)
        # "Especie" toma el espacio sobrante; días y botón con ancho fijo
        cabecera.setSectionResizeMode(0, QHeaderView.Stretch)
        cabecera.setSectionResizeMode(1, QHeaderView.Fixed)
        cabecera.setSectionResizeMode(2, QHeaderView.Fixed)
        self.tabla_especies.setColumnWidth(1, 180)
        self.tabla_especies.setColumnWidth(2, 124)
        self.tabla_especies.verticalHeader().setVisible(False)
        self.tabla_especies.verticalHeader().setDefaultSectionSize(FILA_ESPECIE)
        self.tabla_especies.verticalHeader().setMinimumSectionSize(FILA_ESPECIE)
        self.tabla_especies.setWordWrap(False)
        # sin barras de desplazamiento: la tabla mide exactamente sus filas
        self.tabla_especies.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.tabla_especies.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.tabla_especies.setFrameShape(QFrame.NoFrame)
        vt1.addWidget(self.tabla_especies)
        v1.addWidget(tar1, 1)
        tar2, vt2 = _tarjeta("Alertas configurables")
        grid = QGridLayout()
        self.alertas_widgets = {}
        nombres = {
            "parto_proximo": "Avisar partos próximos (días de anticipación)",
            "sanidad_proxima": "Avisar aplicaciones sanitarias (días de anticipación)",
            "diagnostico_pendiente": "Avisar diagnósticos de gestación pendientes (días)",
        }
        fila = 0
        for clave, texto in nombres.items():
            chk = QCheckBox(texto)
            spin = QSpinBox()
            spin.setRange(1, 365)
            grid.addWidget(chk, fila, 0)
            grid.addWidget(spin, fila, 1)
            self.alertas_widgets[clave] = (chk, spin)
            fila += 1
        tar_consang, vt3 = _tarjeta("")
        self.spin_umbral = QSpinBox()
        self.spin_umbral.setRange(0, 50)
        vt3.addWidget(QLabel("Umbral de consanguinidad (%): advertencia al cruzar animales"))
        vt3.addWidget(self.spin_umbral)
        grid.addWidget(tar_consang, fila, 0, 1, 2)
        btn_guardar = QPushButton(iconos.icono("aceptar", "#FFFFFF"), "Guardar ajustes")
        btn_guardar.setObjectName("primario")
        btn_guardar.clicked.connect(self._guardar)
        grid.addWidget(btn_guardar, fila + 1, 0, 1, 2)
        vt2.addLayout(grid)
        vt2.addStretch(1)
        v1.addWidget(tar2)
        tabs.addTab(w1, "Reproducción y alertas")

        # --- Respaldo ---
        w2 = QWidget(); v2 = QVBoxLayout(w2); v2.setContentsMargins(4, 8, 4, 4)
        tar_b, vb = _tarjeta("Respaldo y restauración local")
        vb.addWidget(QLabel(
            "El respaldo es un archivo ZIP con la base de datos, las fotografías y los documentos. "
            "Guárdelo en una unidad externa o en la nube si lo desea: la restauración es local."))
        fila_b = QHBoxLayout()
        btn_bk = QPushButton(iconos.icono("respaldo"), "Crear respaldo…")
        btn_bk.setObjectName("primario")
        btn_bk.clicked.connect(self._respaldar)
        btn_rs = QPushButton(iconos.icono("importar"), "Restaurar respaldo…")
        btn_rs.clicked.connect(self._restaurar)
        btn_folder = QPushButton(iconos.icono("info"), "Abrir carpeta de datos")
        btn_folder.clicked.connect(self._abrir_carpeta)
        fila_b.addWidget(btn_bk)
        fila_b.addWidget(btn_rs)
        fila_b.addWidget(btn_folder)
        fila_b.addStretch(1)
        vb.addLayout(fila_b)
        self.lbl_ruta = QLabel("")
        self.lbl_ruta.setWordWrap(True)
        self.lbl_ruta.setStyleSheet(f"color: {tema.MUTED};")
        vb.addWidget(self.lbl_ruta)
        v2.addWidget(tar_b)

        tar_x, vx = _tarjeta("Importación y exportación de Excel")
        fila_x = QHBoxLayout()
        btn_x1 = QPushButton(iconos.icono("excel"), "Exportar animales")
        btn_x1.clicked.connect(lambda: self._exportar(animales=True))
        btn_x2 = QPushButton(iconos.icono("excel"), "Exportar reproducción")
        btn_x2.clicked.connect(lambda: self._exportar(repro=True))
        btn_x3 = QPushButton(iconos.icono("excel"), "Exportar sanidad")
        btn_x3.clicked.connect(lambda: self._exportar(sanidad=True))
        btn_x4 = QPushButton(iconos.icono("excel"), "Exportar pesos")
        btn_x4.clicked.connect(lambda: self._exportar(pesos=True))
        btn_x5 = QPushButton(iconos.icono("importar"), "Importar Excel…")
        btn_x5.setObjectName("primario")
        btn_x5.clicked.connect(self._importar)
        for b in (btn_x1, btn_x2, btn_x3, btn_x4, btn_x5):
            fila_x.addWidget(b)
        fila_x.addStretch(1)
        vx.addLayout(fila_x)
        vx.addWidget(QLabel(
            "La importación hace coincidencia por arete: actualiza animales existentes "
            "en lugar de duplicarlos. Genere la plantilla desde la vista Reportes."))
        vx.addStretch(1)
        v2.addWidget(tar_x)

        # --- Acerca de ---
        tar_a, va = _tarjeta("Acerca de")
        fila_a = QHBoxLayout()
        ruta_icono = config.branding_dir() / "icono.svg"
        if ruta_icono.exists():
            lbl_icono = QLabel()
            lbl_icono.setPixmap(iconos.pixmap_svg_ruta(
                ruta_icono, 48, self.devicePixelRatioF()))
            lbl_icono.setFixedSize(50, 50)
            fila_a.addWidget(lbl_icono, 0, Qt.AlignTop)
        col_a = QVBoxLayout()
        lbl_nombre = QLabel(f"{config.APP_NOMBRE} · versión {config.VERSION}")
        lbl_nombre.setStyleSheet(f"font-weight: 800; font-size: 12pt; color: {tema.VERDE_OSCURO};")
        col_a.addWidget(lbl_nombre)
        col_a.addWidget(QLabel(
            "Trazabilidad genética y control de hato: genealogía, reproducción, sanidad, "
            "pesos y reportes. Aplicación de escritorio con datos 100 % locales, sin "
            "internet ni suscripciones."))
        col_a.addWidget(QLabel(f"Carpeta de datos: {config.datos_dir()}"))
        fila_a.addLayout(col_a, 1)
        va.addLayout(fila_a)
        v2.addWidget(tar_a)
        tabs.addTab(w2, "Respaldo y Excel")
        v.addWidget(tabs, 1)

    def refrescar(self):
        d = bd()
        self.tabla_especies.setRowCount(0)
        for e in repos.especies(d):
            r = self.tabla_especies.rowCount()
            self.tabla_especies.insertRow(r)
            it = QTableWidgetItem(e["nombre"])
            it.setFlags(it.flags() & ~Qt.ItemIsEditable)  # no editable
            self.tabla_especies.setItem(r, 0, it)
            # spin dentro de un contenedor con márgenes para que no pegue a la celda
            wrap_spin = QWidget()
            lay_spin = QHBoxLayout(wrap_spin)
            lay_spin.setContentsMargins(8, 6, 8, 6)
            spin = QSpinBox()
            spin.setRange(90, 700)
            spin.setValue(e["dias_gestacion"])
            spin.setToolTip(f"Días de gestación de la especie {e['nombre']}")
            lay_spin.addWidget(spin)
            self.tabla_especies.setCellWidget(r, 1, wrap_spin)
            wrap_btn = QWidget()
            lay_btn = QHBoxLayout(wrap_btn)
            lay_btn.setContentsMargins(8, 6, 8, 6)
            btn = QPushButton("Guardar")
            btn.setObjectName("compacto")
            btn.setToolTip(f"Guardar el período de gestación de {e['nombre']}")
            btn.clicked.connect(lambda _, eid=e["id"], sp=spin:
                                (repos.actualizar_especie(eid, sp.value(), bd()),
                                 QMessageBox.information(self, "Especies",
                                                         "Período actualizado.")))
            lay_btn.addWidget(btn)
            self.tabla_especies.setCellWidget(r, 2, wrap_btn)
        self._ajustar_altura_tabla()
        for clave, (chk, spin) in self.alertas_widgets.items():
            cfg = repos.config_alerta(clave, d)
            chk.setChecked(bool(cfg["activa"]))
            spin.setValue(cfg["dias_anticipacion"])
        self.spin_umbral.setValue(int(float(repos.obtener_config(
            "umbral_consanguinidad", "3.125", d)) * 100))
        self.lbl_ruta.setText(f"Carpeta de datos: {config.datos_dir()} · "
                              f"Base de datos: {config.ruta_bd()} · "
                              f"Multimedia: {config.media_dir()}")

    def _ajustar_altura_tabla(self):
        """Ajusta la altura de la tabla a sus filas: con pocas especies no
        aparece la barra de desplazamiento vertical."""
        filas = self.tabla_especies.rowCount()
        alto_cabecera = self.tabla_especies.horizontalHeader().sizeHint().height()
        total = alto_cabecera + filas * FILA_ESPECIE + 4
        self.tabla_especies.setFixedHeight(total)
        self.tabla_especies.updateGeometry()

    def _guardar(self):
        d = bd()
        for clave, (chk, spin) in self.alertas_widgets.items():
            repos.actualizar_alerta(clave, chk.isChecked(), spin.value(), d)
        repos.fijar_config("umbral_consanguinidad",
                           f"{self.spin_umbral.value() / 100:.5f}", d)
        QMessageBox.information(self, "Ajustes", "Ajustes guardados.")

    def _respaldar(self):
        ruta, _ = QFileDialog.getSaveFileName(
            self, "Guardar respaldo",
            f"respaldo_kaanan_{repos.hoy()}.zip", "Respaldo ZIP (*.zip)")
        if ruta:
            respaldo.crear_respaldo(ruta, bd())
            QMessageBox.information(
                self, "Respaldo",
                f"Respaldo creado correctamente:\n{ruta}\n\n"
                "Incluye la base de datos, las fotografías y los documentos.")

    def _restaurar(self):
        ruta, _ = QFileDialog.getOpenFileName(
            self, "Elegir respaldo", "", "Respaldo ZIP (*.zip)")
        if not ruta:
            return
        r = QMessageBox.question(
            self, "Restaurar",
            "La restauración reemplaza TODA la información actual "
            "(se guardará una copia previa automática). ¿Continuar?")
        if r != QMessageBox.Yes:
            return
        try:
            respaldo.restaurar(ruta, bd())
        except Exception as exc:
            QMessageBox.critical(self, "Restaurar", f"No se pudo restaurar:\n{exc}")
            return
        abrir()  # reabre la base restaurada
        QMessageBox.information(self, "Restaurar",
                                "Respaldo restaurado. La información ya está disponible.")
        self.refrescar()
        if self.principal:
            self.principal.refrescar_todo()

    def _abrir_carpeta(self):
        import subprocess, sys
        ruta = config.datos_dir()
        ruta.mkdir(parents=True, exist_ok=True)
        if sys.platform == "win32":
            import os
            os.startfile(str(ruta))
        elif sys.platform == "darwin":
            subprocess.run(["open", str(ruta)])
        else:
            subprocess.run(["xdg-open", str(ruta)])

    def _exportar(self, animales=False, repro=False, sanidad=False, pesos=False):
        if animales:
            ruta, _ = QFileDialog.getSaveFileName(self, "Guardar", "animales.xlsx",
                                                  "Excel (*.xlsx)")
            if ruta:
                excel_io.exportar_animales(ruta, bd())
                QMessageBox.information(self, "Excel", f"Exportado:\n{ruta}")
        elif repro:
            ruta, _ = QFileDialog.getSaveFileName(self, "Guardar", "reproduccion.xlsx",
                                                  "Excel (*.xlsx)")
            if ruta:
                excel_io.exportar_reproduccion(ruta, bd())
                QMessageBox.information(self, "Excel", f"Exportado:\n{ruta}")
        elif sanidad:
            ruta, _ = QFileDialog.getSaveFileName(self, "Guardar", "sanidad.xlsx",
                                                  "Excel (*.xlsx)")
            if ruta:
                excel_io.exportar_sanidad(ruta, bd())
                QMessageBox.information(self, "Excel", f"Exportado:\n{ruta}")
        elif pesos:
            ruta, _ = QFileDialog.getSaveFileName(self, "Guardar", "pesos.xlsx",
                                                  "Excel (*.xlsx)")
            if ruta:
                excel_io.exportar_pesos(ruta, bd())
                QMessageBox.information(self, "Excel", f"Exportado:\n{ruta}")

    def _importar(self):
        ruta, _ = QFileDialog.getOpenFileName(self, "Importar Excel", "",
                                              "Excel (*.xlsx *.xlsm)")
        if not ruta:
            return
        informe = excel_io.importar_excel(ruta, bd())
        errores = "\n".join(informe["errores"][:10])
        QMessageBox.information(
            self, "Importación",
            f"Insertados: {informe['insertados']} · Actualizados: {informe['actualizados']} · "
            f"Errores: {len(informe['errores'])}\n{errores}")
        self.refrescar()
        if self.principal:
            self.principal.refrescar_todo()
