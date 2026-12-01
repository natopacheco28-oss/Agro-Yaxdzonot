"""Diálogos de captura: animales, montas, diagnósticos, partos con crías,
pesos, sanidad, movimientos, multimedia, potreros/lotes, captura por lotes
y evaluador de cruzamientos.
"""
from __future__ import annotations

from datetime import date, datetime
from typing import List, Optional

from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QDialogButtonBox,
                               QDoubleSpinBox, QFormLayout, QFrame, QGridLayout,
                               QHBoxLayout, QLabel, QLineEdit, QMessageBox, QPushButton,
                               QSpinBox, QTableWidget, QTableWidgetItem, QTextEdit,
                               QVBoxLayout, QWidget, QFileDialog, QDateEdit, QTabWidget)

from agroyaxdzonot.core import genealogia, repos, reproduccion
from agroyaxdzonot.db import bd
from agroyaxdzonot.ui import iconos, tema
from agroyaxdzonot.ui.widgets import SelectorAnimal


# ---------------------------------------------------------------------------
# Utilidades de forma
# ---------------------------------------------------------------------------

def campo_fecha(valor: Optional[str] = None, padre=None) -> QDateEdit:
    f = QDateEdit(padre)
    f.setCalendarPopup(True)
    f.setDisplayFormat("dd/MM/yyyy")
    if valor:
        f.setDate(QDate.fromString(str(valor)[:10], "yyyy-MM-dd"))
    else:
        f.setDate(QDate.currentDate())
    return f


def valor_fecha(f: QDateEdit) -> Optional[str]:
    q = f.date()
    if not q.isValid():
        return None
    return f"{q.year():04d}-{q.month():02d}-{q.day():02d}"


def _etiqueta_mitad(texto: str) -> QLabel:
    lbl = QLabel(texto)
    lbl.setStyleSheet(f"color: {tema.MUTED};")
    return lbl


class DialogoForm(QDialog):
    """Base: formulario con campos nombrados y botones Aceptar/Cancelar."""

    def __init__(self, titulo: str, padre=None, subtitulo: str = ""):
        super().__init__(padre)
        self.setWindowTitle(titulo)
        self.setMinimumWidth(460)
        self.campos = {}
        v = QVBoxLayout(self)
        v.setContentsMargins(18, 16, 18, 14)
        if subtitulo:
            s = QLabel(subtitulo)
            s.setStyleSheet(f"color: {tema.MUTED};")
            v.addWidget(s)
        self.form = QFormLayout()
        self.form.setSpacing(10)
        v.addLayout(self.form)
        self.botones = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.botones.button(QDialogButtonBox.Ok).setText("Guardar")
        self.botones.button(QDialogButtonBox.Cancel).setText("Cancelar")
        self.botones.button(QDialogButtonBox.Ok).setObjectName("primario")
        self.botones.accepted.connect(self._aceptar)
        self.botones.rejected.connect(self.reject)
        v.addWidget(self.botones)

    def add(self, clave: str, etiqueta: str, widget, fila: Optional[QFormLayout] = None):
        (fila or self.form).addRow(etiqueta, widget)
        self.campos[clave] = widget
        return widget

    def valor(self, clave: str):
        w = self.campos[clave]
        if isinstance(w, QDateEdit):
            return valor_fecha(w)
        if isinstance(w, QComboBox):
            return w.currentData()
        if isinstance(w, (QSpinBox, QDoubleSpinBox)):
            return w.value()
        if isinstance(w, QCheckBox):
            return w.isChecked()
        if isinstance(w, QTextEdit):
            return w.toPlainText().strip()
        if isinstance(w, QLineEdit):
            return w.text().strip()
        return None

    def _aceptar(self):
        try:
            self.validar()
        except ValueError as exc:
            QMessageBox.warning(self, "Falta información", str(exc))
            return
        self.accept()

    def validar(self):
        """Sobrecargable."""


# ---------------------------------------------------------------------------
# Animal
# ---------------------------------------------------------------------------

class DialogoAnimal(DialogoForm):
    def __init__(self, animal_id=None, padre=None):
        self.animal_id = animal_id
        d = bd()
        a = repos.obtener_animal(animal_id, d) if animal_id else None
        titulo = "Editar animal" if animal_id else "Nuevo animal"
        super().__init__(titulo, padre, "Complete la ficha. La madre y el padre deben estar registrados.")
        self.setMinimumWidth(560)

        self.c_arete = QLineEdit()
        self.c_nombre = QLineEdit()
        self.c_especie = QComboBox()
        for e in repos.especies(d):
            self.c_especie.addItem(e["nombre"], e["id"])
        self.c_raza = QLineEdit()
        self.c_sexo = QComboBox()
        self.c_sexo.addItem("Hembra", "H")
        self.c_sexo.addItem("Macho", "M")
        self.c_nac = campo_fecha(None)
        self.c_origen = QComboBox()
        for o in repos.ORIGENES:
            self.c_origen.addItem(o, o)
        self.c_procedencia = QLineEdit()
        self.c_madre = SelectorAnimal()
        self.c_madre.cargar(sexo="H")
        self.c_padre = SelectorAnimal()
        self.c_padre.cargar(sexo="M")
        self.c_lote = QComboBox()
        self.c_lote.addItem("— Sin lote —", None)
        for l in repos.lotes(d):
            self.c_lote.addItem(l["nombre"], l["id"])
        self.c_potrero = QComboBox()
        self.c_potrero.addItem("— Sin potrero —", None)
        for p in repos.potreros(d):
            self.c_potrero.addItem(p["nombre"], p["id"])
        self.c_estado = QComboBox()
        for e in repos.ESTADOS:
            self.c_estado.addItem(e, e)
        self.c_caracteristicas = QLineEdit()
        self.c_notas = QTextEdit()
        self.c_notas.setFixedHeight(60)

        g2 = QGridLayout()
        g2.addWidget(QLabel("Madre (hembra del rancho):"), 0, 0)
        g2.addWidget(self.c_madre, 1, 0)
        g2.addWidget(QLabel("Padre (macho del rancho):"), 0, 1)
        g2.addWidget(self.c_padre, 1, 1)
        self.add("arete", "Arete (SINIIGA):", self.c_arete)
        self.add("nombre", "Nombre:", self.c_nombre)
        self.add("especie_id", "Especie:", self.c_especie)
        self.add("raza", "Raza:", self.c_raza)
        self.add("sexo", "Sexo:", self.c_sexo)
        self.add("fecha_nacimiento", "Fecha de nacimiento:", self.c_nac)
        self.add("padres", "Genealogía:", g2)
        self.add("origen", "Origen:", self.c_origen)
        self.add("procedencia", "Procedencia (rancho/vendedor):", self.c_procedencia)
        self.add("lote_id", "Lote:", self.c_lote)
        self.add("potrero_id", "Potrero:", self.c_potrero)
        if animal_id:
            self.add("estado", "Estado:", self.c_estado)
        self.add("caracteristicas", "Características (marcas/señas):", self.c_caracteristicas)
        self.add("notas", "Notas:", self.c_notas)

        if a:
            self.c_arete.setText(a["arete"] or "")
            self.c_nombre.setText(a["nombre"] or "")
            i = self.c_especie.findData(a["especie_id"])
            if i >= 0:
                self.c_especie.setCurrentIndex(i)
            self.c_raza.setText(a["raza"] or "")
            self.c_sexo.setCurrentIndex(0 if a["sexo"] == "H" else 1)
            if a["fecha_nacimiento"]:
                self.c_nac.setDate(QDate.fromString(a["fecha_nacimiento"], "yyyy-MM-dd"))
            i = self.c_origen.findData(a["origen"])
            if i >= 0:
                self.c_origen.setCurrentIndex(i)
            self.c_procedencia.setText(a["procedencia"] or "")
            self.c_madre.fijar(a["madre_id"])
            self.c_padre.fijar(a["padre_id"])
            for combo, clave in ((self.c_lote, a["lote_id"]),
                                 (self.c_potrero, a["potrero_id"])):
                i = combo.findData(clave)
                combo.setCurrentIndex(i if i >= 0 else 0)
            self.c_estado.setCurrentIndex(self.c_estado.findData(a["estado"]))
            self.c_caracteristicas.setText(a["caracteristicas"] or "")
            self.c_notas.setPlainText(a["notas"] or "")

    def validar(self):
        if not self.valor("especie_id"):
            raise ValueError("Seleccione la especie.")
        if not self.valor("arete") and not self.valor("nombre"):
            raise ValueError("Escriba el arete o el nombre del animal.")

    def datos(self) -> dict:
        return dict(
            arete=self.valor("arete") or None, nombre=self.valor("nombre") or None,
            especie_id=self.valor("especie_id"), raza=self.valor("raza") or None,
            sexo=self.valor("sexo"), fecha_nacimiento=self.valor("fecha_nacimiento"),
            origen=self.valor("origen"), procedencia=self.valor("procedencia") or None,
            madre_id=self.c_madre.id_actual(), padre_id=self.c_padre.id_actual(),
            lote_id=self.c_lote.currentData(), potrero_id=self.c_potrero.currentData(),
            estado=self.valor("estado") if self.animal_id else "Activo",
            caracteristicas=self.valor("caracteristicas") or None,
            notas=self.valor("notas") or None,
        )


class DialogoCapturaLotes(DialogoForm):
    """Alta masiva: datos comunes + una línea por animal 'ARETE | NOMBRE'."""

    def __init__(self, padre=None):
        super().__init__("Captura por lotes (alta masiva)", padre,
                         "Una línea por animal con el formato:  ARETE | NOMBRE  (el nombre es opcional).")
        self.setMinimumWidth(560)
        self.c_especie = QComboBox()
        for e in repos.especies(bd()):
            self.c_especie.addItem(e["nombre"], e["id"])
        self.c_sexo = QComboBox()
        self.c_sexo.addItem("Hembra", "H")
        self.c_sexo.addItem("Macho", "M")
        self.c_raza = QLineEdit()
        self.c_nac = campo_fecha()
        self.c_origen = QComboBox()
        for o in repos.ORIGENES:
            self.c_origen.addItem(o, o)
        self.c_lote = QComboBox()
        self.c_lote.addItem("— Sin lote —", None)
        for l in repos.lotes(bd()):
            self.c_lote.addItem(l["nombre"], l["id"])
        self.c_potrero = QComboBox()
        self.c_potrero.addItem("— Sin potrero —", None)
        for p in repos.potreros(bd()):
            self.c_potrero.addItem(p["nombre"], p["id"])
        self.c_lista = QTextEdit()
        self.c_lista.setPlaceholderText("SIN101 | Sol\nSIN102\nSIN103 | Luna")
        self.c_lista.setFixedHeight(130)
        self.add("especie_id", "Especie:", self.c_especie)
        self.add("sexo", "Sexo:", self.c_sexo)
        self.add("raza", "Raza:", self.c_raza)
        self.add("fecha_nacimiento", "Fecha de nacimiento:", self.c_nac)
        self.add("origen", "Origen:", self.c_origen)
        self.add("lote_id", "Lote:", self.c_lote)
        self.add("potrero_id", "Potrero:", self.c_potrero)
        self.add("lista", "Animales:", self.c_lista)

    def validar(self):
        if not self.animales_parseados():
            raise ValueError("Escriba al menos un animal (ARETE | NOMBRE).")

    def animales_parseados(self) -> List[dict]:
        comunes = dict(
            especie_id=self.c_especie.currentData(), sexo=self.c_sexo.currentData(),
            raza=self.valor("raza") or None, fecha_nacimiento=valor_fecha(self.c_nac),
            origen=self.c_origen.currentData(),
            lote_id=self.c_lote.currentData(), potrero_id=self.c_potrero.currentData(),
        )
        salida = []
        for linea in self.c_lista.toPlainText().splitlines():
            linea = linea.strip()
            if not linea:
                continue
            partes = [p.strip() for p in linea.split("|")]
            d2 = dict(comunes)
            d2["arete"] = partes[0] or None
            d2["nombre"] = partes[1] if len(partes) > 1 else None
            salida.append(d2)
        return salida


# ---------------------------------------------------------------------------
# Reproducción
# ---------------------------------------------------------------------------

class DialogoMonta(DialogoForm):
    def __init__(self, hembra_id=None, padre=None):
        super().__init__("Registrar servicio (monta o inseminación)", padre)
        self.c_hembra = SelectorAnimal()
        self.c_hembra.cargar(sexo="H")
        if hembra_id:
            self.c_hembra.fijar(hembra_id)
        self.c_sexo_box = QCheckBox("Semental de otro rancho (externo)")
        self.c_semental = SelectorAnimal()
        self.c_semental.cargar(sexo="M")
        self.c_externo = QLineEdit()
        self.c_externo.setPlaceholderText("Nombre o identificación del semental externo")
        self.c_externo.setEnabled(False)
        self.c_fecha = campo_fecha()
        self.c_tipo = QComboBox()
        for t in repos.TIPOS_MONTA:
            self.c_tipo.addItem(t, t)
        self.c_pajilla = QLineEdit()
        self.c_raza_semen = QLineEdit()
        self.c_inseminador = QLineEdit()
        self.c_notas = QTextEdit()
        self.c_notas.setFixedHeight(50)
        self.add("hembra_id", "Hembra:", self.c_hembra)
        self.add("tipo", "Tipo de servicio:", self.c_tipo)
        self.add("fecha_monta", "Fecha:", self.c_fecha)
        self.add("externo_box", "Semental:", self.c_sexo_box)
        self.add("semental_id", "Semental del rancho:", self.c_semental)
        self.add("semental_externo", "Semental externo:", self.c_externo)
        self.add("raza_semen", "Raza del semen:", self.c_raza_semen)
        self.add("pajilla", "Pajilla / lote de semen:", self.c_pajilla)
        self.add("inseminador", "Inseminador / responsable:", self.c_inseminador)
        self.add("notas", "Notas:", self.c_notas)
        self.c_sexo_box.toggled.connect(self._cambio_semental)

    def _cambio_semental(self, activo: bool):
        self.c_externo.setEnabled(activo)
        self.c_semental.setEnabled(not activo)

    def validar(self):
        if not self.c_hembra.id_actual():
            raise ValueError("Seleccione la hembra.")
        if self.c_sexo_box.isChecked():
            if not self.valor("semental_externo"):
                raise ValueError("Escriba el nombre del semental externo.")
        elif not self.c_semental.id_actual():
            raise ValueError("Seleccione el semental del rancho.")

    def datos(self) -> dict:
        return dict(
            hembra_id=self.c_hembra.id_actual(),
            semental_id=None if self.c_sexo_box.isChecked() else self.c_semental.id_actual(),
            semental_externo=self.valor("semental_externo") if self.c_sexo_box.isChecked() else None,
            fecha_monta=valor_fecha(self.c_fecha), tipo=self.c_tipo.currentData(),
            raza_semen=self.valor("raza_semen") or None,
            pajilla=self.valor("pajilla") or None,
            inseminador=self.valor("inseminador") or None,
            notas=self.valor("notas") or None,
        )


class DialogoDiagnostico(DialogoForm):
    def __init__(self, hembra_id=None, monta_id=None, padre=None):
        super().__init__("Registrar diagnóstico de gestación", padre)
        d = bd()
        self.c_monta = QComboBox()
        montas = repos.montas(hembra_id=hembra_id, bd=d) if hembra_id else repos.montas(bd=d)
        for m in montas[:200]:
            semental = m["semental_externo"] or m["semental_nombre"] or m["semental_arete"] or "—"
            self.c_monta.addItem(
                f"{m['hembra_arete'] or m['hembra_nombre']} · {repos.fTexto(m['fecha_monta'])} · {semental}",
                m["id"])
        if monta_id:
            i = self.c_monta.findData(monta_id)
            if i >= 0:
                self.c_monta.setCurrentIndex(i)
        self.c_fecha = campo_fecha()
        self.c_resultado = QComboBox()
        for r in repos.RESULTADOS_DIAG:
            self.c_resultado.addItem(r, r)
        self.c_metodo = QComboBox()
        for m2 in ("Palpación rectal", "Ecografía", "Observación", "Otro"):
            self.c_metodo.addItem(m2, m2)
        self.c_dias = QSpinBox()
        self.c_dias.setRange(0, 500)
        self.c_dias.setSpecialValueText("—")
        self.c_notas = QLineEdit()
        self.add("monta_id", "Servicio:", self.c_monta)
        self.add("fecha", "Fecha del diagnóstico:", self.c_fecha)
        self.add("resultado", "Resultado:", self.c_resultado)
        self.add("metodo", "Método:", self.c_metodo)
        self.add("dias_gestacion", "Días de gestación estimados:", self.c_dias)
        self.add("notas", "Notas:", self.c_notas)
        if self.c_monta.count() == 0:
            raise RuntimeError("No hay servicios registrados para diagnosticar.")

    def validar(self):
        if not self.c_monta.currentData():
            raise ValueError("Seleccione el servicio a diagnosticar.")

    def datos(self) -> dict:
        return dict(monta_id=self.c_monta.currentData(), fecha=valor_fecha(self.c_fecha),
                    resultado=self.c_resultado.currentData(), metodo=self.c_metodo.currentData(),
                    dias_gestacion=self.c_dias.value() or None, notas=self.valor("notas") or None)


class DialogoParto(DialogoForm):
    def __init__(self, hembra_id=None, padre=None):
        super().__init__("Registrar parto", padre,
                         "El parto cierra la gestación y registra las crías. "
                         "Marque 'Inventario' para dar de alta la cría como animal.")
        self.setMinimumWidth(620)
        d = bd()
        self.hembra_id = hembra_id
        self.c_hembra = SelectorAnimal()
        self.c_hembra.cargar(sexo="H")
        if hembra_id:
            self.c_hembra.fijar(hembra_id)
            self.c_hembra.setEnabled(False)
        self.c_monta = QComboBox()
        self.c_monta.addItem("— Sin servicio vinculado —", None)
        for m in (repos.montas(hembra_id=hembra_id, bd=d) if hembra_id else []):
            semental = m["semental_externo"] or m["semental_nombre"] or m["semental_arete"] or "—"
            self.c_monta.addItem(f"{repos.fTexto(m['fecha_monta'])} · {semental}", m["id"])
        self.c_fecha = campo_fecha()
        self.c_tipo = QComboBox()
        for t in repos.TIPOS_PARTO:
            self.c_tipo.addItem(t, t)
        self.c_asistencia = QLineEdit()
        self.c_notas = QTextEdit()
        self.c_notas.setFixedHeight(44)

        self.tabla_crias = QTableWidget(0, 7)
        self.tabla_crias.setHorizontalHeaderLabels(
            ["Inventario", "Arete", "Nombre", "Sexo", "Peso nac. (kg)", "Estado", "Notas"])
        self.tabla_crias.horizontalHeader().setStretchLastSection(True)
        self.tabla_crias.setColumnWidth(0, 80)
        self.tabla_crias.verticalHeader().setDefaultSectionSize(42)
        self.tabla_crias.verticalHeader().setMinimumSectionSize(42)
        self._fila_cria()

        self.add("hembra_id", "Madre:", self.c_hembra)
        self.add("fecha_parto", "Fecha del parto:", self.c_fecha)
        self.add("tipo_parto", "Tipo de parto:", self.c_tipo)
        self.add("monta", "Servicio que originó el parto:", self.c_monta)
        self.add("asistencia", "Asistencia (quién):", self.c_asistencia)
        fila = QHBoxLayout()
        fila.addWidget(self.tabla_crias, 1)
        col = QVBoxLayout()
        btn_add = QPushButton("+ Cría")
        btn_add.clicked.connect(self._fila_cria)
        btn_del = QPushButton("− Quitar")
        btn_del.setObjectName("peligro")
        btn_del.clicked.connect(self._quitar_cria)
        col.addWidget(btn_add)
        col.addWidget(btn_del)
        col.addStretch(1)
        fila.addLayout(col)
        w = QWidget(); w.setLayout(fila)
        self.add("crias", "Crías:", w)
        self.add("notas", "Notas:", self.c_notas)
        self.c_hembra.currentIndexChanged.connect(self._cargar_montas)

    def _cargar_montas(self):
        h = self.c_hembra.id_actual()
        self.c_monta.clear()
        self.c_monta.addItem("— Sin servicio vinculado —", None)
        if h:
            for m in repos.montas(hembra_id=h, bd=bd()):
                semental = m["semental_externo"] or m["semental_nombre"] or "—"
                self.c_monta.addItem(f"{repos.fTexto(m['fecha_monta'])} · {semental}", m["id"])

    def _fila_cria(self):
        r = self.tabla_crias.rowCount()
        self.tabla_crias.insertRow(r)
        chk = QCheckBox()
        chk.setChecked(True)
        self.tabla_crias.setCellWidget(r, 0, chk)
        self.tabla_crias.setItem(r, 1, QTableWidgetItem())
        self.tabla_crias.setItem(r, 2, QTableWidgetItem())
        sexo = QComboBox(); sexo.addItem("H", "H"); sexo.addItem("M", "M")
        self.tabla_crias.setCellWidget(r, 3, sexo)
        peso = QDoubleSpinBox(); peso.setRange(0, 200); peso.setDecimals(1)
        self.tabla_crias.setCellWidget(r, 4, peso)
        estado = QComboBox()
        estado.addItem("Viva", "Viva"); estado.addItem("Muerta", "Muerta")
        estado.addItem("Desconocido", "Desconocido")
        self.tabla_crias.setCellWidget(r, 5, estado)
        self.tabla_crias.setItem(r, 6, QTableWidgetItem())
        self.tabla_crias.setRowHeight(r, 42)

    def _quitar_cria(self):
        r = self.tabla_crias.currentRow()
        if r >= 0:
            self.tabla_crias.removeRow(r)

    def validar(self):
        if not self.c_hembra.id_actual():
            raise ValueError("Seleccione la madre.")

    def crias(self) -> List[dict]:
        salida = []
        for r in range(self.tabla_crias.rowCount()):
            arete = (self.tabla_crias.item(r, 1).text().strip()
                     if self.tabla_crias.item(r, 1) else "")
            nombre = (self.tabla_crias.item(r, 2).text().strip()
                      if self.tabla_crias.item(r, 2) else "")
            notas = (self.tabla_crias.item(r, 6).text().strip()
                     if self.tabla_crias.item(r, 6) else "")
            sexo_w = self.tabla_crias.cellWidget(r, 3)
            peso_w = self.tabla_crias.cellWidget(r, 4)
            estado_w = self.tabla_crias.cellWidget(r, 5)
            chk = self.tabla_crias.cellWidget(r, 0)
            tiene_datos = bool(arete or nombre or peso_w.value() > 0)
            if not tiene_datos:
                continue
            salida.append(dict(
                arete=arete or None, nombre=nombre or None,
                sexo=sexo_w.currentData() if sexo_w else None,
                peso_nacimiento=peso_w.value() if peso_w.value() > 0 else None,
                estado=estado_w.currentData() if estado_w else "Viva",
                notas=notas or None,
                registrar=bool(chk.isChecked()) if chk else False))
        return salida

    def datos(self) -> dict:
        return dict(hembra_id=self.c_hembra.id_actual(),
                    fecha_parto=valor_fecha(self.c_fecha),
                    tipo_parto=self.c_tipo.currentData(),
                    monta_id=self.c_monta.currentData(),
                    notas=self.valor("notas") or None)


# ---------------------------------------------------------------------------
# Pesos y sanidad
# ---------------------------------------------------------------------------

class DialogoPeso(DialogoForm):
    def __init__(self, animal_id=None, padre=None):
        super().__init__("Registrar pesaje", padre)
        self.c_animal = SelectorAnimal()
        self.c_animal.cargar(estado=None)
        if animal_id:
            self.c_animal.fijar(animal_id)
        self.c_fecha = campo_fecha()
        self.c_peso = QDoubleSpinBox()
        self.c_peso.setRange(0.1, 2000)
        self.c_peso.setDecimals(1)
        self.c_peso.setSuffix(" kg")
        self.c_condicion = QDoubleSpinBox()
        self.c_condicion.setRange(1, 9)
        self.c_condicion.setDecimals(1)
        self.c_condicion.setSpecialValueText("—")
        self.c_notas = QLineEdit()
        self.add("animal_id", "Animal:", self.c_animal)
        self.add("fecha", "Fecha:", self.c_fecha)
        self.add("peso_kg", "Peso:", self.c_peso)
        self.add("condicion_corporal", "Condición corporal:", self.c_condicion)
        self.add("notas", "Notas:", self.c_notas)

    def validar(self):
        if not self.c_animal.id_actual():
            raise ValueError("Seleccione el animal.")
        if self.c_peso.value() <= 0:
            raise ValueError("El peso debe ser mayor que cero.")

    def datos(self) -> dict:
        return dict(animal_id=self.c_animal.id_actual(), fecha=valor_fecha(self.c_fecha),
                    peso_kg=self.c_peso.value(),
                    condicion_corporal=self.c_condicion.value() or None,
                    notas=self.valor("notas") or None)


class DialogoSanidad(DialogoForm):
    def __init__(self, animal_id=None, animales_lote=None, padre=None):
        self.animales_lote = animales_lote or []
        titulo = ("Aplicar evento sanitario a varios animales"
                  if self.animales_lote else "Registrar evento sanitario")
        super().__init__(titulo, padre)
        if self.animales_lote:
            self.lbl_lote = QLabel(f"Se aplicará a {len(self.animales_lote)} animales seleccionados.")
            self.lbl_lote.setStyleSheet(f"color: {tema.VERDE_OSCURO}; font-weight: 600;")
            self.form.addRow(self.lbl_lote)
        else:
            self.c_animal = SelectorAnimal()
            self.c_animal.cargar(estado=None)
            if animal_id:
                self.c_animal.fijar(animal_id)
            self.add("animal_id", "Animal:", self.c_animal)
        self.c_fecha = campo_fecha()
        self.c_tipo = QComboBox()
        for t in repos.TIPOS_SANIDAD:
            self.c_tipo.addItem(t, t)
        self.c_concepto = QLineEdit()
        self.c_concepto.setPlaceholderText("Ej.: Trípice bovino, Ivermectina 1 %, Mastitis…")
        self.c_producto = QLineEdit()
        self.c_dosis = QLineEdit()
        self.c_via = QComboBox()
        for v in ("Subcutánea", "Intramuscular", "Intravenosa", "Oral", "Tópica", "Otra"):
            self.c_via.addItem(v, v)
        self.c_lote_producto = QLineEdit()
        self.c_veterinario = QLineEdit()
        self.c_costo = QDoubleSpinBox()
        self.c_costo.setRange(0, 10_000_000)
        self.c_costo.setDecimals(2)
        self.c_costo.setSpecialValueText("—")
        self.c_retiro = QSpinBox()
        self.c_retiro.setRange(0, 365)
        self.c_retiro.setSpecialValueText("—")
        self.c_proxima = campo_fecha()
        self.c_proxima.setSpecialValueText("—")
        self.c_proxima.setDate(QDate.currentDate().addDays(365))
        self.c_notas = QTextEdit()
        self.c_notas.setFixedHeight(44)
        self.add("fecha", "Fecha:", self.c_fecha)
        self.add("tipo", "Tipo de evento:", self.c_tipo)
        self.add("concepto", "Concepto (vacuna/producto/enfermedad):", self.c_concepto)
        self.add("producto", "Producto / marca:", self.c_producto)
        self.add("dosis", "Dosis:", self.c_dosis)
        self.add("via", "Vía de aplicación:", self.c_via)
        self.add("lote_producto", "Lote del producto:", self.c_lote_producto)
        self.add("veterinario", "Veterinario / responsable:", self.c_veterinario)
        self.add("costo", "Costo:", self.c_costo)
        self.add("dias_retiro", "Días de retiro:", self.c_retiro)
        self.add("fecha_proxima", "Próxima aplicación (recordatorio):", self.c_proxima)
        self.add("notas", "Notas:", self.c_notas)

    def validar(self):
        if not self.animales_lote and not self.c_animal.id_actual():
            raise ValueError("Seleccione el animal.")
        if not self.valor("concepto"):
            raise ValueError("Escriba el concepto (vacuna, producto o enfermedad).")

    def datos(self) -> dict:
        proxima = valor_fecha(self.c_proxima)
        hoy_q = QDate.currentDate()
        if self.campos["fecha_proxima"].date() == hoy_q.addDays(365):
            proxima = None
        return dict(
            animal_id=None if self.animales_lote else self.c_animal.id_actual(),
            fecha=valor_fecha(self.c_fecha), tipo=self.c_tipo.currentData(),
            concepto=self.valor("concepto"),
            producto=self.valor("producto") or None, dosis=self.valor("dosis") or None,
            via=self.c_via.currentData(), lote_producto=self.valor("lote_producto") or None,
            veterinario=self.valor("veterinario") or None,
            costo=self.c_costo.value() or None,
            dias_retiro=self.c_retiro.value() or None,
            fecha_proxima=proxima,
            notas=self.valor("notas") or None)


# ---------------------------------------------------------------------------
# Movimientos
# ---------------------------------------------------------------------------

class DialogoMovimiento(DialogoForm):
    def __init__(self, tipo="Venta", animal_id=None, padre=None):
        self.tipo = tipo
        titulo = {"Venta": "Registrar venta", "Compra": "Registrar compra",
                  "Traslado": "Trasladar animal", "Muerte": "Registrar muerte",
                  "Robo/Pérdida": "Registrar robo o pérdida"}.get(tipo, tipo)
        super().__init__(titulo, padre)
        d = bd()
        self.c_animal = SelectorAnimal()
        if tipo == "Compra":
            # la compra da de alta el animal nuevo
            self.c_animal.setEnabled(False)
            self.lbl_nuevo = QLabel("La compra dará de alta un animal nuevo con los datos de abajo.")
            self.lbl_nuevo.setStyleSheet(f"color: {tema.VERDE_OSCURO};")
            self.form.addRow(self.lbl_nuevo)
        else:
            self.c_animal.cargar(estado="Activo")
            if animal_id:
                self.c_animal.fijar(animal_id)
            self.add("animal_id", "Animal:", self.c_animal)
        self.c_fecha = campo_fecha()
        self.add("fecha", "Fecha:", self.c_fecha)
        self.c_contraparte = QLineEdit()
        if tipo in ("Venta", "Compra"):
            self.c_concepto_precio = QDoubleSpinBox()
            self.c_concepto_precio.setRange(0, 99_999_999)
            self.c_concepto_precio.setDecimals(2)
            self.add("contraparte", "Comprador" if tipo == "Venta" else "Vendedor:",
                     self.c_contraparte)
            self.add("precio", "Precio:", self.c_concepto_precio)
            self.c_peso = QDoubleSpinBox()
            self.c_peso.setRange(0, 3000)
            self.c_peso.setDecimals(1)
            self.c_peso.setSpecialValueText("—")
            if tipo == "Venta":
                self.add("peso", "Peso de venta (kg):", self.c_peso)
        elif tipo == "Traslado":
            self.c_potrero = QComboBox()
            self.c_potrero.addItem("— Sin potrero —", None)
            for p in repos.potreros(d):
                self.c_potrero.addItem(p["nombre"], p["id"])
            self.c_lote = QComboBox()
            self.c_lote.addItem("— Sin lote —", None)
            for l in repos.lotes(d):
                self.c_lote.addItem(l["nombre"], l["id"])
            self.add("potrero_destino_id", "Potrero destino:", self.c_potrero)
            self.add("lote_destino_id", "Lote destino:", self.c_lote)
        self.c_motivo = QLineEdit()
        self.add("motivo", "Motivo / notas:", self.c_motivo)

    def datos(self) -> dict:
        salida = dict(tipo=self.tipo, fecha=valor_fecha(self.c_fecha),
                      motivo=self.valor("motivo") or None)
        if self.tipo == "Compra":
            salida["nuevo_animal"] = True
        else:
            salida["animal_id"] = self.c_animal.id_actual()
        if self.tipo in ("Venta", "Compra"):
            salida["contraparte"] = self.valor("contraparte") or None
            salida["precio"] = self.c_concepto_precio.value() or None
            if self.tipo == "Venta":
                salida["peso_venta"] = self.c_peso.value() or None
        if self.tipo == "Traslado":
            salida["potrero_destino_id"] = self.c_potrero.currentData()
            salida["lote_destino_id"] = self.c_lote.currentData()
        return salida


class DialogoCompra(DialogoForm):
    """Compra: alta del animal + movimiento de compra."""

    def __init__(self, padre=None):
        super().__init__("Registrar compra de animal", padre)
        d = bd()
        self.c_especie = QComboBox()
        for e in repos.especies(d):
            self.c_especie.addItem(e["nombre"], e["id"])
        self.c_arete = QLineEdit()
        self.c_nombre = QLineEdit()
        self.c_sexo = QComboBox()
        self.c_sexo.addItem("Hembra", "H"); self.c_sexo.addItem("Macho", "M")
        self.c_raza = QLineEdit()
        self.c_nac = campo_fecha()
        self.c_nac.setSpecialValueText("—")
        self.c_nac.setDate(QDate.currentDate().addDays(-365))
        self.c_procedencia = QLineEdit()
        self.c_precio = QDoubleSpinBox()
        self.c_precio.setRange(0, 99_999_999)
        self.c_precio.setDecimals(2)
        self.c_potrero = QComboBox()
        self.c_potrero.addItem("— Sin potrero —", None)
        for p in repos.potreros(d):
            self.c_potrero.addItem(p["nombre"], p["id"])
        self.c_lote = QComboBox()
        self.c_lote.addItem("— Sin lote —", None)
        for l in repos.lotes(d):
            self.c_lote.addItem(l["nombre"], l["id"])
        self.c_fecha = campo_fecha()
        self.add("arete", "Arete:", self.c_arete)
        self.add("nombre", "Nombre:", self.c_nombre)
        self.add("especie_id", "Especie:", self.c_especie)
        self.add("sexo", "Sexo:", self.c_sexo)
        self.add("raza", "Raza:", self.c_raza)
        self.add("fecha_nacimiento", "Fecha de nacimiento:", self.c_nac)
        self.add("procedencia", "Vendedor / procedencia:", self.c_procedencia)
        self.add("precio", "Precio de compra:", self.c_precio)
        self.add("fecha", "Fecha de la compra:", self.c_fecha)
        self.add("potrero_id", "Potrero:", self.c_potrero)
        self.add("lote_id", "Lote:", self.c_lote)

    def validar(self):
        if not self.valor("arete") and not self.valor("nombre"):
            raise ValueError("Escriba el arete o el nombre del animal comprado.")

    def datos(self) -> dict:
        nac = valor_fecha(self.c_nac)
        return dict(
            arete=self.valor("arete") or None, nombre=self.valor("nombre") or None,
            especie_id=self.c_especie.currentData(), sexo=self.c_sexo.currentData(),
            raza=self.valor("raza") or None,
            fecha_nacimiento=nac if self.campos["fecha_nacimiento"].date() != QDate.currentDate() else nac,
            origen="Comprado",
            procedencia=self.valor("procedencia") or None,
            precio_compra=self.c_precio.value() or None,
            potrero_id=self.c_potrero.currentData(), lote_id=self.c_lote.currentData(),
            fecha_registro=valor_fecha(self.c_fecha),
        )


# ---------------------------------------------------------------------------
# Multimedia, potreros y lotes
# ---------------------------------------------------------------------------

class DialogoMultimedia(DialogoForm):
    def __init__(self, animal_id: int, padre=None):
        super().__init__("Agregar fotografía o documento", padre)
        self.animal_id = animal_id
        self.ruta = ""
        self.c_btn = QPushButton("Seleccionar archivo…")
        self.c_btn.clicked.connect(self._elegir)
        self.lbl_archivo = QLabel("—")
        self.lbl_archivo.setStyleSheet(f"color: {tema.MUTED};")
        fila = QHBoxLayout()
        fila.addWidget(self.c_btn)
        fila.addWidget(self.lbl_archivo, 1)
        w = QWidget(); w.setLayout(fila)
        self.c_tipo = QComboBox()
        for t in repos.TIPOS_MEDIA:
            self.c_tipo.addItem(t, t)
        self.c_desc = QLineEdit()
        self.c_fecha = campo_fecha()
        self.add("archivo", "Archivo:", w)
        self.add("tipo", "Tipo:", self.c_tipo)
        self.add("descripcion", "Descripción:", self.c_desc)
        self.add("fecha", "Fecha:", self.c_fecha)

    def _elegir(self):
        ruta, _ = QFileDialog.getOpenFileName(
            self, "Seleccionar archivo", "",
            "Imágenes y documentos (*.jpg *.jpeg *.png *.bmp *.gif *.webp *.pdf *.doc *.docx *.xls *.xlsx *.txt);;Todos los archivos (*)")
        if ruta:
            self.ruta = ruta
            self.lbl_archivo.setText(ruta)

    def validar(self):
        if not self.ruta:
            raise ValueError("Seleccione un archivo.")

    def datos(self) -> dict:
        return dict(ruta=self.ruta, tipo=self.c_tipo.currentData(),
                    descripcion=self.valor("descripcion") or None,
                    fecha=valor_fecha(self.c_fecha))


class DialogoPotrero(DialogoForm):
    def __init__(self, potrero=None, padre=None):
        self.potrero = potrero
        super().__init__("Editar potrero" if potrero else "Nuevo potrero", padre)
        self.c_nombre = QLineEdit()
        self.c_superficie = QDoubleSpinBox()
        self.c_superficie.setRange(0, 1_000_000)
        self.c_superficie.setDecimals(2)
        self.c_superficie.setSuffix(" ha")
        self.c_superficie.setSpecialValueText("—")
        self.c_tipo = QComboBox()
        for t in ("Potrero de pastoreo", "Corral", "Estabulación", "Aprovechamiento", "Otro"):
            self.c_tipo.addItem(t, t)
        self.c_notas = QLineEdit()
        self.add("nombre", "Nombre:", self.c_nombre)
        self.add("superficie_ha", "Superficie:", self.c_superficie)
        self.add("tipo", "Tipo:", self.c_tipo)
        self.add("notas", "Notas:", self.c_notas)
        if potrero:
            self.c_nombre.setText(potrero["nombre"])
            self.c_superficie.setValue(potrero["superficie_ha"] or 0)
            i = self.c_tipo.findText(potrero["tipo"] or "")
            if i >= 0:
                self.c_tipo.setCurrentIndex(i)
            self.c_notas.setText(potrero["notas"] or "")

    def validar(self):
        if not self.valor("nombre"):
            raise ValueError("Escriba el nombre del potrero.")

    def datos(self) -> dict:
        return dict(nombre=self.valor("nombre"),
                    superficie_ha=self.c_superficie.value() or None,
                    tipo=self.c_tipo.currentText(), notas=self.valor("notas") or None)


class DialogoLote(DialogoForm):
    def __init__(self, lote=None, padre=None):
        self.lote = lote
        super().__init__("Editar lote" if lote else "Nuevo lote", padre)
        self.c_nombre = QLineEdit()
        self.c_desc = QLineEdit()
        self.add("nombre", "Nombre:", self.c_nombre)
        self.add("descripcion", "Descripción:", self.c_desc)
        if lote:
            self.c_nombre.setText(lote["nombre"])
            self.c_desc.setText(lote["descripcion"] or "")

    def validar(self):
        if not self.valor("nombre"):
            raise ValueError("Escriba el nombre del lote.")

    def datos(self) -> dict:
        return dict(nombre=self.valor("nombre"), descripcion=self.valor("descripcion") or None)


class DialogoTrasladarLote(DialogoForm):
    """Traslado de varios animales (selección previa en la tabla de animales)."""

    def __init__(self, ids_animales: List[int], padre=None):
        super().__init__(f"Trasladar {len(ids_animales)} animales", padre)
        self.ids = ids_animales
        d = bd()
        self.c_fecha = campo_fecha()
        self.c_potrero = QComboBox()
        self.c_potrero.addItem("— Sin cambio —", None)
        for p in repos.potreros(d):
            self.c_potrero.addItem(p["nombre"], p["id"])
        self.c_lote = QComboBox()
        self.c_lote.addItem("— Sin cambio —", None)
        for l in repos.lotes(d):
            self.c_lote.addItem(l["nombre"], l["id"])
        self.c_motivo = QLineEdit()
        self.add("fecha", "Fecha del traslado:", self.c_fecha)
        self.add("potrero_destino_id", "Potrero destino:", self.c_potrero)
        self.add("lote_destino_id", "Lote destino:", self.c_lote)
        self.add("motivo", "Motivo:", self.c_motivo)

    def validar(self):
        if self.c_potrero.currentData() is None and self.c_lote.currentData() is None:
            raise ValueError("Seleccione potrero o lote de destino.")

    def datos(self) -> dict:
        return dict(fecha=valor_fecha(self.c_fecha),
                    potrero_destino_id=self.c_potrero.currentData(),
                    lote_destino_id=self.c_lote.currentData(),
                    notas=self.valor("motivo") or None)


# ---------------------------------------------------------------------------
# Evaluador de cruzamientos (consanguinidad)
# ---------------------------------------------------------------------------

class DialogoCruzamiento(DialogoForm):
    """Evalúa un cruzamiento propuesto: consanguinidad esperada y advertencias."""

    def __init__(self, semental_id=None, hembra_id=None, padre=None):
        super().__init__("Evaluar cruzamiento (consanguinidad)", padre)
        self.setMinimumWidth(620)
        self.c_semental = SelectorAnimal()
        self.c_semental.cargar(sexo="M")
        self.c_hembra = SelectorAnimal()
        self.c_hembra.cargar(sexo="H")
        if semental_id:
            self.c_semental.fijar(semental_id)
        if hembra_id:
            self.c_hembra.fijar(hembra_id)
        self.lbl_resultado = QLabel("Seleccione semental y hembra.")
        self.lbl_resultado.setWordWrap(True)
        self.lbl_resultado.setStyleSheet("font-size: 11pt;")
        self.add("semental_id", "Semental:", self.c_semental)
        self.add("hembra_id", "Hembra:", self.c_hembra)
        self.form.addRow(QLabel("Resultado:"))
        self.form.addRow(self.lbl_resultado)
        self.c_semental.currentIndexChanged.connect(self._evaluar)
        self.c_hembra.currentIndexChanged.connect(self._evaluar)
        if semental_id and hembra_id:
            self._evaluar()

    def _evaluar(self):
        s, h = self.c_semental.id_actual(), self.c_hembra.id_actual()
        if not s or not h:
            return
        r = genealogia.evaluar_cruzamiento(s, h)
        color = {"sin_riesgo": tema.VERDE_OSCURO, "bajo": tema.AMBAR,
                 "alto": tema.ROJO}[r["nivel"]]
        comunes = ""
        if r["comunes"]:
            filas = []
            for c in r["comunes"][:8]:
                filas.append(f"• {c['arete'] or 'ID ' + str(c['id'])} "
                             f"{c['nombre'] or ''} (gen. {c['gen_a']} / gen. {c['gen_b']})")
            comunes = "<br>Ancestros comunes:<br>" + "<br>".join(filas)
        self.lbl_resultado.setStyleSheet(f"color: {color}; font-size: 11pt; font-weight: 600;")
        self.lbl_resultado.setText(
            f"<b>Consanguinidad esperada de la progenie: {r['porcentaje']:.2f}%</b><br>"
            f"{r['mensaje']}{comunes}")
