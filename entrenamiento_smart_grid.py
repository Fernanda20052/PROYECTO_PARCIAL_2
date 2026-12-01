import os
import sqlite3
import warnings
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.neural_network import MLPClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, average_precision_score,
    confusion_matrix, ConfusionMatrixDisplay,
    classification_report
)
from xgboost import XGBClassifier

warnings.filterwarnings("ignore")

DB = "smart_grid_energy_limpia.db"
CARPETA = "resultados_fase3"
SEMILLA = 42

os.makedirs(CARPETA, exist_ok=True)

print("=" * 60)
print("FASE 3 - SMART GRID ENERGY")
print("=" * 60)

# 1. CARGAR DATOS
conexion = sqlite3.connect(DB)

consulta = """
SELECT hora_idx, voltaje_v, corriente_a, factor_potencia,
       consumo_kwh, capacidad_mw, anio_instalacion,
       temperatura_c, humedad_pct, velocidad_viento,
       registros_clima, estabilidad
FROM smart_grid_modelo
"""

df = pd.read_sql_query(consulta, conexion)
conexion.close()

X = df.drop(columns=["estabilidad"])
y = df["estabilidad"].astype(int)

print("Registros:", f"{len(df):,}")
print("\nDistribución:")
print(y.value_counts())

# 2. DIVISIÓN 70/15/15
X_train, X_temp, y_train, y_temp = train_test_split(
    X, y, test_size=0.30, random_state=SEMILLA, stratify=y
)

X_val, X_test, y_val, y_test = train_test_split(
    X_temp, y_temp, test_size=0.50,
    random_state=SEMILLA, stratify=y_temp
)

print("\nEntrenamiento:", f"{len(X_train):,}")
print("Validación:", f"{len(X_val):,}")
print("Prueba:", f"{len(X_test):,}")

# 3. IMPUTACIÓN
imputador = SimpleImputer(strategy="median")

X_train_imp = imputador.fit_transform(X_train)
X_val_imp = imputador.transform(X_val)
X_test_imp = imputador.transform(X_test)

# 4. ESCALAMIENTO
escalador = StandardScaler()

X_train_scaled = escalador.fit_transform(X_train_imp)
X_val_scaled = escalador.transform(X_val_imp)
X_test_scaled = escalador.transform(X_test_imp)

# 5. MODELOS
modelos = {
    "Red_Neuronal": MLPClassifier(
        hidden_layer_sizes=(64, 32),
        activation="relu",
        solver="adam",
        batch_size=4096,
        learning_rate_init=0.001,
        max_iter=50,
        random_state=SEMILLA,
        verbose=True,
        early_stopping=False
    ),

    "Regresion_Logistica": LogisticRegression(
        max_iter=250,
        solver="lbfgs",
        class_weight="balanced",
        random_state=SEMILLA
    ),

    "XGBoost": XGBClassifier(
        n_estimators=800,
        learning_rate=0.05,
        max_depth=6,
        subsample=0.8,
        colsample_bytree=0.8,
        objective="binary:logistic",
        eval_metric="logloss",
        tree_method="hist",
        n_jobs=-1,
        random_state=SEMILLA
    )
}

resultados = []

# 6. ENTRENAMIENTO
for nombre, modelo in modelos.items():

    print("\n" + "=" * 60)
    print("ENTRENANDO:", nombre)
    print("=" * 60)

    if nombre == "XGBoost":
        modelo.fit(
            X_train_imp, y_train,
            eval_set=[(X_val_imp, y_val)],
            verbose=100
        )
        pred = modelo.predict(X_test_imp)
        prob = modelo.predict_proba(X_test_imp)[:, 1]

    elif nombre == "Red_Neuronal":
        modelo.fit(X_train_scaled, y_train)
        pred = modelo.predict(X_test_scaled)
        prob = modelo.predict_proba(X_test_scaled)[:, 1]

    else:
        modelo.fit(X_train_scaled, y_train)
        pred = modelo.predict(X_test_scaled)
        prob = modelo.predict_proba(X_test_scaled)[:, 1]

    # 7. MÉTRICAS
    accuracy = accuracy_score(y_test, pred)
    precision = precision_score(y_test, pred, zero_division=0)
    recall = recall_score(y_test, pred, zero_division=0)
    f1 = f1_score(y_test, pred, zero_division=0)
    roc = roc_auc_score(y_test, prob)
    pr_auc = average_precision_score(y_test, prob)

    resultados.append({
        "Modelo": nombre,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1": f1,
        "ROC_AUC": roc,
        "PR_AUC": pr_auc
    })

    matriz = confusion_matrix(y_test, pred)

    print("\nAccuracy:", round(accuracy, 4))
    print("Precision:", round(precision, 4))
    print("Recall:", round(recall, 4))
    print("F1:", round(f1, 4))
    print("ROC-AUC:", round(roc, 4))
    print("PR-AUC:", round(pr_auc, 4))

    print("\nMatriz de confusión:")
    print(matriz)

    print("\nReporte:")
    print(classification_report(
        y_test, pred,
        target_names=["Inestable", "Estable"],
        zero_division=0
    ))

    # GUARDAR MODELO
    joblib.dump(
        modelo, os.path.join(CARPETA, nombre + ".joblib")
    )

    # GUARDAR MATRIZ
    visual = ConfusionMatrixDisplay(
        confusion_matrix=matriz,
        display_labels=["Inestable", "Estable"]
    )
    visual.plot(cmap="Blues", values_format="d")
    plt.title("Matriz de confusión - " + nombre)
    plt.tight_layout()
    plt.savefig(
        os.path.join(CARPETA, "matriz_" + nombre + ".png"),
        dpi=200
    )
    plt.close()

# 8. GUARDAR TABLA DE RESULTADOS
tabla = pd.DataFrame(resultados)

tabla.to_csv(
    os.path.join(CARPETA, "metricas_modelos.csv"),
    index=False,
    encoding="utf-8-sig"
)

print("\n" + "=" * 60)
print("COMPARACIÓN FINAL DE MODELOS")
print("=" * 60)
print(tabla.to_string(index=False))

# 9. GRÁFICA COMPARATIVA
metricas = [
    "Accuracy", "Precision", "Recall",
    "F1", "ROC_AUC", "PR_AUC"
]

tabla.set_index("Modelo")[metricas].plot(
    kind="bar", figsize=(12, 7)
)

plt.title("Comparación de algoritmos - Smart Grid Energy")
plt.ylabel("Valor de la métrica")
plt.xlabel("Algoritmo")
plt.ylim(0, 1.05)
plt.xticks(rotation=15)
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    os.path.join(CARPETA, "comparacion_modelos.png"),
    dpi=200
)
plt.close()

# 10. GUARDAR PREPROCESAMIENTO
joblib.dump(imputador, os.path.join(CARPETA, "imputador.joblib"))
joblib.dump(escalador, os.path.join(CARPETA, "escalador.joblib"))

print("\nENTRENAMIENTO FINALIZADO")
print("Resultados guardados en:", CARPETA)
