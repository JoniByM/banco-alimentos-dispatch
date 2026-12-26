-- Esquema Relacional: Banco de Alimentos (Sabana Centro)
-- Motor: SQLite (compatible con PostgreSQL/MySQL con ajustes menores)

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS comedores (
    id_comedor      INTEGER PRIMARY KEY,
    nombre          TEXT NOT NULL,
    ciudad          TEXT NOT NULL,
    distancia_km    REAL NOT NULL CHECK (distancia_km >= 0),
    prioridad       INTEGER NOT NULL CHECK (prioridad IN (1, 2, 3)), -- 1=Alta, 2=Media, 3=Baja
    acepta_urgente  INTEGER NOT NULL CHECK (acepta_urgente IN (0, 1))
);

CREATE TABLE IF NOT EXISTS lotes (
    id_lote          TEXT PRIMARY KEY,
    kg_disponibles   REAL NOT NULL CHECK (kg_disponibles >= 0),
    dias_vencimiento INTEGER NOT NULL CHECK (dias_vencimiento >= 0),
    fecha_ingreso    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS furgones (
    id_furgon        INTEGER PRIMARY KEY,
    placa            TEXT UNIQUE NOT NULL,
    capacidad_max_kg REAL NOT NULL CHECK (capacidad_max_kg > 0)
);

CREATE TABLE IF NOT EXISTS despachos (
    id_despacho    INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha_despacho TEXT NOT NULL,
    numero_viaje   INTEGER NOT NULL CHECK (numero_viaje IN (1, 2)),
    id_furgon      INTEGER NOT NULL,
    id_comedor     INTEGER NOT NULL,
    id_lote        TEXT NOT NULL,
    kg_entregados  REAL NOT NULL CHECK (kg_entregados > 0),
    FOREIGN KEY (id_furgon)  REFERENCES furgones(id_furgon),
    FOREIGN KEY (id_comedor) REFERENCES comedores(id_comedor),
    FOREIGN KEY (id_lote)    REFERENCES lotes(id_lote)
);