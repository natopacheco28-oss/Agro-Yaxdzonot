"""Widgets reutilizables: tablas modelo/vista, KPIs, línea de tiempo,
árbol genealógico interactivo, calendario mensual y gráfica de pesos.
"""
from __future__ import annotations

from datetime import date
from typing import List, Optional

from PySide6.QtCore import (QAbstractTableModel, QModelIndex, QRectF, QSize, Qt,
                            Signal, QSortFilterProxyModel)
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (QComboBox, QFrame, QGraphicsLineItem, QGraphicsObject,
                               QGraphicsScene, QGraphicsView, QHBoxLayout, QHeaderView,
                               QLabel, QListWidget, QListWidgetItem, QSizePolicy,
                               QTableView, QVBoxLayout, QWidget)

from agroyaxdzonot.core import genealogia, repos
from agroyaxdzonot.ui import iconos, tema

ROJO = tema.ROJO
AMBAR = tema.AMBAR
VERDE = tema.VERDE
VERDE_OSCURO = tema.VERDE_OSCURO
AZUL = tema.AZUL
ROSA = tema.ROSA
MUTED = tema.MUTED


# ===========================================================================
# Tabla modelo/vista
# ===========================================================================

class ModeloTabla(QAbstractTableModel):
    def __init__(self, columnas: List[dict], filas: Optional[List[dict]] = None):
        super().__init__()
        self.columnas = columnas  # {clave, titulo, ancho, fmt, alinear}
        self.filas = filas or []

    def rowCount(self, parent=QModelIndex()):
        return len(self.filas)

    def columnCount(self, parent=QModelIndex()):
        return len(self.columnas)

    def _mostrar(self, fila: dict, col: dict):
        v = fila.get(col["clave"])
        fmt = col.get("fmt", "texto")
        if v is None or v == "":
            return "—"
        if fmt == "fecha":
            return repos.fTexto(v)
        if fmt == "numero":
            return f"{v:,.0f}" if isinstance(v, (int, float)) else str(v)
        if fmt == "decimal":
            return f"{v:,.2f}" if isinstance(v, (int, float)) else str(v)
        if fmt == "si_no":
            return "Sí" if v else "No"
        return str(v)

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid():
            return None
        fila = self.filas[index.row()]
        col = self.columnas[index.column()]
        if role == Qt.DisplayRole:
            return self._mostrar(fila, col)
        if role == Qt.TextAlignmentRole:
            if col.get("alinear") == "der":
                return int(Qt.AlignRight | Qt.AlignVCenter)
            if col.get("alinear") == "cen":
                return int(Qt.AlignCenter)
            return int(Qt.AlignLeft | Qt.AlignVCenter)
        if role == Qt.UserRole:
            return fila.get(col["clave"])
        return None

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if role == Qt.DisplayRole and orientation == Qt.Horizontal:
            return self.columnas[section]["titulo"]
        return None

    def set_filas(self, filas: List[dict]):
        self.beginResetModel()
        self.filas = filas
        self.endResetModel()


class TablaBase(QTableView):
    """Tabla moderna con ordenamiento por columna y selección por filas."""

    def __init__(self, columnas: List[dict], padre=None):
        super().__init__(padre)
        self.modelo = ModeloTabla(columnas)
        self.proxy = _Proxy()
        self.proxy.setSourceModel(self.modelo)
        self.setModel(self.proxy)
        self.setSortingEnabled(True)
        self.setSelectionBehavior(QTableView.SelectRows)
        self.setSelectionMode(QTableView.SingleSelection)
        self.setEditTriggers(QTableView.NoEditTriggers)
        self.setAlternatingRowColors(True)
        self.setWordWrap(False)
        self.verticalHeader().setVisible(False)
        self.verticalHeader().setDefaultSectionSize(30)
        h = self.horizontalHeader()
        h.setStretchLastSection(True)
        h.setSectionResizeMode(QHeaderView.Interactive)
        for i, c in enumerate(columnas):
            if c.get("ancho"):
                self.setColumnWidth(i, c["ancho"])

    def set_datos(self, filas: List[dict]):
        self.modelo.set_filas(filas)

    def fila_actual(self) -> Optional[dict]:
        idx = self.currentIndex()
        if not idx.isValid():
            return None
        return self.modelo.filas[self.proxy.mapToSource(idx).row()]

    def seleccionadas(self) -> List[dict]:
        sel = []
        for idx in self.selectionModel().selectedRows():
            sel.append(self.modelo.filas[self.proxy.mapToSource(idx).row()])
        return sel


class _Proxy(QSortFilterProxyModel):
    pass


# ===========================================================================
# Tarjeta KPI
# ===========================================================================

class TarjetaKPI(QFrame):
    def __init__(self, titulo: str, color: str = tema.VERDE_OSCURO):
        super().__init__()
        self.setObjectName("tarjetaKpi")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 12, 16, 12)
        self.lbl_titulo = QLabel(titulo)
        self.lbl_titulo.setObjectName("kpiTitulo")
        self.lbl_valor = QLabel("0")
        self.lbl_valor.setObjectName("kpiValor")
        self.lbl_valor.setStyleSheet(f"color: {color};")
        lay.addWidget(self.lbl_titulo)
        lay.addWidget(self.lbl_valor)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    def set_valor(self, valor: str):
        self.lbl_valor.setText(str(valor))


# ===========================================================================
# Línea de tiempo
# ===========================================================================

COLORES_EVENTO = {
    "Nacimiento": VERDE, "Registro": MUTED, "Monta": ROSA, "Diagnóstico": AMBAR,
    "Parto": "#6A1B9A", "Peso": AZUL, "Sanidad": ROJO, "Movimiento": "#546E7A",
}


class LineaTiempo(QListWidget):
    def __init__(self, padre=None):
        super().__init__(padre)
        self.setObjectName("tiempo")
        self.setWordWrap(True)

    def cargar(self, eventos: List[dict]):
        self.clear()
        for e in eventos:
            color = COLORES_EVENTO.get(e["tipo"], MUTED)
            item = QListWidgetItem()
            item.setIcon(iconos.pixmap("info", color, 12))
            texto = f"{repos.fTexto(e['fecha'])} · {e['titulo']}"
            if e.get("detalle"):
                texto += f"\n{e['detalle']}"
            item.setText(texto)
            item.setForeground(QBrush(QColor("#1D2723")))
            item.setData(Qt.UserRole, e)
            self.addItem(item)


# ===========================================================================
# Árbol genealógico interactivo (QGraphicsView)
# ===========================================================================

NODO_W, NODO_H, GAPX, GAPY = 148, 52, 44, 12


class NodoAnimal(QGraphicsObject):
    clicDoble = Signal(int)

    def __init__(self, animal: dict, es_raiz=False, placeholder=False):
        super().__init__()
        self.animal = animal
        self.es_raiz = es_raiz
        self.placeholder = placeholder

    def boundingRect(self):
        return QRectF(0, 0, NODO_W, NODO_H)

    def paint(self, p: QPainter, option, widget=None):
        p.setRenderHint(QPainter.Antialiasing)
        if self.placeholder:
            p.setPen(QPen(QColor("#B9C4B9"), 1, Qt.DashLine))
            p.setBrush(QColor("#F6F8F6"))
            p.drawRoundedRect(QRectF(0, 0, NODO_W, NODO_H), 8, 8)
            p.setPen(QPen(QColor("#9AA79A")))
            p.setFont(QFont("Segoe UI", 8))
            p.drawText(QRectF(0, 0, NODO_W, NODO_H), Qt.AlignCenter, "Sin registro")
            return
        a = self.animal
        if a["sexo"] == "H":
            relleno, borde = "#FCE9EF", ROSA
        else:
            relleno, borde = "#E7F0FB", AZUL
        if self.es_raiz:
            borde, grosor = VERDE, 3.0
        else:
            grosor = 1.6
        p.setPen(QPen(QColor(borde), grosor))
        p.setBrush(QColor(relleno))
        p.drawRoundedRect(QRectF(0, 0, NODO_W, NODO_H), 8, 8)
        p.setPen(QPen(QColor("#1D2723")))
        nombre = a["nombre"] or a["arete"] or f"ID {a['id']}"
        arete = a["arete"] or f"ID {a['id']}"
        f1 = QFont("Segoe UI", 9, QFont.Bold)
        f2 = QFont("Segoe UI", 8)
        p.setFont(f2)
        p.drawText(QRectF(8, 6, NODO_W - 16, 14), Qt.AlignLeft, f"{arete}")
        p.setFont(f1)
        p.drawText(QRectF(8, 18, NODO_W - 16, 16), Qt.AlignLeft,
                   nombre if len(nombre) <= 16 else nombre[:15] + "…")
        p.setPen(QPen(QColor(MUTED)))
        p.setFont(QFont("Segoe UI", 7.5))
        extra = f"{a.get('raza') or ''} {'· ' + a['estado'] if a.get('estado') and a['estado'] != 'Activo' else ''}".strip()
        p.drawText(QRectF(8, 33, NODO_W - 16, 14), Qt.AlignLeft, extra or " ")

    def mouseDoubleClickEvent(self, event):
        if not self.placeholder:
            self.clicDoble.emit(self.animal["id"])
        super().mouseDoubleClickEvent(event)


class ArbolGenealogico(QGraphicsView):
    """Árbol de ancestros o de descendientes, navegable con profundidad ilimitada:
    doble clic en cualquier nodo lo vuelve raíz para seguir explorando."""

    nodoDobleClic = Signal(int)

    def __init__(self, padre=None):
        super().__init__(padre)
        self.setScene(QGraphicsScene(self))
        self.setRenderHint(QPainter.Antialiasing)
        self.setDragMode(QGraphicsView.ScrollHandDrag)
        self.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.setBackgroundBrush(QColor("#FFFFFF"))
        self._escena_vacia("Doble clic en un animal para explorar su genealogía")

    def _escena_vacia(self, mensaje: str):
        self.scene().clear()
        self.scene().addText(mensaje, QFont("Segoe UI", 10))
        self.scene().setSceneRect(self.scene().itemsBoundingRect())

    def resizeEvent(self, event):  # reencuadra al cambiar de tamaño (pestañas, ventana)
        super().resizeEvent(event)
        if self.scene() is not None and self.scene().items():
            self.fitInView(self.sceneRect(), Qt.KeepAspectRatio)

    def mostrar_ancestros(self, animal_id: int, profundidad: int = 4):
        arbol = genealogia.arbol_ancestros(animal_id, profundidad)
        if arbol is None:
            self._escena_vacia("Animal no encontrado")
            return
        self._dibujar(arbol, modo="ancestros")

    def mostrar_descendientes(self, animal_id: int, profundidad: int = 4):
        raiz = repos.obtener_animal(animal_id)
        if raiz is None:
            self._escena_vacia("Animal no encontrado")
            return
        arbol = self._anidar_descendientes(animal_id, profundidad)
        self._dibujar(arbol, modo="descendientes")

    def _anidar_descendientes(self, animal_id: int, profundidad: int) -> dict:
        from agroyaxdzonot.db import bd
        d = bd()

        def construir(aid, gen):
            a = repos.obtener_animal(aid, d)
            nodo = dict(animal=a, gen=gen, hijos=[])
            if gen < profundidad and a is not None:
                filas = d.todos(
                    "SELECT id FROM animales WHERE madre_id=? OR padre_id=? "
                    "ORDER BY fecha_nacimiento, id", (aid, aid))
                for h in filas:
                    nodo["hijos"].append(construir(h["id"], gen + 1))
            return nodo

        return construir(animal_id, 0)

    def _dibujar(self, raiz: dict, modo: str):
        self.scene().clear()
        self._ycursor = 0.0
        self._posicionar(raiz, 0)
        # extensión real del árbol (todas las generaciones dibujadas)
        ext = {"x": 0.0, "y": 0.0}

        def medir(nodo):
            ext["x"] = max(ext["x"], nodo["_x"] + NODO_W)
            ext["y"] = max(ext["y"], nodo["_y"] + NODO_H)
            for h in self._hijos(nodo):
                medir(h)

        medir(raiz)
        rect = QRectF(-20, -20, ext["x"] + 60, max(ext["y"] + 40, 160))
        self._agregar(raiz, modo)
        self.scene().setSceneRect(rect)
        self.setSceneRect(rect)
        self.fitInView(rect, Qt.KeepAspectRatio)

    # ---- posicionamiento recursivo ----
    def _posicionar(self, nodo, col):
        nodo["_prof"] = col
        hijos = self._hijos(nodo)
        if not hijos:
            y = self._ycursor
            self._ycursor += NODO_H + GAPY
            nodo["_x"], nodo["_y"] = col * (NODO_W + GAPX), y
            return NODO_H + GAPY
        total = 0.0
        for h in hijos:
            total += self._posicionar(h, col + 1)
        ys = [h["_y"] for h in hijos]
        nodo["_x"], nodo["_y"] = col * (NODO_W + GAPX), sum(ys) / len(ys)
        return total

    def _hijos(self, nodo):
        if "madre" in nodo:  # modo ancestros (binario)
            return [nodo[k] for k in ("madre", "padre") if nodo.get(k)]
        return nodo.get("hijos", [])

    def _agregar(self, nodo, modo, padre=None):
        animal = nodo["animal"]
        es_raiz = nodo["_prof"] == 0
        item = NodoAnimal(animal, es_raiz=es_raiz)
        item.setPos(nodo["_x"], nodo["_y"])
        item.clicDoble.connect(self.nodoDobleClic.emit)
        self.scene().addItem(item)
        if padre is not None:
            x1 = padre["_x"] + NODO_W
            y1 = padre["_y"] + NODO_H / 2
            x2 = nodo["_x"]
            y2 = nodo["_y"] + NODO_H / 2
            xm = (x1 + x2) / 2
            self.scene().addLine(x1, y1, xm, y1, QPen(QColor("#9AA79A"), 1.2))
            self.scene().addLine(xm, y1, xm, y2, QPen(QColor("#9AA79A"), 1.2))
            self.scene().addLine(xm, y2, x2, y2, QPen(QColor("#9AA79A"), 1.2))
        for h in self._hijos(nodo):
            self._agregar(h, modo, nodo)


# ===========================================================================
# Calendario mensual
# ===========================================================================

DIAS_SEMANA = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]


class CalendarioMensual(QWidget):
    diaClic = Signal(object)  # datetime.date

    def __init__(self, padre=None):
        super().__init__(padre)
        self.setMinimumHeight(340)
        self.anio = date.today().year
        self.mes = date.today().month
        self.eventos = {}          # date -> [(texto, color)]
        self.dia_sel = date.today()
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def set_mes(self, anio, mes):
        self.anio, self.mes = anio, mes
        self.update()

    def set_eventos(self, eventos):
        self.eventos = eventos
        self.update()

    def _celdas(self):
        primer = date(self.anio, self.mes, 1)
        desplaz = primer.weekday()  # lunes=0
        inicio = primer - __import__("datetime").timedelta(days=desplaz)
        return [inicio + __import__("datetime").timedelta(days=i) for i in range(42)]

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        alto_enc = 26
        cw = w / 7
        ch = (h - alto_enc) / 6
        p.setFont(QFont("Segoe UI", 9, QFont.Bold))
        for i, nombre in enumerate(DIAS_SEMANA):
            p.setPen(QPen(QColor(MUTED)))
            p.drawText(QRectF(i * cw, 2, cw, alto_enc - 6), Qt.AlignCenter, nombre)
        for idx, dia in enumerate(self._celdas()):
            col, fila = idx % 7, idx // 7
            x, y = col * cw, alto_enc + fila * ch
            rect = QRectF(x + 1.5, y + 1.5, cw - 3, ch - 3)
            en_mes = dia.month == self.mes
            if dia == self.dia_sel:
                p.setPen(QPen(QColor(VERDE), 2))
                p.setBrush(QColor("#EAF5EB"))
            else:
                p.setPen(QPen(QColor(tema.BORDE), 1))
                p.setBrush(QColor("#FFFFFF" if en_mes else "#F6F8F6"))
            p.drawRoundedRect(rect, 6, 6)
            p.setPen(QPen(QColor(VERDE_OSCURO if dia == date.today()
                                else "#1D2723" if en_mes else "#A9B3AA")))
            p.setFont(QFont("Segoe UI", 9, QFont.Bold if dia == date.today() else QFont.Normal))
            p.drawText(QRectF(x + 6, y + 4, cw - 12, 16), Qt.AlignLeft, str(dia.day))
            evs = self.eventos.get(dia, [])[:3]
            p.setFont(QFont("Segoe UI", 7.2))
            for j, (texto, color) in enumerate(evs):
                yy = y + 22 + j * 13
                if yy > y + ch - 12:
                    break
                p.setBrush(QColor(color))
                p.setPen(Qt.NoPen)
                p.drawEllipse(QRectF(x + 6, yy + 3, 6, 6))
                p.setPen(QPen(QColor("#3A4640")))
                p.drawText(QRectF(x + 15, yy - 1, cw - 20, 13), Qt.AlignLeft,
                           texto if len(texto) <= 14 else texto[:13] + "…")
        p.end()

    def mousePressEvent(self, event):
        w, h = self.width(), self.height()
        alto_enc = 26
        cw = w / 7
        ch = (h - alto_enc) / 6
        col = int(event.position().x() // cw)
        fila = int((event.position().y() - alto_enc) // ch)
        if 0 <= col < 7 and 0 <= fila < 6:
            idx = fila * 7 + col
            celdas = self._celdas()
            if idx < len(celdas):
                self.dia_sel = celdas[idx]
                self.update()
                self.diaClic.emit(self.dia_sel)
        super().mousePressEvent(event)


# ===========================================================================
# Gráfica simple de pesos
# ===========================================================================

class GraficoPesos(QWidget):
    def __init__(self, padre=None):
        super().__init__(padre)
        self.puntos = []  # [(fecha_str, peso)]
        self.setMinimumHeight(160)

    def set_datos(self, puntos):
        self.puntos = puntos
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        margen = 34
        p.setPen(QPen(QColor(tema.BORDE)))
        p.drawLine(int(margen), int(h - margen), int(w - 8), int(h - margen))
        p.drawLine(int(margen), 8, int(margen), int(h - margen))
        if len(self.puntos) == 0:
            p.setPen(QPen(QColor(MUTED)))
            p.setFont(QFont("Segoe UI", 9))
            p.drawText(self.rect(), Qt.AlignCenter, "Sin pesajes registrados")
            p.end()
            return
        valores = [v for _, v in self.puntos]
        vmin, vmax = min(valores), max(valores)
        rango = max(vmax - vmin, 5)
        n = len(self.puntos)
        def px(i):
            if n == 1:
                return (margen + w - 8 - margen) / 2
            return margen + (w - margen - 12) * i / (n - 1)
        def py(v):
            return h - margen - (h - margen - 14) * (v - vmin) / rango
        plum = QPen(QColor(VERDE), 2)
        for i in range(1, n):
            p.setPen(plum)
            p.drawLine(int(px(i - 1)), int(py(valores[i - 1])), int(px(i)), int(py(valores[i])))
        p.setPen(QPen(QColor(VERDE_OSCURO)))
        for i, (f, v) in enumerate(self.puntos):
            p.setBrush(QColor("#FFFFFF"))
            p.drawEllipse(QRectF(px(i) - 3.5, py(v) - 3.5, 7, 7))
        p.setPen(QPen(QColor(MUTED)))
        p.setFont(QFont("Segoe UI", 7.5))
        if n >= 2:
            p.drawText(QRectF(2, 8, margen - 4, 12), Qt.AlignRight, f"{vmax:.0f}")
            p.drawText(QRectF(2, h - margen - 10, margen - 4, 12), Qt.AlignRight, f"{vmin:.0f}")
        p.drawText(QRectF(0, h - margen + 2, w, 14), Qt.AlignCenter,
                   f"{repos.fTexto(self.puntos[0][0])} — {repos.fTexto(self.puntos[-1][0])} · "
                   f"último: {valores[-1]:.0f} kg")
        p.end()


# ===========================================================================
# Widget central con marca de agua
# ===========================================================================

class MarcoConMarcaAgua(QWidget):
    """Widget central de la ventana principal: pinta el fondo y, por debajo
    del contenido, el logo de marca de agua centrado con opacidad ~10 %.

    El watermark NO aparece en reportes ni PDF: estos se generan con
    QTextDocument/QPdfWriter y no pasan por este widget.
    """

    def __init__(self, padre=None):
        super().__init__(padre)
        self.setObjectName("contenido")
        self._renderer = None
        ruta = None
        try:
            from agroyaxdzonot import config
            ruta = config.branding_dir() / "logo_marca_agua.svg"
        except Exception:
            ruta = None
        if ruta is not None and ruta.exists():
            self._renderer = QSvgRenderer(str(ruta))
        self._dpr = 1.0

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(tema.FONDO))
        if self._renderer is not None and self.width() > 200 and self.height() > 200:
            ancho = self.width() * 0.45
            vbr = self._renderer.defaultSize()  # 480x480
            alto = ancho * (vbr.height() / max(vbr.width(), 1))
            x = (self.width() - ancho) / 2
            y = (self.height() - alto) / 2
            p.setOpacity(0.10)
            self._renderer.render(p, QRectF(x, y, ancho, alto))
            p.setOpacity(1.0)
        p.end()


# ===========================================================================
# Selectores auxiliares
# ===========================================================================

class SelectorAnimal(QComboBox):
    _UNSPECIFIED = object()

    def __init__(self, padre=None, con_todos=False, texto_todos="— Todos —",
                 estado="Activo"):
        super().__init__(padre)
        self.con_todos = con_todos
        self.texto_todos = texto_todos
        self.estado_defecto = estado

    def cargar(self, sexo=None, especie_id=None, estado=_UNSPECIFIED, incluir=None):
        self.clear()
        if self.con_todos:
            self.addItem(self.texto_todos, None)
        if estado is self._UNSPECIFIED:
            estado = self.estado_defecto
        filtros = dict(sexo=sexo, especie_id=especie_id)
        if estado:
            filtros["estado"] = estado
        if incluir:
            filtros["ids"] = incluir
        for a in repos.animales(filtros):
            etiqueta = a["arete"] or f"ID {a['id']}"
            if a["nombre"]:
                etiqueta += f" — {a['nombre']}"
            self.addItem(etiqueta, a["id"])

    def id_actual(self):
        return self.currentData()

    def fijar(self, animal_id):
        if animal_id is None:
            if self.con_todos:
                self.setCurrentIndex(0)
            return
        for i in range(self.count()):
            if self.itemData(i) == animal_id:
                self.setCurrentIndex(i)
                return
