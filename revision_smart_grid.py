
import os
import sqlite3

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "smart_grid_energy.db")

conexion = sqlite3.connect(DB)
cursor = conexion.cursor()

print("=" * 60)
print("REVISION DE SMART GRID ENERGY")
print("=" * 60)

cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
    ORDER BY name
""")

tablas = cursor.fetchall()

for tabla in tablas:

    nombre = tabla[0]

    print("\nTABLA:", nombre)

    cursor.execute(
        f"PRAGMA table_info('{nombre}')"
    )

    columnas = cursor.fetchall()

    for columna in columnas:
        print(
            "Columna:",
            columna[1],
            "| Tipo:",
            columna[2]
        )

    cursor.execute(
        f'SELECT COUNT(*) FROM "{nombre}"'
    )

    print("Registros:", cursor.fetchone()[0])

    cursor.execute(
        f'SELECT * FROM "{nombre}" LIMIT 5'
    )

    print("\nPrimeros 5 registros:")

    for registro in cursor.fetchall():
        print(registro)

conexion.close()

print("\nREVISION FINALIZADA")
