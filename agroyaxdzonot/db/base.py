"""Capa de datos: conexión SQLite, esquema completo y semillas.

El DDL es idempotente y versionado (`configuracion.version_esquema`), de modo
que las actualizaciones futuras puedan migrar sin perder el historial.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, List, Optional

from agroyaxdzonot import config

DDL = """
CREATE TABLE IF NOT EXISTS especies (
    id INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL UNIQUE,
    dias_gestacion INTEGER NOT NULL DEFAULT 283
);

CREATE TABLE IF NOT EXISTS potreros (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL UNIQUE,
    superficie_ha REAL,
    tipo TEXT,
    notas TEXT,
    activo INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS lotes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL UNIQUE,
    descripcion TEXT,
    activo INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS animales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    arete TEXT UNIQUE,
    nombre TEXT,
    especie_id INTEGER NOT NULL REFERENCES especies(id),
    raza TEXT,
    sexo TEXT NOT NULL CHECK (sexo IN ('H','M')),
    fecha_nacimiento DATE,
    origen TEXT,
    procedencia TEXT,
    madre_id INTEGER REFERENCES animales(id) ON DELETE SET NULL,
    padre_id INTEGER REFERENCES animales(id) ON DELETE SET NULL,
    lote_id INTEGER REFERENCES lotes(id) ON DELETE SET NULL,
    potrero_id INTEGER REFERENCES potreros(id) ON DELETE SET NULL,
    estado TEXT NOT NULL DEFAULT 'Activo',
    fecha_estado DATE,
    motivo_salida TEXT,
    caracteristicas TEXT,
    notas TEXT,
    fecha_registro DATE NOT NULL,
    foto TEXT
);
CREATE INDEX IF NOT EXISTS idx_animales_especie ON animales(especie_id);
CREATE INDEX IF NOT EXISTS idx_animales_madre ON animales(madre_id);
CREATE INDEX IF NOT EXISTS idx_animales_padre ON animales(padre_id);
CREATE INDEX IF NOT EXISTS idx_animales_estado ON animales(estado);

CREATE TABLE IF NOT EXISTS montas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hembra_id INTEGER NOT NULL REFERENCES animales(id),
    semental_id INTEGER REFERENCES animales(id) ON DELETE SET NULL,
    semental_externo TEXT,
    fecha_monta DATE NOT NULL,
    tipo TEXT NOT NULL DEFAULT 'Monta natural',
    pajilla TEXT,
    raza_semen TEXT,
    inseminador TEXT,
    notas TEXT
);
CREATE INDEX IF NOT EXISTS idx_montas_hembra ON montas(hembra_id);
CREATE INDEX IF NOT EXISTS idx_montas_semental ON montas(semental_id);
CREATE INDEX IF NOT EXISTS idx_montas_fecha ON montas(fecha_monta);

CREATE TABLE IF NOT EXISTS diagnosticos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    monta_id INTEGER NOT NULL REFERENCES montas(id),
    hembra_id INTEGER NOT NULL REFERENCES animales(id),
    fecha DATE NOT NULL,
    resultado TEXT NOT NULL CHECK (resultado IN ('Positiva','Negativa','Dudosa','Repetida')),
    metodo TEXT,
    dias_gestacion REAL,
    notas TEXT
);
CREATE INDEX IF NOT EXISTS idx_diag_monta ON diagnosticos(monta_id);
CREATE INDEX IF NOT EXISTS idx_diag_hembra ON diagnosticos(hembra_id);

CREATE TABLE IF NOT EXISTS partos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hembra_id INTEGER NOT NULL REFERENCES animales(id),
    monta_id INTEGER REFERENCES montas(id) ON DELETE SET NULL,
    semental_id INTEGER REFERENCES animales(id) ON DELETE SET NULL,
    fecha_parto DATE NOT NULL,
    tipo_parto TEXT,
    asistencia TEXT,
    notas TEXT
);
CREATE INDEX IF NOT EXISTS idx_partos_hembra ON partos(hembra_id);
CREATE INDEX IF NOT EXISTS idx_partos_fecha ON partos(fecha_parto);

CREATE TABLE IF NOT EXISTS crias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    parto_id INTEGER NOT NULL REFERENCES partos(id),
    animal_id INTEGER REFERENCES animales(id) ON DELETE SET NULL,
    arete TEXT,
    nombre TEXT,
    sexo TEXT CHECK (sexo IN ('H','M') OR sexo IS NULL),
    peso_nacimiento REAL,
    estado TEXT NOT NULL DEFAULT 'Viva' CHECK (estado IN ('Viva','Muerta','Desconocido')),
    destino TEXT,
    notas TEXT
);
CREATE INDEX IF NOT EXISTS idx_crias_parto ON crias(parto_id);

CREATE TABLE IF NOT EXISTS pesos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    animal_id INTEGER NOT NULL REFERENCES animales(id),
    fecha DATE NOT NULL,
    peso_kg REAL NOT NULL,
    condicion_corporal REAL,
    notas TEXT
);
CREATE INDEX IF NOT EXISTS idx_pesos_animal ON pesos(animal_id, fecha);

CREATE TABLE IF NOT EXISTS eventos_sanidad (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    animal_id INTEGER NOT NULL REFERENCES animales(id),
    fecha DATE NOT NULL,
    tipo TEXT NOT NULL,
    concepto TEXT NOT NULL,
    producto TEXT,
    dosis TEXT,
    via TEXT,
    lote_producto TEXT,
    veterinario TEXT,
    costo REAL,
    dias_retiro INTEGER,
    fecha_proxima DATE,
    estado TEXT NOT NULL DEFAULT 'Completado',
    notas TEXT
);
CREATE INDEX IF NOT EXISTS idx_sanidad_animal ON eventos_sanidad(animal_id);
CREATE INDEX IF NOT EXISTS idx_sanidad_proxima ON eventos_sanidad(fecha_proxima);

CREATE TABLE IF NOT EXISTS movimientos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    animal_id INTEGER NOT NULL REFERENCES animales(id),
    fecha DATE NOT NULL,
    tipo TEXT NOT NULL,
    potrero_origen_id INTEGER REFERENCES potreros(id) ON DELETE SET NULL,
    potrero_destino_id INTEGER REFERENCES potreros(id) ON DELETE SET NULL,
    lote_destino_id INTEGER REFERENCES lotes(id) ON DELETE SET NULL,
    contraparte TEXT,
    precio REAL,
    peso_venta REAL,
    motivo TEXT,
    notas TEXT
);
CREATE INDEX IF NOT EXISTS idx_mov_animal ON movimientos(animal_id);
CREATE INDEX IF NOT EXISTS idx_mov_fecha ON movimientos(fecha);
CREATE INDEX IF NOT EXISTS idx_mov_tipo ON movimientos(tipo);

CREATE TABLE IF NOT EXISTS multimedia (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    animal_id INTEGER NOT NULL REFERENCES animales(id),
    tipo TEXT NOT NULL DEFAULT 'Fotografía',
    archivo TEXT NOT NULL,
    descripcion TEXT,
    fecha DATE,
    fecha_registro DATE NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_media_animal ON multimedia(animal_id);

CREATE TABLE IF NOT EXISTS alertas_config (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    clave TEXT NOT NULL UNIQUE,
    dias_anticipacion INTEGER NOT NULL DEFAULT 30,
    activa INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS configuracion (
    clave TEXT PRIMARY KEY,
    valor TEXT
);
"""


SEMILLAS_ESPECIES = [
    ("Bovino", 283),
    ("Caprino", 150),
    ("Ovino", 147),
    ("Porcino", 114),
    ("Equino", 340),
]

SEMILLAS_ALERTAS = [
    ("parto_proximo", 30, 1),
    ("sanidad_proxima", 21, 1),
    ("diagnostico_pendiente", 45, 1),
]

SEMILLAS_CONFIG = [
    ("version_esquema", "1"),
    ("umbral_consanguinidad", "0.03125"),
    ("moneda", "MXN"),
]


class BaseDatos:
    """Conexión SQLite con esquema propio y helpers de consulta."""

    def __init__(self, ruta: Optional[Path] = None):
        self.ruta = Path(ruta) if ruta else config.ruta_bd()
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        self.con = sqlite3.connect(str(self.ruta))
        self.con.row_factory = sqlite3.Row
        self.con.execute("PRAGMA foreign_keys=ON")
        self.con.execute("PRAGMA journal_mode=WAL")
        self._crear_esquema()
        self._sembrar()

    # ---------- infraestructura ----------
    def _crear_esquema(self) -> None:
        self.con.executescript(DDL)
        self.con.commit()

    def _sembrar(self) -> None:
        c = self.con.cursor()
        for nombre, dias in SEMILLAS_ESPECIES:
            c.execute(
                "INSERT OR IGNORE INTO especies (nombre, dias_gestacion) VALUES (?,?)",
                (nombre, dias),
            )
        for clave, dias, activa in SEMILLAS_ALERTAS:
            c.execute(
                "INSERT OR IGNORE INTO alertas_config (clave, dias_anticipacion, activa) VALUES (?,?,?)",
                (clave, dias, activa),
            )
        for clave, valor in SEMILLAS_CONFIG:
            c.execute(
                "INSERT OR IGNORE INTO configuracion (clave, valor) VALUES (?,?)",
                (clave, valor),
            )
        self.con.commit()

    def version_esquema(self) -> int:
        fila = self.uno("SELECT valor FROM configuracion WHERE clave='version_esquema'")
        return int(fila["valor"]) if fila else 1

    # ---------- consultas ----------
    def ejecutar(self, sql: str, params: tuple = ()) -> sqlite3.Cursor:
        cur = self.con.execute(sql, params)
        self.con.commit()
        return cur

    def uno(self, sql: str, params: tuple = ()) -> Optional[dict]:
        fila = self.con.execute(sql, params).fetchone()
        return dict(fila) if fila is not None else None

    def todos(self, sql: str, params: tuple = ()) -> List[dict]:
        return [dict(f) for f in self.con.execute(sql, params).fetchall()]

    def escalar(self, sql: str, params: tuple = ()) -> Any:
        fila = self.con.execute(sql, params).fetchone()
        return fila[0] if fila is not None else None

    def transaccion(self) -> "sqlite3.Connection":
        """Devuelve la conexión para usarla con `with` (transacción atómica)."""
        return self.con

    def cerrar(self) -> None:
        try:
            self.con.close()
        except Exception:
            pass


# ---------------------------------------------------------------------------
# Acceso global a la base de datos activa (una sola por proceso)
_bd: Optional[BaseDatos] = None


def abrir(ruta: Optional[Path] = None) -> BaseDatos:
    """Abre (o reabre) la base de datos activa."""
    global _bd
    if _bd is not None:
        _bd.cerrar()
    _bd = BaseDatos(ruta)
    return _bd


def bd() -> BaseDatos:
    """Devuelve la base de datos activa, abriendo la por defecto si no hay."""
    global _bd
    if _bd is None:
        _bd = BaseDatos()
    return _bd


def cerrar() -> None:
    global _bd
    if _bd is not None:
        _bd.cerrar()
        _bd = None
