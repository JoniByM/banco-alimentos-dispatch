def planificar_despachos(comedores, lotes, furgon):
    """
    Asigna lotes a comedores priorizando:
    1. Prioridad social (1 -> 2 -> 3) y menor distancia.
    2. Lógica FEFO (primero los lotes con menos días antes de vencer).
    3. Regla de frescura: lotes con 1 día solo van a comedores con acepta_urgente=True.
    4. Agrupación por capacidad máxima del furgón.
    """
    comedores_ordenados = sorted(comedores, key=lambda c: (c.prioridad, c.distancia_km))
    lotes_ordenados = sorted(lotes, key=lambda l: l.dias_vencimiento)

    asignaciones = []
    numero_viaje = 1
    carga_viaje_actual = 0

    for comedor in comedores_ordenados:
        for lote in lotes_ordenados:
            if comedor.falta_kg() == 0:
                break
            if lote.kg_disponibles == 0:
                continue
            if lote.dias_vencimiento == 1 and not comedor.acepta_urgente:
                continue

            asignado = lote.descontar(comedor.falta_kg())
            comedor.kg_recibidos += asignado

            if carga_viaje_actual + asignado > furgon.capacidad_max_kg:
                numero_viaje = 2
                carga_viaje_actual = 0
            carga_viaje_actual += asignado

            asignaciones.append({
                "numero_viaje": numero_viaje,
                "comedor": comedor,
                "lote": lote,
                "kg": asignado,
            })

    return asignaciones