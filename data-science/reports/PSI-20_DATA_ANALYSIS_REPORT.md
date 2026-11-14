# NASA PSI-20 (ACME BRE) — Reporte de Ciencia de Datos y Limpieza
**NASA Space Apps Challenge 2026: Flame in Freefall**  
**Proyecto:** FireGuard AI / Curie-X  
**Autor:** Jonathan Manzanares (Área de Ciencia de Datos)  
**Módulo:** `data-science`  
**Destinatarios:** Elizabeth (Backend & Base de Datos), Graciela (Frontend & Visualización)

---

## 1. Resumen Ejecutivo y Contexto Científico

La investigación **PSI-20 (Advanced Combustion via Microgravity Experiments - Burning Rate Emulator / ACME BRE)** fue operada en la Estación Espacial Internacional (ISS) dentro del *Combustion Integrated Rack (CIR)* por el Centro de Investigación Glenn de la NASA (GRC).

### Propósito del Experimento
Emular la combustión de **materiales sólidos y plásticos espaciales reales** (como Polietileno, Polipropileno, Plexiglás/PMMA y Nailon) mediante un quemador poroso circular plano (de 25 mm y 50 mm) alimentado por mezclas gaseosas de etileno ($C_2H_4$) y metano ($CH_4$), midiendo el flujo de calor retroalimentado hacia la superficie y la radiación emitida.

### Hallazgo Crítico para la Seguridad en Hábitats Espaciales
1. **Procedimiento estándar actual en naves:** Ante un conato de incendio en la ISS, el primer paso operacional es apagar la ventilación forzada.
2. **Descubrimiento de BRE:**
   * En aire normal (21% $O_2$, 101.3 kPa), las llamas en microgravedad sin ventilación se **autoextinguen rápidamente** por sofocación y pérdida radiativa.
   * Sin embargo, en las **atmósferas de exploración espacial enriquecidas con oxígeno** planificadas para las misiones Artemis, bases lunares y Marte (26.5% $O_2$ a 70.3 kPa y 34.0% $O_2$ a 56.5 kPa), **el fuego se mantiene encendido en combustión cuasi-estacionaria por varios minutos sin necesidad de flujo de aire ni ventilación**.
   * Las muestras de mayor tamaño (50 mm) experimentan mayor pérdida radiativa y colapsan en inestabilidad tras aproximadamente 1.5 minutos.

---

## 2. Auditoría y Registro de Limpieza de Datos

El archivo original `data-science/data/raw/PSI-20/PSI-20_Experimental table_ACME BRE.csv` presentaba varias inconsistencias y limitaciones de granularidad que impedían su ingesta directa a PostgreSQL:

| Problema Identificado en Datos Crudos | Corrección Científica Aplicada | Impacto / Justificación |
|---|---|---|
| **Múltiples concentraciones en una sola celda:** `21; 26.5; 40` | Desagregación (*explode/unnest*) en filas atómicas individuales | Permite consultas SQL directas (`WHERE oxygen_percentage = 21.0`) y modelos matemáticos. |
| **Errores tipográficos de NASA:** `3400%` (fila 5) y `2100%` (fila 8) | Normalización a `34.0` y `21.0` | Corrección de error de digitación en los registros originales. |
| **Nombres de combustible inconsistentes:** `100% C2H4`, `100%C2H4`, `50% C2H4` | Estandarización a `Ethylene (100% C2H4)`, `Ethylene (50% C2H4 in N2)`, `Methane (100% CH4)` | Unificación de categorías y mapeo con su polímero equivalente. |
| **Fechas con meses en texto:** `Feb`, `March`, `Sept` | Conversión a estándar ISO 8601 (`YYYY-MM-DD`) y código de día GMT (`YYDDD`) | Compatibilidad estricta con tipos `DATE` de PostgreSQL. |
| **Presión ausente en la tabla resumen:** La tabla cruda indicaba que variaba sin dar el número | Deducción de las 3 presiones oficiales de NASA reportadas en los papers técnicos y tablas de test: 101.35 kPa (21% $O_2$), 70.33 kPa (26.5% $O_2$), 56.54 kPa (34.0% $O_2$) | Proporciona el valor exacto en kPa para las atmósferas estándar. |

---

## 3. Cumplimiento del Contrato Técnico con Backend (Reglas de Elizabeth)

Se han implementado todas las especificaciones solicitadas por Elizabeth para la base de datos y backend:

1. **Formato de Entrega:** Archivo CSV delimitado por comas, codificación `UTF-8`.
2. **Distinción Estricta entre `0.0` y `null/NaN`:**
   * **`flow_velocity_cms`:** En la investigación BRE, los experimentos se diseñaron explícitamente como una atmósfera **quiescente** (*quiescent microgravity*, sin ventilación ni convección forzada). Por lo tanto, el flujo de aire está controlado y fijado en **`0.0` cm/s**, cumpliendo la regla de que si un sensor o parámetro marca cero flujo, debe ser `0.0` y no nulo.
   * **`pressure_kpa`:** Para concentraciones donde la presión de cámara varió sin un valor nominal único fijo reportado (ej. pruebas de 40% o 25%), la celda se deja **completamente vacía (null / NaN)** sin colocar ceros ficticios.
3. **Mapeo de Variables Solicitadas:**
   * `test_id`: Identificador único (ej. `BRE-19039-01`).
   * `investigation`: `BRE`.
   * `fuel`: Nombre del combustible estandarizado.
   * `oxygen_percentage`: Valor numérico flotante (`21.0`, `26.5`, `34.0`, `40.0`).
   * `pressure_kpa`: Presión en kilopascales (`101.35`, `70.33`, `56.54`, o vacío).
   * `flow_velocity_cms`: `0.0`.
   * `gravity_level`: `'Microgravity'`.
   * `outcome`: `'sustained'`, `'unstable'`, `'extinguished'`.

---

## 4. Estructura de Archivos Generados

Los archivos limpios y estructurados están ubicados en:

* [`data-science/data/processed/psi_20_bre_clean.csv`](file:///home/jonathan/Documents/FireGuard_AI/data-science/data/processed/psi_20_bre_clean.csv): Dataset atómico con 43 condiciones individuales listo para importar a PostgreSQL.
* [`data-science/data/processed/psi_20_bre_sessions.csv`](file:///home/jonathan/Documents/FireGuard_AI/data-science/data/processed/psi_20_bre_sessions.csv): Resumen de las 18 jornadas de prueba en la ISS.
* [`data-science/data/processed/psi_20_bre_dictionary.json`](file:///home/jonathan/Documents/FireGuard_AI/data-science/data/processed/psi_20_bre_dictionary.json): Diccionario de datos formal con tipos, unidades y descripciones.
* [`data-science/notebooks/01_eda_psi20_acme_bre.ipynb`](file:///home/jonathan/Documents/FireGuard_AI/data-science/notebooks/01_eda_psi20_acme_bre.ipynb): Jupyter Notebook con análisis y validaciones.
* **Gráficas y Visualizaciones (para Frontend / Graciela):**
  * [`reports/figures/psi20_flammability_map.png`](file:///home/jonathan/Documents/FireGuard_AI/data-science/reports/figures/psi20_flammability_map.png): Mapa de inflamabilidad en microgravedad (Umbral de 25% $O_2$ vs Tamaño de Quemador).
  * [`reports/figures/psi20_fuel_outcomes.png`](file:///home/jonathan/Documents/FireGuard_AI/data-science/reports/figures/psi20_fuel_outcomes.png): Comparativa de desenlaces por combustible y polímero emulado.
  * [`reports/figures/psi20_atmosphere_matrix.png`](file:///home/jonathan/Documents/FireGuard_AI/data-science/reports/figures/psi20_atmosphere_matrix.png): Matriz de presiones de las atmósferas de exploración espacial de NASA.

---

## 5. Instrucciones de Ingesta para Elizabeth (PostgreSQL / FastAPI)

Para cargar el dataset directamente en la tabla de experimentos de la base de datos Neon:

```sql
COPY experiments (
    test_id, session_id, investigation, fuel,
    oxygen_percentage, pressure_kpa, flow_velocity_cms,
    gravity_level, outcome, burner_size_mm,
    emulated_material, test_date, notes
)
FROM '/path/to/data-science/data/processed/psi_20_bre_clean.csv'
WITH (FORMAT csv, HEADER true, DELIMITER ',', NULL '');
```
*(El parámetro `NULL ''` asegura que las celdas vacías de presión se interpreten correctamente como `NULL` de SQL).*
