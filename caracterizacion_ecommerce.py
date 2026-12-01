
import sqlite3
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "ecommerce_churn_ltv_limpia.db")

SALIDA = os.path.join(BASE_DIR, "resultados_caracterizacion")
os.makedirs(SALIDA, exist_ok=True)

# Conectar a SQLite
conexion = sqlite3.connect(DB_PATH)

print("=" * 65)
print("CARACTERIZACION DE VARIABLES - ECOMMERCE CHURN LTV")
print("=" * 65)

# Cargar tabla integrada
df = pd.read_sql_query(
    "SELECT * FROM ecommerce_integrada",
    conexion
)

conexion.close()

print("\nDIMENSIONES DEL CONJUNTO DE DATOS")
print("Registros:", f"{len(df):,}")
print("Columnas:", len(df.columns))

# 1. Tipos de datos
print("\nTIPOS DE DATOS")
print(df.dtypes)

# 2. Valores nulos
print("\nVALORES NULOS")
nulos = df.isnull().sum()
porcentajes = (nulos / len(df)) * 100

resumen_nulos = pd.DataFrame({
    "Valores_nulos": nulos,
    "Porcentaje": porcentajes.round(2)
})

print(resumen_nulos)

resumen_nulos.to_csv(
    os.path.join(SALIDA, "valores_nulos.csv"),
    encoding="utf-8-sig"
)

# 3. Estadisticas descriptivas
numericas = df.select_dtypes(include=np.number).columns.tolist()

estadisticas = df[numericas].describe().T
estadisticas.to_csv(
    os.path.join(SALIDA, "estadisticas_descriptivas.csv"),
    encoding="utf-8-sig"
)

print("\nESTADISTICAS DESCRIPTIVAS")
print(estadisticas.round(2))

# 4. Valores atipicos mediante IQR
print("\nANALISIS DE VALORES ATIPICOS")

resultados_iqr = []

for columna in numericas:
    if columna in ["user_id", "riesgo_abandono"]:
        continue

    serie = df[columna].dropna()

    if len(serie) == 0:
        continue

    q1 = serie.quantile(0.25)
    q3 = serie.quantile(0.75)
    iqr = q3 - q1

    limite_inferior = q1 - 1.5 * iqr
    limite_superior = q3 + 1.5 * iqr

    atipicos = (
        (serie < limite_inferior) |
        (serie > limite_superior)
    ).sum()

    porcentaje = atipicos / len(serie) * 100

    resultados_iqr.append({
        "Variable": columna,
        "Q1": q1,
        "Q3": q3,
        "Limite_inferior": limite_inferior,
        "Limite_superior": limite_superior,
        "Atipicos": int(atipicos),
        "Porcentaje": porcentaje
    })

    print(
        f"{columna}: {atipicos:,} "
        f"({porcentaje:.2f}%)"
    )

pd.DataFrame(resultados_iqr).to_csv(
    os.path.join(SALIDA, "valores_atipicos_iqr.csv"),
    index=False,
    encoding="utf-8-sig"
)

# 5. Distribucion de riesgo de abandono
print("\nDISTRIBUCION DE RIESGO DE ABANDONO")

distribucion = df["riesgo_abandono"].value_counts().sort_index()
print(distribucion)

distribucion.to_csv(
    os.path.join(SALIDA, "distribucion_riesgo.csv"),
    encoding="utf-8-sig"
)

plt.figure(figsize=(8, 5))
distribucion.plot(kind="bar")
plt.title("Distribucion del riesgo de abandono")
plt.xlabel("Clase de riesgo")
plt.ylabel("Cantidad de usuarios")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig(
    os.path.join(SALIDA, "figura_1_riesgo_abandono.png"),
    dpi=300
)
plt.close()

# 6. Distribucion de variables categoricas
categoricas = ["canal_adquisicion"]

for columna in categoricas:
    conteo = df[columna].value_counts(dropna=False)

    print(f"\nDISTRIBUCION DE {columna}")
    print(conteo)

    conteo.to_csv(
        os.path.join(SALIDA, f"distribucion_{columna}.csv"),
        encoding="utf-8-sig"
    )

    plt.figure(figsize=(9, 5))
    conteo.plot(kind="bar")
    plt.title(f"Distribucion de {columna}")
    plt.xlabel(columna)
    plt.ylabel("Cantidad de usuarios")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(
        os.path.join(SALIDA, f"figura_2_{columna}.png"),
        dpi=300
    )
    plt.close()

# 7. Histogramas de variables numericas
variables_hist = [
    "edad",
    "duracion_promedio_sesion",
    "paginas_promedio",
    "tasa_rebote",
    "total_sesiones",
    "gasto_promedio",
    "dias_envio",
    "tasa_devoluciones",
    "total_ordenes",
    "calificacion_promedio"
]

for columna in variables_hist:
    plt.figure(figsize=(8, 5))
    df[columna].dropna().hist(bins=40)
    plt.title(f"Distribucion de {columna}")
    plt.xlabel(columna)
    plt.ylabel("Frecuencia")
    plt.tight_layout()
    nombre = f"histograma_{columna}.png"
    plt.savefig(os.path.join(SALIDA, nombre), dpi=300)
    plt.close()

# 8. Correlaciones numéricas
correlaciones = df[numericas].corr(method="pearson")

correlaciones.to_csv(
    os.path.join(SALIDA, "matriz_correlacion.csv"),
    encoding="utf-8-sig"
)

plt.figure(figsize=(13, 10))
plt.imshow(correlaciones, cmap="coolwarm", aspect="auto",
           vmin=-1, vmax=1)
plt.colorbar(label="Correlacion")
plt.xticks(
    range(len(correlaciones.columns)),
    correlaciones.columns,
    rotation=90
)
plt.yticks(
    range(len(correlaciones.columns)),
    correlaciones.columns
)
plt.title("Matriz de correlacion de variables")
plt.tight_layout()
plt.savefig(
    os.path.join(SALIDA, "figura_13_matriz_correlacion.png"),
    dpi=300
)
plt.close()

# 9. Relacion de variables con riesgo de abandono
variables_riesgo = [
    "duracion_promedio_sesion",
    "paginas_promedio",
    "tasa_rebote",
    "gasto_promedio",
    "dias_envio",
    "tasa_devoluciones"
]

resumen_riesgo = df.groupby("riesgo_abandono")[
    variables_riesgo
].mean()

print("\nPROMEDIOS POR CLASE DE RIESGO")
print(resumen_riesgo.round(2))

resumen_riesgo.to_csv(
    os.path.join(SALIDA, "promedios_por_riesgo.csv"),
    encoding="utf-8-sig"
)

print("\nARCHIVOS GENERADOS EN:")
print(SALIDA)

print("\nCARACTERIZACION FINALIZADA")

