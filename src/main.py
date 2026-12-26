import sqlite3
from datetime import date

# ==========================================
# 1. TUS CLASES (POO)
# ==========================================
class Lote:
    def __init__(self, id_lote, kg_disponibles, dias_vencimiento):
        self.id_lote = id_lote
        self.kg_disponibles = kg_disponibles
        self.dias_vencimiento = dias_vencimiento

    def descontar(self, kg):
        entregado = min(kg, self.kg_disponibles)
        self.kg_disponibles -= entregado
        return entregado


class Comedor:
    def __init__(self, id_comedor, nombre, ciudad, distancia_km, demanda_kg, prioridad, acepta_urgente):
        self.id_comedor = id_comedor
        self.nombre = nombre
        self.ciudad = ciudad
        self.distancia_km = distancia_km
        self.demanda_kg = demanda_kg
        self.prioridad = prioridad
        self.acepta_urgente = acepta_urgente
        self.kg_recibidos = 0

    def falta_kg(self):
        return self.demanda_kg - self.kg_recibidos


class Furgon:
    def __init__(self, id_furgon, placa, capacidad_max_kg):
        self.id_furgon = id_furgon
        self.placa = placa
        self.capacidad_max_kg = capacidad_max_kg


# ==========================================
# 2. CONFIGURACIÓN DE LA BASE DE DATOS SQLITE
# ==========================================
DB_NAME = "banco_alimentos.db"

def inicializar_bd():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    # Activar validación de llaves foráneas en SQLite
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


# ==========================================
# 3. CARGAR DATOS, EJECUTAR Y GUARDAR
# ==========================================
def ejecutar_operacion():
    conn = inicializar_bd()
    cursor = conn.cursor()
    hoy = date.today().isoformat()

    # Creamos los objetos del día
    furgon = Furgon(1, "ABC-123", 250)
    lotes = [
        Lote("Lote A", 150, 1),
        Lote("Lote B", 150, 3),
        Lote("Lote C", 100, 5),
    ]
    comedores = [
        Comedor(1, "Comedor 1", "Chía", 8, 180, prioridad=1, acepta_urgente=True),
        Comedor(2, "Comedor 2", "Cajicá", 15, 160, prioridad=2, acepta_urgente=False),
        Comedor(3, "Comedor 3", "Zipaquirá", 28, 140, prioridad=1, acepta_urgente=True),
    ]

    # Insertamos catálogos base (INSERT OR IGNORE evita error si ya existen)
    cursor.execute(
        "INSERT OR IGNORE INTO furgones (id_furgon, placa, capacidad_max_kg) VALUES (?, ?, ?)",
        (furgon.id_furgon, furgon.placa, furgon.capacidad_max_kg)
    )
    for c in comedores:
        cursor.execute(
            """INSERT OR IGNORE INTO comedores 
               (id_comedor, nombre, ciudad, distancia_km, prioridad, acepta_urgente)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (c.id_comedor, c.nombre, c.ciudad, c.distancia_km, c.prioridad, int(c.acepta_urgente))
        )
    for l in lotes:
        cursor.execute(
            """INSERT OR IGNORE INTO lotes 
               (id_lote, kg_disponibles, dias_vencimiento, fecha_ingreso)
               VALUES (?, ?, ?, ?)""",
            (l.id_lote, l.kg_disponibles, l.dias_vencimiento, hoy)
        )

    # Ordenamos según TU lógica (Prioridad -> Distancia | FEFO)
    comedores.sort(key=lambda c: (c.prioridad, c.distancia_km))
    lotes.sort(key=lambda l: l.dias_vencimiento)

    print("=== EJECUTANDO Y GUARDANDO DESPACHOS EN SQLITE ===")
    numero_viaje = 1
    carga_viaje_actual = 0

    for comedor in comedores:
        for lote in lotes:
            if comedor.falta_kg() == 0:
                break
            if lote.kg_disponibles == 0:
                continue
            if lote.dias_vencimiento == 1 and not comedor.acepta_urgente:
                continue

            asignado = lote.descontar(comedor.falta_kg())
            comedor.kg_recibidos += asignado

            # Si esta carga no cabe en el viaje 1, pasamos al viaje 2
            if carga_viaje_actual + asignado > furgon.capacidad_max_kg:
                numero_viaje = 2
                carga_viaje_actual = 0
            carga_viaje_actual += asignado

            # 1) Guardamos la transacción en la tabla despachos
            cursor.execute(
                """INSERT INTO despachos 
                   (fecha_despacho, numero_viaje, id_furgon, id_comedor, id_lote, kg_entregados)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (hoy, numero_viaje, furgon.id_furgon, comedor.id_comedor, lote.id_lote, asignado)
            )
            # 2) Actualizamos el inventario real en la tabla lotes
            cursor.execute(
                "UPDATE lotes SET kg_disponibles = ? WHERE id_lote = ?",
                (lote.kg_disponibles, lote.id_lote)
            )

            print(f"[Viaje {numero_viaje}] {comedor.nombre} ({comedor.ciudad}) <- {asignado} kg de {lote.id_lote}")

    # Confirmamos todos los cambios de una vez (Transacción atómica)
    conn.commit()

    # ==========================================
    # 4. CONSULTA DE VERIFICACIÓN DIRECTO DE LA BD
    # ==========================================
    print("\n=== REPORTE DE OCUPACIÓN POR VIAJE (DESDE SQL) ===")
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
    """, (hoy,))

    for fila in cursor.fetchall():
        print(f"Viaje {fila[0]}: {fila[1]} / {fila[2]} kg ({fila[3]}% de ocupación)")

    conn.close()

if __name__ == "__main__":
    ejecutar_operacion()