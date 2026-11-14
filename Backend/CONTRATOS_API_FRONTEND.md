# GUÍA DE INTEGRACIÓN Y CONTRATOS JSON DE LA API - FIREGUARD AI
**Destinatario:** Graciela (Frontend) y Equipo de Desarrollo  
**Responsable Backend:** Elizabeth  
**Versión API:** 1.0.0  
**Prefijo base:** `/api`  
**Swagger UI interactivo:** `http://localhost:8000/docs`  
**ReDoc:** `http://localhost:8000/redoc`

---

## 1. Configuración de Conexión (CORS y Base URL)

El backend ya tiene configurado **CORS** para aceptar peticiones desde cualquier origen local habitual de Next.js / Vite / React:
- `http://localhost:3000`
- `http://localhost:3001`
- `http://localhost:5173`
- `http://127.0.0.1:3000`
- `*` (en desarrollo)

Configura en tu archivo `.env.local` del frontend:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## 2. Endpoints de Datasets y Archivos

### 2.1. Subir y analizar un dataset
- **Método:** `POST`
- **Ruta:** `/api/files/analyze`
- **Content-Type:** `multipart/form-data`
- **Body:** `file` (archivo `.csv` o `.xlsx`, máximo 50 MB)
- **Comportamiento:** Valida estructura, calcula hash SHA256, genera reporte de calidad y extrae automáticamente las evidencias científicas.
- **Respuesta Exitosa (200 OK):**
```json
{
  "message": "Archivo analizado correctamente.",
  "dataset_id": 1,
  "stored_filename": "b96c148f95c14170a4a6e3ce0f9076dc.csv",
  "status": "valid",
  "evidences_count": 25,
  "report": {
    "file": {
      "filename": "ensayo_bre_nasa.csv",
      "extension": ".csv",
      "size_bytes": 10240,
      "sha256": "4a7d...3f"
    },
    "validation": {
      "valid": true,
      "rows": 25,
      "columns": 8,
      "errors": [],
      "warnings": []
    },
    "data_structure": {
      "columns": [
        {"name": "Fuel", "data_type": "object", "missing_values": 0},
        {"name": "O2", "data_type": "float64", "missing_values": 0}
      ]
    }
  }
}
```

### 2.2. Listar datasets registrados
- **Método:** `GET`
- **Ruta:** `/api/files?limit=20&offset=0`
- **Respuesta (200 OK):**
```json
[
  {
    "id": 1,
    "original_filename": "ensayo_bre_nasa.csv",
    "extension": ".csv",
    "size_bytes": 10240,
    "sha256": "4a7d...",
    "status": "valid",
    "rows": 25,
    "columns_count": 8,
    "created_at": "2026-11-12T20:00:00Z"
  }
]
```

### 2.3. Previsualizar registros tabulares
- **Método:** `GET`
- **Ruta:** `/api/files/{dataset_id}/preview?limit=10&offset=0`
- **Respuesta (200 OK):**
```json
{
  "dataset_id": 1,
  "filename": "ensayo_bre_nasa.csv",
  "total_rows": 25,
  "columns": ["Investigation", "Fuel", "O2", "Outcome"],
  "limit": 10,
  "offset": 0,
  "records": [
    {
      "Investigation": "BRE",
      "Fuel": "Methane",
      "O2": 21.0,
      "Outcome": "sustained"
    }
  ]
}
```

### 2.4. Búsqueda por texto o columna dentro del dataset
- **Método:** `GET`
- **Ruta:** `/api/files/{dataset_id}/search?q=Methane&column=Fuel&limit=20&offset=0`
  * Si omites `column`, busca en todas las columnas.
  * La búsqueda es insensible a mayúsculas/minúsculas.
- **Respuesta (200 OK):**
```json
{
  "dataset_id": 1,
  "filename": "ensayo_bre_nasa.csv",
  "search_term": "Methane",
  "searched_column": "Fuel",
  "total_matches": 5,
  "limit": 20,
  "offset": 0,
  "results": [ ... ]
}
```

---

## 3. Endpoints de Evidencia Científica y Consultas Genéricas

### 3.1. Consultar y filtrar evidencias (Buscador y Filtros Principales)
- **Método:** `GET`
- **Ruta:** `/api/evidence`
- **Query Params opcionales:**
  * `q`: Búsqueda libre sobre cualquier campo de texto o dato original.
  * `dataset_id`: Filtrar por dataset específico.
  * `investigation`: Filtrar por investigación (`BRE`, `FLEX`, `BASS`, `ACME`, etc.).
  * `fuel`: Filtrar por combustible (`Methane`, `Heptane`, `Wax`, etc.).
  * `gravity_level`: Filtrar por gravedad (`Microgravity`, `1/6 g`, `1 g`).
  * `outcome`: Filtrar por resultado (`sustained`, `unstable`, `extinguished`).
  * `epistemic_status`: `OBSERVED`, `INFERRED`, `PREDICTED`, `UNKNOWN`.
  * `min_oxygen` / `max_oxygen`: Rango de % de O2 (ej: `min_oxygen=21&max_oxygen=30`).
  * `min_pressure` / `max_pressure`: Rango de presión en kPa.
  * `min_flow` / `max_flow`: Rango de flujo en cm/s.
  * `raw_filter_key` y `raw_filter_value`: **Filtro genérico** para columnas arbitrarias que no existían previamente.
  * `limit` (default 20, max 100), `offset` (default 0).
- **Respuesta (200 OK):**
```json
{
  "total": 4,
  "limit": 20,
  "offset": 0,
  "items": [
    {
      "id": 1,
      "dataset_file_id": 1,
      "source_row_index": 0,
      "experiment_name": "BRE-01",
      "investigation": "BRE",
      "epistemic_status": "OBSERVED",
      "fuel": "Methane",
      "oxygen_percentage": 21.0,
      "pressure_kpa": 101.3,
      "flow_velocity_cms": 5.0,
      "gravity_level": "Microgravity",
      "outcome": "sustained",
      "raw_data": {
        "Investigation": "BRE",
        "Experiment": "BRE-01",
        "Fuel": "Methane",
        "O2": 21.0,
        "Pressure_kPa": 101.3,
        "Burn_Rate": 12.5,
        "Sensor_Extra": 0
      },
      "metadata_info": {
        "source_file": "ensayo_bre_nasa.csv",
        "source_row": 0,
        "unreported_fields": [],
        "zero_fields": ["Sensor_Extra"]
      },
      "created_at": "2026-11-12T20:00:00Z",
      "updated_at": "2026-11-12T20:00:00Z"
    }
  ]
}
```

### 3.2. Detalle de una evidencia específica
- **Método:** `GET`
- **Ruta:** `/api/evidence/{evidence_id}`
- **Respuesta (200 OK):** Mismo objeto que en `items`, agregando `original_filename` y `dataset_sha256`.

### 3.3. Resumen y auditoría de variables (Data Audit / Explore)
- **Método:** `GET`
- **Ruta:** `/api/evidence/variables/summary` (opcional: `?dataset_id=1`)
- **Respuesta (200 OK):**
```json
{
  "dataset_id": null,
  "total_evidences": 120,
  "physical_variables": {
    "oxygen_percentage": {
      "count": 115,
      "min": 15.0,
      "max": 35.0,
      "avg": 22.4
    },
    "pressure_kpa": {
      "count": 110,
      "min": 85.0,
      "max": 105.0,
      "avg": 101.1
    },
    "fuel_types": {
      "count": 4,
      "distinct_values": ["Heptane", "Methane", "PMMA", "Wax"]
    },
    "gravity_levels": {
      "count": 3,
      "distinct_values": ["1 g", "1/6 g", "Microgravity"]
    },
    "outcomes": {
      "count": 3,
      "distinct_values": ["extinguished", "sustained", "unstable"]
    }
  },
  "generic_columns": [
    {
      "variable": "Burn_Rate",
      "data_type": "numeric",
      "total_records": 120,
      "unreported_count": 5,
      "zeros_count": 0,
      "distinct_sample_values": ["12.5", "18.2"],
      "min_value": 0.5,
      "max_value": 25.0,
      "avg_value": 11.2
    }
  ]
}
```

### 3.4. Comparación lado a lado de experimentos
- **Método:** `POST`
- **Ruta:** `/api/evidence/compare`
- **Body:**
```json
{
  "evidence_ids": [1, 2, 3]
}
```
- **Respuesta (200 OK):**
```json
{
  "compared_count": 3,
  "evidences": [ ... ],
  "shared_variables": {
    "experiments": ["BRE-01", "BRE-02", "FLEX-01"],
    "common_investigations": ["BRE", "FLEX"],
    "common_fuels": ["Methane", "Heptane"]
  },
  "variable_matrix": [
    {
      "variable": "fuel",
      "category": "standard_physics",
      "evidence_1": "Methane",
      "evidence_2": "Methane",
      "evidence_3": "Heptane"
    },
    {
      "variable": "oxygen_percentage",
      "category": "standard_physics",
      "evidence_1": 21.0,
      "evidence_2": 30.0,
      "evidence_3": 18.0
    }
  ]
}
```

---

## 4. Endpoints del Asistente Científico (Bot RAG con Gemini Fallback)

### 4.1. Consultar al Asistente (Pantalla Principal "Ask" y "Safety Insight")
- **Método:** `POST`
- **Ruta:** `/api/assistant/ask`
- **Body:**
```json
{
  "question": "Methane fire inside lunar habitat with 30% oxygen and low flow",
  "override_conditions": {
    "fuel": "Methane",
    "oxygen_percentage": 30.0,
    "gravity_level": "1/6 g"
  },
  "max_evidence_count": 5
}
```
*Nota:* `override_conditions` es opcional, se usa cuando el usuario edita o agrega información manualmente con el botón `+ Add info`.

- **Respuesta (200 OK):**
```json
{
  "question": "Methane fire inside lunar habitat with 30% oxygen and low flow",
  "detected_conditions": {
    "fuel": "Methane",
    "oxygen_percentage": 30.0,
    "pressure_kpa": null,
    "flow_velocity": "Low (< 5 cm/s)",
    "gravity_level": "1/6 g",
    "items": [
      {"variable": "fuel", "value": "Methane", "source": "user"},
      {"variable": "oxygen_percentage", "value": 30.0, "source": "user"},
      {"variable": "gravity_level", "value": "1/6 g", "source": "inferred"},
      {"variable": "flow_velocity", "value": "Low (< 5 cm/s)", "source": "user"}
    ]
  },
  "sufficiency_status": "SUFFICIENT",
  "confidence": "HIGH",
  "plain_language_answer": "Con base en 2 experimentos análogos (BRE-01, BRE-02), una llama de Methane a 30% de O2 en 1/6 g tiende a sostenerse...",
  "technical_view": "Régimen de transporte dominado por difusión molecular y convección forzada residual...",
  "outcome_tendency": "sustained",
  "claims": [
    {
      "statement": "En el ensayo BRE-01 a 21.0% O2, la llama resultó en estado 'sustained'.",
      "epistemic_status": "OBSERVED",
      "evidence_citations": ["BRE-01"]
    },
    {
      "statement": "Se predice una tendencia de llama 'sustained' bajo condiciones físicas similares.",
      "epistemic_status": "PREDICTED",
      "evidence_citations": ["BRE-01", "BRE-02"]
    },
    {
      "statement": "Vacío de datos crítico: Hay escasa evidencia en gravedad parcial lunar (1/6 g) con bajo flujo.",
      "epistemic_status": "UNKNOWN",
      "evidence_citations": []
    }
  ],
  "evidence_used": [
    {
      "evidence_id": 1,
      "experiment_name": "BRE-01",
      "investigation": "BRE",
      "relevance_score": 90.0,
      "key_variables": {
        "fuel": "Methane",
        "oxygen_percentage": 21.0,
        "pressure_kpa": 101.3,
        "flow_velocity_cms": 5.0,
        "gravity_level": "Microgravity",
        "outcome": "sustained",
        "epistemic_status": "OBSERVED"
      },
      "source_file": "nasa_experiment_data.csv",
      "source_row": 0,
      "raw_data": { "Fuel": "Methane", "O2": 21.0 }
    }
  ],
  "knowledge_gaps": [
    "Vacío de datos crítico: Hay escasa evidencia en gravedad parcial lunar (1/6 g). No se debe extrapolar directamente desde ISS."
  ],
  "model_used": "gemini-3.8-flash",
  "fallback_occurred": false,
  "models_attempted": ["gemini-3.8-flash"]
}
```

### 4.2. Consultar Modelos y Estado de Fallback
- **Método:** `GET`
- **Ruta:** `/api/assistant/models`
- **Respuesta (200 OK):**
```json
{
  "status": "ready",
  "has_api_key": true,
  "configured_fallback_models": [
    "gemini-3.8-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-4-argon"
  ],
  "fallback_strategy": "priority_sequential_on_rate_limit_or_token_exhaustion"
}
```

---

## 5. Endpoints de Documentos Científicos y Reportes (PDF / PPTX)

### 5.1. Subir Reporte Técnico o Presentación de Diapositivas
- **Método:** `POST`
- **Ruta:** `/api/documents/upload`
- **Content-Type:** `multipart/form-data`
- **Form Fields:**
  - `file`: Archivo binario (`.pdf`, `.pptx`, `.txt`, `.md`).
  - `evidence_id` *(opcional)*: ID del experimento en la tabla `evidences` (ej: `1`).
  - `experiment_name` *(opcional)*: Nombre del experimento (ej: `"BRE-01"`). Si se pasa `evidence_id`, se auto-completa solo.
  - `investigation` *(opcional)*: Campaña o misión (ej: `"BRE"`, `"FLEX"`, `"ACME"`).
  - `title` *(opcional)*: Título del documento.
  - `description` *(opcional)*: Descripción o notas adicionales.
- **Respuesta Exitosa (201 Created):**
```json
{
  "status": "success",
  "message": "Documento 'Reporte_BRE01.pdf' procesado e indexado correctamente (14 páginas/slides, 26 fragmentos generados).",
  "document": {
    "id": 1,
    "original_filename": "Reporte_BRE01.pdf",
    "file_type": "pdf",
    "file_size_bytes": 1048576,
    "sha256": "8f3b2a...",
    "total_pages": 14,
    "total_chunks": 26,
    "evidence_id": 1,
    "experiment_name": "BRE-01",
    "investigation": "BRE",
    "title": "Reporte Final de Ignición BRE-01",
    "description": "Observaciones de llama azul y hollín",
    "created_at": "2026-11-13T23:30:00Z"
  },
  "chunks_sample": [
    {
      "id": 1,
      "chunk_index": 0,
      "page_number": 1,
      "content": "NASA Glenn Research Center: Flame extinguishing limits in microgravity...",
      "char_count": 640
    }
  ]
}
```

### 5.2. Listar Documentos Registrados
- **Método:** `GET`
- **Ruta:** `/api/documents`
- **Query Params:** `evidence_id`, `experiment_name`, `investigation`, `file_type`, `limit`, `offset`.
- **Respuesta (200 OK):**
```json
[
  {
    "id": 1,
    "original_filename": "Reporte_BRE01.pdf",
    "file_type": "pdf",
    "file_size_bytes": 1048576,
    "sha256": "8f3b2a...",
    "total_pages": 14,
    "total_chunks": 26,
    "evidence_id": 1,
    "experiment_name": "BRE-01",
    "investigation": "BRE",
    "title": "Reporte Final de Ignición BRE-01",
    "description": null,
    "created_at": "2026-11-13T23:30:00Z"
  }
]
```

### 5.3. Buscar en Fragmentos de Documentos por Texto Libre
- **Método:** `GET`
- **Ruta:** `/api/documents/search/chunks?query=hollin`
- **Query Params:** `query` (mínimo 2 caracteres), `evidence_id` *(opcional)*, `experiment_name` *(opcional)*, `limit` *(default 10)*.
- **Respuesta (200 OK):**
```json
[
  {
    "chunk_id": 4,
    "document_id": 1,
    "filename": "Reporte_BRE01.pdf",
    "page_number": 3,
    "evidence_id": 1,
    "experiment_name": "BRE-01",
    "investigation": "BRE",
    "content": "Se detectó formación de capas esféricas de hollín que enfriaron la zona reactiva...",
    "relevance_score": 2.0
  }
]
```

### 5.4. Eliminar un Documento
- **Método:** `DELETE`
- **Ruta:** `/api/documents/{document_id}`
- **Respuesta (200 OK):**
```json
{
  "status": "success",
  "message": "Documento 'Reporte_BRE01.pdf' (ID: 1) y sus fragmentos eliminados correctamente."
}
```

---

## 6. Formato Estándar de Errores

Todos los errores de validación (422) o cliente (400, 404) devuelven una estructura uniforme:
```json
{
  "success": false,
  "error_code": "VALIDATION_ERROR",
  "message": "Los parámetros enviados no cumplen con el formato o tipos requeridos.",
  "details": [
    {
      "loc": ["body", "evidence_ids"],
      "msg": "List should have at least 2 items after validation, not 1",
      "type": "too_short"
    }
  ]
}
```
Para errores 404:
```json
{
  "detail": "No se encontró la evidencia con ID 99999."
}
```
