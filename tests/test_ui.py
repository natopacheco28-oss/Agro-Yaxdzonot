"""Humo de la interfaz con Qt offscreen: la app arranca, navega y captura."""
import pytest

try:
    import PySide6.QtWidgets  # noqa: F401  (verifica que Qt pueda cargar)
except ImportError:
    pytest.skip("PySide6/Qt no disponible en este entorno (sin libGL): "
                "pruebas de interfaz omitidas. En Windows funcionan.",
                allow_module_level=True)

from agroyaxdzonot.core import repos  # noqa: E402
from agroyaxdzonot.ui.ventana import SECCIONES  # noqa: E402


@pytest.fixture()
def ventana(db_tmp, qapp):
    from agroyaxdzonot.ui.ventana import VentanaPrincipal
    w = VentanaPrincipal()
    yield w


def test_arranque_y_navegacion(ventana):
    w = ventana
    for clave, _t, _i in SECCIONES:
        w.navegar(clave)
    w.refrescar_todo()


def test_crear_animal_desde_repos_y_ficha(ventana, qapp, tmp_path):
    w = ventana
    aid = repos.crear_animal(dict(arete="UI01", nombre="Uva", especie_id=1, sexo="H"), None)
    w.abrir_ficha(aid)
    assert w.vista_detalle.animal_id == aid
    assert "Uva" in w.vista_detalle.lbl_titulo.text()
    # la pestaña resumen tiene la línea de tiempo con el nacimiento
    w.vista_detalle.refrescar()
    assert w.vista_detalle.tiempo.count() >= 1


def test_flujo_reproductivo_en_ui(ventana, qapp):
    w = ventana
    h = repos.crear_animal(dict(arete="UIH1", especie_id=1, sexo="H"), None)
    t = repos.crear_animal(dict(arete="UIM1", especie_id=1, sexo="M"), None)
    m = repos.crear_monta(dict(hembra_id=h, semental_id=t,
                               fecha_monta="2025-10-01"), None)
    repos.crear_diagnostico(dict(monta_id=m, fecha="2025-11-15",
                                 resultado="Positiva"), None)
    w.vista_reproduccion.refrescar()
    assert w.vista_reproduccion.tabla_gest.modelo.rowCount() == 1
    w.vista_calendario.refrescar()
    # hay al menos un evento en el calendario (fecha probable de parto)
    assert sum(len(v) for v in w.vista_calendario.cal.eventos.values()) >= 1


def test_parto_y_alertas_en_ui(ventana, qapp):
    w = ventana
    h = repos.crear_animal(dict(arete="UIP1", especie_id=1, sexo="H"), None)
    repos.crear_monta(dict(hembra_id=h, semental_externo="Externo",
                           fecha_monta="2025-03-01"), None)
    repos.crear_parto(dict(hembra_id=h, fecha_parto="2026-01-15"),
                      [dict(arete="UIC1", sexo="M", peso_nacimiento=30, estado="Viva",
                            registrar=True)], None)
    w.vista_panel.refrescar()
    assert w.vista_panel.kpis["total"].lbl_valor.text() == "2"
    w.vista_reproduccion.refrescar()
    assert w.vista_reproduccion.tabla_crias.modelo.rowCount() >= 1


def test_busqueda_global(ventana, qapp):
    w = ventana
    repos.crear_animal(dict(arete="UB99", nombre="Búsqueda especial", especie_id=1,
                            sexo="H"), None)
    w.buscar.setText("UB99")
    w._buscar()
    assert w.vista_detalle.animal_id is not None
    assert w.vista_detalle.lbl_titulo.text() != ""


def test_dialogos_se_construyen(ventana, qapp):
    from agroyaxdzonot.ui.dialogos import (DialogoAnimal, DialogoCapturaLotes, DialogoCompra,
                                           DialogoCruzamiento, DialogoLote, DialogoMonta,
                                           DialogoMultimedia, DialogoParto, DialogoPeso,
                                           DialogoPotrero, DialogoSanidad,
                                           DialogoTrasladarLote)
    h = repos.crear_animal(dict(arete="DGH1", especie_id=1, sexo="H"), None)
    m = repos.crear_animal(dict(arete="DGM1", especie_id=1, sexo="M"), None)
    repos.crear_potrero(dict(nombre="Potrero X"), None)
    repos.crear_lote(dict(nombre="Lote X"), None)
    d = [DialogoAnimal(padre=None), DialogoAnimal(h, padre=None),
         DialogoCapturaLotes(), DialogoMonta(hembra_id=h), DialogoPeso(animal_id=h),
         DialogoSanidad(), DialogoCompra(), DialogoPotrero(), DialogoLote(),
         DialogoMultimedia(h), DialogoCruzamiento(semental_id=m, hembra_id=h),
         DialogoTrasladarLote([h])]
    repos.crear_monta(dict(hembra_id=h, semental_id=m, fecha_monta="2025-10-01"), None)
    from agroyaxdzonot.ui.dialogos import DialogoDiagnostico, DialogoMovimiento
    d += [DialogoDiagnostico(hembra_id=h), DialogoMovimiento("Venta", animal_id=h)]
    assert len(d) == 14


def test_dialogo_diagnostico_sin_montas_avisa(db_tmp, qapp):
    from agroyaxdzonot.ui.dialogos import DialogoDiagnostico
    with pytest.raises(RuntimeError):
        DialogoDiagnostico()


def test_widgets_graficos_renderizan(db_tmp, qapp):
    from PySide6.QtWidgets import QWidget
    from agroyaxdzonot.ui.widgets import (ArbolGenealogico, CalendarioMensual,
                                          GraficoPesos, LineaTiempo, TarjetaKPI)
    h = repos.crear_animal(dict(arete="RND1", especie_id=1, sexo="H"), None)
    m = repos.crear_animal(dict(arete="RNM1", especie_id=1, sexo="M"), None)
    c = repos.crear_animal(dict(arete="RNC1", especie_id=1, sexo="H",
                                madre_id=h, padre_id=m), None)
    repos.crear_peso(c, "2026-01-01", 40, bd=None)
    repos.crear_peso(c, "2026-03-01", 80, bd=None)
    contenedor = QWidget()
    arbol = ArbolGenealogico(contenedor)
    arbol.resize(800, 400)
    arbol.mostrar_ancestros(c, 4)
    pm_arbol = arbol.grab()
    assert not pm_arbol.isNull()
    cal = CalendarioMensual(contenedor)
    cal.resize(700, 400)
    from datetime import date
    cal.set_eventos({date.today(): [("Prueba", "#C62828")]})
    cal.set_mes(date.today().year, date.today().month)
    assert not cal.grab().isNull()
    g = GraficoPesos(contenedor)
    g.resize(400, 160)
    g.set_datos([("2026-01-01", 40), ("2026-03-01", 80)])
    assert not g.grab().isNull()
    lt = LineaTiempo(contenedor)
    lt.cargar(repos.linea_de_tiempo(c, None))
    assert lt.count() >= 3
    k = TarjetaKPI("Prueba")
    k.set_valor("42")
    assert k.lbl_valor.text() == "42"


def test_ficha_pdf_desde_vista(ventana, qapp, tmp_path):
    h = repos.crear_animal(dict(arete="PDF1", nombre="PdfVaca", especie_id=1, sexo="H"), None)
    repos.crear_peso(h, "2026-01-01", 300, bd=None)
    ventana.abrir_ficha(h)
    from agroyaxdzonot.core.reportes import ficha_pdf
    ruta = tmp_path / "ficha_vista.pdf"
    ficha_pdf(h, str(ruta), None)
    assert ruta.exists() and ruta.read_bytes()[:4] == b"%PDF"
