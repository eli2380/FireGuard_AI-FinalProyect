# FireGuard Curie-X — Data Science & Machine Learning Engine
**NASA Space Apps Challenge 2026: "Flame in Freefall"**

Este módulo contiene la infraestructura completa de Ciencia de Datos y Machine Learning de **FireGuard Curie-X**. Integra pipelines de limpieza (ETL), análisis exploratorio (EDA), conjuntos de datos estandarizados basados en **NASA Physical Sciences Informatics (PSI)** (`psi.nasa.gov`), y un modelo predictivo de límites de inflamabilidad en microgravedad con soporte de inferencia para el backend en FastAPI y una matriz de simulación física para el visor 3D en Three.js/WebGL.

---

## 1. Arquitectura del Módulo

```text
data-science/
├── README.md                          # Documentación técnica, contratos y guía de inferencia
├── requirements_data_science.txt      # Dependencias aisladas de Ciencia de Datos / ML
├── data/
│   ├── raw/                           # Datos fuente y telemetría original de NASA PSI (ignorado en git)
│   └── processed/                     # Datasets procesados bajo el esquema oficial
│       ├── psi_24_catalog.csv/.json   # Catálogo maestro de 24 investigaciones NASA PSI
│       ├── fireguard_master_experiments.csv # 1,219 ensayos unificados de microgravedad
│       ├── flammability_simulation_matrix.json # 540 escenarios precalculados para el visor 3D
│       ├── psi_20_bre_clean.csv       # ACME BRE (Burning Rate Emulator)
│       ├── psi_22_efield_clean.csv    # ACME E-FIELD (Ionic Wind & Electric Fields)
│       ├── psi_25_bass2_clean.csv     # BASS-II (Burning and Suppression of Solids - II)
│       ├── psi_26_bass_clean.csv      # BASS (Burning and Suppression of Solids)
│       ├── psi_68_flex2_clean.csv     # FLEX-2 (Flame Extinction Experiment - 2)
│       ├── psi_69_flex_clean.csv      # FLEX (Flame Extinction Experiment)
│       ├── psi_159_cfig_clean.csv     # ACME CFI-G (Coflow & Inverse Flames)
│       ├── psi_saffire_clean.csv      # SAFFIRE I, II, III (Large-scale Spacecraft Fires)
│       └── psi_same_clean.csv         # SAME & SAME-R (Spacecraft Smoke Particle Aerosols)
├── models/
│   ├── flammability_model.joblib      # Pipeline RandomForest serializado (~3.1 MB)
│   └── model_metadata.json            # Métricas, hiperparámetros y validación cruzada
├── notebooks/
│   ├── 01_eda_psi20_acme_bre.ipynb
│   ├── 02_eda_psi25_bass2.ipynb
│   ├── 03_eda_psi26_bass.ipynb
│   ├── 04_eda_psi159_cfig.ipynb
│   ├── 05_fireguard_master_analysis.ipynb
│   ├── 06_eda_psi22_efield.ipynb
│   ├── 07_eda_psi68_69_flex.ipynb
│   ├── 08_eda_saffire_same.ipynb
│   └── 09_machine_learning_flammability_model.ipynb
├── reports/
│   ├── PSI-20_DATA_ANALYSIS_REPORT.md
│   └── figures/                       # Gráficas analíticas de alta resolución (300 DPI)
└── scripts/
    ├── train_flammability_model.py    # Entrenamiento y evaluación K-Fold CV del modelo
    ├── predict_flammability.py        # Módulo de inferencia en tiempo real para FastAPI / CLI
    ├── build_simulation_matrix.py     # Generador de rejilla de simulación para frontend
    ├── build_master_dataset.py        # Compilador del dataset unificado
    └── clean_*.py / eda_*.py          # Scripts ETL por investigación
```

---

## 2. Contrato de Datos con el Backend (Reglas de Elizabeth)

Todos los datasets procesados en `data/processed/` cumplen estrictamente con la especificación de interoperabilidad:
- **Formato:** CSV delimitado por comas, codificación `UTF-8` (y réplicas en `.json`).
- **Variables estándar:**
  - `test_id`: Identificador unívoco del ensayo (ej. `BRE-01`, `BASS2-T014`, `SAFFIRE-1-T01`).
  - `investigation`: Campaña oficial de la NASA (`BRE`, `BASS-II`, `BASS`, `CFI-G`, `E-FIELD`, `FLEX`, `FLEX-2`, `SAFFIRE-I..III`, `SAME`).
  - `fuel`: Combustible o material testeado (`Methane`, `PMMA Slab`, `SIBAL Fabric`, `Heptane Droplet`, `Kapton`).
  - `oxygen_percentage`: Porcentaje volumétrico de $O_2$ (ej. `21.0`, `26.5`, `34.0`).
  - `pressure_kpa`: Presión ambiental en kiloPascales (`101.3` a nivel del mar, `70.3` atmósfera de exploración Artemis).
  - `flow_velocity_cms`: Velocidad de ventilación forzada en cm/s.
  - `gravity_level`: Condición gravitatoria (`Microgravity`, `1/6 g`, `1 g`).
  - `outcome`: Resultado empírico observado (`sustained`, `unstable`, `extinguished`).
  - `notes`: Observaciones físicas sobre hollín, radiación, extinción o geometría de llama.
- **Regla crítica de ceros vs no reportados:**
  - **Cero controlado (`0.0`):** Si un sensor o condición estuvo activamente fijado en cero (ej. flujo forzado en ambiente quiescente), el valor es explícitamente `0` o `0.0`.
  - **No reportado (`null/NaN`):** Si una variable no fue medida o no aplica en ese ensayo, la celda se deja vacía (`null/NaN`) para que el backend la clasifique en `metadata_info`.

---

## 3. Investigaciones Procesadas en el Dataset Maestro (1,219 Ensayos)

| Investigación | NASA PSI ID | Total Ensayos | Combustibles / Materiales Clave | Fenómeno Principal |
|---|---|---|---|---|
| **ACME BRE** | PSI-20 | 43 | Quemadores porosos emulando PMMA/PE (Etileno, Metano) | Límite de inflamabilidad en atmósferas Artemis ($26.5\%$ y $34\% O_2$). |
| **ACME E-FIELD** | PSI-22 | 21 | Metano, Etileno | Mitigación y extinción de llamas por viento iónico (campos eléctricos). |
| **ACME CFI-G** | PSI-159 | 333 | Metano, Etano, Etileno, Propano, Butano | Estabilidad de llamas de difusión coaxiales normales e invertidas. |
| **BASS** | PSI-26 | 121 | Placas, películas y varillas de PMMA, velas de cera | Supresión de sólidos bajo flujo forzado con dilución de nitrógeno. |
| **BASS-II** | PSI-25 | 129 | Barras gruesas de PMMA (cilindros de 0.5 pulgada), telas de algodón | Extinción a baja velocidad de ventilación y espesor térmico. |
| **FLEX** | PSI-69 | 274 | Gotas de Heptano puro y mezclas Heptano-IsoOctano | Combustión esférica de gotas aisladas y diámetro de extinción. |
| **FLEX-2** | PSI-68 | 160 | Gotas de Metanol puro, mezclas Propanol-Glicerol | Extinción radiativa y combustión fría (cool flame regime). |
| **SAFFIRE I-III** | PSI-98..100 | 21 | Paneles de tela SIBAL ($0.4 \times 1.0\text{ m}$), PMMA | Incendios reales a gran escala en naves de reabastecimiento Cygnus. |
| **SAME / SAME-R**| PSI-101..102| 117 | Cables sobrecalentados (Kapton, Teflón, Silicona, Lampwick) | Detección temprana de partículas de aerosol de humo y pirólisis. |
| **TOTAL UNIFICADO** | **9 campañas** | **1,219** | **Sólidos, Líquidos, Gases y Textiles** | **Dataset maestro `fireguard_master_experiments.csv`** |

---

## 4. Modelo de Machine Learning (`flammability_model.joblib`)

El modelo es un **Random Forest Classifier Pipeline** optimizado para predecir si un material en microgravedad sostendrá una llama (`sustained`), entrará en régimen inestable/oscilatorio (`unstable`), o se autoextinguirá (`extinguished`).

### Métricas de Validación (5-Fold Stratified Cross-Validation)
- **Exactitud (Accuracy):** $79.6\% \pm 0.5\%$
- **Macro F1-Score:** $0.633$
- **Precisión en Autoextinción (`extinguished`):** $94\%$
- **Sensibilidad en Fuego Sostenido (`sustained`):** $72\%$
- **Artefactos generados:**
  - `models/flammability_model.joblib` (pesos serializados del pipeline preprocesador + modelo).
  - `models/model_metadata.json` (hiperparámetros, métricas y esquema).
  - `reports/figures/model_confusion_matrix.png` (matriz de confusión).
  - `reports/figures/model_feature_importance.png` (importancia de características).

---

## 5. Módulo de Inferencia para FastAPI y CLI (`predict_flammability.py`)

### Uso como librería Python en el Backend:
```python
from data_science.scripts.predict_flammability import predict_flammability

# Evaluar riesgo para material PMMA en cabina Artemis con flujo forzado
result = predict_flammability(
    fuel="PMMA",
    oxygen_percentage=26.5,
    pressure_kpa=70.3,
    flow_velocity_cms=5.0,
    gravity_level="Microgravity"
)

print(result)
```

**Respuesta JSON estructurada:**
```json
{
  "prediction": "sustained",
  "risk_score_0_100": 73.4,
  "risk_level": "HIGH",
  "probabilities": {
    "extinguished": 0.1270,
    "sustained": 0.6414,
    "unstable": 0.2316
  },
  "inputs": {
    "fuel_raw": "PMMA",
    "fuel_category": "Solid Polymer (PMMA)",
    "oxygen_percentage": 26.5,
    "pressure_kpa": 70.3,
    "flow_velocity_cms": 5.0,
    "gravity_level": "Microgravity"
  },
  "recommendation": "HIGH RISK: Flammability boundary exceeded under forced convective airflow. Reduce localized forced air velocity and monitor thermal imaging sensors.",
  "model_evidence": "NASA PSI Empirical Master Model (1,219 Microgravity Experiments)"
}
```

### Uso desde la consola (CLI):
```bash
python data-science/scripts/predict_flammability.py --fuel "PMMA" --oxygen 26.5 --pressure 70.3 --flow 5.0
```

---

## 6. Matriz de Simulación para el Visor 3D (`flammability_simulation_matrix.json`)

Para que el frontend en Three.js/WebGL (Graciela) renderice llamas y dinámicas de propagación sin necesidad de invocar Python en cada frame, se precomputó una cuadrícula multidimensional de 540 escenarios:
- **Materiales:** PMMA, Tejido SIBAL, Metano, Gota de Heptano, Nomex III, Cable Kapton.
- **Concentración de $O_2$:** $14.0\%$, $18.0\%$, $20.9\%$, $24.0\%$, $28.0\%$, $32.0\%$.
- **Velocidad de flujo:** $0.0$, $2.5$, $5.0$, $10.0$, $20.0\text{ cm/s}$.
- **Presión de cabina:** $56.0\text{ kPa}$ (hipobárica Artemis), $70.3\text{ kPa}$, $101.3\text{ kPa}$ (ISS).
- **Parámetros de renderizado físico incluidos:**
  - `flame_length_scale`: Escala geométrica de la llama esférica/elipsoidal.
  - `spread_rate_mms`: Tasa empírica de avance de frente de llama en mm/s.
  - `flame_color_hex`: Color espectral emitido (azul radiativo, amarillo de hollín, etc.).
  - `soot_production_level`: Nivel estimado de radiación y generación de hollín.

---

## 7. Ingesta a PostgreSQL (Neon) con Sentencia `COPY`

El archivo maestro `fireguard_master_experiments.csv` puede ser ingestarse de forma atómica en la base de datos de producción:

```sql
CREATE TABLE psi_master_experiments (
    test_id VARCHAR(64) PRIMARY KEY,
    investigation VARCHAR(64) NOT NULL,
    fuel VARCHAR(128) NOT NULL,
    oxygen_percentage NUMERIC(5, 2) NOT NULL,
    pressure_kpa NUMERIC(6, 2),
    flow_velocity_cms NUMERIC(6, 2),
    gravity_level VARCHAR(32) NOT NULL,
    outcome VARCHAR(32) NOT NULL,
    notes TEXT
);

COPY psi_master_experiments (
    test_id, investigation, fuel, oxygen_percentage,
    pressure_kpa, flow_velocity_cms, gravity_level,
    outcome, notes
)
FROM '/path/to/FireGuard_Curie-X/data-science/data/processed/fireguard_master_experiments.csv'
WITH (FORMAT csv, HEADER true, DELIMITER ',');
```
