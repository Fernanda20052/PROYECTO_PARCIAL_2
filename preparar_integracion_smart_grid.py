
import os
import sqlite3

BASE = os.path.dirname(os.path.abspath(__file__))

DB = os.path.join(
    BASE,
    "smart_grid_energy_limpia.db"
)

conexion = sqlite3.connect(DB)
cursor = conexion.cursor()

print("=" * 60)
print("PREPARACION PARA INTEGRACION - SMART GRID")
print("=" * 60)

# 1. Eliminar IDs de lectura repetidos
cursor.execute("""
    DELETE FROM lecturas_medidores
    WHERE rowid NOT IN (
        SELECT MIN(rowid)
        FROM lecturas_medidores
        GROUP BY lectura_id
    )
""")

print("Lecturas repetidas eliminadas:", cursor.rowcount)

# 2. Crear tabla climática resumida
cursor.execute("""
    DROP TABLE IF EXISTS telemetria_clima_resumida
""")

cursor.execute("""
    CREATE TABLE telemetria_clima_resumida AS
    SELECT
        LOWER(TRIM(zona)) AS zona,
        hora_idx,
        AVG(temperatura_c) AS temperatura_c,
        AVG(humedad_pct) AS humedad_pct,
        AVG(velocidad_viento) AS velocidad_viento,
        COUNT(*) AS registros_clima
    FROM telemetria_clima
    WHERE zona IS NOT NULL
    GROUP BY LOWER(TRIM(zona)), hora_idx
""")

print("Tabla climática resumida creada.")

# 3. Verificar claves únicas
cursor.execute("""
    SELECT COUNT(*)
    FROM (
        SELECT lectura_id
        FROM lecturas_medidores
        GROUP BY lectura_id
        HAVING COUNT(*) > 1
    )
""")

print("IDs de lectura repetidos restantes:", cursor.fetchone()[0])

cursor.execute("""
    SELECT COUNT(*)
    FROM (
        SELECT zona, hora_idx
        FROM telemetria_clima_resumida
        GROUP BY zona, hora_idx
        HAVING COUNT(*) > 1
    )
""")

print("Claves climáticas repetidas:", cursor.fetchone()[0])

conexion.commit()
conexion.close()

print("\nPREPARACION FINALIZADA")
