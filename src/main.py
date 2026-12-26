from datetime import date
from models import Lote, Comedor, Furgon
from database import inicializar_bd, registrar_catalogos, guardar_despachos, obtener_resumen_ocupacion
from optimizer import planificar_despachos


def main():
    hoy = date.today().isoformat()

    # 1. Datos de entrada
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

    # 2. Preparar base de datos y catálogos
    conn = inicializar_bd()
    registrar_catalogos(conn, furgon, comedores, lotes, hoy)

    # 3. Ejecutar algoritmo de optimización
    asignaciones = planificar_despachos(comedores, lotes, furgon)

    print("=== PLAN DE DESPACHO ===")
    for a in asignaciones:
        print(f"[Viaje {a['numero_viaje']}] {a['comedor'].nombre} ({a['comedor'].ciudad}) <- {a['kg']} kg de {a['lote'].id_lote}")

    # 4. Guardar resultados en SQLite
    guardar_despachos(conn, asignaciones, hoy, furgon.id_furgon)

    # 5. Consultar KPI de ocupación desde SQLite
    print("\n=== REPORTE DE OCUPACIÓN POR VIAJE (DESDE SQL) ===")
    for num_viaje, kg_totales, cap_max, pct in obtener_resumen_ocupacion(conn, hoy):
        print(f"Viaje {num_viaje}: {kg_totales} / {cap_max} kg ({pct}% de ocupación)")

    conn.close()


if __name__ == "__main__":
    main()