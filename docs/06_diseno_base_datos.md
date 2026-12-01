# 06 · Diseño de base de datos (SQLite)

Archivo: `datos/ganadero.sqlite3` · Fechas ISO `YYYY-MM-DD` · `PRAGMA foreign_keys=ON` · DDL idempotente en `db/base.py`.

## Entidades y relaciones

```
especies 1──N animales
potreros 1──N animales (ubicación actual)      lotes 1──N animales (lote actual)
animales (madre_id, padre_id) ──► animales     (genealogía, recursiva e ilimitada)
animales 1──N montas (hembra_id)               animales 1──N montas (semental_id)
montas  1──N diagnosticos                      montas 1──N partos (monta_id, opcional)
partos  1──N crias                             crias 0..1──1 animales (animal_id)
animales 1──N pesos | eventos_sanidad | movimientos | multimedia
```

## Tablas

**especies** — catálogo con días de gestación configurables.
`id, nombre UNIQUE, dias_gestacion`
Semillas: Bovino 283, Caprino 150, Ovino 147, Porcino 114, Equino 340.

**animales** — la entidad central.
`id PK · arete UNIQUE · nombre · especie_id FK · raza · sexo ('H'|'M') · fecha_nacimiento · origen ('Nacido en rancho'|'Comprado'|'Trasladado'|'Otro') · procedencia · madre_id FK→animales · padre_id FK→animales · lote_id FK · potrero_id FK · estado ('Activo'|'Vendido'|'Fallecido'|'Trasladado'|'Descartado') · fecha_estado · motivo_salida · caracteristicas (marcas/señas) · notas · fecha_registro · foto (ruta relativa)`

**montas** — servicios (monta natural o IA).
`id PK · hembra_id FK · semental_id FK|null · semental_externo (toro fuera del rancho) · fecha_monta · tipo ('Monta natural'|'Inseminación artificial'|'Transferencia de embrión') · pajilla · raza_semen · inseminador · notas`
El estado del ciclo (pendiente/gestante/vacía/parida) **se deriva** de diagnósticos y partos — nunca se guarda duplicado.

**diagnosticos** — palpaciones/ecografías por monta.
`id PK · monta_id FK · hembra_id FK · fecha · resultado ('Positiva'|'Negativa'|'Dudosa'|'Repetida') · metodo · dias_gestacion (estimado del técnico) · notas`

**partos** — el evento de parición.
`id PK · hembra_id FK · monta_id FK|null · semental_id FK|null · fecha_parto · tipo_parto ('Normal'|'Asistido'|'Cesárea'|'Distocia') · asistencia · notas`

**crias** — resultado del parto (múltiples por parto: gemelos).
`id PK · parto_id FK · animal_id FK|null (si se registró en el inventario) · arete · nombre · sexo · peso_nacimiento · estado ('Viva'|'Muerta'|'Desconocido') · destino · notas`

**pesos** — historial de pesajes.
`id PK · animal_id FK · fecha · peso_kg · condicion_corporal · notas` · índice `(animal_id, fecha)`

**eventos_sanidad** — vacunas, desparasitaciones, tratamientos, enfermedades, pruebas.
`id PK · animal_id FK · fecha · tipo · concepto (producto/enfermedad) · producto · dosis · via · lote_producto · veterinario · costo · dias_retiro · fecha_proxima (siguiente aplicación → recordatorio) · estado ('Completado'|'Programado') · notas` · índice `fecha_proxima`

**movimientos** — trazabilidad de ubicación y propiedad.
`id PK · animal_id FK · fecha · tipo ('Compra'|'Venta'|'Traslado'|'Muerte'|'Robo/Pérdida'|'Otro') · potrero_origen_id FK · potrero_destino_id FK · lote_destino_id FK · contraparte (comprador/vendedor) · precio · peso_venta · motivo · notas`

**multimedia** — fotos, documentos, certificados (archivos locales).
`id PK · animal_id FK · tipo ('Fotografía'|'Documento'|'Certificado'|'Otro') · archivo (ruta relativa bajo datos/media) · descripcion · fecha · fecha_registro`

**alertas_config** — recordatorios configurables.
`id PK · clave UNIQUE ('parto_proximo'|'sanidad_proxima'|'diagnostico_pendiente') · dias_anticipacion · activa`
Semillas: parto_proximo 30 · sanidad_proxima 21 · diagnostico_pendiente 45.

**configuracion** — `clave PK, valor` (p. ej. `version_esquema=1`, `umbral_consanguinidad=0.03125`).

## Reglas de integridad
1. FK activas; borrado **restringido** si hay dependientes (una vaca con crías/montas/partos no se elimina — se marca Vendido/Fallecido/Descartado). `ON DELETE SET NULL` solo en autoreferencias de genealogía para permitir correcciones de parentesco.
2. Un animal no puede ser su propio ancestro (validación en `genealogia.py` antes de asignar madre/padre).
3. `arete` único; si el rancho aún no areteó, se permite NULL y la búsqueda usa nombre.
4. Ciclo reproductivo derivado, no almacenado → imposible quedar inconsistente entre monta/diagnóstico/parto.
5. Trazabilidad: los eventos jamás se eliminan automáticamente; el historial completo vive en la línea de tiempo (derivada de todas las tablas).

## Consultas derivadas principales (implementadas)
- **Línea de tiempo de un animal:** unión ordenada de nacimiento/registro, movimientos, pesos, sanidad, montas/diagnósticos (como hembra o semental), partos (como madre o padre) y multimedia.
- **Estado reproductivo de una hembra:** última monta + último diagnóstico de esa monta + parto posterior → `Gestante (fecha probable) | Vacía | Pendiente de diagnóstico | Parida`.
- **Gestaciones activas:** hembras activas con última monta cuyo último diagnóstico sea Positiva/Dudosa sin parto posterior → días de gestación y fecha probable.
- **Resumen por vaca:** partos, vivas, muertas, intervalo entre partos promedio, peso medio al nacer.
- **Resumen por semental:** servicios, hembras distintas atendidas, descendencia, crías vivas, pérdidas.
- **Consanguinidad:** φ(a,b) tabular con memoización; F(progenie)=φ(padre,madre); ancestros comunes con distancias.
