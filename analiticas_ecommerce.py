
import os
import sqlite3
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    roc_auc_score,
    f1_score,
    confusion_matrix
)

from xgboost import XGBClassifier

warnings.filterwarnings("ignore")

# =====================================================
# CONFIGURACIÓN
# =====================================================

BASE_DATOS = "ecommerce_churn_ltv_limpia.db"
CARPETA_RESULTADOS = "resultados_preguntas_analiticas"

os.makedirs(CARPETA_RESULTADOS, exist_ok=True)

RANDOM_STATE = 42

print("\n==============================================")
print("   PREGUNTAS ANALÍTICAS - ECOMMERCE")
print("==============================================")

# =====================================================
# CARGAR DATOS
# =====================================================

conexion = sqlite3.connect(BASE_DATOS)

df = pd.read_sql_query(
    "SELECT * FROM ecommerce_integrada",
    conexion
)

conexion.close()

df = df.dropna(subset=["riesgo_abandono"]).copy()
df["riesgo_abandono"] = df["riesgo_abandono"].astype(int)

print("\nRegistros cargados:", len(df))

# =====================================================
# PREGUNTA 1
# DETECCIÓN TEMPRANA DE TRANSICIÓN
# =====================================================

print("\n==============================================")
print("PREGUNTA 1: DETECCIÓN TEMPRANA")
print("==============================================")

variables_p1 = [
    "tasa_rebote",
    "duracion_promedio_sesion",
    "dias_envio",
    "tasa_devoluciones"
]

datos_p1 = df[
    df["riesgo_abandono"].isin([1, 2])
].copy()

resultados_p1 = []

for variable in variables_p1:

    datos = datos_p1[
        ["riesgo_abandono", variable]
    ].dropna()

    clase1 = datos.loc[
        datos["riesgo_abandono"] == 1, variable
    ]

    clase2 = datos.loc[
        datos["riesgo_abandono"] == 2, variable
    ]

    if len(clase1) < 2 or len(clase2) < 2:
        continue

    media1 = clase1.mean()
    media2 = clase2.mean()

    desviacion = np.sqrt(
        (
            (len(clase1) - 1) * clase1.var()
            + (len(clase2) - 1) * clase2.var()
        ) /
        (len(clase1) + len(clase2) - 2)
    )

    cohen_d = (
        (media2 - media1) / desviacion
        if desviacion > 0 else np.nan
    )

    y_real = (
        datos["riesgo_abandono"] == 2
    ).astype(int)

    auc_original = roc_auc_score(
        y_real,
        datos[variable]
    )

    auc = max(auc_original, 1 - auc_original)

    resultados_p1.append({
        "Variable": variable,
        "Media clase 1": media1,
        "Media clase 2": media2,
        "Diferencia (2-1)": media2 - media1,
        "Cohen d": cohen_d,
        "AUC": auc
    })

tabla_p1 = pd.DataFrame(resultados_p1)

tabla_p1 = tabla_p1.sort_values(
    "AUC",
    ascending=False
)

print("\nComparación de variables:")
print(tabla_p1.round(4).to_string(index=False))

tabla_p1.to_csv(
    os.path.join(CARPETA_RESULTADOS, "pregunta1_variables.csv"),
    index=False,
    encoding="utf-8-sig"
)

if not tabla_p1.empty:

    plt.figure(figsize=(9, 5))
    plt.bar(
        tabla_p1["Variable"],
        tabla_p1["AUC"]
    )
    plt.title("Capacidad de discriminación de las variables")
    plt.ylabel("AUC")
    plt.xlabel("Variables")
    plt.xticks(rotation=20)
    plt.tight_layout()
    plt.savefig(
        os.path.join(CARPETA_RESULTADOS, "pregunta1_auc.png")
    )
    plt.close()

# =====================================================
# PREPARACIÓN COMÚN PARA PREGUNTA 2 Y 3
# =====================================================

print("\nPreparando datos para PCA y análisis por canal...")

columnas_excluir = [
    "user_id",
    "riesgo_abandono"
]

X = df.drop(
    columns=columnas_excluir,
    errors="ignore"
)

y = df["riesgo_abandono"]

numericas = X.select_dtypes(
    include=["number"]
).columns.tolist()

categoricas = X.select_dtypes(
    exclude=["number"]
).columns.tolist()

preprocesador = ColumnTransformer(
    transformers=[
        (
            "numericas",
            Pipeline([
                ("imputacion", SimpleImputer(strategy="median")),
                ("escalado", StandardScaler())
            ]),
            numericas
        ),
        (
            "categoricas",
            Pipeline([
                ("imputacion", SimpleImputer(strategy="most_frequent")),
                ("codificacion", OneHotEncoder(
                    handle_unknown="ignore"
                ))
            ]),
            categoricas
        )
    ]
)

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=RANDOM_STATE,
    stratify=y
)

# Ajustar preprocesador únicamente con entrenamiento
X_train_procesado = preprocesador.fit_transform(X_train)
X_test_procesado = preprocesador.transform(X_test)

# =====================================================
# ENTRENAR MODELOS BASE PARA COMPARACIÓN
# =====================================================

print("\nEntrenando modelos base...")

modelo_lr_base = LogisticRegression(
    max_iter=250,
    class_weight="balanced",
    solver="lbfgs"
)

modelo_lr_base.fit(X_train_procesado, y_train)

pred_lr_base = modelo_lr_base.predict(X_test_procesado)

f1_lr_base = f1_score(
    y_test,
    pred_lr_base,
    average="macro"
)

modelo_xgb_base = XGBClassifier(
    n_estimators=800,
    learning_rate=0.05,
    max_depth=6,
    objective="multi:softprob",
    num_class=3,
    eval_metric="mlogloss",
    tree_method="hist",
    random_state=RANDOM_STATE,
    n_jobs=-1
)

modelo_xgb_base.fit(X_train_procesado, y_train)

pred_xgb_base = modelo_xgb_base.predict(X_test_procesado)

f1_xgb_base = f1_score(
    y_test,
    pred_xgb_base,
    average="macro"
)

# =====================================================
# PREGUNTA 2
# IMPACTO DEL ESPACIO LATENTE (PCA)
# =====================================================

print("\n==============================================")
print("PREGUNTA 2: ANÁLISIS PCA")
print("==============================================")

pca = PCA(n_components=5, random_state=RANDOM_STATE)

X_train_pca = pca.fit_transform(X_train_procesado)
X_test_pca = pca.transform(X_test_procesado)

varianza = pca.explained_variance_ratio_
varianza_acumulada = np.cumsum(varianza)

print("\nVarianza explicada por componente:")

for i, valor in enumerate(varianza, start=1):
    print(f"Componente {i}: {valor * 100:.4f}%")

print(
    "\nVarianza acumulada de los primeros 5 componentes:",
    round(varianza_acumulada[-1] * 100, 4),
    "%"
)

# Regresión logística con PCA
modelo_lr_pca = LogisticRegression(
    max_iter=250,
    class_weight="balanced",
    solver="lbfgs"
)

modelo_lr_pca.fit(X_train_pca, y_train)

pred_lr_pca = modelo_lr_pca.predict(X_test_pca)

f1_lr_pca = f1_score(
    y_test,
    pred_lr_pca,
    average="macro"
)

# XGBoost con PCA
modelo_xgb_pca = XGBClassifier(
    n_estimators=800,
    learning_rate=0.05,
    max_depth=6,
    objective="multi:softprob",
    num_class=3,
    eval_metric="mlogloss",
    tree_method="hist",
    random_state=RANDOM_STATE,
    n_jobs=-1
)

modelo_xgb_pca.fit(X_train_pca, y_train)

pred_xgb_pca = modelo_xgb_pca.predict(X_test_pca)

f1_xgb_pca = f1_score(
    y_test,
    pred_xgb_pca,
    average="macro"
)

resultados_p2 = pd.DataFrame([
    {
        "Modelo": "Regresión Logística",
        "Macro F1 original": f1_lr_base,
        "Macro F1 PCA": f1_lr_pca,
        "Degradación": f1_lr_base - f1_lr_pca
    },
    {
        "Modelo": "XGBoost",
        "Macro F1 original": f1_xgb_base,
        "Macro F1 PCA": f1_xgb_pca,
        "Degradación": f1_xgb_base - f1_xgb_pca
    }
])

print("\nComparación de modelos:")
print(resultados_p2.round(4).to_string(index=False))

resultados_p2.to_csv(
    os.path.join(CARPETA_RESULTADOS, "pregunta2_pca.csv"),
    index=False,
    encoding="utf-8-sig"
)

tabla_varianza = pd.DataFrame({
    "Componente": [
        "PC1", "PC2", "PC3", "PC4", "PC5"
    ],
    "Varianza explicada": varianza,
    "Varianza acumulada": varianza_acumulada
})

tabla_varianza.to_csv(
    os.path.join(CARPETA_RESULTADOS, "pregunta2_varianza.csv"),
    index=False,
    encoding="utf-8-sig"
)

plt.figure(figsize=(8, 5))
plt.bar(
    ["PC1", "PC2", "PC3", "PC4", "PC5"],
    varianza * 100
)
plt.title("Varianza explicada por los primeros 5 componentes")
plt.ylabel("Varianza explicada (%)")
plt.xlabel("Componentes principales")
plt.tight_layout()
plt.savefig(
    os.path.join(CARPETA_RESULTADOS, "pregunta2_varianza.png")
)
plt.close()

plt.figure(figsize=(8, 5))

posiciones = np.arange(2)
ancho = 0.35

plt.bar(
    posiciones - ancho / 2,
    resultados_p2["Macro F1 original"],
    ancho,
    label="Original"
)

plt.bar(
    posiciones + ancho / 2,
    resultados_p2["Macro F1 PCA"],
    ancho,
    label="Con PCA"
)

plt.xticks(
    posiciones,
    resultados_p2["Modelo"]
)

plt.ylabel("Macro F1")
plt.title("Comparación de modelos: original vs PCA")
plt.legend()
plt.tight_layout()
plt.savefig(
    os.path.join(CARPETA_RESULTADOS, "pregunta2_comparacion.png")
)
plt.close()

# =====================================================
# PREGUNTA 3
# FALSOS NEGATIVOS POR CANAL DE ADQUISICIÓN
# =====================================================

print("\n==============================================")
print("PREGUNTA 3: FALSOS NEGATIVOS POR CANAL")
print("==============================================")

canales_objetivo = [
    "Social_Ads",
    "Paid_Search",
    "Organico"
]

canal_test = X_test["canal_adquisicion"].reset_index(drop=True)
y_test_array = y_test.reset_index(drop=True)

predicciones_modelos = {
    "Red Neuronal": None,
    "Regresión Logística": pred_lr_base,
    "XGBoost": pred_xgb_base
}

# Recuperar la predicción de la red neuronal entrenada
# en la fase 3, usando el mismo preprocesador y división.
# Si el artefacto existe, se utiliza para la comparación.
try:
    import joblib

    modelo_red = joblib.load("resultados_fase3/red_neuronal.joblib")
    predicciones_modelos["Red Neuronal"] = modelo_red.predict(
        X_test_procesado
    )

except Exception:
    print(
        "\nAviso: no se encontró el modelo de red neuronal "
        "en resultados_fase3. Se calcularán los resultados "
        "de Regresión Logística y XGBoost."
    )
    predicciones_modelos.pop("Red Neuronal")

resultados_p3 = []

for nombre_modelo, predicciones in predicciones_modelos.items():

    if predicciones is None:
        continue

    predicciones = np.asarray(predicciones)

    for canal in canales_objetivo:

        mascara = canal_test.eq(canal).to_numpy()

        reales_canal = y_test_array.to_numpy()[mascara]
        pred_canal = predicciones[mascara]

        positivos_reales = reales_canal == 2

        total_altos = positivos_reales.sum()

        if total_altos == 0:
            continue

        falsos_negativos = (
            positivos_reales & (pred_canal != 2)
        ).sum()

        tasa_fn = falsos_negativos / total_altos

        resultados_p3.append({
            "Modelo": nombre_modelo,
            "Canal": canal,
            "Casos reales clase 2": int(total_altos),
            "Falsos negativos": int(falsos_negativos),
            "Tasa falsos negativos": tasa_fn,
            "Recall clase 2": 1 - tasa_fn
        })

tabla_p3 = pd.DataFrame(resultados_p3)

print("\nResultados por canal:")
print(tabla_p3.round(4).to_string(index=False))

tabla_p3.to_csv(
    os.path.join(CARPETA_RESULTADOS, "pregunta3_falsos_negativos.csv"),
    index=False,
    encoding="utf-8-sig"
)

if not tabla_p3.empty:

    tabla_grafica = tabla_p3.pivot(
        index="Canal",
        columns="Modelo",
        values="Tasa falsos negativos"
    )

    tabla_grafica.plot(
        kind="bar",
        figsize=(9, 5)
    )

    plt.title("Tasa de falsos negativos en abandono alto por canal")
    plt.ylabel("Tasa de falsos negativos")
    plt.xlabel("Canal de adquisición")
    plt.xticks(rotation=0)
    plt.tight_layout()

    plt.savefig(
        os.path.join(CARPETA_RESULTADOS, "pregunta3_canales.png")
    )

    plt.close()

# =====================================================
# RESUMEN FINAL
# =====================================================

print("\n==============================================")
print("ANÁLISIS FINALIZADO")
print("==============================================")

print("\nArchivos generados en:")
print(os.path.abspath(CARPETA_RESULTADOS))

print("\nArchivos principales:")
print("- pregunta1_variables.csv")
print("- pregunta1_auc.png")
print("- pregunta2_pca.csv")
print("- pregunta2_varianza.csv")
print("- pregunta2_varianza.png")
print("- pregunta2_comparacion.png")
print("- pregunta3_falsos_negativos.csv")
print("- pregunta3_canales.png")

print("\nRevisa los resultados para responder las tres preguntas.")
