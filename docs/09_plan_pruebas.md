# 09 · Plan de pruebas

Framework: `pytest`. Los tests de dominio no requieren Qt; los de UI usan Qt en modo *offscreen* (`QT_QPA_PLATFORM=offscreen`) y se omiten con aviso si PySide6 no está disponible. Cada prueba usa una carpeta de datos temporal (`AGRO_DATA_DIR` a TMP) para no tocar datos reales.

## 1. Pruebas de unidad y de integración (dominio)

| Grupo | Casos cubiertos | Archivo |
|---|---|---|
| Esquema y semillas | Creación de BD, especies sembradas con días de gestación, alertas configuradas, FK activas (integridad al violarlas). | `tests/test_base_datos.py` |
| CRUD de animales | Alta con genealogía, búsqueda por arete/texto, actualización, cambio de estado con motivo, restricción de borrado con dependientes, anti-loop (un animal no puede ser su propio ancestro). | `tests/test_base_datos.py` |
| Genealogía — estructura | Padres/abuelos/bisabuelos, ancestros en profundidad N, descendientes, hermanos completos y medios hermanos, líneas paterna/materna. | `tests/test_genealogia.py` |
| Genealogía — consanguinidad | Coeficiente exacto: sin ancestros comunes = 0; medios hermanos que se cruzan = 0.125; hermanos completos = 0.25; ancestros comunes detectados con distancias; evaluación de cruzamiento con advertencias por umbral. | `tests/test_genealogia.py` |
| Parentesco | Descripción textual de parentescos (padre, hermano, medio hermano, abuelo, tío, primo) y búsqueda de ancestros comunes entre pares. | `tests/test_genealogia.py` |
| Reproducción | Fecha probable de parto por especie; ciclo de monta→diagnóstico positivo→gestación activa con días restantes; diagnóstico negativo→vacía; parto→cierre de ciclo y crías registradas; intervalo entre partos; resumen consolidado por vaca; resumen por semental; próximos partos en ventana de días. | `tests/test_reproduccion.py` |
| Sanidad y alertas | Registro de eventos; próxima aplicación con fecha_proxima; alertas unificadas: parto próximo dentro del umbral, aplicación próxima, diagnóstico pendiente (monta sin diagnosticar después de N días); respeto de flags activa/inactiva. | `tests/test_sanidad_alertas.py` |
| Pesos / GPD | Cálculo de ganancia diaria promedio entre dos pesajes y promedio del animal. | `tests/test_reproduccion.py` |
| Excel | Exportación de animales/pesos/sanidad/montas/partos a XLSX; generación de plantilla; importación idempotente por arete (inserta, luego actualiza), informe de errores por fila. | `tests/test_excel.py` |
| Respaldo | Creación de ZIP (BD + multimedia + manifiesto); restauración en carpeta nueva con copia previa automática; verificación de datos restaurados. | `tests/test_respaldo.py` |
| Reportes | Generación real de PDF (ficha individual, inventario, reproductivo) y validación de estructura de archivo (`%PDF`), tamaños > 0. | `tests/test_reportes.py` |

## 2. Pruebas de UI (humo, offscreen)
| Caso | Archivo |
|---|---|
| Arranque completo de la aplicación con BD temporal; navegación por las 12 vistas; creación de animal desde la UI; búsqueda global; diálogo de parto con cría; generación de PDF desde la ficha; calendario con evento; importación de plantilla. | `tests/test_ui.py` |

## 3. Criterios de aceptación funcionales (manuales, con el ganadero)
1. Alta de una vaca con madre y padre → su árbol genealógico muestra abuelos y bisabuelos; el parentesco con una prima es detectable y el cruzamiento con un pariente dispara advertencia.
2. Monta hoy → fecha probable de parto correcta para la especie; la gestación aparece en Calendario y en alertas a los días configurados.
3. Parto → la cría queda registrada con madre/padre, y el resumen de la vaca (partos, vivas, pérdidas, intervalo) se actualiza.
4. Vacuna con `fecha_proxima` → aparece en próximas aplicaciones y calendario; la alerta anticipa según Ajustes.
5. Desconectar internet por completo → captura, consultas, calendario, reportes PDF/XLSX y respaldo funcionan sin error (no existe dependencia de red).
6. Respaldo → restaurar en otra carpeta reproduce la información íntegra, incluida multimedia.
7. Exportar → importar Excel en blanco no duplica animales (coincidencia por arete).

## 4. Ejecución
```bash
# en Windows (PowerShell), dentro del proyecto:
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
set QT_QPA_PLATFORM=offscreen   # solo para correr los tests de UI sin escritorio
pytest -v
# para usar la aplicación:
python run.py
```
