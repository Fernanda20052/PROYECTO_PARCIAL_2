
import sqlite3

conexion = sqlite3.connect("smart_grid_energy_limpia.db")

print("=" * 55)
print("TABLAS DISPONIBLES - SMART GRID ENERGY")
print("=" * 55)

tablas = conexion.execute("""
SELECT name
FROM sqlite_master
WHERE type = 'table'
ORDER BY name
""").fetchall()

for tabla in tablas:
    nombre = tabla[0]

    print(f"\nTabla: {nombre}")

    columnas = conexion.execute(
        f"PRAGMA table_info([{nombre}])"
    ).fetchall()

    for columna in columnas:
        print(f"  - {columna[1]} ({columna[2]})")

    cantidad = conexion.execute(
        f"SELECT COUNT(*) FROM [{nombre}]"
    ).fetchone()[0]

    print("  Registros:", f"{cantidad:,}")

conexion.close()
