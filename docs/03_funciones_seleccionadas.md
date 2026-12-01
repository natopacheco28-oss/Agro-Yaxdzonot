# 03 · Funciones seleccionadas de cada plataforma

Qué adoptamos de cada sistema y cómo se traduce en Agro Yaxdzonot. **Un solo sistema integrado**, no cinco programas.

## De CattleMax → profundidad del expediente y desempeño
| Función adoptada | Implementación en Agro Yaxdzonot |
|---|---|
| Expediente individual como hub central | Ficha del animal con pestañas: Resumen (línea de tiempo), Genealogía, Reproducción, Sanidad, Pesos, Multimedia, Trazabilidad. |
| Historial de partos en una pantalla | Pestaña Reproducción de la vaca: tabla cronológica de todos sus partos con crías, pesos y resultado. |
| Fechas proyectadas de parto | Servicio reproductivo calcula fecha probable = fecha de monta + días de gestación de la especie (configurable). |
| Pesos y desempeño | Historial de pesos con GPD (ganancia diaria promedio) entre pesajes, por animal y por lote. |
| Actualización en grupos (multi-record update) | Captura por lotes: alta masiva de animales y eventos sanitarios/traslados aplicados a varios animales a la vez. |
| Instantáneas de gestión (snapshots) | Panel con KPIs: inventario activo por sexo/especie, preñeces, partos próximos, aplicaciones próximas. |

## De Herdwatch → captura rápida y ciclo sanitario
| Función adoptada | Implementación |
|---|---|
| Libro digital de partos (madre→cría en un flujo) | Diálogo de parto: registra parto + cría(s) con sexo, peso al nacer y estado (viva/muerta); la cría puede darse de alta como animal con madre y padre prellenados. |
| Dificultad y detalle del parto | Campo tipo de parto (normal/asistido/cesárea/distocia) y notas. |
| Medicamentos con períodos de retiro | Evento sanitario con producto, dosis, vía, lote, costo y `fecha_próxima` + `días_retiro` para alertas. |
| ADG calculado al momento | GPD automático al capturar un peso nuevo (comparado con el pesaje anterior). |
| Facilidad de captura | Formas cortas con valores por defecto, búsqueda rápida de animal por arete/nombre, y "últimos animales usados". |

## De HATOS.ai → identidad y contexto mexicano
| Función adoptada | Implementación |
|---|---|
| Areteo como identidad primaria | Campo `arete` (SINIIGA) único e indexado; búsqueda global por arete/nombre. |
| Multiespecie con períodos de gestación propios | Tabla `especies` con días de gestación configurables (Bovino 283, Caprino 150, Ovino 147, Porcino 114, Equino 340 — editables en Ajustes). |
| Árbol de cruzas | Registro de raza de madre, padre y semental (incluido semen externo) → vista de cruzamientos (combinaciones hembra×semental con conteos) y herencia de raza en crías. |
| Alertas al abrirla | Panel de inicio con alertas unificadas (partos próximos, aplicaciones sanitarias, diagnósticos pendientes). |

## De GestionGanadera → suite administrativa
| Función adoptada | Implementación |
|---|---|
| Inventario + potreros + lotes como administración | Tablas `potreros`, `lotes`; animales ubicados; vista Potreros con conteos por potrero/lote. |
| Compras y ventas con finanzas básicas | `movimientos` con tipo Compra/Venta/Traslado/Muerte, precio y contraparte; resumen de ventas del año en el panel. |
| Calendario de finca | Vista Calendario mensual unificada (partos estimados + aplicaciones sanitarias + diagnósticos pendientes). |
| Rotación/pastoreo | Historial de traslados entre potreros con fechas (movimientos), base para días de ocupación. |

## De Corralia → seguimiento de vientres e informes
| Función adoptada | Implementación |
|---|---|
| Indicadores de vientres | Resumen reproductivo por vaca: número de partos, crías vivas/muertas, intervalo entre partos promedio, peso medio al nacer. |
| "Próximos partos" siempre visible | Alerta y calendario con cuenta de días restantes por gestación activa. |
| Inventario de insumos genéticos | Campo de pajilla/raza de semen y semental externo en montas por IA (registro de cruzamientos con toros que no están en el rancho). |
| Reportes periódicos | Generador de reportes: inventario, reproductivo, sanitario y ficha individual en PDF/XLSX. |

**Resultado:** un sistema único con una sola base SQLite, una sola navegación y una sola lógica de negocio donde cada módulo alimenta a los demás (p. ej., un parto crea la cría, actualiza el estado reproductivo de la madre y queda en la línea de tiempo y el calendario).
