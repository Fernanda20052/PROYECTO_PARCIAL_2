
import sqlite3
import os
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# ============================================================
# FASE 2: CARACTERIZACION DE VARIABLES - SMART GRID ENERGY
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "smart_grid_energy_limpia.db")
OUTPUT_DIR = os.path.join(BASE_DIR, "resultados_caracterizacion")

os.makedirs(OUTPUT_DIR, exist_ok=True)

print("=" * 65)
print("FASE 2 - CARACTERIZACION DE VARIABLES")
print("SMART GRID ENERGY")
print("=" * 65)

# Conexion a la base de datos
conexion = sqlite3.connect(DB_PATH)

# Variables numericas para analizar
variables_numericas = [
    "hora_idx",
    "voltaje_v",
    "corriente_a",
    "factor_potencia",
    "consumo_kwh",
    "capacidad_mw",
    "anio_instalacion",
    "temperatura_c",
    "humedad_pct",
    "velocidad_viento",
    "registros_clima"
]

# ------------------------------------------------------------
# 1. INFORMACION GENERAL
# ------------------------------------------------------------

print("\n1. INFORMACION GENERAL")

total = pd.read_sql_query(
    "SELECT COUNT(*) AS total FROM smart_grid_integrada",
    conexion
).iloc[0, 0]

columnas = pd.read_sql_query(
    "PRAGMA table_info(smart_grid_integrada)",
    conexion
)

print("Total de registros:", f"{total:,}")
print("Total de columnas:", len(columnas))

# Guardar estructura de variables
columnas.to_csv(
    os.path.join(OUTPUT_DIR, "estructura_variables.csv"),
    index=False
)

# ------------------------------------------------------------
# 2. VALORES NULOS
# ------------------------------------------------------------

print("\n2. ANALISIS DE VALORES NULOS")

nulos = []

for columna in columnas["name"]:
    cantidad = pd.read_sql_query(
        f"SELECT COUNT(*) AS total FROM smart_grid_integrada "
        f"WHERE [{columna}] IS NULL",
        conexion
    ).iloc[0, 0]

    porcentaje = (cantidad / total) * 100

    nulos.append({
        "variable": columna,
        "valores_nulos": cantidad,
        "porcentaje_nulos": porcentaje
    })

df_nulos = pd.DataFrame(nulos)
df_nulos.to_csv(
    os.path.join(OUTPUT_DIR, "valores_nulos.csv"),
    index=False
)

print(df_nulos.to_string(index=False))

# ------------------------------------------------------------
# 3. MUESTRA PARA ANALISIS ESTADISTICO Y GRAFICAS
# ------------------------------------------------------------

print("\n3. OBTENIENDO MUESTRA DE DATOS")

consulta = """
SELECT
    zona,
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
    registros_clima
FROM smart_grid_integrada
WHERE rowid % 45 = 0
"""

df = pd.read_sql_query(consulta, conexion)

print("Registros de la muestra:", f"{len(df):,}")

# Convertir variables numericas
for variable in variables_numericas:
    df[variable] = pd.to_numeric(
        df[variable],
        errors="coerce"
    )

# ------------------------------------------------------------
# 4. ESTADISTICAS DESCRIPTIVAS
# ------------------------------------------------------------

print("\n4. ESTADISTICAS DESCRIPTIVAS")

estadisticas = df[variables_numericas].describe().T

estadisticas.to_csv(
    os.path.join(OUTPUT_DIR, "estadisticas_descriptivas.csv")
)

print(estadisticas.round(3).to_string())

# ------------------------------------------------------------
# 5. DETECCION DE VALORES ATIPICOS MEDIANTE IQR
# ------------------------------------------------------------

print("\n5. DETECCION DE POSIBLES VALORES ATIPICOS")

resultados_atipicos = []

for variable in variables_numericas:

    serie = df[variable].dropna()

    if len(serie) == 0:
        continue

    q1 = serie.quantile(0.25)
    q3 = serie.quantile(0.75)
    iqr = q3 - q1

    limite_inferior = q1 - 1.5 * iqr
    limite_superior = q3 + 1.5 * iqr

    cantidad = (
        (serie < limite_inferior) |
        (serie > limite_superior)
    ).sum()

    resultados_atipicos.append({
        "variable": variable,
        "limite_inferior": limite_inferior,
        "limite_superior": limite_superior,
        "valores_atipicos": int(cantidad),
        "porcentaje": (cantidad / len(serie)) * 100
    })

df_atipicos = pd.DataFrame(resultados_atipicos)

df_atipicos.to_csv(
    os.path.join(OUTPUT_DIR, "valores_atipicos.csv"),
    index=False
)

print(df_atipicos.round(3).to_string(index=False))

# ------------------------------------------------------------
# 6. DISTRIBUCION DE ZONAS
# ------------------------------------------------------------

print("\n6. DISTRIBUCION DE ZONAS")

zonas = df["zona"].fillna("Sin zona").value_counts()

zonas.to_csv(
    os.path.join(OUTPUT_DIR, "distribucion_zonas.csv"),
    header=["cantidad"]
)

plt.figure(figsize=(10, 6))
zonas.plot(kind="bar")
plt.title("Distribucion de lecturas por zona")
plt.xlabel("Zona")
plt.ylabel("Cantidad de registros")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig(
    os.path.join(OUTPUT_DIR, "figura_1_distribucion_zonas.png"),
    dpi=300
)
plt.close()

# ------------------------------------------------------------
# 7. DISTRIBUCIONES DE VARIABLES NUMERICAS
# ------------------------------------------------------------

print("\n7. GENERANDO GRAFICAS DE DISTRIBUCION")

variables_graficas = [
    "voltaje_v",
    "corriente_a",
    "factor_potencia",
    "consumo_kwh",
    "temperatura_c",
    "humedad_pct",
    "velocidad_viento"
]

for i, variable in enumerate(variables_graficas, start=2):

    valores = df[variable].dropna()

    plt.figure(figsize=(9, 5))
    plt.hist(valores, bins=40, edgecolor="black")
    plt.title(f"Distribucion de {variable}")
    plt.xlabel(variable)
    plt.ylabel("Frecuencia")
    plt.tight_layout()

    plt.savefig(
        os.path.join(
            OUTPUT_DIR,
            f"figura_{i}_distribucion_{variable}.png"
        ),
        dpi=300
    )

    plt.close()

# ------------------------------------------------------------
# 8. MATRIZ DE CORRELACION
# ------------------------------------------------------------

print("\n8. MATRIZ DE CORRELACION")

correlacion = df[variables_numericas].corr()

correlacion.to_csv(
    os.path.join(OUTPUT_DIR, "matriz_correlacion.csv")
)

plt.figure(figsize=(12, 9))

imagen = plt.imshow(
    correlacion,
    cmap="coolwarm",
    vmin=-1,
    vmax=1,
    aspect="auto"
)

plt.colorbar(imagen, label="Correlacion")

plt.xticks(
    range(len(correlacion.columns)),
    correlacion.columns,
    rotation=45,
    ha="right"
)

plt.yticks(
    range(len(correlacion.columns)),
    correlacion.columns
)

plt.title("Matriz de correlacion de variables")
plt.tight_layout()

plt.savefig(
    os.path.join(OUTPUT_DIR, "figura_9_matriz_correlacion.png"),
    dpi=300
)

plt.close()

# ------------------------------------------------------------
# 9. FINALIZACION
# ------------------------------------------------------------

conexion.close()

print("\n" + "=" * 65)
print("CARACTERIZACION FINALIZADA")
print("=" * 65)

print("Total de registros analizados:", f"{total:,}")
print("Registros de muestra:", f"{len(df):,}")
print("Archivos guardados en:")
print(OUTPUT_DIR)
