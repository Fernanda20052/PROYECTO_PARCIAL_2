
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
print("AUDITORIA DE RELACIONES - SMART GRID")
print("=" * 60)

# 1. Duplicados exactos en lecturas
cursor.execute("""
    SELECT COUNT(*)
    FROM (
        SELECT lectura_id
        FROM lecturas_medidores
        GROUP BY lectura_id
        HAVING COUNT(*) > 1
    )
""")

print("\nIDs de lecturas repetidos:", cursor.fetchone()[0])

# 2. Lecturas sin subestacion relacionada
cursor.execute("""
    SELECT COUNT(*)
    FROM lecturas_medidores l
    LEFT JOIN subestaciones s
        ON l.substation_id = s.substation_id
    WHERE s.substation_id IS NULL
""")

print("Lecturas sin subestacion:", cursor.fetchone()[0])

# 3. IDs de subestaciones duplicados
cursor.execute("""
    SELECT COUNT(*)
    FROM (
        SELECT substation_id
        FROM subestaciones
        GROUP BY substation_id
        HAVING COUNT(*) > 1
    )
""")

print("IDs de subestaciones duplicados:", cursor.fetchone()[0])

# 4. Claves de clima repetidas
cursor.execute("""
    SELECT COUNT(*)
    FROM (
        SELECT zona, hora_idx
        FROM telemetria_clima
        WHERE zona IS NOT NULL
        GROUP BY zona, hora_idx
        HAVING COUNT(*) > 1
    )
""")

print("Combinaciones zona-hora repetidas en clima:",
      cursor.fetchone()[0])

# 5. Lecturas que encuentran clima
cursor.execute("""
    SELECT COUNT(*)
    FROM lecturas_medidores l
    INNER JOIN telemetria_clima c
        ON LOWER(TRIM(l.zona)) = LOWER(TRIM(c.zona))
        AND l.hora_idx = c.hora_idx
""")

print("Lecturas con coincidencia climatica:", cursor.fetchone()[0])

# 6. Lecturas sin coincidencia climatica
cursor.execute("""
    SELECT COUNT(*)
    FROM lecturas_medidores l
    LEFT JOIN telemetria_clima c
        ON LOWER(TRIM(l.zona)) = LOWER(TRIM(c.zona))
        AND l.hora_idx = c.hora_idx
    WHERE c.clima_id IS NULL
""")

print("Lecturas sin coincidencia climatica:", cursor.fetchone()[0])

conexion.close()

print("\nAUDITORIA FINALIZADA")
