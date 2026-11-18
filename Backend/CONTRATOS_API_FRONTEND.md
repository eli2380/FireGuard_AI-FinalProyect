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

## 4. Endpoints del Asistente Científico (Bot Curie Multimodal con Voz y RAG)

### 4.0. Obtener Token Efímero para Gemini Live API (WebSockets en Tiempo Real)
- **Método:** `POST`
- **Ruta:** `/api/assistant/live/token`
- **Comportamiento:** Emite un token efímero temporal y seguro para que el Frontend (Next.js) abra una conexión bidireccional de baja latencia con Gemini Live mediante la API WebSocket nativa del navegador, **sin exponer la API Key maestra en el cliente**.
- **Respuesta (200 OK):**
```json
{
  "token": "auth_tokens/Ab8RN6JR...xyz",
  "model": "gemini-3.8-live",
  "ws_url": "wss://generativelanguage.googleapis.com/ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContentConstrained?access_token=auth_tokens/Ab8RN6JR...xyz",
  "expires_at": "2026-11-16T21:30:00+00:00"
}
```
- **Uso en Frontend (Next.js con WebSocket nativo):**
```javascript
// 1. Obtener token efímero del backend
const res = await fetch('/api/assistant/live/token', { method: 'POST' });
const { ws_url } = await res.json();

// 2. Conectar directamente con WebSocket nativo (sin librerías extras)
const socket = new WebSocket(ws_url);

socket.onopen = () => {
  console.log("Conectado a Gemini Live API");
  // Enviar configuración inicial (setup)
  socket.send(JSON.stringify({
    setup: {
      model: "models/gemini-3.8-live",
      generationConfig: {
        responseModalities: ["AUDIO"]
      }
    }
  }));
};
```

### 4.1. Iniciar Sesión y Bienvenida por Voz (Onboarding)
- **Método:** `POST`
- **Ruta:** `/api/assistant/session/start`
- **Body (Opcional):**
```json
{
  "language": "es",
  "user_area": null,
  "user_role": "student"
}
```
*Si se omite el body, el idioma por defecto es español (`"es"`).*
- **Comportamiento:** En cuanto el usuario abre la web o hace clic sobre el asistente Curie, este endpoint inicializa la sesión y devuelve el saludo de voz interactivo:
> *"Hola, gusto en conocerte, soy Curie. Para proporcionarte una mejor experiencia de aprendizaje ¿me podrías decir en qué área estás trabajando o estudiando?"*
- **Respuesta (200 OK):**
```json
{
  "session_id": "7f8b9a2c3d4e5f6a",
  "language": "es",
  "user_area": null,
  "greeting_text": "¡Hola! Gusto en conocerte, soy Curie.",
  "voice_text": "Hola, gusto en conocerte, soy Curie. Para proporcionarte una mejor experiencia de aprendizaje ¿me podrías decir en qué área estás trabajando o estudiando?",
  "prompt_question": "Para proporcionarte una mejor experiencia de aprendizaje, ¿me podrías decir en qué área estás trabajando o estudiando?",
  "available_languages": ["es", "en"]
}
```

---

### 4.2. Consultar a Curie (Texto o Voz) con Filtros Dinámicos y Acciones Reactivas
- **Método:** `POST`
- **Ruta:** `/api/assistant/ask` (o `/api/assistant/session/message`)
- **Body:**
```json
{
  "question": "Yo estudio ingeniería en computación, ¿de qué manera puedo aplicar lo aprendido de estos experimentos con mi carrera? Dame ideas de investigaciones y muéstrame una gráfica comparando el oxígeno",
  "session_id": "7f8b9a2c3d4e5f6a",
  "language": "es",
  "user_area": "Ingeniería en Computación",
  "user_role": "student",
  "override_conditions": null,
  "max_evidence_count": 5
}
```
- **Respuesta Exitosa (200 OK):**
```json
{
  "session_id": "7f8b9a2c3d4e5f6a",
  "language": "es",
  "user_area": "Ingeniería en Computación / IA",
  "question": "Yo estudio ingeniería en computación...",
  "detected_conditions": {
    "fuel": null,
    "oxygen_percentage": null,
    "oxygen_level": null,
    "pressure_kpa": null,
    "flow_velocity": null,
    "gravity_level": "Microgravity",
    "safety_pillar": "Prevention & Flammability",
    "items": []
  },
  "active_filters": {
    "gravity_level": "Microgravity"
  },
  "sufficiency_status": "SUFFICIENT",
  "confidence": "HIGH",
  "overall_match_percentage": 92,
  "plain_language_answer": "¡Hola! Soy Curie. Encontré 3 experimentos en el catálogo de la NASA (BRE-19039-01, BASS2-BHA-B1)... Respecto a tu campo (Ingeniería en Computación), una aplicación directa es el entrenamiento de Redes Neuronales Informadas por la Física (PINNs)...",
  "voice_text": "Hola, soy Curie. Encontré experimentos análogos en el catálogo de la NASA. Para tu área en computación, una línea de investigación excelente es el uso de redes neuronales informadas por la física para predecir la autoextinción de la flama en tiempo real.",
  "technical_view": "Transporte difusivo puro gobernado por número de Grashof Gr << 1. Disipación de calor dominada por enfriamiento radiativo...",
  "outcome_tendency": "sustained",
  "matched_evidence_ids": [1, 2, 7],
  "ui_action": {
    "action_type": "SHOW_CHART",
    "chart_type": "BAR_COMPARISON",
    "title": "Comparación de Concentración de Oxígeno (% O2) en Ensayos",
    "description": "Niveles de oxidante probados y desenlace de la llama en cada ensayo análogo.",
    "x_label": "Experimento NASA",
    "y_label": "Concentración de Oxígeno (% O2)",
    "data_points": [
      {
        "label": "BRE-19039-01",
        "value": 21.0,
        "secondary_value": 101.35,
        "category": "extinguished",
        "experiment_id": 1,
        "notes": "Etileno al 21% O2 en microgravedad"
      },
      {
        "label": "BRE-19039-02",
        "value": 26.5,
        "secondary_value": 70.33,
        "category": "sustained",
        "experiment_id": 2,
        "notes": "Etileno al 26.5% O2 en microgravedad"
      }
    ],
    "applied_filters": {
      "gravity_level": "Microgravity"
    }
  },
  "research_ideas": [
    {
      "title": "Modelado Predictivo de Extinción de Llama con Redes Neuronales Informadas por la Física (PINNs)",
      "target_area": "Ingeniería en Computación / IA",
      "problem_statement": "Predecir el momento exacto de autoextinción por asfixia radiativa sin resolver costosas simulaciones CFD en tiempo real en una nave.",
      "methodology": "Entrenar un modelo PINN usando los datos de temperatura del quemador y O2 de ACME BRE (PSI-20).",
      "nasa_connection": "Utiliza directamente series temporales de 43 ensayos de BRE y BASS-II."
    }
  ],
  "claims": [
    {
      "statement": "En el ensayo BRE-19039-01 a 21% O2, la flama se autoextinguió.",
      "epistemic_status": "OBSERVED",
      "evidence_citations": ["BRE-19039-01"]
    }
  ],
  "evidence_used": [ ... ],
  "document_citations": [
    {
      "document_name": "BRE_final_report_20220201.pdf",
      "page_number": 8,
      "snippet": "In long-duration microgravity tests aboard the ISS, quasi-steady burning of ethylene was sustained at 26.5% O2...",
      "experiment_name": "BRE-19039-02",
      "evidence_id": 2
    }
  ],
  "knowledge_gaps": [
    "Vacío de datos crítico: Todavía NO existen datos empíricos de combustión en gravedad parcial lunar (1/6 g). Los datos provienen de ISS (microgravedad orbital)."
  ],
  "weaknesses_and_strengthening": [
    "Debilidad de ACME BRE (PSI-20): Emula materiales sólidos mediante gases inyectados; no reproduce regresión de superficie ni formación de carbonizado (char). Cómo fortalecerlo: Cruzar datos con BASS-II que prueba muestras sólidas reales."
  ],
  "model_used": "gemini-3.8-flash",
  "fallback_occurred": false,
  "models_attempted": ["gemini-3.8-flash"]
}
```

---

### 4.3. Finalizar Chat (Confirmación de Reporte)
- **Método:** `POST`
- **Ruta:** `/api/assistant/session/{session_id}/finalize`
- **Comportamiento:** Se ejecuta al hacer clic en el botón *"Finalizar chat"*. Curie pregunta al usuario:
> *"¿Deseas un reporte de los datos compartidos en esta sesión?"*
- **Respuesta (200 OK):**
```json
{
  "session_id": "7f8b9a2c3d4e5f6a",
  "prompt_text": "¿Deseas un reporte de los datos compartidos en esta sesión?",
  "voice_text": "¿Deseas un reporte de los datos compartidos en esta sesión?",
  "can_generate_pdf": true
}
```

---

### 4.4. Descargar Informe Ejecutivo en PDF
- **Método:** `GET`
- **Ruta:** `/api/assistant/session/{session_id}/report-pdf`
- **Headers de Respuesta:**
  - `Content-Type: application/pdf`
  - `Content-Disposition: attachment; filename="Reporte_Curie_NASA_FireGuard_7f8b9a2c.pdf"`
- **Contenido del PDF:**
  - **NO es una transcripción del chat.**
  - Documento limpio, visual y estructurado:
    1. Portada y membrete oficial NASA FireGuard Curie-X.
    2. Perfil de especialidad del usuario (e.g. Ingeniería en Computación / Química) y ambiente evaluado.
    3. Síntesis científica ejecutiva y fundamento termofísico.
    4. Tabla comparativa de ensayos análogos de la NASA (ID, combustible, O2%, presión, resultado, % afinidad).
    5. Debilidades de las pruebas de la NASA analizadas y cómo fortalecerlas.
    6. Alerta de vacíos de conocimiento (gravedad lunar 1/6 g).
    7. Hoja de ruta de aprendizaje e ideas de investigación aplicadas a su carrera.
    8. Citas con número de página exacta de reportes técnicos.

---

### 4.5. Vista Previa Imprimible en HTML del Reporte
- **Método:** `GET`
- **Ruta:** `/api/assistant/session/{session_id}/report-html`
- **Respuesta:** Documento HTML estilizado con diseño aeroespacial listo para previsualizar en pantalla o imprimir desde el navegador (`Ctrl + P`).

---

### 4.6. Ingesta Masiva de Datos de la NASA (Datasets y PDFs de Data Science)
- **Método:** `POST`
- **Ruta:** `/api/files/ingest-nasadata`
- **Comportamiento:** Lee automáticamente todos los CSVs y PDFs organizados por Jonathan en `data-science/data/` (PSI-20 BRE, PSI-25 BASS-II, PSI-26 BASS, PSI-159 CFI-G) y los ingresa a la base de datos:
  - Crea una fila `Evidence` por cada experimento (ID único por experimento: `BRE-19039-01`, `BASS2-BHA-B1`, `21088A1`, etc.).
  - Vincula los PDFs a su correspondiente investigación y fragmenta sus textos con número de página exacto.
- **Respuesta (200 OK):**
```json
{
  "status": "success",
  "message": "Ingesta de datos de la NASA completada correctamente.",
  "report": {
    "datasets_ingested": [
      {"file": "psi_20_bre_clean.csv", "investigation": "BRE", "evidences": 43},
      {"file": "psi_25_bass2_clean.csv", "investigation": "BASS-II", "evidences": 129},
      {"file": "PSI-159_Experimental table_CFI-G_Normal Flames.csv", "investigation": "CFI-G", "evidences": 179}
    ],
    "documents_ingested": [
      {"file": "BRE_final_report_20220201.pdf", "investigation": "BRE", "doc_id": 1},
      {"file": "SRD_BASS-II.pdf", "investigation": "BASS-II", "doc_id": 2},
      {"file": "PSI-159_Reports_FinalRpt_ACME.CFI-G.pdf", "investigation": "CFI-G", "doc_id": 3}
    ],
    "total_evidences_created": 351,
    "total_documents_created": 11
  }
}
```

---

### 4.7. Consultar Modelos y Estado de Fallback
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
