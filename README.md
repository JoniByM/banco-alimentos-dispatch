# Banco de Alimentos: Sistema de Asignación y Despacho (POO + SQLite)

Sistema modular en Python diseñado para optimizar la asignación diaria de alimentos perecederos desde una bodega central hacia comedores comunitarios en Sabana Centro (Chía, Cajicá y Zipaquirá), priorizando el **impacto social** y reduciendo el desperdicio mediante lógica **FEFO** (*First Expired, First Out*).

## Problema que resuelve
Los bancos de alimentos operan con recursos limitados: oferta menor a la demanda, productos con distintas fechas de vencimiento y una flota restringida (1 furgón de 250 kg con máximo 2 viajes diarios). Este proyecto automatiza:
1. La priorización de comedores según **vulnerabilidad social** y **distancia**.
2. La asignación de lotes urgentes únicamente a comedores con capacidad de consumo inmediato.
3. El registro histórico y transaccional de cada despacho en **SQLite** para análisis posterior de KPIs logísticos y sociales.

## Arquitectura del Proyecto
* `src/models.py`: Modelado orientado a objetos (`Lote`, `Comedor`, `Furgon`).
* `src/database.py`: Capa de persistencia con SQLite, llaves foráneas activas y transacciones atómicas.
* `src/optimizer.py`: Algoritmo *greedy* de asignación FEFO y agrupación por capacidad de viaje.
* `src/main.py`: Script principal de ejecución.
* `sql/kpi_queries.sql`: Consultas SQL analíticas (CTEs, `LEFT JOIN`, agregaciones condicionales).

## Tecnologías utilizadas
* **Python 3** (Programación Orientada a Objetos, `sqlite3`, `datetime`).
* **SQL / SQLite** (Diseño relacional, restricciones `CHECK`, `FOREIGN KEY`).

## Cómo ejecutarlo localmente
1. Clona este repositorio:
   ```bash
   git clone [https://github.com/TU_USUARIO/banco-alimentos-dispatch.git](https://github.com/TU_USUARIO/banco-alimentos-dispatch.git)
   cd banco-alimentos-dispatch