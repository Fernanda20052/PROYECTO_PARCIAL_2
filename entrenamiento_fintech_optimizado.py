
import os
import sqlite3
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.neural_network import MLPClassifier
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix,
    classification_report
)

from xgboost import XGBClassifier

warnings.filterwarnings("ignore")


# ==========================================
# 1. CONFIGURACION
# ==========================================

BASE = os.path.dirname(os.path.abspath(__file__))

DB = os.path.join(BASE, "fintech_fraud_limpia.db")

CARPETA = os.path.join(
    BASE,
    "resultados_fintech_optimizados"
)

os.makedirs(CARPETA, exist_ok=True)

print("=" * 60)
print("PROYECTO PARCIAL 2 - FINTECH")
print("ENTRENAMIENTO Y ANALISIS DE MODELOS")
print("=" * 60)

print("\nCARGANDO DATOS...")

conexion = sqlite3.connect(DB)

df = pd.read_sql_query(
    "SELECT * FROM fintech_integrada",
    conexion
)

conexion.close()


# ==========================================
# 2. PREPARACION DE DATOS
# ==========================================

df["timestamp"] = pd.to_datetime(
    df["timestamp"],
    errors="coerce"
)

df = df.dropna(
    subset=["timestamp", "is_fraud"]
)

df["hora"] = df["timestamp"].dt.hour
df["mes"] = df["timestamp"].dt.month
df["dia_semana"] = df["timestamp"].dt.dayofweek

df = df.sort_values(
    "timestamp"
).reset_index(drop=True)

# Conservar las variables necesarias para el analisis
# y eliminar identificadores y fecha original.

df = df.drop(
    columns=[
        c for c in [
            "tx_id",
            "client_id",
            "merchant_id",
            "timestamp"
        ]
        if c in df.columns
    ]
)

X = df.drop(columns=["is_fraud"])
y = df["is_fraud"].astype(int)


# ==========================================
# 3. DIVISION CRONOLOGICA
# ==========================================

# 64% entrenamiento
# 16% validacion
# 20% prueba

n = len(X)

corte_train = int(n * 0.64)
corte_val = int(n * 0.80)

X_train = X.iloc[:corte_train]
y_train = y.iloc[:corte_train]

X_val = X.iloc[corte_train:corte_val]
y_val = y.iloc[corte_train:corte_val]

X_test = X.iloc[corte_val:]
y_test = y.iloc[corte_val:]

print("\nDIVISION DE DATOS")

print("Entrenamiento:", len(X_train))
print("Validacion:", len(X_val))
print("Prueba:", len(X_test))

print("\nFraudes en entrenamiento:", int(y_train.sum()))
print("Fraudes en validacion:", int(y_val.sum()))
print("Fraudes en prueba:", int(y_test.sum()))


# ==========================================
# 4. PREPROCESAMIENTO
# ==========================================

numericas = X.select_dtypes(
    include=["number"]
).columns.tolist()

categoricas = X.select_dtypes(
    exclude=["number"]
).columns.tolist()


def crear_preprocesador():

    return ColumnTransformer([

        (
            "numericas",
            Pipeline([
                (
                    "imputacion",
                    SimpleImputer(strategy="median")
                ),
                (
                    "escalado",
                    StandardScaler()
                )
            ]),
            numericas
        ),

        (
            "categoricas",
            Pipeline([
                (
                    "imputacion",
                    SimpleImputer(strategy="most_frequent")
                ),
                (
                    "codificacion",
                    OneHotEncoder(
                        handle_unknown="ignore",
                        sparse_output=False
                    )
                )
            ]),
            categoricas
        )

    ])


# ==========================================
# 5. SELECCION DEL UMBRAL
# ==========================================

def mejor_umbral(y_real, probabilidades):

    mejor = None

    for umbral in np.arange(0.05, 0.81, 0.01):

        pred = (
            probabilidades >= umbral
        ).astype(int)

        precision = precision_score(
            y_real,
            pred,
            zero_division=0
        )

        recall = recall_score(
            y_real,
            pred,
            zero_division=0
        )

        f1 = f1_score(
            y_real,
            pred,
            zero_division=0
        )

        if mejor is None or f1 > mejor["F1"]:

            mejor = {
                "umbral": float(umbral),
                "Precision": precision,
                "Recall": recall,
                "F1": f1
            }

    return mejor["umbral"]


# ==========================================
# 6. EVALUACION DE MODELOS
# ==========================================

resultados = []


def evaluar(nombre, modelo, umbral):

    probabilidades = modelo.predict_proba(
        X_test
    )[:, 1]

    predicciones = (
        probabilidades >= umbral
    ).astype(int)

    pr_auc = average_precision_score(
        y_test,
        probabilidades
    )

    metricas = {

        "Modelo": nombre,

        "Umbral": umbral,

        "Accuracy": accuracy_score(
            y_test,
            predicciones
        ),

        "Precision": precision_score(
            y_test,
            predicciones,
            zero_division=0
        ),

        "Recall": recall_score(
            y_test,
            predicciones,
            zero_division=0
        ),

        "F1": f1_score(
            y_test,
            predicciones,
            zero_division=0
        ),

        "ROC_AUC": roc_auc_score(
            y_test,
            probabilidades
        ),

        "PR_AUC": pr_auc
    }

    resultados.append(metricas)

    print("\n" + "=" * 60)
    print("RESULTADOS:", nombre)
    print("=" * 60)

    for k, v in metricas.items():

        if k != "Modelo":

            print(f"{k}: {v:.4f}")

    print("\nReporte de clasificacion:")

    print(
        classification_report(
            y_test,
            predicciones,
            zero_division=0
        )
    )

    # Guardar probabilidades y predicciones

    pd.DataFrame({

        "valor_real": y_test.to_numpy(),

        "probabilidad": probabilidades,

        "prediccion": predicciones

    }).to_csv(

        os.path.join(
            CARPETA,
            "predicciones_" + nombre + ".csv"
        ),

        index=False
    )

    # Matriz de confusion

    matriz = confusion_matrix(
        y_test,
        predicciones
    )

    plt.figure(figsize=(6, 5))

    plt.imshow(matriz)

    plt.title(
        "Matriz de confusion - " + nombre
    )

    plt.xlabel("Prediccion")
    plt.ylabel("Valor real")

    plt.xticks(
        [0, 1],
        ["Legitima", "Fraudulenta"]
    )

    plt.yticks(
        [0, 1],
        ["Legitima", "Fraudulenta"]
    )

    for i in range(2):

        for j in range(2):

            plt.text(
                j,
                i,
                matriz[i, j],
                ha="center",
                va="center"
            )

    plt.tight_layout()

    plt.savefig(
        os.path.join(
            CARPETA,
            "matriz_" + nombre + ".png"
        )
    )

    plt.close()


# ==========================================
# 7. RED NEURONAL
# ==========================================

print("\nENTRENANDO RED NEURONAL (50 EPOCAS)...")

red = Pipeline([

    (
        "preprocesamiento",
        crear_preprocesador()
    ),

    (
        "modelo",
        MLPClassifier(

            hidden_layer_sizes=(64, 32),

            activation="relu",

            solver="adam",

            learning_rate_init=0.001,

            max_iter=50,

            tol=0,

            n_iter_no_change=1000,

            early_stopping=False,

            random_state=42,

            verbose=True
        )
    )

])

red.fit(
    X_train,
    y_train
)

prob_val = red.predict_proba(
    X_val
)[:, 1]

umbral_red = mejor_umbral(
    y_val,
    prob_val
)

print(
    "Umbral seleccionado con validacion:",
    umbral_red
)

evaluar(
    "Red_Neuronal",
    red,
    umbral_red
)


# ==========================================
# 8. REGRESION LOGISTICA
# ==========================================

print("\nENTRENANDO REGRESION LOGISTICA...")

regresion = Pipeline([

    (
        "preprocesamiento",
        crear_preprocesador()
    ),

    (
        "modelo",
        LogisticRegression(

            max_iter=250,

            class_weight="balanced",

            random_state=42
        )
    )

])

regresion.fit(
    X_train,
    y_train
)

prob_val = regresion.predict_proba(
    X_val
)[:, 1]

umbral_reg = mejor_umbral(
    y_val,
    prob_val
)

print(
    "Umbral seleccionado con validacion:",
    umbral_reg
)

evaluar(
    "Regresion_Logistica",
    regresion,
    umbral_reg
)


# ==========================================
# 9. XGBOOST
# ==========================================

print("\nENTRENANDO XGBOOST...")

negativos = int(
    (y_train == 0).sum()
)

positivos = int(
    (y_train == 1).sum()
)

peso_clase = negativos / max(
    positivos,
    1
)

xgb = Pipeline([

    (
        "preprocesamiento",
        crear_preprocesador()
    ),

    (
        "modelo",
        XGBClassifier(

            n_estimators=800,

            learning_rate=0.05,

            max_depth=6,

            subsample=0.8,

            colsample_bytree=0.8,

            scale_pos_weight=peso_clase,

            eval_metric="logloss",

            random_state=42,

            n_jobs=-1
        )
    )

])

xgb.fit(
    X_train,
    y_train
)

prob_val = xgb.predict_proba(
    X_val
)[:, 1]

umbral_xgb = mejor_umbral(
    y_val,
    prob_val
)

print(
    "Umbral seleccionado con validacion:",
    umbral_xgb
)

evaluar(
    "XGBoost",
    xgb,
    umbral_xgb
)


# ==========================================
# 10. ANALISIS DE INTERACCION DE VARIABLES
# ==========================================

print("\n" + "=" * 60)
print("ANALISIS DE INTERACCION DE VARIABLES")
print("=" * 60)

# Los umbrales se calculan con entrenamiento,
# evitando utilizar los resultados de prueba.

montos_validos = pd.to_numeric(
    X_train["monto"],
    errors="coerce"
)

montos_validos = montos_validos[
    montos_validos > 0
]

umbral_monto = montos_validos.quantile(0.75)


riesgos_validos = pd.to_numeric(
    X_train["riesgo_historico"],
    errors="coerce"
).dropna()

umbral_riesgo = riesgos_validos.quantile(0.75)


# Variables del conjunto de prueba

monto_test = pd.to_numeric(
    X_test["monto"],
    errors="coerce"
)

riesgo_test = pd.to_numeric(
    X_test["riesgo_historico"],
    errors="coerce"
)

hora_test = pd.to_numeric(
    X_test["hora"],
    errors="coerce"
)


# Condiciones

monto_alto = (
    monto_test >= umbral_monto
)

riesgo_alto = (
    riesgo_test >= umbral_riesgo
)

madrugada = (
    hora_test.between(0, 5)
)


combinacion = (
    monto_alto &
    riesgo_alto &
    madrugada
)


# Grupos para comparar

grupos = {

    "Todas las transacciones":
        pd.Series(True, index=X_test.index),

    "Monto alto":
        monto_alto,

    "Madrugada":
        madrugada,

    "Riesgo historico alto":
        riesgo_alto,

    "Las tres condiciones":
        combinacion

}


analisis = []


for nombre, mascara in grupos.items():

    cantidad = int(
        mascara.sum()
    )

    if cantidad > 0:

        fraudes = int(
            y_test.loc[mascara].sum()
        )

        tasa_fraude = (
            fraudes / cantidad
        )

    else:

        fraudes = 0

        tasa_fraude = 0


    analisis.append({

        "Grupo": nombre,

        "Transacciones": cantidad,

        "Fraudes": fraudes,

        "Tasa_fraude": tasa_fraude

    })


tabla_interaccion = pd.DataFrame(
    analisis
)

print("\nUmbral de monto alto:")
print(umbral_monto)

print("\nUmbral de riesgo alto:")
print(umbral_riesgo)

print("\nRESULTADOS DE INTERACCION")

print(
    tabla_interaccion.to_string(
        index=False
    )
)


tabla_interaccion.to_csv(

    os.path.join(
        CARPETA,
        "analisis_interaccion_fintech.csv"
    ),

    index=False
)


# ==========================================
# 11. COMPARACION FINAL
# ==========================================

print("\n" + "=" * 60)
print("COMPARACION FINAL DE MODELOS")
print("=" * 60)

tabla = pd.DataFrame(
    resultados
)

print(
    tabla.to_string(
        index=False
    )
)

tabla.to_csv(

    os.path.join(
        CARPETA,
        "comparacion_optimizados.csv"
    ),

    index=False
)


# Grafica comparativa

ax = tabla.set_index(
    "Modelo"
)[
    [
        "Precision",
        "Recall",
        "F1",
        "ROC_AUC",
        "PR_AUC"
    ]
].plot(

    kind="bar",

    figsize=(11, 6)
)

ax.set_title(
    "Comparacion de modelos optimizados - Fintech"
)

ax.set_ylabel("Valor")

ax.set_ylim(0, 1)

plt.xticks(
    rotation=15
)

plt.tight_layout()

plt.savefig(

    os.path.join(
        CARPETA,
        "comparacion_optimizados.png"
    )
)

plt.close()


# ==========================================
# 12. FINALIZACION
# ==========================================

print("\n" + "=" * 60)
print("PROCESO FINALIZADO CORRECTAMENTE")
print("=" * 60)

print("\nResultados guardados en:")

print(CARPETA)

print("\nArchivos generados:")

for archivo in os.listdir(CARPETA):

    print("-", archivo)
