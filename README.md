# Kaanan Genética y Control — Gestión ganadera de escritorio

![Compilar Windows](https://github.com/natopacheco28-oss/Agro-Yaxdzonot/actions/workflows/build.yml/badge.svg)

**Kaanan** (antes *Agro Yaxdzonot*) es una aplicación **nativa de Windows** (también corre en
Linux/macOS) para administrar un rancho ganadero: expediente individual por animal,
**genealogía avanzada con detección de consanguinidad**, control reproductivo completo
(montas, IA, diagnósticos, partos y crías), historial sanitario, pesos con ganancia diaria
promedio, potreros y lotes, compras y ventas, calendario unificado, reportes PDF/Excel y
respaldo local.

**Funciona 100 % sin internet.** Sin servidores, sin suscripciones, sin nube, sin cuentas:
toda la información vive en una carpeta local del ganadero.

> Producto desarrollado tras un análisis funcional de cinco sistemas comerciales
> (CattleMax, Herdwatch, HATOS.ai, GestionGanadera y Corralia) integrando sus mejores
> capacidades y añadiendo mejoras propias. Ver `docs/01` a `docs/09`.

---

## Instalación en Windows

### Opción A · Descargar el ejecutable compilado (recomendado para probar)

1. Ir a la pestaña **Actions** del repositorio:
   <https://github.com/natopacheco28-oss/Agro-Yaxdzonot/actions/workflows/build.yml>
2. Abrir la última corrida exitosa (✔ verde) y bajar la sección **Artifacts**.
3. Descargar **`Kaanan-Genetica-y-Control-Windows-x64`** → contiene
   `Kaanan Genetica y Control.exe` (con el ícono de Kaanan).
4. Doble clic para ejecutar (Windows mostrará un aviso de "aplicación no reconocida":
   elegir *Más información → Ejecutar de todos modos*).

Cada push compila de nuevo automáticamente (GitHub Actions), y también se puede
disparar a mano con el botón **Run workflow**.

> Nota: la primera vez el ejecutable tarda unos segundos en abrir (empaquetado
> onefile) y los datos se crean en `%USERPROFILE%\AgroYaxdzonot\datos`.

### Opción B · Ejecutar desde el código fuente

1. Instalar **Python 3.10 o superior** desde <https://www.python.org/downloads/> marcando
   la casilla *"Add Python to PATH"*.
2. Descargar o copiar esta carpeta del proyecto a la PC del rancho.
3. Abrir PowerShell o CMD en la carpeta y ejecutar:

```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

Opcional: `python run.py --demo` crea animales, partos, gestaciones y sanidad de ejemplo
para aprender a usar el sistema (los datos se guardan igual que los reales).

### Dónde viven sus datos

```
%USERPROFILE%\AgroYaxdzonot\datos\
├── ganadero.sqlite3     ← TODA la información (único archivo)
└── media\…              ← fotografías, documentos y certificados
```

La carpeta se puede cambiar con la variable de entorno `AGRO_DATA_DIR` (por ejemplo para
guardar en una unidad externa). **Copia esa carpeta y llevas todo el rancho contigo.**

## Módulos

| Módulo | Qué incluye |
|---|---|
| **Panel de inicio** | KPIs del rancho, alertas unificadas configurables y últimos eventos |
| **Animales** | Inventario con filtros, captura individual y **por lotes**, edición, eventos rápidos |
| **Ficha del animal** | 7 pestañas: resumen con línea de tiempo, genealogía, reproducción, sanidad, pesos, multimedia y trazabilidad |
| **Genealogía** | Árbol gráfico navegable con **profundidad ilimitada**, hermanos/medios hermanos, líneas paterna y materna, coeficiente de consanguinidad exacto y **evaluador de cruzamientos** con advertencias |
| **Reproducción** | Gestaciones activas con fecha probable de parto por especie, servicios (monta e inseminación), diagnósticos, partos con crías, y diagnósticos pendientes |
| **Sementales** | Expedientes con estadísticas (servicios, hembras, descendencia, crías vivas/pérdidas) y registro de cruzamientos raciales |
| **Sanidad** | Vacunas, desparasitaciones, tratamientos con dosis, retiros y **próximas aplicaciones**; captura individual o por lote/potrero |
| **Potreros y lotes** | Potreros con superficie y tipo, lotes, conteos y traslados con historial |
| **Compras y ventas** | Alta por compra, ventas con precio y peso, traslados, muertes; resumen financiero del año |
| **Calendario** | Mes navegable con partos estimados, aplicaciones próximas y diagnósticos pendientes |
| **Reportes** | Ficha individual PDF, inventario PDF/Excel, reporte reproductivo PDF, sanidad y pesos Excel, plantilla de importación |
| **Ajustes y datos** | Días de gestación por especie, alertas configurables, umbral de consanguinidad, **respaldo/restauración ZIP** y **importación/exportación Excel** |

## Reglas de trazabilidad

- El historial de un animal **nunca se elimina automáticamente**.
- Un animal con crías, montas o partos no se puede borrar: se marca *Vendido / Fallecido /
  Descartado* y conserva su expediente completo.
- Todo acontecimiento queda en la línea de tiempo: nacimiento o compra, montas,
  diagnósticos, partos, pesos, sanidad, traslados y salida del rancho.

## Importación desde Excel

1. `Reportes → Plantilla de importación` genera un libro Excel con instrucciones.
2. Llenar las hojas *Animales, Pesos, Sanidad, Montas, Partos* (fechas `AAAA-MM-DD`,
   sexo `H`/`M`, madre/padre por arete).
3. `Ajustes y datos → Importar Excel` — coincide **por arete**: actualiza animales
   existentes en lugar de duplicarlos, y entrega un informe de errores fila por fila.

## Respaldo

`Ajustes y datos → Crear respaldo` produce un ZIP con la base de datos, la multimedia y un
manifiesto. `Restaurar` repone todo en otra computadora (guarda una copia previa automática).

## Pruebas

```bash
pip install -r requirements.txt -r requirements-dev.txt
pytest -v          # 55 pruebas: dominio, genealogía exacta, reproducción,
                   # Excel, respaldo, PDF y humo de interfaz (Qt offscreen)
```

## Ejecutable de Windows (opcional)

Para distribuir la aplicación como un solo `.exe` sin instalar Python:

```powershell
pip install pyinstaller
pyinstaller --noconfirm --windowed --onefile ^
  --name "Kaanan Genetica y Control" ^
  --icon assets/branding/kaanan.ico ^
  --add-data "assets/branding;assets/branding" ^
  --add-data "assets/fonts;assets/fonts" ^
  --collect-all openpyxl run.py
```

El ejecutable queda en `dist\Kaanan Genetica y Control.exe`, con el ícono de Kaanan
(en el .exe, el acceso directo y la barra de tareas) y el splash de arranque incluido.
Los datos siguen viviendo en `%USERPROFILE%\AgroYaxdzonot\datos`, independientes del programa.

## Arquitectura

| Capa | Tecnología |
|---|---|
| Interfaz | PySide6 (Qt 6) — widgets nativos, tema propio, íconos SVG originales |
| Dominio | Python puro sin Qt: `agroyaxdzonot/core/` (repos, genealogía con coeficiente tabular de Wright, reproducción, sanidad, alertas, reportes, Excel, respaldo) |
| Datos | SQLite local con claves foráneas y WAL; DDL idempotente versionado |
| PDF | Qt nativo (QPdfWriter + QTextDocument) |
| Excel | openpyxl |

Documentación completa del diseño: `docs/01_comparativa_funcional.md` …
`docs/09_plan_pruebas.md`.

## Estructura del proyecto

```
Agro-Yaxdzonot/
├── run.py                  # punto de entrada (python run.py [--demo])
├── requirements.txt        # PySide6, openpyxl
├── requirements-dev.txt    # pytest
├── docs/                   # 9 entregables de investigación y diseño
├── agroyaxdzonot/
│   ├── app.py              # arranque Qt
│   ├── config.py           # rutas de datos locales
│   ├── db/base.py          # esquema SQLite completo + semillas
│   ├── core/               # dominio sin Qt (8 módulos)
│   └── ui/                 # tema, íconos, widgets, diálogos, 12 vistas, ventana
└── tests/                  # 55 pruebas (pytest)
```
