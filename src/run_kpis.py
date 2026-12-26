import os
import sqlite3
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "banco_alimentos.db")
SQL_PATH = os.path.join(BASE_DIR, "sql", "kpi_queries.sql")
EXCEL_PATH = os.path.join(BASE_DIR, "data", "reporte_kpis.xlsx")

# Nombres claros para las pestañas del Excel (en el mismo orden que kpi_queries.sql)
NOMBRES_HOJAS = [
    "Ocupacion_Viajes",
    "Prioridad_Social",
    "Auditoria_FEFO",
]

with open(SQL_PATH, "r", encoding="utf-8") as f:
    contenido_sql = f.read()

consultas = [q.strip() for q in contenido_sql.split(";") if q.strip()]

conn = sqlite3.connect(DB_PATH)

# ExcelWriter permite guardar varios DataFrames en distintas pestañas del mismo archivo
with pd.ExcelWriter(EXCEL_PATH, engine="openpyxl") as writer:
    indice_kpi = 0
    for query in consultas:
        lineas_codigo = [l for l in query.splitlines() if not l.strip().startswith("--")]
        if not "".join(lineas_codigo).strip():
            continue

        nombre_hoja = (
            NOMBRES_HOJAS[indice_kpi]
            if indice_kpi < len(NOMBRES_HOJAS)
            else f"KPI_{indice_kpi + 1}"
        )

        # pd.read_sql_query devuelve directamente un DataFrame limpio
        df = pd.read_sql_query(query, conn)

        print(f"\n=== {nombre_hoja.upper()} ===")
        print(df.to_string(index=False))

        # Guarda cada KPI en su propia hoja sin la columna de índice (0, 1, 2...)
        df.to_excel(writer, sheet_name=nombre_hoja, index=False)
        indice_kpi += 1

conn.close()
print(f"\nListo: reporte exportado a {EXCEL_PATH}")