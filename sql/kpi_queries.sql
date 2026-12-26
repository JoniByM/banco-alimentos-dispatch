-- Consultas Analíticas (KPIs Logísticos y de Impacto Social)

-- 1. Porcentaje de ocupación por viaje (Detecta capacidad ociosa del furgón)
SELECT 
    d.fecha_despacho,
    d.numero_viaje,
    SUM(d.kg_entregados) AS kg_totales_viaje,
    f.capacidad_max_kg,
    ROUND((SUM(d.kg_entregados) / f.capacidad_max_kg) * 100, 1) AS porcentaje_ocupacion
FROM despachos d
JOIN furgones f ON d.id_furgon = f.id_furgon
GROUP BY d.fecha_despacho, d.numero_viaje, f.capacidad_max_kg
ORDER BY d.fecha_despacho DESC, porcentaje_ocupacion ASC;

-- 2. Auditoría de prioridad social (Detecta comedores de prioridad alta con menor cobertura)
SELECT 
    c.nombre,
    c.ciudad,
    COALESCE(SUM(d.kg_entregados), 0) AS total_kg_recibidos
FROM comedores c
LEFT JOIN despachos d ON c.id_comedor = d.id_comedor
WHERE c.prioridad = 1
GROUP BY c.id_comedor, c.nombre, c.ciudad
ORDER BY total_kg_recibidos ASC;

-- 3. Porcentaje de alimentos urgentes (vencimiento en 1 día) salvados con lógica FEFO
WITH resumen_entregas AS (
    SELECT 
        SUM(d.kg_entregados) AS total_kg,
        SUM(CASE WHEN l.dias_vencimiento = 1 THEN d.kg_entregados ELSE 0 END) AS kg_urgentes
    FROM despachos d
    JOIN lotes l ON d.id_lote = l.id_lote
)
SELECT 
    total_kg,
    kg_urgentes,
    ROUND((kg_urgentes * 100.0) / total_kg, 2) AS pct_urgente_salvado
FROM resumen_entregas;
