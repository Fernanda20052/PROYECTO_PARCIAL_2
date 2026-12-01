
import sqlite3
import pandas as pd

conexion = sqlite3.connect("fintech_fraud_limpia.db")

print("=" * 60)
print("CARACTERIZACION ESTADISTICA - FINTECH")
print("=" * 60)

# Estadísticas de variables numéricas
df = pd.read_sql_query("""
    SELECT monto, edad, ingreso_anual, score_buro,
           antiguedad_meses, intentos_pin, riesgo_historico,
           is_fraud
    FROM fintech_integrada
""", conexion)

print("\n1. ESTADISTICAS NUMERICAS")
print(df.describe().T.to_string())

# Comparación de variables numéricas por clase
print("\n2. COMPARACION ENTRE TRANSACCIONES")
print(df.groupby("is_fraud").agg({
    "monto": "median",
    "edad": "median",
    "ingreso_anual": "median",
    "score_buro": "median",
    "intentos_pin": "mean",
    "riesgo_historico": "median"
}).to_string())

# Variables categóricas
categorias = pd.read_sql_query("""
    SELECT dispositivo, categoria_mcc, pais, moneda, is_fraud
    FROM fintech_integrada
""", conexion)

print("\n3. DISTRIBUCION POR DISPOSITIVO")
print(categorias["dispositivo"].value_counts(dropna=False))

print("\n4. DISTRIBUCION POR CATEGORIA COMERCIAL")
print(categorias["categoria_mcc"].value_counts(dropna=False))

print("\n5. DISTRIBUCION POR PAIS")
print(categorias["pais"].value_counts(dropna=False))

conexion.close()

print("\nCARACTERIZACION ESTADISTICA TERMINADA")
