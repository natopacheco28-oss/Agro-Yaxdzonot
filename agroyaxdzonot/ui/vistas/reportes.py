"""Vista Reportes: generación local de PDF y Excel + plantilla/importación."""
from __future__ import annotations

from PySide6.QtWidgets import (QFileDialog, QHBoxLayout, QLabel, QMessageBox,
                               QPushButton, QVBoxLayout, QWidget)

from agroyaxdzonot.core import excel_io, reportes
from agroyaxdzonot.db import bd
from agroyaxdzonot.ui import iconos
from agroyaxdzonot.ui.vistas.animales import VistaAnimales

REPORTES = [
    ("ficha", "Ficha individual (PDF)",
     "Expediente completo de un animal: genealogía, reproducción, sanidad, pesos, "
     "movimientos y multimedia."),
    ("inventario_pdf", "Inventario (PDF)",
     "Todos los animales con sus filtros vigentes y resumen por especie y estado."),
    ("inventario_xlsx", "Inventario (Excel)",
     "Animales, potreros, lotes y especies en un libro Excel."),
    ("repro_pdf", "Reporte reproductivo (PDF)",
     "Gestaciones activas, diagnósticos pendientes, rendimiento por hembra y sementales."),
    ("repro_xlsx", "Reproducción (Excel)",
     "Montas, diagnósticos, partos, crías y resumen por hembra."),
    ("sanidad_xlsx", "Sanidad (Excel)",
     "Historial sanitario completo con próximas aplicaciones."),
    ("pesos_xlsx", "Pesos y GPD (Excel)",
     "Pesajes con ganancia diaria promedio por animal."),
    ("plantilla", "Plantilla de importación (Excel)",
     "Libro con instrucciones y formato para importar animales, pesos, sanidad, montas y partos."),
]


class VistaReportes(QWidget):
    def __init__(self, principal=None):
        super().__init__()
        self.principal = principal
        v = QVBoxLayout(self)
        v.setContentsMargins(22, 20, 22, 14)
        v.setSpacing(10)
        t = QLabel("Reportes personalizados")
        t.setObjectName("tituloVista")
        sub = QLabel("Todo se genera localmente en esta computadora; elige dónde guardar")
        sub.setObjectName("subtituloVista")
        v.addWidget(t)
        v.addWidget(sub)

        for clave, titulo, desc in REPORTES:
            fila = QHBoxLayout()
            btn = QPushButton(iconos.icono("pdf" if "PDF" in titulo else "excel"), titulo)
            btn.setMinimumWidth(280)
            btn.clicked.connect(lambda _, c=clave: self._generar(c))
            fila.addWidget(btn)
            lbl = QLabel(desc)
            lbl.setStyleSheet("color: #64716A;")
            fila.addWidget(lbl, 1)
            v.addLayout(fila)

        fila_imp = QHBoxLayout()
        btn_imp = QPushButton(iconos.icono("importar"), "Importar Excel…")
        btn_imp.setObjectName("primario")
        btn_imp.clicked.connect(self._importar)
        fila_imp.addWidget(btn_imp)
        self.lbl_info = QLabel("")
        self.lbl_info.setStyleSheet("color: #64716A;")
        fila_imp.addWidget(self.lbl_info, 1)
        v.addLayout(fila_imp)
        v.addStretch(1)

    def _filtros(self):
        if self.principal and hasattr(self.principal, "vista_animales"):
            return self.principal.vista_animales._filtros_vigentes()
        return None

    def _generar(self, clave):
        if clave == "ficha":
            aid = _elegir_animal(self)
            if not aid:
                return
            ruta, _ = QFileDialog.getSaveFileName(self, "Guardar ficha PDF",
                                                  "ficha.pdf", "PDF (*.pdf)")
            if ruta:
                reportes.ficha_pdf(aid, ruta, bd())
                QMessageBox.information(self, "Reporte", f"PDF generado:\n{ruta}")
        elif clave == "inventario_pdf":
            ruta, _ = QFileDialog.getSaveFileName(self, "Guardar inventario PDF",
                                                  "inventario.pdf", "PDF (*.pdf)")
            if ruta:
                reportes.inventario_pdf(ruta, self._filtros(), bd())
                QMessageBox.information(self, "Reporte", f"PDF generado:\n{ruta}")
        elif clave == "inventario_xlsx":
            ruta, _ = QFileDialog.getSaveFileName(self, "Guardar inventario Excel",
                                                  "inventario.xlsx", "Excel (*.xlsx)")
            if ruta:
                excel_io.exportar_animales(ruta, bd())
                QMessageBox.information(self, "Reporte", f"Excel generado:\n{ruta}")
        elif clave == "repro_pdf":
            ruta, _ = QFileDialog.getSaveFileName(self, "Guardar reporte reproductivo PDF",
                                                  "reproductivo.pdf", "PDF (*.pdf)")
            if ruta:
                reportes.reproductivo_pdf(ruta, bd())
                QMessageBox.information(self, "Reporte", f"PDF generado:\n{ruta}")
        elif clave == "repro_xlsx":
            ruta, _ = QFileDialog.getSaveFileName(self, "Guardar reproducción Excel",
                                                  "reproduccion.xlsx", "Excel (*.xlsx)")
            if ruta:
                excel_io.exportar_reproduccion(ruta, bd())
                QMessageBox.information(self, "Reporte", f"Excel generado:\n{ruta}")
        elif clave == "sanidad_xlsx":
            ruta, _ = QFileDialog.getSaveFileName(self, "Guardar sanidad Excel",
                                                  "sanidad.xlsx", "Excel (*.xlsx)")
            if ruta:
                excel_io.exportar_sanidad(ruta, bd())
                QMessageBox.information(self, "Reporte", f"Excel generado:\n{ruta}")
        elif clave == "pesos_xlsx":
            ruta, _ = QFileDialog.getSaveFileName(self, "Guardar pesos Excel",
                                                  "pesos.xlsx", "Excel (*.xlsx)")
            if ruta:
                excel_io.exportar_pesos(ruta, bd())
                QMessageBox.information(self, "Reporte", f"Excel generado:\n{ruta}")
        elif clave == "plantilla":
            ruta, _ = QFileDialog.getSaveFileName(self, "Guardar plantilla",
                                                  "plantilla_importacion.xlsx",
                                                  "Excel (*.xlsx)")
            if ruta:
                excel_io.plantilla_importacion(ruta)
                QMessageBox.information(self, "Reporte",
                                        f"Plantilla generada:\n{ruta}\n\nLlene las hojas y "
                                        "luego use Importar Excel…")

    def _importar(self):
        ruta, _ = QFileDialog.getOpenFileName(self, "Importar Excel", "",
                                              "Excel (*.xlsx *.xlsm)")
        if not ruta:
            return
        informe = excel_io.importar_excel(ruta, bd())
        errores = "\n".join(informe["errores"][:12])
        if len(informe["errores"]) > 12:
            errores += f"\n… y {len(informe['errores']) - 12} más"
        QMessageBox.information(
            self, "Importación",
            f"Hojas leídas: {', '.join(informe['hojas']) or 'ninguna'}\n"
            f"Registros insertados: {informe['insertados']}\n"
            f"Animales actualizados: {informe['actualizados']}\n"
            f"Errores: {len(informe['errores'])}\n{errores}")
        self.refrescar()
        if self.principal:
            self.principal.refrescar_todo()

    def refrescar(self):
        self.lbl_info.setText("La importación hace coincidencia por arete: "
                              "actualiza animales existentes en lugar de duplicarlos.")


def _elegir_animal(padre=None):
    from agroyaxdzonot.ui.dialogos import DialogoForm
    from agroyaxdzonot.ui.widgets import SelectorAnimal
    dlg = DialogoForm("Elegir animal para la ficha", padre)
    sel = SelectorAnimal(estado=None)
    sel.cargar(estado=None)
    dlg.add("animal_id", "Animal:", sel)
    if dlg.exec():
        return sel.id_actual()
    return None
