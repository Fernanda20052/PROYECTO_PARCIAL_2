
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
print("CORRECCION DE VALORES CENTINELA - SMART GRID")
print("=" * 60)

# Revisar temperatura antes de corregir
cursor.execute("""
    SELECT COUNT(*)
    FROM telemetria_clima
    WHERE temperatura_c IN (-999, 999999.9)
""")

centinelas = cursor.fetchone()[0]

print("\nCentinelas de temperatura:", centinelas)

# Reemplazar valores centinela por NULL
cursor.execute("""
    UPDATE telemetria_clima
    SET temperatura_c = NULL
    WHERE temperatura_c IN (-999, 999999.9)
""")

print("Temperaturas corregidas:", cursor.rowcount)

# Recalcular tabla climática resumida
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

# Actualizar la tabla integrada
cursor.execute("""
    UPDATE smart_grid_integrada
    SET
        temperatura_c = (
            SELECT c.temperatura_c
            FROM telemetria_clima_resumida c
            WHERE c.zona = LOWER(TRIM(smart_grid_integrada.zona))
            AND c.hora_idx = smart_grid_integrada.hora_idx
        ),
        humedad_pct = (
            SELECT c.humedad_pct
            FROM telemetria_clima_resumida c
            WHERE c.zona = LOWER(TRIM(smart_grid_integrada.zona))
            AND c.hora_idx = smart_grid_integrada.hora_idx
        ),
        velocidad_viento = (
            SELECT c.velocidad_viento
            FROM telemetria_clima_resumida c
            WHERE c.zona = LOWER(TRIM(smart_grid_integrada.zona))
            AND c.hora_idx = smart_grid_integrada.hora_idx
        ),
        registros_clima = (
            SELECT c.registros_clima
            FROM telemetria_clima_resumida c
            WHERE c.zona = LOWER(TRIM(smart_grid_integrada.zona))
            AND c.hora_idx = smart_grid_integrada.hora_idx
        )
""")

conexion.commit()

# Verificar temperatura después de corregir
cursor.execute("""
    SELECT
        MIN(temperatura_c),
        MAX(temperatura_c),
        AVG(temperatura_c),
        COUNT(*)
    FROM smart_grid_integrada
""")

print("\nRESULTADOS DE TEMPERATURA:")
print(cursor.fetchone())

# Verificar registros
cursor.execute("""
    SELECT COUNT(*)
    FROM smart_grid_integrada
""")

print(
    "\nRegistros integrados:",
    cursor.fetchone()[0]
)

conexion.close()

print("\nCORRECCION FINALIZADA")
