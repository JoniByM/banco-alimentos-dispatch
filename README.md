# Banco de Alimentos: Sistema de Asignación y Despacho (POO + SQLite + Analytics)

## Vista previa del Dashboard (Power BI)

![Vista previa del Dashboard en Power BI](assets/dashboard_preview.png)

Sistema modular en Python diseñado para optimizar la asignación diaria de alimentos perecederos desde una bodega central hacia comedores comunitarios en Sabana Centro (Chía, Cajicá y Zipaquirá), priorizando el **impacto social** y reduciendo el desperdicio mediante lógica **FEFO** (*First Expired, First Out*).

Además de automatizar el despacho, incluye un flujo de analítica que ejecuta consultas SQL sobre la base de datos y exporta automáticamente un **reporte de KPIs en Excel** con una hoja por métrica.

## Problema que resuelve
Los bancos de alimentos operan con recursos limitados: oferta menor a la demanda, productos con distintas fechas de vencimiento y una flota restringida (1 furgón de 250 kg con máximo 2 viajes diarios). Este proyecto automatiza:
1. La priorización de comedores según **vulnerabilidad social** y **distancia**.
2. La asignación de lotes urgentes únicamente a comedores con capacidad de consumo inmediato.
3. El registro histórico y transaccional de cada despacho en **SQLite**.
4. La generación automática de **reportes gerenciales en Excel** a partir de consultas SQL analíticas.

## Arquitectura del Proyecto
* `src/models.py`: Modelado orientado a objetos (`Lote`, `Comedor`, `Furgon`).
* `src/database.py`: Capa de persistencia con SQLite, llaves foráneas activas y transacciones atómicas.
* `src/optimizer.py`: Algoritmo *greedy* de asignación FEFO y agrupación por capacidad de viaje.
* `src/main.py`: Script principal que ejecuta la operación diaria y guarda los despachos en `data/banco_alimentos.db`.
* `src/run_kpis.py`: Script de analítica que lee `sql/kpi_queries.sql` con `pandas` y exporta los resultados a `data/reporte_kpis.xlsx`.
* `sql/schema.sql`: Esquema relacional DDL (`CREATE TABLE`).
* `sql/kpi_queries.sql`: Consultas SQL analíticas (CTEs, `LEFT JOIN`, agregaciones condicionales).

## Tecnologías utilizadas
* **Python 3** (Programación Orientada a Objetos, `sqlite3`, `datetime`, `os`).
* **SQL / SQLite** (Diseño relacional, restricciones `CHECK`, `FOREIGN KEY`).
* **pandas & openpyxl** (Lectura directa de consultas SQL a DataFrames y exportación automática a Excel multipestaña).

## Cómo ejecutarlo localmente

1. **Clona este repositorio:**
   ```bash
   git clone [https://github.com/TU_USUARIO/banco-alimentos-dispatch.git](https://github.com/TU_USUARIO/banco-alimentos-dispatch.git)
   cd banco-alimentos-dispatch