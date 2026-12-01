
import sqlite3
import pandas as pd

conexion = sqlite3.connect("fintech_fraud_limpia.db")

print("AUDITORIA DE INTEGRACION FINTECH")
print("=" * 50)

consultas = {
    "Clientes sin coincidencia": """
        SELECT COUNT(*)
        FROM transacciones t
        LEFT JOIN clientes c ON t.client_id = c.client_id
        WHERE c.client_id IS NULL
    """,
    "Comercios sin coincidencia": """
        SELECT COUNT(*)
        FROM transacciones t
        LEFT JOIN comercios m ON t.merchant_id = m.merchant_id
        WHERE m.merchant_id IS NULL
    """,
    "Transacciones sin ID de cliente": """
        SELECT COUNT(*) FROM transacciones
        WHERE client_id IS NULL
    """,
    "Transacciones sin ID de comercio": """
        SELECT COUNT(*) FROM transacciones
        WHERE merchant_id IS NULL
    """
}

for nombre, consulta in consultas.items():
    resultado = pd.read_sql_query(consulta, conexion).iloc[0, 0]
    print(f"{nombre}: {resultado:,}")

print("\nRegistros por etiqueta:")
print(pd.read_sql_query("""
    SELECT is_fraud, COUNT(*) AS cantidad
    FROM fintech_integrada
    GROUP BY is_fraud
""", conexion))

conexion.close()
