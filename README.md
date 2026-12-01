# Proyecto Parcial 2 – Extracción de Conocimiento en Bases de Datos

# 1. Descripción del proyecto

Este proyecto consiste en realizar un proceso completo de análisis de datos utilizando tres bases de datos de diferentes sectores: Fintech, Ecommerce y Smart Grid.

El desarrollo contempla auditoría, limpieza, integración de datos, caracterización de variables, entrenamiento de modelos de aprendizaje automático y análisis de resultados.

Las tres bases de datos permiten trabajar con diferentes problemas:

- **Fintech:** detección de fraude financiero mediante la clasificación de transacciones.
- **Ecommerce:** análisis del abandono de clientes y clasificación de usuarios según su nivel de riesgo.
- **Smart Grid:** análisis de la estabilidad de una red eléctrica mediante variables relacionadas con su funcionamiento.

# 2. Algoritmos utilizados

Durante el proyecto se implementaron tres algoritmos principales:

- Regresión Logística.
- XGBoost.
- Red Neuronal con Backpropagation.

También se utilizó PCA (Análisis de Componentes Principales) para estudiar la reducción de dimensionalidad y evaluar su impacto en el desempeño de los modelos.

# 3. Bases de datos

## 3.1 Fintech – Detección de fraude financiero

La base de datos Fintech contiene información relacionada con operaciones financieras y transacciones.

Se desarrollaron procesos de auditoría, limpieza, integración, caracterización y entrenamiento de modelos para identificar patrones relacionados con posibles operaciones fraudulentas.

**Principales archivos:**

- `fintech.py`
- `auditoria_integracion.py`
- `limpieza_fintech.py`
- `integracion_fintech.py`
- `estadisticas_fintech.py`
- `caracterizacion_fintech.py`
- `entrenamiento_fintech.py`
- `entrenamiento_fintech_optimizado.py`
- `experimento_ruido_fintech.py`
- `graficas_fintech.py`
- `graficas_fase3_fintech.py`
- `revision_fintech.py`
- `verificar_fintech.py`

Bases de datos:

- `fintech_fraud.db`
- `fintech_fraud_limpia.db`

## 3.2 Ecommerce – Abandono de clientes

Esta base de datos contiene información sobre usuarios, sesiones de navegación y órdenes de compra.

Se realizó la integración de las tablas para generar una sola fila por usuario, incorporando variables relacionadas con navegación, compras, envíos y devoluciones.

**Principales archivos:**

- `auditoria_ecommerce.py`
- `limpieza_ecommerce.py`
- `integracion_ecommerce.py`
- `caracterizacion_ecommerce.py`
- `entrenamiento_ecommerce.py`
- `analiticas_ecommerce.py`
- `revision_ecommerce.py`
- `verificar_ecommerce.py`

Bases de datos:

- `ecommerce_churn_ltv.db`
- `ecommerce_churn_ltv_limpia.db`

Carpetas de resultados:

- `resultados_caracterizacion`
- `resultados_fase3`
- `resultados_preguntas_analiticas`

**Resultados de las preguntas analíticas:**

- Los días de envío obtuvieron la mayor capacidad individual de discriminación entre riesgo medio y alto, con un AUC de 0.7794.
- Los primeros cinco componentes principales explicaron el 56.1689 % de la varianza.
- El canal Paid_Search presentó la mayor tasa de falsos negativos en abandono alto, alcanzando un 16.78 % con XGBoost.

## 3.3 Smart Grid – Estabilidad de la red eléctrica

Esta base de datos está orientada al análisis de variables relacionadas con el comportamiento y la estabilidad de una red eléctrica.

Se desarrollaron procesos de auditoría, limpieza, integración, caracterización y entrenamiento de modelos de clasificación.

**Principales archivos:**

- `auditoria_smart_grid.py`
- `auditoria_integracion_smart_grid.py`
- `limpieza_smart_grid.py`
- `integracion_smart_grid.py`
- `caracterizacion_smart_grid.py`
- `entrenamiento_smart_grid.py`
- `entrenamiento_smart_grid_sin_fuga.py`
- `preparar_modelo_smart_grid.py`
- `preparar_integracion_smart_grid.py`
- `resolver_preguntas_smart_grid.py`
- `revision_smart_grid.py`
- `revision_objetivo_smart_grid.py`
- `listar_tablas_smart_grid.py`
- `correccion_smart_grid.py`

Bases de datos:

- `smart_grid_energy.db`
- `smart_grid_energy_limpia.db`

# 4. Fases del proyecto

## Fase 1 – ETL

Se realizaron procesos de extracción, transformación y carga de datos para preparar las tres bases de datos.

Las actividades incluyeron:

- Auditoría de registros.
- Identificación de valores nulos.
- Detección y eliminación de duplicados.
- Corrección de valores inconsistentes.
- Normalización de variables.
- Integración de tablas.
- Generación de bases de datos limpias.

Las bases originales se conservaron y los procesos de limpieza generaron nuevas versiones para trabajar con información depurada.

## Fase 2 – Caracterización de variables

Se realizó un análisis exploratorio de los datos mediante estadísticas descriptivas y visualizaciones.

Se utilizaron:

- Histogramas.
- Gráficas de barras.
- Distribuciones de clases.
- Matrices de correlación.
- Análisis de variables numéricas y categóricas.
- Análisis de componentes principales.

Esta fase permitió identificar patrones, relaciones y características relevantes de cada base de datos.

## Fase 3 – Entrenamiento y evaluación

Se entrenaron tres modelos de aprendizaje automático:

**Regresión Logística:** utilizada para realizar tareas de clasificación.

**XGBoost:** algoritmo basado en árboles de decisión que permite realizar predicciones de clasificación.

**Red Neuronal con Backpropagation:** utilizada para aprender patrones a partir de los datos mediante el ajuste de pesos durante el entrenamiento.

Para evaluar los modelos se utilizaron métricas como:

- Accuracy.
- Precision.
- Recall.
- Macro F1.
- Matrices de confusión.
- Curvas de pérdida durante el entrenamiento.

# 5. Análisis de resultados

Se realizaron comparaciones entre los modelos para identificar sus diferencias de desempeño en cada una de las bases de datos.

También se desarrollaron análisis adicionales mediante PCA y preguntas analíticas para interpretar los resultados y reconocer variables importantes en cada problema.

En Ecommerce se analizaron específicamente las variables relacionadas con el abandono de clientes, el impacto de la reducción de dimensionalidad y los falsos negativos por canal de adquisición.

# 6. Tecnologías y herramientas utilizadas

- **Python:** desarrollo de scripts y análisis de datos.
- **SQLite:** almacenamiento y administración de las bases de datos.
- **Pandas:** manipulación y procesamiento de datos.
- **NumPy:** operaciones numéricas.
- **Scikit-learn:** preprocesamiento y entrenamiento de modelos.
- **XGBoost:** entrenamiento del algoritmo XGBoost.
- **Matplotlib:** generación de gráficas.
- **Joblib:** almacenamiento de modelos entrenados.

# 7. Instalación de dependencias

Para instalar las principales bibliotecas utilizadas en el proyecto, ejecutar:

```bash
pip install pandas numpy scikit-learn matplotlib xgboost joblib
```

# 8. Estructura del proyecto

La organización general del repositorio es la siguiente:

```text
Proyecto_Parcial_2/
│
├── ecommerce_churn_ltv.db/
│   ├── resultados_caracterizacion/
│   ├── resultados_fase3/
│   ├── resultados_preguntas_analiticas/
│   ├── auditoria_ecommerce.py
│   ├── limpieza_ecommerce.py
│   ├── integracion_ecommerce.py
│   ├── caracterizacion_ecommerce.py
│   ├── entrenamiento_ecommerce.py
│   ├── analiticas_ecommerce.py
│   ├── revision_ecommerce.py
│   ├── verificar_ecommerce.py
│   ├── ecommerce_churn_ltv.db
│   └── ecommerce_churn_ltv_limpia.db
│
├── fintech_fraud/
│   ├── auditoria_integracion.py
│   ├── limpieza_fintech.py
│   ├── integracion_fintech.py
│   ├── caracterizacion_fintech.py
│   ├── entrenamiento_fintech.py
│   ├── entrenamiento_fintech_optimizado.py
│   ├── experimento_ruido_fintech.py
│   ├── fintech_fraud.db
│   └── fintech_fraud_limpia.db
│
├── smart_grid_energy/
│   ├── auditoria_smart_grid.py
│   ├── limpieza_smart_grid.py
│   ├── integracion_smart_grid.py
│   ├── caracterizacion_smart_grid.py
│   ├── entrenamiento_smart_grid.py
│   ├── entrenamiento_smart_grid_sin_fuga.py
│   ├── preparar_modelo_smart_grid.py
│   ├── resolver_preguntas_smart_grid.py
│   ├── smart_grid_energy.db
│   └── smart_grid_energy_limpia.db
│
├── resultados_experimento_ruido/
├── resultados_fintech/
├── resultados_fintech_optimizados/
│
└── README.md
```

# 9. Ejecución del proyecto

Los programas se ejecutan desde la terminal de Python, ingresando primero a la carpeta correspondiente a cada base de datos.

Ejemplo para Ecommerce:

```bash
python auditoria_ecommerce.py
python limpieza_ecommerce.py
python integracion_ecommerce.py
python caracterizacion_ecommerce.py
python entrenamiento_ecommerce.py
python analiticas_ecommerce.py
```

Los demás scripts de revisión y verificación se pueden ejecutar según las necesidades de cada fase.

Para Fintech y Smart Grid se deben utilizar los scripts correspondientes a cada carpeta.

# 10. Resultados generados

Durante el desarrollo se generaron diferentes archivos y carpetas que contienen:

- Bases de datos limpias.
- Resultados de auditoría.
- Estadísticas descriptivas.
- Gráficas de caracterización.
- Matrices de confusión.
- Métricas de evaluación.
- Comparaciones de modelos.
- Resultados del análisis PCA.
- Modelos entrenados.
- Resultados de preguntas analíticas.

Estos archivos permiten consultar y revisar el desarrollo de las diferentes fases del proyecto.

# 11. Nota sobre las bases de datos

Las bases de datos originales se conservan para mantener la información de origen. Las versiones limpias se utilizan para los procesos posteriores de integración, caracterización y entrenamiento.

Debido al tamaño de algunos archivos, se debe verificar su disponibilidad en el repositorio. Si alguna base de datos no se incluye por sus dimensiones, será necesario colocarla manualmente en la carpeta correspondiente antes de ejecutar los scripts.

# 12. Autoría

Proyecto académico desarrollado en la Universidad Tecnológica de Querétaro como parte de la asignatura de Extracción de Conocimiento en Bases de Datos.

**Alumno:** [Fernanda Guadalupe Rodriguez Perez]  
**Grupo:** [IDGS17]  
