# 04 · Mejoras propias sobre los sistemas comerciales

Doce mejoras diseñadas para superar a las plataformas estudiadas. Cada una se implementó con una referencia al módulo correspondiente del código.

| # | Mejora | Cómo funciona | Dónde vive en el código |
|---|---|---|---|
| 1 | **Genealogía navegable con profundidad ilimitada** | Árbol gráfico interactivo de ancestros (padres, abuelos, bisabuelos, generaciones anteriores) dibujado por columnas de generación; doble clic en cualquier nodo lo convierte en la nueva raíz para seguir subiendo sin límite según los registros existentes. Incluye descendientes, hermanos y medios hermanos, y líneas paterna/materna. | `ui/widgets.py · ArbolGenealogico`, `core/genealogia.py` |
| 2 | **Ficha individual con línea de tiempo completa** | Todos los acontecimientos del animal (nacimiento/compra, montas, diagnósticos, partos, pesos, sanidad, traslados, venta/muerte, documentos) en una línea de tiempo cronológica dentro de la ficha. | `ui/widgets.py · LineaTiempo`, `core/repos.py · linea_de_tiempo()` |
| 3 | **Historial reproductivo consolidado por vaca** | Expediente reproductivo permanente: servicios, sementales, diagnósticos, partos y crías con métricas comparables (número de partos, vivas, pérdidas, intervalo entre partos promedio, peso medio al nacer). | `core/reproduccion.py · resumen_vaca()` |
| 4 | **Búsqueda rápida de parentescos** | Consulta de parentesco entre dos animales: ancestros comunes con distancias generacionales y descripción textual del parentesco (hermano, medio hermano, tíos, primos, abuelo→nieto). | `core/genealogia.py · parentesco(), ancestros_comunes()` |
| 5 | **Detección de cruces consanguíneos** | Coeficiente de consanguinidad exacto (método tabular de Wright/Kinship con memoización) para cada animal y para un cruzamiento propuesto (semental × vaca), con umbrales de advertencia configurables y listado de ancestros comunes que causan el riesgo. | `core/genealogia.py · consanguinidad(), evaluar_cruzamiento()` |
| 6 | **Alertas configurables** | Anticipación (días) y activación por tipo: partos próximos, aplicaciones sanitarias, diagnósticos de gestación pendientes. Editables en Ajustes y usadas por Panel y Calendario. | `core/alertas.py`, tabla `alertas_config` |
| 7 | **Calendario reproductivo y sanitario unificado** | Un calendario mensual que combina fechas probables de parto, próximas aplicaciones/vacunas y fechas de diagnóstico pendiente, con detalle por día. | `ui/vistas/calendario.py` |
| 8 | **Comparación de rendimiento entre vacas y sementales** | Vista Sementales con estadísticas por toro (servicios, hembras atendidas, descendencia, crías vivas, pérdida, cruzamientos) y resumen por vaca comparable y ordenable. | `core/reproduccion.py · resumen_sementales()`, `ui/vistas/sementales.py` |
| 9 | **Registro por animal o por lotes** | Alta masiva de animales (serie de aretes con datos comunes), eventos sanitarios aplicados a varios animales, y traslado por lote. | `ui/dialogos.py · DialogoCapturaLotes, DialogoSanidadLote`, `core/repos.py · registrar_monta_lote? / eventos lote` |
| 10 | **Reportes personalizados** | Reportes con filtros (especie, estado, lote, potrero, rango de fechas) exportables a PDF y XLSX: inventario, reproductivo, sanitario, pesos y ficha individual completa. | `core/reportes.py`, `core/excel_io.py` |
| 11 | **Respaldo completo local** | Respaldo/restauración en un archivo ZIP que incluye base de datos + carpeta de multimedia + manifiesto; restauración con copia de seguridad previa automática. | `core/respaldo.py` |
| 12 | **Importación y exportación Excel** | Plantilla XLSX con hojas Animales/Pesos/Sanidad/Montas/Partos; importación con coincidencia por arete, informe de insertados/actualizados/errores fila por fila; exportaciones completas a XLSX. | `core/excel_io.py` |

Además, diferenciadores estructurales frente a las plataformas estudiadas:

- **Operación 100% offline sin nube:** a diferencia de los cinco sistemas, no existe sincronización ni servidor: toda operación fundamental (capturar, calcular, consultar, reportar) corre en la PC del rancho.
- **Trazabilidad sin borrado automático:** el sistema jamás purga historial; la eliminación de un animal solo se permite si no tiene registros dependientes (crías, montas, partos) y siempre con confirmación explícita.
- **Sin suscripción ni autenticación en la nube:** licencia de uso local; los datos son del ganadero.
