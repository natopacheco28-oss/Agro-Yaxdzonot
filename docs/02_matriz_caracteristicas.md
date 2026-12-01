# 02 · Matriz de características

**Leyenda:** ✔ = confirmado en fuente oficial/documentación · ◐ = parcialmente confirmado (inferido, no detallado) · ? = no verificado (sin evidencia pública) · ✗ = sin evidencia de la función · 🎯 = en Agro Yaxdzonot, implementado.

> Regla de honestidad: **no se inventó ninguna función.** Las celdas `?` y `✗` señalan donde la información pública no basta para confirmar.

| # | Característica | CattleMax | Herdwatch | HATOS.ai | GestionGanadera | Corralia | Agro Yaxdzonot |
|---|---|---|---|---|---|---|---|
| 1 | Registro individual de animales | ✔ (ficha con ID visual+EID) | ✔ (perfil por animal) | ✔ (areteo SINIIGA) | ✔ (perfil con arete, raza, peso) | ✔ (control de animales) | 🎯 |
| 2 | Árbol genealógico | ◐ (pedigree, plan registrado) | ◐ (familias por libro de partos) | ✔ (árbol materno/paterno) | ✔ (genealogía en perfil) | ? | 🎯 (navegable, ilimitado) |
| 3 | Profundidad de generaciones | ? (no documentada) | ? | ? (no documentada) | ? | ? | 🎯 (ilimitada según registros) |
| 4 | Historial de padres y madres | ✔ (pedigree/padres en registro) | ◐ (madre y semental en parto) | ✔ (líneas materna/paterna) | ✔ (genealogía) | ? | 🎯 |
| 5 | Historial de descendencia | ✔ (toda la descendencia en una pantalla) | ◐ (crías desde la madre) | ◐ (selección genética del hato) | ✔ (historial) | ? | 🎯 |
| 6 | Registro de crías por vaca | ✔ (calving history completa) | ✔ (libro digital de partos) | ◐ (crianza de becerros) | ◐ (partos) | ◐ | 🎯 (tabla cronológica) |
| 7 | Control de sementales | ✔ (registro; semen y embriones en plan registrado) | ◐ (semental en parto) | ◐ | ◐ | ◐ (pajillas/embriones) | 🎯 (expediente de semental) |
| 8 | Registro de montas | ✔ (breeding records) | ✔ (breeding records) | ✔ (monta e IA) | ✔ (celos, servicios, IATF) | ✔ (actividades reproductivas) | 🎯 |
| 9 | Inseminación artificial | ◐ (semen/embriones) | ◐ | ✔ (IA con datos de semen y técnico) | ✔ (inseminaciones, IATF) | ◐ (pajillas) | 🎯 |
| 10 | Diagnóstico de gestación | ✔ (pregnancy checks) | ◐ (preg checks en flujo) | ◐ (tasa de concepción) | ✔ (pregnancy checks) | ◐ | 🎯 (por monta, con método) |
| 11 | Cálculo de fecha probable de parto | ✔ (projected calving dates) | ◐ (due dates) | ◐ (calendario de partos) | ✔ (due dates) | ◐ (próximos partos) | 🎯 (auto por especie) |
| 12 | Historial de partos | ✔ (todo en una pantalla) | ✔ (libro de partos) | ◐ | ✔ (calvings) | ◐ (intervalo entre partos) | 🎯 |
| 13 | Control sanitario | ✔ (health records) | ✔ (tratamientos) | ✔ (control del hato) | ✔ (tratamientos) | ✔ | 🎯 |
| 14 | Vacunas y desparasitaciones | ✔ | ✔ (libro de medicinas) | ✔ (explícito) | ✔ | ✔ | 🎯 |
| 15 | Tratamientos y medicamentos | ✔ | ✔ (+ períodos de retiro) | ✔ (historial médico por animal) | ✔ (+ retiros) | ✔ (+ almacén veterinario) | 🎯 |
| 16 | Historial de pesos | ✔ | ✔ | ✔ (pesaje periódico) | ✔ | ✔ (pesajes) | 🎯 |
| 17 | Ganancia diaria promedio | ✔ (peso 205 días ajustado) | ✔ (ADG al momento) | ◐ (curvas de crecimiento) | ✔ (ADG) | ✔ (GDP) | 🎯 (GPD por animal/lote) |
| 18 | Fotografías y documentos | ✔ (photos & documents) | ? | ? | ? | ? | 🎯 (multimedia local) |
| 19 | Inventario de animales | ✔ (snapshots por categoría) | ◐ | ✔ | ✔ (inventario) | ✔ | 🎯 |
| 20 | Compras y ventas | ✔ | ◐ | ◐ (hasta la venta) | ✔ (finanzas) | ✔ (ventas) | 🎯 (con movimientos) |
| 21 | Potreros y movimientos | ✔ (movimientos automáticos) | ✔ (Pasture by Herdwatch) | ◐ (movimientos) | ✔ (mapa, carga, rotación) | ✔ (movimientos entre potreros) | 🎯 (+ lotes) |
| 22 | Calendario y notificaciones | ✔ (upcoming events, snapshots) | ? | ✔ (calendario de partos + alertas) | ✔ (events & calendar) | ◐ (próximos partos) | 🎯 (calendario unificado) |
| 23 | Reportes PDF y Excel | ✔ (reportes, exportación) | ✔ (farm assurance) | ◐ (reportes básicos/avanzados) | ? | ◐ | 🎯 (PDF + XLSX + importación) |
| 24 | Funcionamiento sin internet | ◐ (solo lector EID; el sistema es web) | ✔ (app móvil offline) | ✔ (offline-first) | ✔ (app offline + sync) | ✔ (PWA offline) | 🎯 (100% local, sin nube) |
| 25 | Facilidad de uso | ✔ ("simplicity") | ✔ (captura en segundos) | ✔ ("desde el primer día") | ✔ | ✔ (creado por ganadero) | 🎯 (UI orientada al rancho) |
| 26 | Compatibilidad con Windows | ◐ (web en navegador; sin app nativa actual) | ◐ (web en navegador) | ? (no evidenciada) | ✗ (Android) | ◐ (navegador/PWA) | 🎯 (nativa, PySide6) |
| 27 | Trazabilidad permanente / sin pérdida de historial | ◐ (cloud) | ◐ (cloud) | ✔ (SINIIGA, NOM-033) | ◐ (historial) | ✔ (trazabilidad) | 🎯 (nunca se elimina historia automáticamente) |
| 28 | Datos 100% locales / sin suscripción | ✗ (suscripción cloud) | ✗ (suscripción) | ✗ (suscripción MXN) | ◐ (app + sync a la nube) | ✗ (planes de pago) | 🎯 (SQLite local, sin servidores) |

**Nota metodológica:** cada celda se basa en las fuentes citadas en `01_comparativa_funcional.md`. Las celdas `?` no implican que el sistema no tenga la función: implican que **no fue posible verificarla** en material público a la fecha del análisis (2026-12-01).
