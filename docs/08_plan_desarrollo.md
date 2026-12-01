# 08 · Plan de desarrollo por etapas

Estado al cierre de esta entrega: **E0–E6 completados en la rama `arena/159df61f-agro-yaxdzonot`** (implementación incluida, no solo el plan).

| Etapa | Alcance | Estado |
|---|---|---|
| **E0 · Investigación** | Comparativa, matriz y selección de funciones de los 5 sistemas. | ✅ `docs/01–04` |
| **E1 · Fundamentos** | Arquitectura, diseño de BD completo (DDL + semillas), repositorio de datos, configuración de rutas. | ✅ `db/base.py`, `core/repos.py` |
| **E2 · Dominio** | Genealogía (parentesco, consanguinidad exacta, cruzamientos), reproducción (fechas probables, gestaciones activas, resúmenes por vaca/semental, intervalos, GPD), sanidad, alertas configurables. | ✅ `core/` |
| **E3 · Servicios de salida** | Reportes PDF (ficha, inventario, reproductivo, sanitario), exportación/importación XLSX con informe, respaldo/restauración ZIP, multimedia local. | ✅ `core/reportes.py`, `excel_io.py`, `respaldo.py`, `multimedia.py` |
| **E4 · UI base** | Tema moderno QSS, íconos propios, MainWindow con navegación lateral + búsqueda global, widgets (tablas modelo/vista, KPI, línea de tiempo, árbol genealógico gráfico, calendario mensual, gráfica de pesos). | ✅ `ui/` |
| **E5 · Vistas y capturas** | Panel, Animales (+captura por lotes), Ficha completa (7 pestañas), Genealogía (+evaluador de cruzamientos), Reproducción (gestaciones/servicios/partos), Sementales (+cruzas), Sanidad (individual y por varios animales), Potreros y lotes, Compras y ventas, Calendario unificado, Reportes, Ajustes y datos. | ✅ `ui/vistas/`, `ui/dialogos.py` |
| **E6 · Pruebas y documentación** | Suite pytest (dominio + UI offscreen), README con instalación en Windows, planes. | ✅ `tests/`, `README.md` |
| **E7 · Distribución (siguiente)** | Empaquetado PyInstaller para Windows (instalador único), datos de ejemplo opcionales, capacitación del usuario final. | ⏳ pendiente de decisión del rancho |

## Orden de construcción (aplicado)
1. Datos antes de UI: esquema íntegro y repositorio probados con pytest.
2. Reglas de negocio (genealogía/reproducción) con pruebas de matemática exacta (consanguinidad de hermanos completos = 0.25, medios hermanos = 0.125, sin parentesco = 0.0).
3. UI sobre dominio estable; ninguna lógica de negocio dentro de las vistas.
4. Salidas (PDF/XLSX/ZIP) al final del dominio, probadas como archivos reales en disco.

## Riesgos y mitigaciones
| Riesgo | Mitigación implementada |
|---|---|
| Datos legacy del rancho en papel/Excel | Plantilla de importación XLSX con informe de errores fila por fila. |
| Arboles genealógicos profundos (rendimiento) | Memoización de parentescos; límites de profundidad de dibujo configurables con navegación por recolocación de raíz. |
| Pérdida de información | Respaldo ZIP completo + copia previa automática antes de restaurar; historial nunca se borra automáticamente. |
| Usuario sin experiencia técnica | UI en español de rancho, formas cortas con valores por defecto, alertas al inicio, manual en README. |
