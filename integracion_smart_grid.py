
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
print("INTEGRACION DE SMART GRID ENERGY")
print("=" * 60)

cursor.execute("""
    DROP TABLE IF EXISTS smart_grid_integrada
""")

cursor.execute("""
    CREATE TABLE smart_grid_integrada AS
    SELECT
        l.lectura_id,
        l.substation_id,
        l.zona,
        l.hora_idx,
        l.voltaje_v,
        l.corriente_a,
        l.factor_potencia,
        l.consumo_kwh,

        s.capacidad_mw,
        s.anio_instalacion,

        c.temperatura_c,
        c.humedad_pct,
        c.velocidad_viento,
        c.registros_clima

    FROM lecturas_medidores l

    LEFT JOIN subestaciones s
        ON l.substation_id = s.substation_id

    LEFT JOIN telemetria_clima_resumida c
        ON LOWER(TRIM(l.zona)) = c.zona
        AND l.hora_idx = c.hora_idx
""")

conexion.commit()

# Cantidad de registros integrados
cursor.execute("""
    SELECT COUNT(*)
    FROM smart_grid_integrada
""")

total = cursor.fetchone()[0]

print("\nRegistros integrados:", total)

# Cantidad de columnas
cursor.execute("""
    PRAGMA table_info(smart_grid_integrada)
""")

columnas = cursor.fetchall()

print("Columnas integradas:", len(columnas))

print("\nNombre de columnas:")

for columna in columnas:
    print("-", columna[1])

# Valores nulos
print("\nVALORES NULOS:")

for columna in columnas:

    nombre = columna[1]

    cursor.execute(
        f'SELECT COUNT(*) FROM smart_grid_integrada WHERE "{nombre}" IS NULL'
    )

    nulos = cursor.fetchone()[0]

    if nulos > 0:
        print(nombre, ":", nulos)

# Primeros registros
cursor.execute("""
    SELECT *
    FROM smart_grid_integrada
    LIMIT 5
""")

print("\nPRIMEROS 5 REGISTROS:")

for fila in cursor.fetchall():
    print(fila)

conexion.close()

print("\nINTEGRACION FINALIZADA")
