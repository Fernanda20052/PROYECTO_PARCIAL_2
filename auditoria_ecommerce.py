
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "ecommerce_churn_ltv.db")

conexion = sqlite3.connect(DB_PATH)
cursor = conexion.cursor()

tablas = ["usuarios", "sesiones_web", "ordenes_compra"]

print("=" * 65)
print("AUDITORIA DE CALIDAD - ECOMMERCE CHURN LTV")
print("=" * 65)

for tabla in tablas:
    print(f"\n{'=' * 50}")
    print("TABLA:", tabla)

    cursor.execute(f'SELECT COUNT(*) FROM "{tabla}"')
    total = cursor.fetchone()[0]
    print("Total de registros:", total)

    # Revisar valores nulos
    cursor.execute(f'PRAGMA table_info("{tabla}")')
    columnas = [col[1] for col in cursor.fetchall()]

    print("\nValores nulos:")
    for columna in columnas:
        cursor.execute(
            f'SELECT COUNT(*) FROM "{tabla}" '
            f'WHERE "{columna}" IS NULL'
        )
        nulos = cursor.fetchone()[0]
        porcentaje = (nulos / total * 100) if total else 0
        print(f"{columna}: {nulos} ({porcentaje:.2f}%)")

    # Revisar identificadores duplicados
    id_columna = {
        "usuarios": "user_id",
        "sesiones_web": "session_id",
        "ordenes_compra": "order_id"
    }[tabla]

    cursor.execute(f"""
        SELECT COUNT(*) - COUNT(DISTINCT "{id_columna}")
        FROM "{tabla}"
    """)
    duplicados = cursor.fetchone()[0]
    print(f"\nIdentificadores duplicados ({id_columna}):", duplicados)

    # Estadísticas de columnas numéricas
    print("\nValores mínimos y máximos:")
    for columna in columnas:
        cursor.execute(f'PRAGMA table_info("{tabla}")')
        info = cursor.fetchall()
        tipo = next(col[2] for col in info if col[1] == columna)

        if "INT" in tipo.upper() or "REAL" in tipo.upper():
            cursor.execute(
                f'SELECT MIN("{columna}"), MAX("{columna}") '
                f'FROM "{tabla}"'
            )
            minimo, maximo = cursor.fetchone()
            print(f"{columna}: mínimo={minimo}, máximo={maximo}")

# Revisar relaciones entre tablas
print("\n" + "=" * 65)
print("AUDITORIA DE RELACIONES")
print("=" * 65)

relaciones = [
    ("sesiones_web", "user_id"),
    ("ordenes_compra", "user_id")
]

for tabla, columna in relaciones:
    cursor.execute(f"""
        SELECT COUNT(*)
        FROM "{tabla}" t
        LEFT JOIN usuarios u ON t."{columna}" = u.user_id
        WHERE u.user_id IS NULL
    """)
    huerfanos = cursor.fetchone()[0]
    print(f"{tabla}: registros sin usuario relacionado = {huerfanos}")

# Revisar categorías y clases
consultas = {
    "Canales de adquisición": """
        SELECT canal_adquisicion, COUNT(*)
        FROM usuarios GROUP BY canal_adquisicion
    """,
    "Clases de riesgo": """
        SELECT riesgo_abandono, COUNT(*)
        FROM usuarios GROUP BY riesgo_abandono
    """,
    "Dispositivos": """
        SELECT dispositivo_os, COUNT(*)
        FROM sesiones_web GROUP BY dispositivo_os
    """,
    "Valores de rebote": """
        SELECT rebote, COUNT(*)
        FROM sesiones_web GROUP BY rebote
    """,
    "Valores de devolución": """
        SELECT devuelto, COUNT(*)
        FROM ordenes_compra GROUP BY devuelto
    """
}

print("\nDistribuciones categóricas:")
for titulo, consulta in consultas.items():
    print(f"\n{titulo}:")
    cursor.execute(consulta)
    for fila in cursor.fetchall():
        print(fila)

conexion.close()

print("\nAUDITORIA FINALIZADA")
