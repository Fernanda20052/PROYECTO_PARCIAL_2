import sqlite3

DB = "smart_grid_energy_limpia.db"

conexion = sqlite3.connect(DB)
cursor = conexion.cursor()

cursor.execute("DROP TABLE IF EXISTS smart_grid_modelo")

cursor.execute("""
CREATE TABLE smart_grid_modelo AS
SELECT
    lectura_id,
    substation_id,
    hora_idx,
    voltaje_v,
    corriente_a,
    factor_potencia,
    consumo_kwh,
    capacidad_mw,
    anio_instalacion,
    temperatura_c,
    humedad_pct,
    velocidad_viento,
    registros_clima,
    CASE
        WHEN voltaje_v BETWEEN 198 AND 242
         AND factor_potencia >= 0.90
        THEN 1
        ELSE 0
    END AS estabilidad
FROM smart_grid_integrada
WHERE voltaje_v IS NOT NULL
  AND factor_potencia IS NOT NULL
""")

conexion.commit()

print("===== CONJUNTO DE DATOS PARA MODELADO =====")

print("Total de registros:",
      cursor.execute("SELECT COUNT(*) FROM smart_grid_modelo").fetchone()[0])

print("\nDistribución de estabilidad:")
for etiqueta, cantidad in cursor.execute("""
    SELECT estabilidad, COUNT(*)
    FROM smart_grid_modelo
    GROUP BY estabilidad
    ORDER BY estabilidad
"""):
    nombre = "Inestable" if etiqueta == 0 else "Estable"
    print(f"{nombre}: {cantidad:,}")

print("\nColumnas:")
for columna in cursor.execute("PRAGMA table_info(smart_grid_modelo)"):
    print("-", columna[1])

conexion.close()
print("\nTabla creada correctamente.")
