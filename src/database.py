import sqlite3
import os

# Apunta a data/banco_alimentos.db sin importar desde dónde corras el script
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "banco_alimentos.db")


def inicializar_bd():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS comedores (
            id_comedor      INTEGER PRIMARY KEY,
            nombre          TEXT NOT NULL,
            ciudad          TEXT NOT NULL,
            distancia_km    REAL NOT NULL CHECK (distancia_km >= 0),
            prioridad       INTEGER NOT NULL CHECK (prioridad IN (1, 2, 3)),
            acepta_urgente  INTEGER NOT NULL CHECK (acepta_urgente IN (0, 1))
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS lotes (
            id_lote          TEXT PRIMARY KEY,
            kg_disponibles   REAL NOT NULL CHECK (kg_disponibles >= 0),
            dias_vencimiento INTEGER NOT NULL CHECK (dias_vencimiento >= 0),
            fecha_ingreso    TEXT NOT NULL
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS furgones (
            id_furgon        INTEGER PRIMARY KEY,
            placa            TEXT UNIQUE NOT NULL,
            capacidad_max_kg REAL NOT NULL CHECK (capacidad_max_kg > 0)
        );
    """)

    cursor.execute("""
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
    """)
    conn.commit()
    return conn


def registrar_catalogos(conn, furgon, comedores, lotes, fecha_hoy):
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR IGNORE INTO furgones (id_furgon, placa, capacidad_max_kg) VALUES (?, ?, ?)",
        (furgon.id_furgon, furgon.placa, furgon.capacidad_max_kg),
    )
    for c in comedores:
        cursor.execute(
            """INSERT OR IGNORE INTO comedores 
               (id_comedor, nombre, ciudad, distancia_km, prioridad, acepta_urgente)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (c.id_comedor, c.nombre, c.ciudad, c.distancia_km, c.prioridad, int(c.acepta_urgente)),
        )
    for l in lotes:
        cursor.execute(
            """INSERT OR IGNORE INTO lotes 
               (id_lote, kg_disponibles, dias_vencimiento, fecha_ingreso)
               VALUES (?, ?, ?, ?)""",
            (l.id_lote, l.kg_disponibles, l.dias_vencimiento, fecha_hoy),
        )
    conn.commit()


def guardar_despachos(conn, asignaciones, fecha_hoy, id_furgon):
    cursor = conn.cursor()
    for a in asignaciones:
        cursor.execute(
            """INSERT INTO despachos 
               (fecha_despacho, numero_viaje, id_furgon, id_comedor, id_lote, kg_entregados)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (fecha_hoy, a["numero_viaje"], id_furgon, a["comedor"].id_comedor, a["lote"].id_lote, a["kg"]),
        )
        cursor.execute(
            "UPDATE lotes SET kg_disponibles = ? WHERE id_lote = ?",
            (a["lote"].kg_disponibles, a["lote"].id_lote),
        )
    conn.commit()


def obtener_resumen_ocupacion(conn, fecha_hoy):
    cursor = conn.cursor()
    cursor.execute("""
        SELECT 
            d.numero_viaje,
            SUM(d.kg_entregados) AS kg_totales,
            f.capacidad_max_kg,
            ROUND((SUM(d.kg_entregados) / f.capacidad_max_kg) * 100, 1) AS pct_ocupacion
        FROM despachos d
        JOIN furgones f ON d.id_furgon = f.id_furgon
        WHERE d.fecha_despacho = ?
        GROUP BY d.numero_viaje, f.capacidad_max_kg;
    """, (fecha_hoy,))
    return cursor.fetchall()
    