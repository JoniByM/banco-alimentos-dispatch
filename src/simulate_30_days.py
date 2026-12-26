import random
from datetime import date, timedelta
from models import Lote, Comedor, Furgon
from database import inicializar_bd, registrar_catalogos, guardar_despachos
from optimizer import planificar_despachos


def simular_30_dias(dias=30):
    # Semilla fija para que cualquiera que corra tu repo obtenga los mismos resultados
    random.seed(42)

    conn = inicializar_bd()
    cursor = conn.cursor()

    # Limpiamos despachos y lotes previos para empezar la simulación desde cero
    cursor.execute("DELETE FROM despachos;")
    cursor.execute("DELETE FROM lotes;")
    conn.commit()

    furgon = Furgon(1, "ABC-123", 250)
    fecha_inicio = date.today() - timedelta(days=dias - 1)

    print(f"Simulando {dias} días desde {fecha_inicio.isoformat()} hasta {date.today().isoformat()}...")

    total_registros = 0

    for d in range(dias):
        fecha_actual = fecha_inicio + timedelta(days=d)
        fecha_str = fecha_actual.isoformat()

        # En fines de semana (sábado=5, domingo=6) aumenta ligeramente la demanda
        es_fin_de_semana = fecha_actual.weekday() >= 5
        factor_demanda = 1.15 if es_fin_de_semana else 1.0

        # 1. Generamos lotes con ID único por día (para respetar PRIMARY KEY en SQLite)
        lotes = [
            Lote(f"LA-{fecha_str}", round(random.uniform(110, 170), 1), 1),  # Urgente (1 día)
            Lote(f"LB-{fecha_str}", round(random.uniform(120, 180), 1), 3),  # Medio (3 días)
            Lote(f"LC-{fecha_str}", round(random.uniform(80, 140), 1), 5),   # Estable (5 días)
        ]

        # 2. Generamos comedores con demanda variable cada día
        comedores = [
            Comedor(1, "Comedor 1", "Chía", 8, round(random.uniform(150, 200) * factor_demanda, 1), prioridad=1, acepta_urgente=True),
            Comedor(2, "Comedor 2", "Cajicá", 15, round(random.uniform(130, 180) * factor_demanda, 1), prioridad=2, acepta_urgente=False),
            Comedor(3, "Comedor 3", "Zipaquirá", 28, round(random.uniform(120, 165) * factor_demanda, 1), prioridad=1, acepta_urgente=True),
        ]

        # 3. Guardamos catálogos y ejecutamos tu optimizador
        registrar_catalogos(conn, furgon, comedores, lotes, fecha_str)
        asignaciones = planificar_despachos(comedores, lotes, furgon)

        if asignaciones:
            guardar_despachos(conn, asignaciones, fecha_str, furgon.id_furgon)
            total_registros += len(asignaciones)

    conn.close()
    print(f"¡Simulación completada! Se registraron {total_registros} movimientos en la tabla 'despachos'.")


if __name__ == "__main__":
    simular_30_dias(30)
    