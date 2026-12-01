# 05 · Arquitectura técnica propuesta

## Principios
1. **Offline absoluto:** cero llamadas de red en operaciones fundamentales. Todo cálculo, consulta y almacenamiento ocurre en la PC.
2. **Datos del ganadero:** SQLite en archivo local + carpeta de multimedia; el usuario puede copiarla, respaldarla y llevarla a otra PC.
3. **Integridad:** claves foráneas activadas, transacciones, y regla de no-borrado de historial.
4. **Mantenibilidad:** capas separadas (datos → dominio → UI), sin lógica de negocio en las vistas.

## Stack
| Capa | Tecnología | Razón |
|---|---|---|
| Lenguaje | Python 3.10+ | Ecosistema maduro, instalable sin internet vía `pip` local/wheel. |
| UI | PySide6 (Qt 6) | Aplicación **nativa de Windows** (también corre en Linux/macOS), widgets profesionales, impresión/PDF nativo sin servicios web. |
| Base de datos | SQLite 3 (módulo estándar `sqlite3`) | Archivo único, transaccional, sin servidor; `PRAGMA foreign_keys=ON` y WAL. |
| Excel | openpyxl | Lectura/escritura XLSX 100% local (importación/exportación). |
| PDF | Qt (QPdfWriter + QTextDocument) | PDF generado por el propio Qt, sin dependencias de red ni binarios externos. |
| Empaquetado | `run.py` + instrucciones PyInstaller (`agroyaxdzonot.spec` no requerido para desarrollo) | Ejecutable único para Windows opcional. |

## Estructura del proyecto
```
Agro-Yaxdzonot/
├── run.py                      # punto de entrada (python run.py)
├── requirements.txt            # PySide6, openpyxl (pytest para desarrollo)
├── agroyaxdzonot/
│   ├── app.py                  # bootstrap Qt: tema, ventana, fuente de datos
│   ├── config.py               # rutas de datos (env AGRO_DATA_DIR o ~/AgroYaxdzonot)
│   ├── db/base.py              # conexión, DDL completo, semillas, migración por versión
│   ├── core/                   # DOMINIO (sin Qt)
│   │   ├── repos.py            # repositorio único: CRUD + consultas + línea de tiempo
│   │   ├── genealogia.py       # ancestros, descendientes, hermanos, parentesco,
│   │   │                       #   consanguinidad (tabular Wright), evaluación de cruzamientos
│   │   ├── reproduccion.py     # fechas probables, gestaciones activas, resumen por vaca
│   │   │                       #   y por semental, intervalos entre partos, GPD
│   │   ├── sanidad.py          # eventos, próximas aplicaciones
│   │   ├── alertas.py          # motor de alertas unificado (configurable)
│   │   ├── reportes.py         # PDF: ficha individual, inventario, reproductivo, sanitario
│   │   ├── excel_io.py         # exportación XLSX + plantilla + importación con informe
│   │   ├── respaldo.py         # ZIP de respaldo/restauración con manifiesto
│   │   └── multimedia.py       # copia local de fotos/documentos + miniaturas
│   └── ui/
│       ├── tema.py             # hoja de estilos QSS moderna (luz + acento agro)
│       ├── iconos.py           # íconos SVG propios (dibujados, sin recursos de terceros)
│       ├── widgets.py          # TablaBase (modelo/vista), KPI, LineaTiempo,
│       │                       #   ArbolGenealogico (QGraphicsView), CalendarioMensual, GraficoPesos
│       ├── dialogos.py         # formas de captura (animal, monta, diagnóstico, parto+crías,
│       │                       #   peso, sanidad, movimiento, multimedia, captura por lotes,
│       │                       #   evaluador de cruzamientos)
│       ├── ventana.py          # MainWindow: barra lateral + pila de vistas + búsqueda global
│       └── vistas/             # panel, animales, detalle_animal, genealogia, reproduccion,
│                               #   sementales, sanidad, potreros, movimientos, calendario,
│                               #   reportes, ajustes
└── tests/                      # pytest: dominio + humo de UI (Qt offscreen)
```

## Flujo de datos
```
Vista (PySide6) ──lee/escribe──► Núcleo (repos + servicios de dominio) ──► BaseDatos (SQLite)
                                        │
                                        ├─► Multimedia (archivos locales datos/media/…)
                                        ├─► Reportes (PDF vía Qt, XLSX vía openpyxl)
                                        └─► Respaldo (ZIP local)
```
- `BaseDatos` abre la conexión con `row_factory=sqlite3.Row`, ejecuta `PRAGMA foreign_keys=ON`, aplica DDL idempotente y semillas (especies + alertas + configuración) solo la primera vez, y guarda `configuracion.version_esquema` para migraciones futuras.
- Todas las fechas se guardan en formato ISO `YYYY-MM-DD`; la UI muestra `DD/MM/AAAA`.
- Los archivos multimedia se copian a `datos/media/a<id_animal>/` con nombre UUID (el original queda intacto) y la ruta relativa se guarda en `multimedia.archivo`.

## Ubicación de datos (Windows)
`%USERPROFILE%\AgroYaxdzonot\datos\` (personalizable con la variable de entorno `AGRO_DATA_DIR`):
```
datos/
├── ganadero.sqlite3        # TODA la información
├── media/…                 # fotografías, documentos, certificados
└── respaldo_previo/…       # copia automática antes de restaurar
```

## Decisiones clave
| Decisión | Alternativa descartada | Motivo |
|---|---|---|
| Repositorio único en Python puro (sin ORM) | SQLAlchemy | Menos dependencias, SQL transparente, fácil de auditar por un técnico. |
| PDF por Qt nativo | reportlab | Cero dependencias extra; el HTML de QTextDocument cubre tablas y fotos de la ficha. |
| Coeficiente de consanguinidad tabular exacto | Solo conteo de ancestros comunes | Da un número comparable y detecta casos múltiples/loops; memoización lo hace rápido. |
| Árbol genealógico con QGraphicsView | QTreeView | Permite dos ramas por animal (padre Y madre) y layout por columnas de generación. |
| Archivo de datos en carpeta fija del usuario | `%APPDATA%` oculto | El ganadero debe poder localizar y copiar su información (respaldo manual). |
