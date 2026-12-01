# 01 · Comparativa funcional de los cinco sistemas comerciales

> Análisis de referencia funcional, arquitectónica y de experiencia de usuario.
> **No se copió ni reutilizó código, marcas, interfaces ni recursos de terceros.** Las plataformas se usaron únicamente como referencia de funcionalidades y organización conceptual.
>
> Leyenda de verificación: **[C]** = confirmado en fuente oficial o documentación directa · **[P]** = parcialmente confirmado / inferido de descripción comercial · **[?]** = no verificado, sin evidencia pública.

---

## 1. CattleMax (Cattlesoft, EE. UU.)

**Qué es:** servicio de registro ganadero en la nube para operaciones de cría comercial y de registro (cow-calf). Más de 25 años en el mercado; hoy es una **aplicación web** accesible desde navegador en cualquier equipo.
**Fuente principal:** cattlemax.com (página oficial), reseñas sectoriales (Drovers, 2024–2026).

| Área | Hallazgos |
|---|---|
| Expediente individual | [C] Un solo lugar para el historial completo del animal: identificación visual + EID, pedigree, salud, reproducción, pesos, movimientos, compras/ventas, notas, fotos y documentos. |
| Genealogía | [C] Registro de pedigree en el plan de ganado registrado (Registered Cattle plan); sincronización de datos con asociaciones de raza. Profundidad de árbol configurable: **no documentada** [?]. |
| Reproducción | [C] Servicios, palpaciones (pregnancy checks) y **fechas proyectadas de parto**; estado reproductivo actual por animal; historial de partos con toda la descendencia en una pantalla (nacimientos, destetes y ventas). |
| Sanidad | [C] Tratamientos, vacunación y registros médicos con historial por animal. |
| Pesos / rendimiento | [C] Pesajes y desempeño; **peso ajustado a 205 días** calculado automáticamente al destete; EPD/EBV para animales de registro. |
| Inventario / compras / ventas | [C] Instantáneas de gestión (Management Snapshots): inventario por categoría, partos próximos, eventos próximos; historial de movimientos entre potreros generado automáticamente; compras y ventas. |
| Potreros | [C] Actividad de potreros, producción de heno, mantenimiento de equipo, lluvia y tareas de rancho. |
| Captura de datos | [C] Actualización de animales **en grupos** (multi-record update); EID y lectores; modo "Sessions" del lector permite trabajar sin conexión en la manga y sincronizar después — pero el sistema central es web y **requiere internet para consultar expedientes**. |
| Reportes | [C] Reportes preestablecidos y personalizados; exportación de datos para evaluaciones genéticas. |
| Plataforma | [C] Cloud/web (navegador); versión móvil mejorada. **No es aplicación nativa de Windows hoy** (evolucionó desde el escritorio); requiere suscripción. |
| Modelo | Suscripción; prueba 21 días. |

**Lecciones de diseño para nuestro producto:** la ficha individual como "hub" del animal, el historial de partos en una sola pantalla, las fechas proyectadas de parto, el peso ajustado, y las actualizaciones por grupo.

---

## 2. Herdwatch (Irlanda / EE. UU.)

**Qué es:** app móvil + web ("la app de manejo de ganado #1 del mundo", +22,000 ganaderos) para bovinos de carne, leche y ovinos.
**Fuente principal:** herdwatch.com (páginas oficiales de producto, comunicado NCBA 2025).

| Área | Hallazgos |
|---|---|
| Expediente individual | [C] Historial de cada animal en un lugar, accesible desde teléfono, tablet o computadora. |
| Registro de nacimientos | [C] **Libro digital de partos**: se elige la madre, fecha, dificultad del parto, sexo, arete/identificador visual, número EID/AIN, peso al nacer, semental y raza; además puntaje de habilidad materna y de ubre. |
| Reproducción | [C] Registros de reproducción (servicios, celos) y seguimiento de desempeño del hato. Control de preñeces detallado: [P] (mencionan preg checks en el flujo, sin detalle público). |
| Sanidad | [C] Tratamientos y **libro de medicamentos** con escaneo del producto, aplicación a varios animales y **períodos de retiro** visibles de un vistazo; inventario de medicinas. |
| Pesos / rendimiento | [C] Pesajes y **ganancia diaria de peso (ADG / DLWG) calculada al momento**. |
| Potreros | [C] "Pasture by Herdwatch": manejo de potreros, ubicación del hato y planificación de pastoreo. |
| Captura de datos | [C] **Funciona sin señal**: se registra en el corral/potrero sin internet y sincroniza automáticamente al reconectar. Compatible con lectores EID. |
| Reportes | [C] Reportes de aseguramiento (farm assurance) "listos en segundos"; registro oficial de crías (AgFood en Irlanda). |
| Plataforma | [C] iOS/Android + web en la nube; suscripción. **Sin aplicación nativa de Windows**. |

**Lecciones de diseño:** la captura de nacimientos en segundos desde el potrero, el libro de medicamentos con retiros, el cálculo inmediato de ganancia diaria y la facilidad de captura "primer objeto en pantalla = lo que el ganadero necesita hoy".

---

## 3. HATOS.ai (México)

**Qué es:** software ganadero multiespecie orientado al mercado mexicano, con enfoque "offline-first" en Android y trazabilidad nacional.
**Fuente principal:** hatos.ai (página oficial, completa).

| Área | Hallazgos |
|---|---|
| Alcance | [C] Bovinos, equinos, caprinos, becerros, aves y agricultura en un solo sistema. |
| Identificación | [C] **Areteo y registro SINIIGA**; guías de tránsito, reportes SENASICA y NOM-033 "listos en un toque" (trazabilidad oficial mexicana). |
| Genealogía | [C] **Árbol genealógico con línea materna y paterna** y árbol de cruzas bovinas. Profundidad del árbol: no documentada [?]. |
| Reproducción | [C] Monta e **inseminación artificial con datos del semen y del técnico**; métricas de tasa de concepción y servicios por preñez; **calendario de partos con alertas automáticas**. Cálculo de fecha probable de parto: [P] (calendario de partos y cuenta de preñeces implícitas, sin fórmula documentada). |
| Sanidad | [C] Control de vacunación y desparasitación del hato; **historial médico veterinario completo por animal**. |
| Pesos | [C] Pesaje periódico y **curva de crecimiento**; comparación por lotes, razas y temporadas. |
| Captura de datos | [C] **Offline-first**: registro sin señal en el corral y sincronización automática al detectar red; cero pérdida de datos; optimizado para Android de gama media. |
| Alertas | [C] Recuerda vacunas, partos próximos y cuándo conviene vender ("un capataz extra que no se olvida de nada"). |
| Plataforma | [C] App móvil (Android) + web; planes de suscripción en pesos ($500 Básico hasta 100 cabezas / $1,900 PRO ilimitado). **No se evidencia app nativa de Windows** [?]. |
| Fotos / documentos | [P] La ficha concentra salubridad y movimientos; la galería multimedia por animal no está documentada explícitamente [?]. |

**Lecciones de diseño:** la visión multiespecie con períodos de gestación distintos por especie, la trazabilidad con arete SINIIGA, el árbol de cruzas y la mentalidad offline-first dirigida al campo mexicano.

---

## 4. GestionGanadera (app "Gestion Ganadera", EE. UU./LATAM)

**Qué es:** app móvil "todo en uno" para administrar finca y ganado incluso sin internet, desde fincas pequeñas hasta varios miles de animales.
**Fuente principal:** ficha oficial en Google Play (`com.gestionganado.app`), descripción del desarrollador.

| Área | Hallazgos |
|---|---|
| Expediente individual | [C] Perfil por animal con arete, raza, peso, **genealogía e historial**. |
| Reproducción | [C] Celos, inseminaciones, IA a tiempo fijo (IATF), **chequeos de preñez, partos y fechas de parto estimadas**. |
| Potreros | [C] Potreros dibujados en mapa, **carga animal y rotación de pastoreo**. |
| Sanidad | [C] Tratamientos, vacunas, medicinas y **períodos de retiro**. |
| Pesos | [C] Pesajes, **ganancia diaria promedio (ADG)** y compatibilidad RFID. |
| Producción de leche | [C] Registros diarios, lactancias, curvas y calidad (fuera de alcance para cría de carne, útil como referencia). |
| Finanzas | [C] Ingresos, gastos y rentabilidad de la finca. |
| Calendario | [C] Eventos y calendario para programar y registrar todo lo que pasa en la finca. |
| Captura de datos | [C] Registro en campo sin conexión con sincronización automática al reconectar. |
| Colaboración | [C] Roles (propietario, admin, operador, veterinario) y manejo de varias fincas por cuenta. |
| Reportes / exportación | [P] Indicadores en la app; formato de exportación documentado públicamente: **no verificado** [?]. |
| Plataforma | [C] App Android (móvil); **no hay evidencia de versión de escritorio Windows** [?]. |

**Lecciones de diseño:** la integración inventario + potreros + lotes + sanidad + reproducción + insumos + finanzas + calendario como un solo sistema de administración, con roles y carga animal por potrero.

---

## 5. Corralia (Colombia)

**Qué es:** "ecosistema de gestión ganadera" creado por un ganadero, web/PWA con apps móviles, enfocado en indicadores y trazabilidad.
**Fuente principal:** corralia.com (página oficial) y entrevista en CONtexto Ganadero (oct. 2026).

| Área | Hallazgos |
|---|---|
| Alcance | [C] Control de animales, pesajes, tratamientos, procedimientos sanitarios y actividades reproductivas; movimientos entre potreros y fincas. |
| Reproducción / partos | [C] Actividades reproductivas registradas; indicador de **intervalo entre partos** y seguimiento de vientres vía indicadores. Cuenta regresiva de partos: **no documentada explícitamente** [P]. |
| Inventario genético | [C] Inventario de **pajillas de semen y embriones** y del **almacén veterinario** (insumos). |
| Indicadores | [C] Ganancia promedio de peso, mortalidad, natalidad, gastos, ventas, producción de leche, intervalo entre partos. |
| Trazabilidad / reportes | [C] La plataforma cruza la información "para entregar reportes, indicadores, trazabilidad a tiempo". Formatos de exportación: no detallados públicamente [P]. |
| Asistente | [C] "Torito", asistente virtual con IA que responde consultas (pesajes anteriores, próximos partos). |
| Captura de datos | [C] Registro desde el celular **sin conexión**; sincroniza automáticamente al recuperar señal. |
| Plataforma | [C] Web/PWA + móvil; licencia gratuita hasta 20 animales y planes de pago. **No hay app nativa de Windows** [?]. |

**Lecciones de diseño:** la organización de eventos reproductivos y seguimiento de vientres por indicadores (natalidad, intervalo entre partos, mortalidad), el inventario de insumos veterinarios y la comunicación clara de "próximos partos".

---

## Conclusión comparativa

| Dimensión | CattleMax | Herdwatch | HATOS.ai | GestionGanadera | Corralia |
|---|---|---|---|---|---|
| Modelo | Web cloud | App móvil + web | App móvil + web | App Android | Web/PWA |
| Fortaleza central | Expediente y desempeño individual | Captura rápida en campo (offline) | Trazabilidad y campo mexicano offline | Suite administrativa integral | Indicadores y seguimiento de vientres |
| Genealogía | Pedigree (plan de registro) | Familias por libro de partos | Árbol materno/paterno + cruzas | Genealogía por perfil | No evidenciada [?] |
| Reproducción | Palpaciones + fecha proyectada + historial de partos | Libro de partos digital | IA, calendario de partos, alertas | Celos→IATF→parto→fecha estimada | Eventos + intervalo entre partos |
| Sanidad | Tratamientos + EID | Medicamentos + retiros | Vacunación/desparasitación + historial | Vacunas + retiros | Tratamientos + almacén veterinario |
| Pesos | 205 días ajustado + EPD | ADG al momento | Curvas de crecimiento | ADG + RFID | GDP |
| Potreros/finanzas | Potreros, heno, equipo | Pasture by Herdwatch | Potreros | Potreros en mapa + rotación + finanzas | Movimientos entre potreros + finanzas |
| Offline | Solo en lector EID (sesiones) | Sí (móvil) | Sí (móvil, central) | Sí (móvil) | Sí (móvil) |
| Windows nativo | No (navegador) | No | No evidenciado | No | No |
| Dependencia de nube/suscripción | Sí | Sí | Sí | Sí (con funciones offline) | Sí (con funciones offline) |

**Ninguno de los cinco ofrece una aplicación nativa de Windows completamente offline con datos 100% locales.** Esa es la brecha que Agro Yaxdzonot cubre (Fase 5), integrando además genealogía navegable con detección de consanguinidad, historial reproductivo consolidado por vaca y trazabilidad permanente — capacidades que en estos sistemas están fragmentadas o atadas a suscripciones en la nube.
