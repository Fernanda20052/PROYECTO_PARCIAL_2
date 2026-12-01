
import os
import sqlite3
import pandas as pd

# ==========================================
# 1. CONFIGURACION
# ==========================================

BASE = os.path.dirname(os.path.abspath(__file__))

DB_ORIGINAL = os.path.join(
    BASE, "smart_grid_energy.db"
)

DB_LIMPIA = os.path.join(
    BASE, "smart_grid_energy_limpia.db"
)

print("=" * 60)
print("LIMPIEZA ETL - SMART GRID ENERGY")
print("=" * 60)

conexion = sqlite3.connect(DB_ORIGINAL)

# ==========================================
# 2. CARGA DE TABLAS
# ==========================================

tablas = [
    "lecturas_medidores",
    "subestaciones",
    "telemetria_clima"
]

datos = {}

for nombre in tablas:

    print("\nCARGANDO:", nombre)

    datos[nombre] = pd.read_sql_query(
        f'SELECT * FROM "{nombre}"',
        conexion
    )

    print("Registros iniciales:", len(datos[nombre]))

conexion.close()


# ==========================================
# 3. LIMPIEZA DE LECTURAS
# ==========================================

print("\nLIMPIANDO LECTURAS DE MEDIDORES...")

lecturas = datos["lecturas_medidores"].copy()

duplicados = lecturas.duplicated().sum()
lecturas = lecturas.drop_duplicates()

print("Duplicados eliminados:", duplicados)

# Normalizar zona
lecturas["zona"] = (
    lecturas["zona"]
    .astype("string")
    .str.strip()
    .str.lower()
)

# Convertir voltaje a numérico
lecturas["voltaje_v"] = pd.to_numeric(
    lecturas["voltaje_v"],
    errors="coerce"
)

# Identificar valores inválidos
for columna in [
    "corriente_a",
    "factor_potencia",
    "consumo_kwh",
    "voltaje_v"
]:

    lecturas[columna] = pd.to_numeric(
        lecturas[columna],
        errors="coerce"
    )

# Valores físicamente no válidos
lecturas.loc[
    lecturas["voltaje_v"] <= 0,
    "voltaje_v"
] = None

lecturas.loc[
    lecturas["corriente_a"] < 0,
    "corriente_a"
] = None

lecturas.loc[
    lecturas["consumo_kwh"] < 0,
    "consumo_kwh"
] = None

lecturas.loc[
    ~lecturas["factor_potencia"].between(0, 1),
    "factor_potencia"
] = None

print("Registros finales:", len(lecturas))


# ==========================================
# 4. LIMPIEZA DE SUBESTACIONES
# ==========================================

print("\nLIMPIANDO SUBESTACIONES...")

subestaciones = datos["subestaciones"].copy()

duplicados = subestaciones.duplicated().sum()

subestaciones = subestaciones.drop_duplicates()

subestaciones["zona"] = (
    subestaciones["zona"]
    .astype("string")
    .str.strip()
    .str.lower()
)

subestaciones["capacidad_mw"] = pd.to_numeric(
    subestaciones["capacidad_mw"],
    errors="coerce"
)

subestaciones.loc[
    subestaciones["capacidad_mw"] <= 0,
    "capacidad_mw"
] = None

print("Duplicados eliminados:", duplicados)
print("Registros finales:", len(subestaciones))


# ==========================================
# 5. LIMPIEZA DE TELEMETRIA CLIMATICA
# ==========================================

print("\nLIMPIANDO TELEMETRIA CLIMATICA...")

clima = datos["telemetria_clima"].copy()

duplicados = clima.duplicated().sum()

clima = clima.drop_duplicates()

clima["zona"] = (
    clima["zona"]
    .astype("string")
    .str.strip()
    .str.lower()
)

for columna in [
    "temperatura_c",
    "humedad_pct",
    "velocidad_viento"
]:

    clima[columna] = pd.to_numeric(
        clima[columna],
        errors="coerce"
    )

clima.loc[
    ~clima["humedad_pct"].between(0, 100),
    "humedad_pct"
] = None

clima.loc[
    clima["velocidad_viento"] < 0,
    "velocidad_viento"
] = None

print("Duplicados eliminados:", duplicados)
print("Registros finales:", len(clima))


# ==========================================
# 6. GUARDAR BASE DE DATOS LIMPIA
# ==========================================

print("\nGUARDANDO BASE LIMPIA...")

if os.path.exists(DB_LIMPIA):
    os.remove(DB_LIMPIA)

conexion = sqlite3.connect(DB_LIMPIA)

lecturas.to_sql(
    "lecturas_medidores",
    conexion,
    index=False,
    if_exists="replace"
)

subestaciones.to_sql(
    "subestaciones",
    conexion,
    index=False,
    if_exists="replace"
)

clima.to_sql(
    "telemetria_clima",
    conexion,
    index=False,
    if_exists="replace"
)

conexion.close()


# ==========================================
# 7. RESUMEN DE LIMPIEZA
# ==========================================

print("\nRESUMEN FINAL")

for nombre, tabla in {
    "lecturas_medidores": lecturas,
    "subestaciones": subestaciones,
    "telemetria_clima": clima
}.items():

    print("\nTabla:", nombre)
    print("Registros:", len(tabla))
    print("Duplicados:", tabla.duplicated().sum())
    print("Valores nulos:", tabla.isnull().sum().sum())

print("\nBASE DE DATOS LIMPIA GENERADA:")
print(DB_LIMPIA)

print("\nPROCESO ETL FINALIZADO")
