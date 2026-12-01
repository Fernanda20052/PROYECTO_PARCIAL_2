
import sqlite3
import pandas as pd

conexion = sqlite3.connect("fintech_fraud.db")

tablas = ["clientes", "comercios", "transacciones"]

print("DIAGNOSTICO FINTECH FRAUD")

# DIAGNOSTICO GENERAL
for tabla in tablas:
    print(f"\nTABLA: {tabla.upper()}")

    total = pd.read_sql_query(
        f"SELECT COUNT(*) AS total FROM {tabla}",
        conexion
    )

    print("Total de registros:", total.iloc[0, 0])

    columnas = pd.read_sql_query(
        f"PRAGMA table_info({tabla})",
        conexion
    )

    print("\nColumnas:")
    print(columnas[["name", "type"]].to_string(index=False))

    df = pd.read_sql_query(
        f"SELECT * FROM {tabla} LIMIT 5",
        conexion
    )

    print("\nPrimeros cinco registros:")
    print(df.to_string(index=False))

    print("\nColumnas disponibles:", list(df.columns))


# REVISION DE VALORES FALTANTES
print("\n========== VALORES FALTANTES ==========")

for tabla in tablas:
    df = pd.read_sql_query(
        f"SELECT * FROM {tabla}",
        conexion
    )

    print(f"\nTABLA: {tabla.upper()}")

    faltantes = df.isnull().sum()

    for columna, cantidad in faltantes.items():
        if cantidad > 0:
            porcentaje = cantidad / len(df) * 100
            print(
                f"{columna}: {cantidad:,} "
                f"({porcentaje:.2f}%)"
            )

    if faltantes.sum() == 0:
        print("No se encontraron valores faltantes.")


# REVISION DE CATEGORIAS
print("\n========== REVISION DE CATEGORIAS ==========")

categorias = {
    "clientes": ["segmento"],
    "comercios": ["categoria_mcc", "pais"],
    "transacciones": ["moneda", "dispositivo"]
}

for tabla, columnas in categorias.items():

    print(f"\nTABLA: {tabla.upper()}")

    for columna in columnas:
        consulta = f"""
        SELECT DISTINCT [{columna}]
        FROM [{tabla}]
        ORDER BY [{columna}]
        """

        valores = pd.read_sql_query(consulta, conexion)

        print(f"\nValores de {columna}:")
        print(valores.to_string(index=False))


conexion.close()


print("\nDIAGNOSTICO TERMINADO.")
