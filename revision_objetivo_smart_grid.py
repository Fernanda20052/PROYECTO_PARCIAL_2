import sqlite3

conexion = sqlite3.connect("smart_grid_energy_limpia.db")

consulta = """
SELECT
    COUNT(*) AS total,
    MIN(voltaje_v), MAX(voltaje_v), AVG(voltaje_v),
    MIN(corriente_a), MAX(corriente_a), AVG(corriente_a),
    MIN(factor_potencia), MAX(factor_potencia), AVG(factor_potencia),
    MIN(consumo_kwh), MAX(consumo_kwh), AVG(consumo_kwh),
    MIN(capacidad_mw), MAX(capacidad_mw), AVG(capacidad_mw)
FROM smart_grid_integrada
"""

resultado = conexion.execute(consulta).fetchone()

campos = [
    "Total de registros",
    "Voltaje mínimo", "Voltaje máximo", "Voltaje promedio",
    "Corriente mínima", "Corriente máxima", "Corriente promedio",
    "Factor de potencia mínimo", "Factor de potencia máximo", "Factor de potencia promedio",
    "Consumo mínimo", "Consumo máximo", "Consumo promedio",
    "Capacidad mínima", "Capacidad máxima", "Capacidad promedio"
]

print("===== REVISION DE VARIABLES ELECTRICAS =====")
for campo, valor in zip(campos, resultado):
    print(f"{campo}: {valor}")

conexion.close()
