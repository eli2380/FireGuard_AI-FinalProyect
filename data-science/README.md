# FireGuard Curie-X - Data Science Module
**NASA Space Apps Challenge 2026: "Flame in Freefall"**

Este módulo contiene los datos de investigación, pipelines ETL, modelos predictivos, notebooks exploratorios y utilidades de procesamiento para el proyecto **FireGuard Curie-X**. Está diseñado para catalogar, analizar y modelar el comportamiento del fuego y la combustión en microgravedad basados en la base de datos **NASA Physical Sciences Informatics (PSI)** (`psi.nasa.gov`), orientando los insights a la seguridad en hábitats espaciales (Artemis / Base Lunar / Marte) y transferencia tecnológica a la Tierra.

---

## 1. Estructura del Módulo

```text
data-science/
├── .gitignore               # Exclusión de datos crudos pesados, binarios y contexto privado
├── README.md                # Documentación del módulo y diccionario de datos
├── data/
│   ├── raw/                 # Datos crudos (PDFs, XLSX, ZIPs, telemetría original - ignorados por git)
│   └── processed/           # Datasets procesados y limpios versionados (JSON, CSV maestros)
├── notebooks/               # Jupyter / Marimo notebooks para EDA y experimentación
├── scripts/                 # Scripts de procesamiento, ETL, ingesta y modelado
└── models/                  # Pesos y artefactos de modelos entrenados (.joblib)
```

Los tres pilares de seguridad NASA que articulan el catálogo y los experimentos son:
1. **Prevención (`Prevention & Flammability`):** Control de fuentes de ignición y límites de inflamabilidad en materiales (ej. BASS, SAFFIRE, ACME BRE).
2. **Detección (`Detection`):** Caracterización de aerosoles y partículas de humo en microgravedad sin convección natural (ej. SAME, SAME-R, DAFT).
3. **Supresión (`Suppression`):** Extinción mediante dilución atmosférica ($CO_2$, $N_2$, $He$) o técnicas avanzadas (ej. FLEX, FLEX-2, BASS-II).

---

## 2. Diccionario de Datos (`psi_24_catalog`)

Los archivos maestros `data-science/data/processed/psi_24_catalog.json` y `data-science/data/processed/psi_24_catalog.csv` catalogan las 24 investigaciones oficiales de la NASA sobre combustión en microgravedad y tierra.

| Columna / Campo | Tipo (JSON) | Tipo SQL / DB | Descripción |
|---|---|---|---|
| `id` | `string` | `VARCHAR(32) PRIMARY KEY` | Identificador único oficial de la investigación en NASA PSI (ej. `PSI-117`). |
| `name` | `string` | `TEXT NOT NULL` | Nombre completo de la investigación o experimento espacial/terrestre. |
| `source` | `string` | `VARCHAR(64)` | Entidad u origen de los datos (por defecto `NASA PSI`). |
| `research_area` | `string` | `VARCHAR(100)` | Área temática de investigación (`Combustion Science`). |
| `investigation_type` | `string` | `VARCHAR(64)` | Tipo de investigación (`Microgravity Investigation` o `Ground Investigation`). |
| `gravity_condition` | `string` | `VARCHAR(64)` | Condición gravitatoria (`Microgravity` o `Ground / Modeling`). |
| `safety_pillar` | `string` | `VARCHAR(64)` | Pilar de seguridad espacial (`Detection`, `Suppression`, `Prevention & Flammability`). |
| `fuel_category` | `string` | `VARCHAR(64)` | Estado físico del combustible (`Solid`, `Liquid`, `Gas`, `Solid, Liquid`, `Liquid, Gas`, `Not reported`). |
| `priority_tier` | `string` | `VARCHAR(64)` | Clasificación de prioridad (`Core (Deep Data)` o `Secondary (Catalog & Modeling)`). |
| `summary_snippet` | `string` | `TEXT` | Resumen técnico del objetivo experimental y metodología utilizada. |
| `related_investigations` | `array[str]` (JSON) / `string` (CSV) | `TEXT[]` o `TEXT` | IDs de investigaciones relacionadas (en CSV como cadena separada por comas). |
| `source_url` | `string` | `TEXT` | Enlace de referencia al repositorio oficial de NASA PSI. |
| `evidence_tag` | `string` | `VARCHAR(32)` | Calificador de evidencia científica (`OBSERVED`). |

---

## 3. Integración con el Backend en FastAPI

El backend (`backend/`) consume los datos procesados mediante dos estrategias complementarias:

### Opción A: Carga directa en memoria / Pydantic (FastAPI)
Permite inicializar caché y servir los endpoints de catálogo (`GET /api/experiments`, `GET /api/experiments/{id}`) sin latencia de base de datos:

```python
from pathlib import Path
from typing import List, Optional
import json
from pydantic import BaseModel

class PSICatalogItem(BaseModel):
    id: str
    name: str
    source: str
    research_area: str
    investigation_type: str
    gravity_condition: str
    safety_pillar: str
    fuel_category: str
    priority_tier: str
    summary_snippet: str
    related_investigations: List[str]
    source_url: str
    evidence_tag: str

# Ruta relativa al workspace o inyectable vía variable de entorno
CATALOG_PATH = Path(__file__).resolve().parents[2] / "data-science" / "data" / "processed" / "psi_24_catalog.json"

def load_psi_catalog() -> List[PSICatalogItem]:
    with open(CATALOG_PATH, mode="r", encoding="utf-8") as f:
        data = json.load(f)
    return [PSICatalogItem(**item) for item in data]
```

### Opción B: Ingesta / Migración a PostgreSQL (Neon)
El archivo `data-science/data/processed/psi_24_catalog.csv` está normalizado con delimitador `,` y cadenas de texto entrecomilladas, listo para ingestarse directamente con la sentencia `COPY`:

```sql
COPY psi_catalog (
    id, name, source, research_area, investigation_type,
    gravity_condition, safety_pillar, fuel_category,
    priority_tier, summary_snippet, related_investigations,
    source_url, evidence_tag
)
FROM '/path/to/FireGuard_Curie-X/data-science/data/processed/psi_24_catalog.csv'
WITH (FORMAT csv, HEADER true, DELIMITER ',');
```

---

## 4. Scripts y Utilidades

### Sincronización JSON $\rightarrow$ CSV
Para regenerar `psi_24_catalog.csv` tras modificar el catálogo JSON:

```bash
python3 data-science/scripts/json_to_csv.py
```

El script convierte automáticamente arrays como `related_investigations` en texto delimitado por comas (`PSI-69, PSI-142`), preservando la integridad del formato para PostgreSQL.
