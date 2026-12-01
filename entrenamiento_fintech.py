
import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
import warnings

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report
)
from xgboost import XGBClassifier

warnings.filterwarnings("ignore")

# ==========================================
# 1. CONFIGURACIÓN
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "fintech_fraud_limpia.db")
RESULTADOS = os.path.join(BASE_DIR, "resultados_fintech")

os.makedirs(RESULTADOS, exist_ok=True)

print("\nCARGANDO DATOS FINTECH...")

conexion = sqlite3.connect(DB_PATH)

df = pd.read_sql_query(
    "SELECT * FROM fintech_integrada",
    conexion
)

conexion.close()

# ==========================================
# 2. PREPARACIÓN DE DATOS
# ==========================================

df["timestamp"] = pd.to_datetime(
    df["timestamp"], errors="coerce"
)

df = df.dropna(subset=["timestamp", "is_fraud"])

df["hora"] = df["timestamp"].dt.hour
df["mes"] = df["timestamp"].dt.month
df["dia_semana"] = df["timestamp"].dt.dayofweek

df = df.sort_values("timestamp").reset_index(drop=True)

# Eliminar identificadores y fecha original
columnas_eliminar = [
    "tx_id",
    "client_id",
    "merchant_id",
    "timestamp"
]

df = df.drop(
    columns=[c for c in columnas_eliminar if c in df.columns]
)

# Separar variables y objetivo
X = df.drop(columns=["is_fraud"])
y = df["is_fraud"].astype(int)

# Identificar variables numéricas y categóricas
numericas = X.select_dtypes(include=["number"]).columns.tolist()
categoricas = X.select_dtypes(exclude=["number"]).columns.tolist()

# División temporal 80% entrenamiento y 20% prueba
corte = int(len(X) * 0.80)

X_train = X.iloc[:corte].copy()
X_test = X.iloc[corte:].copy()

y_train = y.iloc[:corte].copy()
y_test = y.iloc[corte:].copy()

print("\nDATOS PREPARADOS")
print("Entrenamiento:", len(X_train))
print("Prueba:", len(X_test))
print("Variables numéricas:", numericas)
print("Variables categóricas:", categoricas)

print("\nDistribución de clases en entrenamiento:")
print(y_train.value_counts())

print("\nDistribución de clases en prueba:")
print(y_test.value_counts())

# ==========================================
# 3. PREPROCESAMIENTO
# ==========================================

procesador = ColumnTransformer(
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
                    handle_unknown="ignore",
                    sparse_output=False
                ))
            ]),
            categoricas
        )
    ],
    remainder="drop"
)

# ==========================================
# 4. FUNCIÓN DE EVALUACIÓN
# ==========================================

resultados = []

def evaluar_modelo(nombre, modelo, X_prueba, y_real):
    predicciones = modelo.predict(X_prueba)

    probabilidades = modelo.predict_proba(X_prueba)[:, 1]

    metricas = {
        "Modelo": nombre,
        "Accuracy": accuracy_score(y_real, predicciones),
        "Precision": precision_score(
            y_real, predicciones, zero_division=0
        ),
        "Recall": recall_score(
            y_real, predicciones, zero_division=0
        ),
        "F1": f1_score(
            y_real, predicciones, zero_division=0
        ),
        "ROC_AUC": roc_auc_score(y_real, probabilidades)
    }

    resultados.append(metricas)

    print("\n", "=" * 50)
    print("RESULTADOS:", nombre)
    print("=" * 50)

    for clave, valor in metricas.items():
        if clave != "Modelo":
            print(f"{clave}: {valor:.4f}")

    print("\nReporte de clasificación:")
    print(classification_report(
        y_real,
        predicciones,
        zero_division=0
    ))

    matriz = confusion_matrix(y_real, predicciones)

    plt.figure(figsize=(6, 5))
    plt.imshow(matriz)
    plt.title(f"Matriz de confusión - {nombre}")
    plt.xlabel("Predicción")
    plt.ylabel("Valor real")
    plt.xticks([0, 1], ["Legítima", "Fraudulenta"])
    plt.yticks([0, 1], ["Legítima", "Fraudulenta"])

    for i in range(2):
        for j in range(2):
            plt.text(j, i, matriz[i, j],
                     ha="center", va="center")

    plt.tight_layout()
    plt.savefig(
        os.path.join(RESULTADOS, f"matriz_{nombre}.png")
    )
    plt.close()

# ==========================================
# 5. RED NEURONAL BACKPROPAGATION
# ==========================================

print("\nENTRENANDO RED NEURONAL...")

red_neuronal = Pipeline([
    ("preprocesamiento", procesador),
    ("modelo", MLPClassifier(
        hidden_layer_sizes=(64, 32),
        activation="relu",
        solver="adam",
        learning_rate_init=0.001,
        max_iter=50,
        random_state=42,
        early_stopping=False,
        verbose=True
    ))
])

red_neuronal.fit(X_train, y_train)

evaluar_modelo(
    "Red_Neuronal",
    red_neuronal,
    X_test,
    y_test
)

# ==========================================
# 6. REGRESIÓN LOGÍSTICA
# ==========================================

print("\nENTRENANDO REGRESIÓN LOGÍSTICA...")

regresion = Pipeline([
    ("preprocesamiento", procesador),
    ("modelo", LogisticRegression(
        max_iter=200,
        class_weight="balanced",
        random_state=42
    ))
])

regresion.fit(X_train, y_train)

evaluar_modelo(
    "Regresion_Logistica",
    regresion,
    X_test,
    y_test
)

# ==========================================
# 7. XGBOOST
# ==========================================

print("\nENTRENANDO XGBOOST...")

xgb = Pipeline([
    ("preprocesamiento", procesador),
    ("modelo", XGBClassifier(
        n_estimators=800,
        learning_rate=0.05,
        max_depth=6,
        subsample=0.8,
        colsample_bytree=0.8,
        eval_metric="logloss",
        random_state=42,
        n_jobs=-1
    ))
])

xgb.fit(X_train, y_train)

evaluar_modelo(
    "XGBoost",
    xgb,
    X_test,
    y_test
)

# ==========================================
# 8. COMPARACIÓN DE RESULTADOS
# ==========================================

tabla = pd.DataFrame(resultados)

print("\nCOMPARACIÓN FINAL DE MODELOS")
print(tabla.to_string(index=False))

tabla.to_csv(
    os.path.join(RESULTADOS, "comparacion_modelos.csv"),
    index=False
)

plt.figure(figsize=(10, 6))

tabla.set_index("Modelo")[
    ["Precision", "Recall", "F1", "ROC_AUC"]
].plot(kind="bar")

plt.title("Comparación de modelos de detección de fraude")
plt.ylabel("Valor de la métrica")
plt.ylim(0, 1)
plt.xticks(rotation=15)
plt.tight_layout()

plt.savefig(
    os.path.join(RESULTADOS, "comparacion_modelos.png")
)
plt.close()

print("\nPROCESO FINALIZADO")
print("Resultados guardados en:", RESULTADOS)
