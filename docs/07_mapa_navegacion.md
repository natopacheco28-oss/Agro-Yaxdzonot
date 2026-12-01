# 07 · Mapa de navegación de la aplicación

Ventana principal con **barra lateral de navegación** (izquierda), **búsqueda global** (arriba: arete o nombre → abre la ficha) y **área central en pila de vistas**. Botón "Regresar" cuando se entra a una ficha.

```
AGRO YAXDZONOT
│
├── 1. Panel de inicio
│     ├── KPIs: inventario activo · hembras/machos · gestantes · partos (30 d) ·
│     │         aplicaciones sanitarias (30 d) · ventas del año
│     ├── Alertas del día (unificadas, clic → abre la ficha o el calendario)
│     └── Últimos eventos registrados
│
├── 2. Animales
│     ├── Tabla filtrable: texto (arete/nombre/raza) · especie · sexo · estado · lote · potrero
│     ├── Acciones: Nuevo animal · Captura por lotes · Editar · Registrar evento (peso/sanidad/
│     │             monta/movimiento) · Importar/Exportar Excel
│     └── Doble clic → Ficha del animal
│
├── 3. Ficha del animal (vista detalle)
│     ├── Resumen: foto · datos clave · KPIs (GPD, partos, crías) · línea de tiempo
│     ├── Genealogía: árbol de ancestros (profundidad configurable, ilimitada al navegar) ·
│     │   descendientes · hermanos/medios hermanos · línea paterna · línea materna ·
│     │   coeficiente de consanguinidad · botón "Evaluar cruzamiento"
│     ├── Reproducción: montas · diagnósticos · partos · crías · resumen consolidado
│     ├── Sanidad: eventos · próxima aplicación · registrar evento
│     ├── Pesos: tabla + gráfica de curva + GPD · registrar peso
│     ├── Multimedia: fotos (galería) · documentos/certificados · agregar/quitar/abrir
│     └── Trazabilidad: tabla completa de eventos de vida + Ficha en PDF
│
├── 4. Genealogía
│     ├── Selector de animal → árbol navegable (igual que en ficha)
│     ├── Evaluador de cruzamientos: semental × vaca → consanguinidad esperada,
│     │   ancestros comunes y advertencia de riesgo
│     └── Búsqueda de parentescos entre dos animales
│
├── 5. Reproducción
│     ├── Pestañas: Gestaciones activas (días + fecha probable) · Servicios (montas) ·
│     │   Diagnósticos · Partos · Crías · Diagnósticos pendientes
│     └── Acciones: Registrar monta · Registrar diagnóstico · Registrar parto (con crías)
│
├── 6. Sementales
│     ├── Lista de machos con estadísticas (servicios, hembras, descendencia, vivas, pérdidas)
│     ├── Detalle → ficha del semental (genealogía + descendencia)
│     └── Tabla de cruzamientos (raza hembra × raza semental, conteos)
│
├── 7. Sanidad
│     ├── Eventos filtrables (tipo, fechas, animal) · Próximas aplicaciones
│     └── Acciones: Registrar evento (individual o por varios animales)
│
├── 8. Potreros y lotes
│     ├── Potreros (nombre, superficie, animales actuales) · Lotes
│     └── Crear/editar potrero o lote · Trasladar animales (por selección o lote)
│
├── 9. Compras y ventas
│     ├── Movimientos: compras · ventas · traslados · muertes · pérdidas
│     ├── Registrar compra (alta de animal + movimiento) · Registrar venta · Traslado · Muerte
│     └── Resumen: ventas del año (cabezas y importe)
│
├── 10. Calendario (reproductivo + sanitario unificado)
│     ├── Mes navegable · celdas con eventos: partos estimados · aplicaciones próximas ·
│     │   diagnósticos pendientes
│     └── Clic en día → lista de eventos del día (clic → ficha del animal)
│
├── 11. Reportes
│     ├── Ficha individual (PDF) · Inventario (PDF/XLSX) · Reproductivo (PDF/XLSX) ·
│     │   Sanitario (XLSX) · Pesos con GPD (XLSX)
│     └── Plantilla de importación (XLSX) · Importar datos
│
└── 12. Ajustes y datos
      ├── Períodos de gestación por especie (editables)
      ├── Alertas: activación y días de anticipación · umbral de consanguinidad
      ├── Respaldo completo (ZIP) · Restaurar · Abrir carpeta de datos
      └── Importar/Exportar Excel · acerca de
```

**Principios de experiencia:** máximo 2 clics a cualquier captura frecuente; el ganadero nunca pierde el contexto (Regresar); colores de estado consistentes (verde=ok, ámbar=próximo, rojo=urgente/pérdida); textos en español de rancho, sin jerga técnica; todo funciona sin internet.
