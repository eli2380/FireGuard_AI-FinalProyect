"""
Generate Notebooks 06, 07, 08, and 09 for FireGuard AI Data Science
"""

import os
import json

def make_notebook(cells):
    return {
        "cells": cells,
        "metadata": {
            "language_info": {
                "name": "python",
                "version": "3.12"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 5
    }

def md_cell(text):
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" for line in text.strip().split("\n")]
    }

def code_cell(code):
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + "\n" for line in code.strip().split("\n")]
    }

def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    nb_dir = os.path.join(base_dir, "notebooks")
    
    # -------------------------------------------------------------
    # 06_eda_psi22_efield.ipynb
    # -------------------------------------------------------------
    nb6_cells = [
        md_cell("""# NASA PSI-22: ACME Electric-Field Effects on Diffusion Flames (E-FIELD)
**Exploratory Data Analysis (EDA) & Ionic Wind Diagnostics**
NASA Space Apps Challenge 2026 — *FireGuard AI / Curie-X*

Analiza la interacción de campos electrostáticos (mallas de alta tensión) con llamas de difusión de metano y etileno en microgravedad."""),
        code_cell("""import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

data_path = Path('../data/processed/psi_22_efield_clean.csv')
df = pd.read_csv(data_path)
print("Dimensiones del dataset:", df.shape)
df.head()"""),
        md_cell("""## 1. Contrato de Datos y Variables Clave
- Cumple estrictamente con el esquema de Elizabeth (`test_id`, `investigation`, `fuel`, `oxygen_percentage`, `pressure_kpa`, `flow_velocity_cms`, `gravity_level`, `outcome`).
- En microgravedad quiescente, el flujo forzado es `0.0 cm/s`."""),
        code_cell("""print("Combustibles evaluados:", df['fuel'].unique())
print("\\nDistribución de Resultados:")
print(df['outcome'].value_counts())
print("\\nPolaridad de malla electrostática:")
print(df['mesh_polarity'].value_counts())"""),
        md_cell("""## 2. Análisis de Estabilidad y Supresión por Viento Iónico
Los campos eléctricos inducen fuerzas sobre iones de llama ($HCO^+$, $H_3O^+$), generando corrientes convectivas artificiales ("viento iónico") capaces de mitigar el hollín o extinguir la llama."""),
        code_cell("""ct = pd.crosstab(df['fuel'], df['outcome'], margins=True)
ct"""),
        code_cell("""plt.figure(figsize=(8, 4))
sns.countplot(data=df, x='fuel', hue='outcome', palette='Set2')
plt.title('PSI-22 E-FIELD: Desempeño de Llamas bajo Control Electroestático')
plt.xlabel('Combustible Gaseoso')
plt.ylabel('Cantidad de Ensayos')
plt.tight_layout()
plt.show()""")
    ]
    
    with open(os.path.join(nb_dir, "06_eda_psi22_efield.ipynb"), "w", encoding="utf-8") as f:
        json.dump(make_notebook(nb6_cells), f, indent=2)
    print("Created 06_eda_psi22_efield.ipynb")

    # -------------------------------------------------------------
    # 07_eda_psi68_69_flex.ipynb
    # -------------------------------------------------------------
    nb7_cells = [
        md_cell("""# NASA PSI-68 & PSI-69: Flame Extinction Experiment (FLEX & FLEX-2)
**Exploratory Data Analysis (EDA) — Microgravity Liquid Droplet Combustion**
NASA Space Apps Challenge 2026 — *FireGuard AI / Curie-X*

Estudio de combustión esférica de gotas aisladas de hidrocarburos líquidos (Metanol, Heptano, Etanol, Decano) a bordo del CIR (Combustion Integrated Rack) en la ISS."""),
        code_cell("""import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

df68 = pd.read_csv('../data/processed/psi_68_flex2_clean.csv')
df69 = pd.read_csv('../data/processed/psi_69_flex_clean.csv')
df = pd.concat([df68, df69], ignore_index=True)
print(f"Total ensayos combinados FLEX / FLEX-2: {len(df)}")
df.head()"""),
        md_cell("""## 1. Verificación de Formato y Variables Clave
- Líquidos ensayados: Metanol puro, Heptano, Decano, mezclas Heptano-IsoOctano, Propanol-Glicerol.
- Entorno: Microgravedad estricta sin convección natural boyante."""),
        code_cell("""print("Distribución de resultados:")
print(df['outcome'].value_counts())
print("\\nTop 5 gotas combustibles más testeadas:")
print(df['fuel'].value_counts().head(5))"""),
        md_cell("""## 2. Fenómenos de Extinción Radiativa vs Cinética
En gotas esféricas en microgravedad, la pérdida radiativa del hollín o del vapor caliente provoca la autoextinción antes del consumo completo del líquido (diámetro de extinción $d_e$)."""),
        code_cell("""plt.figure(figsize=(10, 5))
top_fuels = df['fuel'].value_counts().head(5).index
sns.countplot(data=df[df['fuel'].isin(top_fuels)], y='fuel', hue='outcome', palette='Set1')
plt.title('FLEX & FLEX-2: Extinción de Gotas en Microgravedad')
plt.xlabel('Ensayos')
plt.ylabel('Combustible Líquido')
plt.tight_layout()
plt.show()"""),
        code_cell("""# Matriz de O2 vs Presión
plt.figure(figsize=(8, 5))
sns.scatterplot(data=df, x='oxygen_percentage', y='pressure_kpa', hue='outcome', alpha=0.7, palette={'sustained': 'forestgreen', 'extinguished': 'crimson', 'unstable': 'orange'})
plt.title('Envolvente de Extinción de Gotas (O2 vs Presión)')
plt.grid(True, linestyle='--', alpha=0.5)
plt.tight_layout()
plt.show()""")
    ]

    with open(os.path.join(nb_dir, "07_eda_psi68_69_flex.ipynb"), "w", encoding="utf-8") as f:
        json.dump(make_notebook(nb7_cells), f, indent=2)
    print("Created 07_eda_psi68_69_flex.ipynb")

    # -------------------------------------------------------------
    # 08_eda_saffire_same.ipynb
    # -------------------------------------------------------------
    nb8_cells = [
        md_cell("""# NASA PSI-98..102: SAFFIRE (I-III) & SAME / SAME-R
**Exploratory Data Analysis (EDA) — Vehicle-Scale Fires & Spacecraft Smoke Aerosols**
NASA Space Apps Challenge 2026 — *FireGuard AI / Curie-X*

Combina:
1. **SAFFIRE I, II, III (PSI-98, 99, 100):** Ensayos reales de fuego a gran escala en naves de reabastecimiento Cygnus no tripuladas tras desatracar de la ISS (tejido SIBAL de 0.4 m x 1.0 m y muestras de material).
2. **SAME & SAME-R (PSI-101, 102):** Experimento de Monitoreo de Aerosoles de Humo generados por pirólisis de cables y materiales aeroespaciales sobrecalentados."""),
        code_cell("""import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

df_saffire = pd.read_csv('../data/processed/psi_saffire_clean.csv')
df_same = pd.read_csv('../data/processed/psi_same_clean.csv')

print(f"SAFFIRE ensayos a gran escala: {len(df_saffire)}")
print(f"SAME ensayos de aerosoles y pirólisis: {len(df_same)}")"""),
        md_cell("""## 1. SAFFIRE: Fuego Real a Escala de Nave Espacial
El tejido SIBAL (75% Algodón / 25% Fibra de vidrio) expuesto a flujos de ventilación forzada entre 20 y 30 cm/s sostuvo llamas masivas de hasta 420 segundos en microgravedad."""),
        code_cell("""print("SAFFIRE Resumen:")
print(df_saffire[['test_id', 'investigation', 'fuel', 'oxygen_percentage', 'flow_velocity_cms', 'outcome']])"""),
        code_cell("""plt.figure(figsize=(8, 4))
sns.scatterplot(data=df_saffire, x='flow_velocity_cms', y='oxygen_percentage', hue='outcome', s=150, palette={'sustained': 'forestgreen', 'extinguished': 'crimson'})
plt.title('SAFFIRE I-III: Propagación a Gran Escala vs Flujo Forzado')
plt.grid(True, linestyle='--', alpha=0.6)
plt.tight_layout()
plt.show()"""),
        md_cell("""## 2. SAME: Precursores de Incendio y Pirólisis de Cables
Detección temprana de partículas de humo ultrafinas (diámetro 0.01 - 10 µm) antes de la ignición de llama abierta en materiales como Kapton, Teflón y Silicona."""),
        code_cell("""print("SAME Materiales sometidos a pirólisis térmica:")
print(df_same['fuel'].value_counts())"""),
        code_cell("""plt.figure(figsize=(9, 4))
sns.countplot(data=df_same, y='fuel', hue='outcome', palette='magma')
plt.title('SAME / SAME-R: Desprendimiento de Partículas de Humo')
plt.xlabel('Ensayos')
plt.tight_layout()
plt.show()""")
    ]

    with open(os.path.join(nb_dir, "08_eda_saffire_same.ipynb"), "w", encoding="utf-8") as f:
        json.dump(make_notebook(nb8_cells), f, indent=2)
    print("Created 08_eda_saffire_same.ipynb")

    # -------------------------------------------------------------
    # 09_machine_learning_flammability_model.ipynb
    # -------------------------------------------------------------
    nb9_cells = [
        md_cell("""# FireGuard AI: Machine Learning Flammability Model
**Entrenamiento, Evaluación y Despliegue del Modelo Predictivo de Inflamabilidad en Microgravedad**
NASA Space Apps Challenge 2026 — *FireGuard AI / Curie-X*

Este notebook documenta la arquitectura del pipeline de Machine Learning entrenado sobre **1,219 ensayos empíricos de 9 investigaciones de NASA Physical Sciences Informatics (PSI)**:
- ACME BRE (PSI-20)
- ACME E-FIELD (PSI-22)
- ACME CFI-G (PSI-159)
- BASS (PSI-26)
- BASS-II (PSI-25)
- FLEX (PSI-69)
- FLEX-2 (PSI-68)
- SAFFIRE I, II, III (PSI-98, 99, 100)
- SAME & SAME-R (PSI-101, 102)"""),
        code_cell("""import os
import json
import joblib
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix

# Cargar dataset unificado
df = pd.read_csv('../data/processed/fireguard_master_experiments.csv')
print(f"Total observaciones: {len(df)}")
df.head()"""),
        md_cell("""## 1. Ingeniería de Características (Feature Engineering)
Agrupamiento de materiales en familias canónicas de la industria aeroespacial:
- Polímeros sólidos (PMMA acrílico)
- Hidrocarburos gaseosos (Metano, Etano, Etileno, Propano, Butano)
- Gotas de combustible líquido (Metanol, Heptano, Decano)
- Tejidos y textiles de cabina (Algodón-Fibra de vidrio SIBAL, Nomex III)
- Aislantes eléctricos / cables (Kapton, Teflón, Silicona)"""),
        code_cell("""def categorize_fuel(fuel_str):
    f = str(fuel_str).lower()
    if 'pmma' in f or 'rod' in f or 'slab' in f or 'film' in f or 'sphere' in f:
        return 'Solid Polymer (PMMA)'
    elif any(gas in f for gas in ['methane', 'ch4', 'ethane', 'c2h6', 'ethylene', 'c2h4', 'propane', 'c3h8', 'butane', 'c4h10']):
        return 'Gaseous Hydrocarbon'
    elif 'droplet' in f or any(liq in f for liq in ['methanol', 'heptane', 'ethanol', 'decane', 'isooctane', 'propanol', 'glycerol', 'octane']):
        return 'Liquid Droplet Fuel'
    elif 'sibal' in f or 'cotton' in f:
        return 'Spacecraft Fabric (Cotton-Fiberglass)'
    elif 'nomex' in f:
        return 'Flame-Resistant Fabric (Nomex)'
    elif any(wire in f for wire in ['kapton', 'silicone', 'teflon', 'pyrell', 'lampwick']):
        return 'Wire Insulation / Pyrolysis Material'
    elif 'wax' in f or 'candle' in f:
        return 'Wax / Candle'
    else:
        return 'Other Spacecraft Material'

df['fuel_category'] = df['fuel'].apply(categorize_fuel)
df['fuel_category'].value_counts()"""),
        md_cell("""## 2. Pipeline de Preprocesamiento y Clasificador
Construcción de un `ColumnTransformer` que trata variables numéricas (`oxygen_percentage`, `pressure_kpa`, `flow_velocity_cms`) y categóricas (`fuel_category`, `gravity_level`), conectado a un `RandomForestClassifier` calibrado con pesos balanceados de clase."""),
        code_cell("""feature_num = ['oxygen_percentage', 'pressure_kpa', 'flow_velocity_cms']
feature_cat = ['fuel_category', 'gravity_level']
target = 'outcome'

X = df[feature_num + feature_cat]
y = df[target]

num_pipeline = Pipeline([
    ('imputer', SimpleImputer(strategy='median')),
    ('scaler', StandardScaler())
])

cat_pipeline = Pipeline([
    ('imputer', SimpleImputer(strategy='most_frequent')),
    ('encoder', OneHotEncoder(handle_unknown='ignore', sparse_output=False))
])

preprocessor = ColumnTransformer([
    ('num', num_pipeline, feature_num),
    ('cat', cat_pipeline, feature_cat)
])

clf = RandomForestClassifier(
    n_estimators=200,
    max_depth=12,
    min_samples_split=4,
    min_samples_leaf=2,
    class_weight='balanced',
    random_state=42
)

pipeline = Pipeline([
    ('preprocessor', preprocessor),
    ('classifier', clf)
])"""),
        md_cell("""## 3. Validación Cruzada Estratificada (5-Fold CV)"""),
        code_cell("""cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
scores = cross_val_score(pipeline, X, y, cv=cv, scoring='accuracy')
f1_scores = cross_val_score(pipeline, X, y, cv=cv, scoring='f1_macro')

print(f"Accuracy 5-Fold CV: {scores.mean():.4f} (+/- {scores.std():.4f})")
print(f"Macro F1 5-Fold CV: {f1_scores.mean():.4f} (+/- {f1_scores.std():.4f})")"""),
        md_cell("""## 4. Matriz de Confusión y Diagnóstico de Métricas"""),
        code_cell("""X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
pipeline.fit(X_train, y_train)
y_pred = pipeline.predict(X_test)

print(classification_report(y_test, y_pred))

labels = sorted(list(y.unique()))
cm = confusion_matrix(y_test, y_pred, labels=labels)

plt.figure(figsize=(7, 6))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=labels, yticklabels=labels)
plt.title('Matriz de Confusión - FireGuard AI Flammability Model')
plt.xlabel('Predicción')
plt.ylabel('Real')
plt.show()"""),
        md_cell("""## 5. Importancia de Variables en la Combustión Espacial"""),
        code_cell("""fitted_prep = pipeline.named_steps['preprocessor']
fitted_rf = pipeline.named_steps['classifier']

cat_names = list(fitted_prep.named_transformers_['cat'].named_steps['encoder'].get_feature_names_out(feature_cat))
all_features = feature_num + cat_names
importances = fitted_rf.feature_importances_

fi = pd.DataFrame({'feature': all_features, 'importance': importances}).sort_values('importance', ascending=False)
plt.figure(figsize=(9, 5))
sns.barplot(data=fi.head(10), x='importance', y='feature', palette='viridis')
plt.title('Top 10 Variables más Determinantes en la Combustión en Microgravedad')
plt.xlabel('Importancia (Gini Impurity)')
plt.show()"""),
        md_cell("""## 6. Integración con Inferencia en Producción
El modelo serializado se guarda en `models/flammability_model.joblib` y puede ser consumido por el backend de FastAPI o por la herramienta CLI `predict_flammability.py`."""),
        code_cell("""import sys
sys.path.append('../scripts')
from predict_flammability import predict_flammability

# Ejemplo de inferencia para cabina Artemis (26.5% O2, 70.3 kPa, 5 cm/s de flujo)
sample = predict_flammability(fuel='PMMA', oxygen_percentage=26.5, pressure_kpa=70.3, flow_velocity_cms=5.0)
print(json.dumps(sample, indent=2))""")
    ]

    with open(os.path.join(nb_dir, "09_machine_learning_flammability_model.ipynb"), "w", encoding="utf-8") as f:
        json.dump(make_notebook(nb9_cells), f, indent=2)
    print("Created 09_machine_learning_flammability_model.ipynb")

if __name__ == "__main__":
    main()
