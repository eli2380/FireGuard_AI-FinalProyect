# 🚀 Guía Maestra de Integración (Para Elizabeth y Graciela)
**De:** Equipo de Data Science & Machine Learning — *FireGuard Curie-X*  
**Para:** 
- **Elizabeth** (Backend Engineer / FastAPI & PostgreSQL Neon)  
- **Graciela** (Frontend & 3D Visualization Engineer / React, Next.js & Three.js)  
**Proyecto:** NASA Space Apps Challenge 2026: *"Flame in Freefall"*

---

Hola equipo 👋 Aquí tienen **toda la infraestructura de Ciencia de Datos, Machine Learning, Física Espacial y Documentación RAG** lista y empaquetada.

Esta guía está dividida en dos partes claras:
1. **[Parte 1: Para Elizabeth (Backend & Base de Datos)](#parte-1-para-elizabeth-backend--base-de-datos)**
2. **[Parte 2: Para Graciela (Frontend, UI/UX & Visor 3D)](#parte-2-para-graciela-frontend-uiux--visor-3d)**
3. **[Parte 3: Contrato de Endpoints API entre Frontend y Backend](#parte-3-contrato-de-endpoints-api-entre-frontend-y-backend)**

---

## 🗺️ Mapa de Artefactos de Data Science

```text
FireGuard_Curie-X/
├── rag_documents/                          # ⭐ Base de Conocimiento Científica para RAG
│   ├── manifest.json                       # Metadatos JSON de los 25 documentos (ID, peso, ruta)
│   ├── README.md                           # Índice y recomendaciones de chunking / vectorización
│   ├── ACME_BRE_Burning_Rate_Emulator/     # PSI-20 (7 documentos con prefijo PSI-20_...)
│   ├── ACME_CFI-G_Coflow_and_Inverse_.../  # PSI-159 (1 documento con prefijo PSI-159_...)
│   ├── ACME_E-FIELD_Electric_Field_.../    # PSI-22 (3 documentos con prefijo PSI-22_...)
│   ├── BASS_Burning_and_Suppression_.../   # PSI-26 (3 documentos con prefijo PSI-26_...)
│   ├── BASS-II_Burning_and_Suppression_.../# PSI-25 (3 documentos con prefijo PSI-25_...)
│   ├── FLEX_Flame_Extinction_Experiment/   # PSI-69 (1 documento con prefijo PSI-69_...)
│   ├── FLEX-2_Flame_Extinction_Experim.../ # PSI-68 (1 documento con prefijo PSI-68_...)
│   ├── SAFFIRE-II_Spacecraft_Fire_Safety/  # PSI-99 (1 documento con prefijo PSI-99_...)
│   ├── SAME_Smoke_Aerosol_Measurement_.../ # PSI-102 (4 documentos con prefijo PSI-102_...)
│   └── SAME-R_Smoke_Aerosol_Measuremen.../ # PSI-101 (1 documento con prefijo PSI-101_...)
└── data-science/
    ├── data/processed/
    │   ├── fireguard_master_experiments.csv # ⭐ 1,219 ensayos unificados de 9 investigaciones
    │   ├── flammability_simulation_matrix.json # ⭐ 540 estados físicos precalculados para Three.js
    │   ├── habitat_investigations_ranking.json # ⭐ Rankings de investigaciones por hábitat espacial
    │   ├── partial_gravity_flammability_envelope.json # ⭐ Escalamiento físico en Luna (1/6g) y Marte (3/8g)
    │   ├── earth_benefits_transfer.json     # ⭐ Mapeo de tecnologías terrestres derivadas de NASA
    │   ├── psi_24_catalog.csv / .json       # Catálogo de 24 investigaciones oficiales NASA PSI
    │   └── psi_*_clean.csv                  # 9 datasets limpios por investigación individual
    ├── models/
    │   ├── flammability_model.joblib        # ⭐ Modelo de Machine Learning entrenado (~3.1 MB)
    │   └── model_metadata.json              # Métricas de validación (Accuracy ~80%, K-Fold CV, F1)
    └── scripts/
        ├── predict_flammability.py          # Inferencia en tiempo real para FastAPI
        ├── partial_gravity_scaling.py       # Estimador de gravedad parcial (Luna / Marte)
        └── rank_investigations.py           # Motor de ranking por misión espacial
```

---

# Parte 1: Para Elizabeth (Backend & Base de Datos)

Elizabeth, todos los archivos cumplen con el contrato acordado por WhatsApp: formato CSV delimitado por comas, codificación `UTF-8`, nombres de columnas unificados y la **distinción estricta entre `0.0` medido/controlado y `null/NaN` para que tu clasificador llene `metadata_info` automáticamente**.

Tienes **8 tareas concretas de integración**:

### 1.1. Poblar PostgreSQL Neon (`fireguard_master_experiments.csv`)
Carga los 1,219 registros en tu tabla de producción:

```sql
CREATE TABLE psi_master_experiments (
    test_id VARCHAR(64) PRIMARY KEY,
    investigation VARCHAR(64) NOT NULL,
    fuel VARCHAR(128) NOT NULL,
    oxygen_percentage NUMERIC(5, 2) NOT NULL,
    pressure_kpa NUMERIC(6, 2),            -- NULL si no fue medido/reportado
    flow_velocity_cms NUMERIC(6, 2),       -- 0.0 es cero medido, NULL no reportado
    gravity_level VARCHAR(32) NOT NULL,
    outcome VARCHAR(32) NOT NULL,          -- 'sustained', 'unstable', 'extinguished'
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

COPY psi_master_experiments (
    test_id, investigation, fuel, oxygen_percentage,
    pressure_kpa, flow_velocity_cms, gravity_level,
    outcome, notes
)
FROM '/path/to/data-science/data/processed/fireguard_master_experiments.csv'
WITH (FORMAT csv, HEADER true, DELIMITER ',');
```

### 1.2. Endpoints de Consulta de Datos
- **`GET /api/v1/experiments`**: Lista paginada con filtros por `investigation`, `fuel`, `outcome`.
- **`GET /api/v1/experiments/{test_id}`**: Detalle de un ensayo específico con su objeto `metadata_info`.
- **`GET /api/v1/catalog`**: Retorna las 24 investigaciones de [psi_24_catalog.json](file:///home/jonathan/Documents/FireGuard_AI/data-science/data/processed/psi_24_catalog.json).

### 1.3. Endpoint de Predicción con Machine Learning (Microgravedad 0g)
Importa directamente la función `predict_flammability` de [data-science/scripts/predict_flammability.py](file:///home/jonathan/Documents/FireGuard_AI/data-science/scripts/predict_flammability.py):

```python
from fastapi import APIRouter
from pydantic import BaseModel, Field
from typing import Optional
from predict_flammability import predict_flammability

router = APIRouter(prefix="/api/v1/predict", tags=["AI Prediction"])

class FlammabilityRequest(BaseModel):
    fuel: str = Field(..., example="PMMA")
    oxygen_percentage: float = Field(..., ge=0.0, le=100.0, example=26.5)
    pressure_kpa: Optional[float] = Field(101.3, example=70.3)
    flow_velocity_cms: Optional[float] = Field(0.0, example=5.0)
    gravity_level: Optional[str] = Field("Microgravity", example="Microgravity")

@router.post("/flammability")
def predict_flammability_endpoint(payload: FlammabilityRequest):
    return predict_flammability(
        fuel=payload.fuel,
        oxygen_percentage=payload.oxygen_percentage,
        pressure_kpa=payload.pressure_kpa,
        flow_velocity_cms=payload.flow_velocity_cms,
        gravity_level=payload.gravity_level
    )
```

### 1.4. Endpoint de Predicción en Gravedad Parcial (Luna 1/6g & Marte 3/8g)
Importa el estimador [partial_gravity_scaling.py](file:///home/jonathan/Documents/FireGuard_AI/data-science/scripts/partial_gravity_scaling.py):

```python
from partial_gravity_scaling import PartialGravityPredictor

pg_predictor = PartialGravityPredictor()

class PartialGravityRequest(BaseModel):
    material: str = Field(..., example="PMMA (Acrylic)")
    oxygen_pct: float = Field(..., example=34.0)
    pressure_kpa: Optional[float] = Field(56.0, example=56.0)
    forced_flow_cms: Optional[float] = Field(5.0, example=5.0)
    target_gravity: str = Field("Moon", example="Moon") # 'Microgravity', 'Moon', 'Mars', 'Earth'

@router.post("/predict/partial-gravity")
def predict_partial_gravity_endpoint(payload: PartialGravityRequest):
    return pg_predictor.evaluate(
        material=payload.material,
        oxygen_pct=payload.oxygen_pct,
        pressure_kpa=payload.pressure_kpa,
        forced_flow_cms=payload.forced_flow_cms,
        target_gravity=payload.target_gravity
    )
```

### 1.5. Endpoint de Rankings por Hábitat Espacial
Sirve [habitat_investigations_ranking.json](file:///home/jonathan/Documents/FireGuard_AI/data-science/data/processed/habitat_investigations_ranking.json):

```python
RANKING_PATH = Path(__file__).resolve().parents[2] / "data-science" / "data" / "processed" / "habitat_investigations_ranking.json"

@router.get("/rankings/habitats")
def get_habitat_rankings(habitat: Optional[str] = None):
    with open(RANKING_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    if habitat and habitat in data["habitats"]:
        return data["habitats"][habitat]
    return data
```

### 1.6. Endpoint de Simulación Física para Three.js (Graciela)
Sirve [flammability_simulation_matrix.json](file:///home/jonathan/Documents/FireGuard_AI/data-science/data/processed/flammability_simulation_matrix.json) (540 estados precalculados):

```python
MATRIX_PATH = Path(__file__).resolve().parents[2] / "data-science" / "data" / "processed" / "flammability_simulation_matrix.json"

@router.get("/simulation/matrix")
def get_simulation_matrix():
    with open(MATRIX_PATH, "r", encoding="utf-8") as f:
        return json.load(f)
```

### 1.7. Endpoint de Asistente Conversacional RAG Adaptativo con Personalización (`rag_documents/`)
> **DOCUMENTO DE INVESTIGACIÓN COMPLETO:** Lee [INVESTIGACION_IA_PERSONALIZADA_RAG.md](file:///home/jonathan/Documents/FireGuard_AI/data-science/reports/INVESTIGACION_IA_PERSONALIZADA_RAG.md) para ver la arquitectura teórica, esquemas Pydantic completos y respuestas comparativas de los 5 perfiles.

Los 25 documentos de [rag_documents](file:///home/jonathan/Documents/FireGuard_AI/rag_documents) tienen el prefijo `PSI-n_` y están catalogados en `rag_documents/manifest.json`. Para personalizar las respuestas según la profesión o nivel del usuario sin sufrir alucinaciones, usa el motor [rag_persona_engine.py](file:///home/jonathan/Documents/FireGuard_AI/data-science/scripts/rag_persona_engine.py):

```python
from rag_persona_engine import build_personalized_rag_prompt, UserPersona
from predict_flammability import predict_flammability

class ChatQueryRequest(BaseModel):
    query: str
    user_persona: Optional[str] = "student" # 'aerospace_engineer', 'physicist', 'chemist', 'mathematician', 'student'
    include_ml_prediction: Optional[bool] = False
    ml_input: Optional[FlammabilityRequest] = None

@router.post("/chat/query")
async def rag_query_endpoint(req: ChatQueryRequest):
    # 1. Recuperar chunks de rag_documents con tu retriever vectorial (pgvector/Neon)
    retrieved_chunks = await get_relevant_chunks(req.query, top_k=4)
    
    # 2. Ejecutar predict_flammability() si el usuario pide cálculo de riesgo
    ml_context = None
    if req.include_ml_prediction and req.ml_input:
        ml_context = predict_flammability(
            material=req.ml_input.material,
            oxygen_concentration=req.ml_input.oxygen_concentration,
            flow_velocity_cm_s=req.ml_input.flow_velocity_cm_s,
            pressure_kpa=req.ml_input.pressure_kpa,
            gravity_level=req.ml_input.gravity_level
        )
    
    # 3. Construir prompt personalizado y blindado con citas obligatorias de NASA PSI
    prompt_pkg = build_personalized_rag_prompt(
        user_persona=req.user_persona,
        query=req.query,
        retrieved_chunks=retrieved_chunks,
        ml_prediction_context=ml_context
    )
    
    # 4. Llamar a tu LLM (system_prompt=prompt_pkg["system_prompt"], user_message=prompt_pkg["user_message"])
    answer = await call_llm(prompt_pkg["system_prompt"], prompt_pkg["user_message"])
    
    return {
        "answer": answer,
        "persona_applied": prompt_pkg["persona_applied"],
        "citations": [c["source"] for c in retrieved_chunks],
        "ml_context": ml_context
    }
```

### 1.8. Endpoint de Beneficios Terrestres
Sirve [earth_benefits_transfer.json](file:///home/jonathan/Documents/FireGuard_AI/data-science/data/processed/earth_benefits_transfer.json):

```python
EARTH_PATH = Path(__file__).resolve().parents[2] / "data-science" / "data" / "processed" / "earth_benefits_transfer.json"

@router.get("/earth-benefits")
def get_earth_benefits():
    with open(EARTH_PATH, "r", encoding="utf-8") as f:
        return json.load(f)
```

---

# Parte 2: Para Graciela (Frontend, UI/UX & Visor 3D)

Graciela, tienes en tus manos toda la base científica y los datos precalculados para construir un **Dashboard interactivo de nivel aeroespacial**. No necesitas calcular física pesada en el navegador: todo está precalculado para que tu interfaz vuele a 60 FPS.

Aquí están los **6 módulos clave que debes construir en el Frontend**:

### 2.1. Visor 3D Interactivo de Llamas (Three.js / WebGL / Canvas)
Este es el componente visual más impactante del proyecto ante el jurado de la NASA:
- **Datos de entrada:** Consume el endpoint `GET /api/v1/simulation/matrix` (o importa directamente [flammability_simulation_matrix.json](file:///home/jonathan/Documents/FireGuard_AI/data-science/data/processed/flammability_simulation_matrix.json)).
- **Controles en la UI:**
  - Selector de Material: PMMA (acrílico), Tejido SIBAL, Metano, Gota de Heptano, Nomex III, Cable Kapton.
  - Slider de Oxígeno ($O_2$): $14\%$ a $34\%$.
  - Slider de Flujo de Ventilación: $0$ a $20\text{ cm/s}$.
  - Selector de Presión: $56\text{ kPa}$ (Artemis), $70.3\text{ kPa}$, $101.3\text{ kPa}$ (ISS).
  - **Selector de Gravedad:**
    - 🚀 **Microgravedad ($0\text{ g}$):** Renderiza una **esfera azul translúcida y brillante** (usa `flame_color_hex`: `#4da6ff` o `#3366ff`), sin cola convectiva, con partículas de hollín suspendidas si es inestable.
    - 🌙 **Gravedad Lunar ($1/6\text{ g}$):** La llama 3D se alarga ligeramente hacia arriba en forma de elipsoide, se vuelve más brillante y muestra avance continuo (`spread_rate_mms`).
    - 🌍 **Tierra ($1\text{ g}$):** Llama tradicional parpadeante y elongada hacia arriba.

### 2.2. Recomendador y Ranking por Misión Espacial
Responde al segundo requerimiento del reto (*"ranks investigations to deliver fire safety insights for human space exploration"*):
- **Datos de entrada:** Consume `GET /api/v1/rankings/habitats` (o [habitat_investigations_ranking.json](file:///home/jonathan/Documents/FireGuard_AI/data-science/data/processed/habitat_investigations_ranking.json)).
- **Diseño en la UI:**
  - Tabs o botones de selección de misión:
    - 🌙 **Base Lunar Artemis** ($34\% O_2$, $56\text{ kPa}$)
    - 🚜 **Rover Presurizado de Exploración**
    - 🛰️ **Estación Espacial ISS / Lunar Gateway** ($21\% O_2$, $101.3\text{ kPa}$)
    - 🔴 **Hábitat en Marte** ($28\% O_2$, $65\text{ kPa}$)
    - 🚨 **Detección Temprana de Humo y Pirólisis**
  - Al hacer clic en un hábitat, muestra tarjetas con el **Top 5 de investigaciones de la NASA más relevantes**, su barra de porcentaje de afinidad técnica (0 a 100%) y la justificación científica de por qué es relevante para esa misión.

### 2.3. Calculadora de Riesgo de Incendio con IA (Widget Predictivo)
- **Datos de entrada:** Consume `POST /api/v1/predict/flammability` y `POST /api/v1/predict/partial-gravity`.
- **Diseño en la UI:**
  - Muestra un **Gauge / Tacómetro de Riesgo** (de 0 a 100) que cambia de color:
    - **0 - 24 (Verde):** `LOW RISK` (Extinción natural / condiciones seguras).
    - **25 - 44 (Amarillo):** `MODERATE RISK` (Combustión inestable / oscilatoria).
    - **45 - 74 (Naranja):** `HIGH RISK` (Llama sostenida bajo flujo forzado).
    - **75 - 100 (Rojo):** `CRITICAL RISK` (Atmósfera altamente inflamable).
  - Caja de alerta con la **Recomendación Operacional para Astronautas** (ej. *"Cierre inmediato de ductos de ventilación forzada e inicio de supresión gaseosa"*).

### 2.4. Explorador Interactivo de los 1,219 Ensayos de NASA PSI
- **Datos de entrada:** Consume `GET /api/v1/experiments`.
- **Diseño en la UI:**
  - Tabla dinámica moderna (tipo TanStack Table o DataGrid) con paginación y búsqueda instantánea.
  - Filtros rápidos por:
    - Campaña: ACME BRE, BASS, BASS-II, CFI-G, E-FIELD, FLEX, FLEX-2, SAFFIRE, SAME.
    - Resultado: `sustained`, `unstable`, `extinguished`.
    - Nivel de Gravedad: `Microgravity`, `1/6 g`, `1 g`.
  - Al hacer clic en una fila, abre un modal con la ficha técnica detallada y la etiqueta `metadata_info`.

### 2.5. Chatbot / Asistente Espacial con IA (RAG)
- **Datos de entrada:** Consume `POST /api/v1/chat/query`.
- **Diseño en la UI:**
  - Ventana de chat flotante o panel lateral con estética de consola espacial de la NASA (tipo terminal Artemis).
  - Sugerencias rápidas para el usuario:
    - *"¿Por qué la combustión en la Luna puede ser más peligrosa que en gravedad cero?"*
    - *"¿Qué materiales se autoextinguen en microgravedad según BASS-II?"*
    - *"¿Cómo influye el 34% de oxígeno en la ropa de los astronautas?"*
  - En cada respuesta del bot, muestra badges o etiquetas con las **fuentes citadas de la NASA** (`[PSI-20_BRE_final_report.pdf]`, `[PSI-25_BASS-II_Summary.pdf]`).

### 2.6. Sección "Del Espacio a la Tierra" (Beneficios Terrestres)
- **Datos de entrada:** Consume `GET /api/v1/earth-benefits` (o [earth_benefits_transfer.json](file:///home/jonathan/Documents/FireGuard_AI/data-science/data/processed/earth_benefits_transfer.json)).
- **Diseño en la UI:**
  - Cuadrícula de tarjetas interactivas mostrando:
    - 🚒 **Trajes térmicos para bomberos:** Cómo los datos de BASS y SAFFIRE crearon la norma NFPA 1971 con textiles Nomex/Kevlar.
    - 💧 **Extintores de niebla de agua:** Cómo FLEX reemplazó el gas Halón contaminante en centros de datos.
    - ⛏️ **Seguridad en minas:** Cómo los sensores de SAME detectan humo sub-micrónico antes del fuego abierto.

---

# Parte 3: Contrato de Endpoints API entre Frontend y Backend

Este cuadro resume exactamente la comunicación entre Elizabeth (Backend) y Graciela (Frontend):

| Método | Endpoint | Parámetros / Payload | Respuesta JSON | Componente en el Frontend |
|---|---|---|---|---|
| `GET` | `/api/v1/experiments` | `?investigation=&fuel=&outcome=&page=1` | Array de ensayos + paginación | Tabla Exploradora de Ensayos |
| `GET` | `/api/v1/experiments/{id}` | `path: id` (ej: `BRE-01`) | Ficha técnica + `metadata_info` | Modal de Detalle de Ensayo |
| `GET` | `/api/v1/catalog` | Ninguno | Las 24 investigaciones de NASA PSI | Catálogo de Investigaciones |
| `GET` | `/api/v1/rankings/habitats` | `?habitat=moon_base_artemis` | Ranking con scores y justificación | Selector de Misión Espacial |
| `POST`| `/api/v1/predict/flammability` | `{fuel, oxygen_percentage, pressure_kpa, flow_velocity_cms}` | Predicción, probabilidades, score 0-100 y recomendación | Calculadora de Riesgo (0g) |
| `POST`| `/api/v1/predict/partial-gravity`| `{material, oxygen_pct, pressure_kpa, forced_flow_cms, target_gravity}` | Física de boyamiento, tasa de avance en mm/s y score | Simulador Luna (1/6g) y Marte (3/8g) |
| `GET` | `/api/v1/simulation/matrix` | Ninguno | 540 escenarios con física para Three.js | Visor 3D de la Llama |
| `POST`| `/api/v1/chat/query` | `{query: "pregunta del usuario"}` | Respuesta textual con citas oficiales `PSI-n` | Asistente Científico (Chatbot) |
| `GET` | `/api/v1/earth-benefits` | Ninguno | 5 casos de impacto tecnológico en la Tierra | Sección de Beneficios Terrestres |

---

¡Con esto el equipo tiene todo alineado y listo para ensamblar un proyecto ganador en la competencia de la NASA! 🚀🔥
