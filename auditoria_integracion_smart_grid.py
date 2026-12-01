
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
print("AUDITORIA DE INTEGRACION - SMART GRID")
print("=" * 60)

# 1. Total de lecturas originales limpias
cursor.execute("""
    SELECT COUNT(*)
    FROM lecturas_medidores
""")

lecturas = cursor.fetchone()[0]

# 2. Total de registros integrados
cursor.execute("""
    SELECT COUNT(*)
    FROM smart_grid_integrada
""")

integradas = cursor.fetchone()[0]

print("\nLecturas originales limpias:", lecturas)
print("Registros integrados:", integradas)

print(
    "Coincidencia de registros:",
    "CORRECTA" if lecturas == integradas else "REVISAR"
)

# 3. IDs duplicados en tabla integrada
cursor.execute("""
    SELECT COUNT(*)
    FROM (
        SELECT lectura_id
        FROM smart_grid_integrada
        GROUP BY lectura_id
        HAVING COUNT(*) > 1
    )
""")

print(
    "IDs de lectura duplicados:",
    cursor.fetchone()[0]
)

# 4. Lecturas sin subestacion
cursor.execute("""
    SELECT COUNT(*)
    FROM smart_grid_integrada
    WHERE capacidad_mw IS NULL
""")

print(
    "Lecturas sin capacidad de subestacion:",
    cursor.fetchone()[0]
)

# 5. Lecturas sin informacion climatica
cursor.execute("""
    SELECT COUNT(*)
    FROM smart_grid_integrada
    WHERE registros_clima IS NULL
""")

print(
    "Lecturas sin coincidencia climatica:",
    cursor.fetchone()[0]
)

# 6. Valores extremos de temperatura
cursor.execute("""
    SELECT
        MIN(temperatura_c),
        MAX(temperatura_c),
        AVG(temperatura_c)
    FROM smart_grid_integrada
""")

print(
    "\nTemperatura minima, maxima y promedio:",
    cursor.fetchone()
)

# 7. Registros con temperatura menor a -50
cursor.execute("""
    SELECT COUNT(*)
    FROM smart_grid_integrada
    WHERE temperatura_c < -50
""")

print(
    "Temperaturas inferiores a -50 C:",
    cursor.fetchone()[0]
)

conexion.close()

print("\nAUDITORIA FINALIZADA")
