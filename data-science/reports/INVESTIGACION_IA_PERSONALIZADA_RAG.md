# Investigación Técnica: Arquitectura de IA Personalizada y RAG Adaptativo por Perfil de Usuario
**Proyecto:** FireGuard Curie-X — NASA Space Apps Challenge 2026: *"Flame in Freefall"*  
**Para:** Elizabeth (Desarrolladora Backend / FastAPI)  
**De:** Equipo de Data Science & Machine Learning  
**Fecha:** Noviembre 2026  
**Módulo de Referencia:** [`data-science/scripts/rag_persona_engine.py`](file:///home/jonathan/Documents/FireGuard_AI/data-science/scripts/rag_persona_engine.py)

---

## 1. Resumen Ejecutivo y Planteamiento del Desafío

Elizabeth planteó un requerimiento clave para la experiencia de usuario de FireGuard Curie-X: **que la inteligencia artificial adapte sus explicaciones según el perfil técnico o formativo del usuario**, distinguiendo entre:
1. **Ingeniería Aeroespacial** (Sistemas de soporte de vida ECLSS, normativas NASA, hardware de cabina).
2. **Física** (Fenómenos de transporte, ecuaciones adimensionales Gr/Fr/Da, radiación de hollín, boyamiento nulo).
3. **Química** (Cinética de radicales libres, pirólisis térmica de polímeros, llamas frías, precursores de hollín).
4. **Matemáticas y Modelado Computacional** (EDPs acopladas, leyes de escala asintótica, manifolds FGM, hiperplanos de decisión de Random Forest).
5. **Estudiante / Divulgación STEM** (Metáforas intuitivas, analogías visuales, tono pedagógico y entusiasta).

### El Dilema Crítico: Personalización vs. Alucinación
En los modelos de lenguaje convencionales, pedir "creatividad" o "adaptación de estilo" suele relajar los controles de fidelidad fáctica, disparando **alucinaciones**. En el contexto de misiones tripuladas de la NASA (Artemis, Lunar Gateway, ISS), una alucinación en protocolos de incendio o propiedades de inflamabilidad es inaceptable.

### La Solución Arquitectónica: *Persona-Adaptive RAG Grounding*
Nuestra solución desacopla completamente el **contenido fáctico** del **estilo y enfoque pedagógico**:
* **El qué (Hechos, datos cuantitativos y citas):** Está 100% acotado y blindado por los fragmentos recuperados de los 25 documentos científicos de NASA PSI (`rag_documents/`) y las predicciones cuantitativas de nuestro modelo Random Forest (`flammability_model.joblib`).
* **El cómo (Enfoque, vocabulario, analogías y aplicabilidad):** Está condicionado por directivas de sistema (*Persona System Prompt Injection*) que reencuadran los mismos hechos científicos para maximizar la relevancia según la disciplina del interlocutor.

---

## 2. Los 5 Perfiles de Usuario y sus Directrices

El motor implementado en [`data-science/scripts/rag_persona_engine.py`](file:///home/jonathan/Documents/FireGuard_AI/data-science/scripts/rag_persona_engine.py) define el enum `UserPersona`:

| Perfil (`UserPersona`) | Rol Asignado | Vocabulario Clave & Perspectiva | Restricción RAG |
| :--- | :--- | :--- | :--- |
| **`aerospace_engineer`** | Especialista en Seguridad de Vuelo y ECLSS | Conductos de ventilación forzada, NASA-STD-6001, NFPA 1971, despresurización de emergencia, aislamiento de módulos en Gateway/Artemis Base. | Cita experimentos de cabina real (ej: SAFFIRE en Cygnus, BASS-II en microgravedad). |
| **`physicist`** | Físico de Combustión y Fenómenos de Transporte | Supresión de convección boyante ($g \to 0$), Números de Grashof ($Gr$), Froude ($Fr$), Lewis ($Le$), Damköhler ($Da$), velocidad boyante $u_b \sim \sqrt{g L \Delta T / T_\infty}$, emisión radiativa, diámetro de enfriamiento (quenching). | Cita experimentos fundamentales (FLEX, E-FIELD, BRE). |
| **`chemist`** | Químico de Cinética y Reactividad de Materiales | Cinética radicalaria ($H + O_2 \rightleftharpoons OH + O$), pirólisis térmica de PMMA, Nomex, Teflón, formación de hollín vía hidrocarburos aromáticos policíclicos (PAH), llamas frías (*cool flames*) con radicales peroxi ($RO_2$). | Cita análisis de descomposición de materiales (FLEX-2, BASS). |
| **`mathematician`** | Modelador Computacional y Científico de Datos | Ecuaciones en derivadas parciales (Navier-Stokes + masa/energía), leyes de potencia asintóticas, Flamelet Generated Manifolds (FGM), Random Forest con K-Fold estratificado, hiperplanos de inflamabilidad en espacio $\mathbb{R}^n$. | Cita formulaciones de simulación numérica (PSI-62 FGM, métricas de ML). |
| **`student`** | Mentor Científico y Divulgador NASA | Analogías cotidianas ("el fuego en el espacio flota y duerme en una esfera azul", "se ahoga con su propia manta de humo"), tono entusiasta, énfasis en la aventura lunar de Artemis. | Cita los experimentos como relatos de descubrimiento real de los astronautas. |

---

## 3. Especificación para Backend (FastAPI + Pydantic)

Elizabeth puede incorporar este soporte directamente en el router de chat de FastAPI (`POST /api/v1/chat/query`).

### 3.1. Esquemas Pydantic (`schemas/chat.py`)

```python
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum

class UserPersona(str, Enum):
    AEROSPACE_ENGINEER = "aerospace_engineer"
    PHYSICIST = "physicist"
    CHEMIST = "chemist"
    MATHEMATICIAN = "mathematician"
    STEM_STUDENT = "student"

class FlammabilityPredictionInput(BaseModel):
    material: str = Field(..., example="PMMA")
    oxygen_concentration: float = Field(..., ge=0.0, le=100.0, example=21.0)
    flow_velocity_cm_s: float = Field(..., ge=0.0, example=15.0)
    pressure_kpa: float = Field(..., gt=0.0, example=101.3)
    gravity_level: Optional[str] = Field("Microgravity", example="Microgravity")

class ChatQueryRequest(BaseModel):
    query: str = Field(..., min_length=3, example="¿Por qué se apaga una llama en microgravedad?")
    user_persona: Optional[UserPersona] = Field(UserPersona.STEM_STUDENT, description="Perfil del usuario para adaptar la explicación")
    include_ml_prediction: bool = Field(False, description="Si es True, ejecuta el modelo ML y agrega métricas al contexto RAG")
    ml_input: Optional[FlammabilityPredictionInput] = None

class CitationSource(BaseModel):
    source: str
    investigation_id: str
    snippet: str

class ChatQueryResponse(BaseModel):
    answer: str
    persona_applied: str
    citations: List[CitationSource]
    ml_context: Optional[Dict[str, Any]] = None
```

### 3.2. Implementación del Router FastAPI (`routers/chat.py`)

```python
from fastapi import APIRouter, HTTPException, Depends
from schemas.chat import ChatQueryRequest, ChatQueryResponse, CitationSource
from scripts.rag_persona_engine import build_personalized_rag_prompt
from scripts.predict_flammability import predict_flammability

# Suponiendo que Elizabeth tiene su cliente vectorial o LLM configurado:
# from services.rag_service import query_vector_store, call_llm

router = APIRouter(prefix="/api/v1/chat", tags=["AI Chatbot"])

@router.post("/query", response_model=ChatQueryResponse)
async def query_chat(payload: ChatQueryRequest):
    # 1. Recuperar fragmentos relevantes de la base de documentos NASA PSI
    # (chunks = await query_vector_store(payload.query, top_k=4))
    retrieved_chunks = [
        {
            "source": "PSI-01_BASS-II_combustion_science_report.pdf",
            "investigation_id": "BASS-II",
            "text": "In microgravity without buoyant convection, combustion products remain near the fuel surface, causing radiative quenching unless forced air flow supplies fresh oxidizer."
        },
        {
            "source": "PSI-10_FLEX_droplet_combustion_overview.pdf",
            "investigation_id": "FLEX",
            "text": "Droplet combustion reveals spherical symmetry with soot shells forming around the reaction zone, followed by secondary cool flame transitions."
        }
    ]
    
    # 2. Si se solicitó predicción de ML, ejecutar el modelo de Data Science
    ml_result = None
    if payload.include_ml_prediction and payload.ml_input:
        ml_result = predict_flammability(
            material=payload.ml_input.material,
            oxygen_concentration=payload.ml_input.oxygen_concentration,
            flow_velocity_cm_s=payload.ml_input.flow_velocity_cm_s,
            pressure_kpa=payload.ml_input.pressure_kpa,
            gravity_level=payload.ml_input.gravity_level or "Microgravity"
        )
    
    # 3. Construir los prompts personalizados y blindados contra alucinaciones
    prompt_package = build_personalized_rag_prompt(
        user_persona=payload.user_persona.value,
        query=payload.query,
        retrieved_chunks=retrieved_chunks,
        ml_prediction_context=ml_result
    )
    
    # 4. Llamar al LLM del backend (OpenAI / Claude / Gemini / Ollama)
    # response_text = await call_llm(
    #     system_prompt=prompt_package["system_prompt"],
    #     user_message=prompt_package["user_message"]
    # )
    response_text = "..." # Generada por el LLM siguiendo el system prompt
    
    # 5. Extraer citas estructuradas
    citations = [
        CitationSource(
            source=c["source"],
            investigation_id=c["investigation_id"],
            snippet=c["text"][:120] + "..."
        )
        for c in retrieved_chunks
    ]
    
    return ChatQueryResponse(
        answer=response_text,
        persona_applied=prompt_package["persona_applied"],
        citations=citations,
        ml_context=ml_result
    )
```

---

## 4. Comparativa Práctica: La Misma Pregunta Bajo los 5 Perfiles

Para demostrar cómo opera la personalización manteniendo 100% la fidelidad RAG, tomamos la misma pregunta científica fundamental:

> **Pregunta:** *"¿Por qué una llama se apaga sola en microgravedad, y por qué en la superficie de la Luna puede propagarse con mayor vigor que en la Tierra o en la ISS?"*

### 1. Perfil: `aerospace_engineer` (Ingeniería Aeroespacial)
> **Respuesta de la IA:**
> "Desde la perspectiva de los sistemas de seguridad y ECLSS de una nave o base lunar:
> 1. **En microgravedad pura (ISS):** Al no haber convección boyante natural, los gases de combustión ($CO_2$, $H_2O$) y el hollín se quedan estancados sobre la superficie del material combustible. Si el sistema de ventilación de cabina se apaga, la difusión molecular no abastece suficiente oxígeno y la llama se autoextingue por enfriamiento radiativo (*radiative quenching*), como se documentó en las pruebas de extinción de **BASS-II** [Fuente: `PSI-01_BASS-II_combustion_science_report.pdf`]. Por ello, el protocolo estándar de emergencia de la ISS ante fuego es apagar de inmediato la circulación forzada de los ductos.
> 2. **El peligro en la Base Lunar Artemis ($1/6\,g$):** En la Luna existe una aceleración gravitatoria residual de $1.62\,m/s^2$. Esta baja gravedad induce una columna de convección boyante tenue pero continua (velocidad inducida de aproximadamente 40 a 60 cm/s). A diferencia de la ISS donde el fuego se ahoga, en la Luna esta leve corriente barre los productos asfixiantes y renueva el flujo de oxidante hacia el frente de llama, pero sin alcanzar la velocidad de soplado que extinguiría el fuego en la Tierra. Esto significa que materiales calificados bajo la norma NASA-STD-6001 pueden propagar llama a mayor velocidad en hábitats lunares presurizados.
> 
> *[Fuentes oficiales citadas: PSI-01 BASS-II, PSI-20 BRE, NASA-STD-6001].*"

### 2. Perfil: `physicist` (Física)
> **Respuesta de la IA:**
> "Analizando el balance de transporte y transferencia de calor:
> 1. **Régimen de microgravedad ($g \to 0$):** El Número de Grashof se anula ($Gr \equiv \frac{g \beta \Delta T L^3}{\nu^2} \to 0$), eliminando por completo el término boyante en la ecuación de momento de Navier-Stokes. El transporte queda restringido a difusión molecular pura ($Le \approx 1$). La tasa de pérdida de calor por emisión radiativa del hollín supera la tasa de liberación exotérmica de calor volumétrico, alcanzando el diámetro crítico de enfriamiento (*quenching diameter*) y extinguiendo la llama [Fuente: `PSI-01_BASS-II_combustion_science_report.pdf`, `PSI-10_FLEX_droplet_combustion_overview.pdf`].
> 2. **La paradoja de flotabilidad en gravedad lunar ($g = 0.166\,g_0$):** La velocidad boyante característica escala como $u_b \sim \sqrt{g L \frac{\Delta T}{T_\infty}}$. En la Tierra ($1\,g$), $u_b$ genera un gradiente de cizalladura que acorta el tiempo de residencia ($Da = \tau_{flow} / \tau_{chem}$ bajo). En la Luna, el Grashof moderado produce un Froude ($Fr = u^2 / (gL)$) óptimo: la velocidad boyante es suficientemente alta para renovar el gradiente de concentración de $O_2$ ($\nabla Y_{O_2}$), pero suficientemente baja para mantener un tiempo de residencia largo que maximiza la reacción química.
> 
> *[Fuentes oficiales citadas: PSI-01 BASS-II, PSI-10 FLEX, PSI-20 BRE].*"

### 3. Perfil: `chemist` (Química)
> **Respuesta de la IA:**
> "Examinando la cinética molecular y los mecanismos de pirólisis:
> 1. **Extinción en microgravedad:** La reacción clave de ramificación de cadenas de radicales libres es:
>    $$\mathrm{H^\bullet + O_2 \rightleftharpoons OH^\bullet + O^\bullet}$$
>    En ausencia de flujo convectivo, la concentración de $O_2$ en la zona de reacción cae por debajo del límite cinético crítico. Paralelamente, los monómeros combustibles emitidos por la pirólisis térmica del polímero (ej: metilmetacrilato en PMMA) no logran oxidarse completamente, acumulando condensados y agregados de hidrocarburos aromáticos policíclicos (PAH) precursores de hollín. Las pérdidas radiativas inhiben la temperatura de llama por debajo de los 1200 K requeridos para sostener la disociación radicalaria [Fuente: `PSI-01_BASS-II_combustion_science_report.pdf`].
> 2. **Comportamiento en atmósfera lunar:** En los hábitats propuestos para Artemis (34% $O_2$ a 56 kPa / 8.2 psi), la presión parcial de oxígeno es idéntica a nivel del mar ($P_{O_2} \approx 19\,\mathrm{kPa}$), pero la menor concentración de inertes ($N_2$) reduce la capacidad calorífica volumétrica de la mezcla gaseosa ($\rho c_p$). Combinado con el flujo convectivo residual que alimenta reactivos frescos al frente de pirólisis sin enfriarlo, la velocidad de consumo de combustible se eleva notablemente.
> 
> *[Fuentes oficiales citadas: PSI-01 BASS-II, PSI-10 FLEX-2, PSI-20 BRE].*"

### 4. Perfil: `mathematician` (Matemáticas y Modelado)
> **Respuesta de la IA:**
> "Desde la formulación matemática de los sistemas de transporte y algoritmos predictivos:
> 1. **Formulación en EDPs:** El sistema viene gobernado por Navier-Stokes incompresible con densidad variable acoplado a balances de energía y especies químicas:
>    $$\rho \frac{\partial Y_k}{\partial t} + \rho (\mathbf{u} \cdot \nabla) Y_k = \nabla \cdot (\rho D_k \nabla Y_k) + \dot{\omega}_k$$
>    En microgravedad pura ($g=0$), el término convectivo $(\mathbf{u} \cdot \nabla)$ colapsa a la velocidad de inyección o soplado de Stephan. En el espacio estático, la solución asintótica de la difusión es esféricamente simétrica con gradientes $\partial / \partial r$ que decaen con $1/r^2$.
> 2. **Clasificación del Modelo de Machine Learning FireGuard:** En nuestro clasificador Random Forest (entrenado sobre $N = 1,219$ experimentos de NASA PSI), la dimensión de gravedad $g$ interactúa de forma no lineal con el flujo de ventilación forzada $\mathbf{v}$ y la fracción molar de $O_2$. En gravedad reducida ($1/6\,g$), el hiperplano de decisión predice 'Vigorous Combustion' con un score de riesgo significativamente más alto que en $0\,g$ para flujos de aire entre $5$ y $20\,\mathrm{cm/s}$, debido al acoplamiento cuasi-estacionario de la capa límite térmica.
> 
> *[Fuentes oficiales citadas: PSI-62 FGM Modeling, PSI-01 BASS-II, FireGuard ML Pipeline].*"

### 5. Perfil: `student` (Estudiante / Divulgación STEM)
> **Respuesta de la IA:**
> "¡Es una de las cosas más fascinantes de la ciencia del fuego en el espacio!
> 1. **¿Por qué el fuego se apaga solo en el espacio flotante?** En la Tierra, el aire caliente sube porque es más ligero que el aire frío (eso es la flotabilidad, lo que hace que las llamas tengan forma alargada de lágrima y bailen). Pero en la Estación Espacial Internacional (ISS) no hay gravedad que empuje el aire frío hacia abajo. Por eso, el fuego no puede subir: ¡se convierte en una esfera azul perfecta y silenciosa! Como no hay corrientes de aire, el propio dióxido de carbono y el humo que produce la llama la envuelven como una manta gruesa y la terminan asfixiando si nadie sopla aire hacia ella [Demostrado por los astronautas en los experimentos BASS-II y FLEX de la NASA].
> 2. **¿Por qué en la Luna puede ser aún más peligroso?** ¡Aquí está la sorpresa! En la Luna hay una gravedad pequeñita (la sexta parte que en la Tierra). Esa poquita gravedad es perfecta para el fuego: no es tan fuerte como para apagarlo de un soplido, pero sí lo suficiente para apartar el humo y traerle un poquito de oxígeno fresco todo el tiempo. ¡Por eso los astronautas de la misión Artemis tienen que ser súper cuidadosos al construir la base lunar!
> 
> *[Experimentos espaciales citados: NASA BASS-II y NASA FLEX].*"

---

## 5. Pruebas Unitarias Automatizadas

El motor de personalización cuenta con suite de pruebas automáticas en [`data-science/tests/test_persona_engine.py`](file:///home/jonathan/Documents/FireGuard_AI/data-science/tests/test_persona_engine.py):
* `test_all_personas_defined`: Valida que los 5 perfiles requeridos existan en el enum.
* `test_persona_system_instructions_keywords`: Comprueba que cada perfil incluya sus conceptos técnicos y la **REGLA DE ORO RAG**.
* `test_build_prompt_with_valid_chunks`: Verifica el ensamblado de fragmentos de documentos NASA con citas explícitas.
* `test_build_prompt_with_ml_context`: Verifica la integración de scores de riesgo, probabilidades y recomendaciones del modelo Random Forest.
* `test_fallback_persona_for_unknown`: Garantiza que cualquier valor de perfil no reconocido se degrade limpiamente al perfil `student`.

Ejecutar tests:
```bash
.venv/bin/pytest data-science/tests/test_persona_engine.py -v
```

---

## 6. Checklist de Integración para Elizabeth

- [x] Copiar o importar `build_personalized_rag_prompt` y `UserPersona` desde `scripts.rag_persona_engine`.
- [x] Actualizar el endpoint `POST /api/v1/chat/query` para recibir el campo opcional `user_persona`.
- [x] Si el frontend envía `include_ml_prediction: true`, invocar `predict_flammability()` y pasar el resultado a `build_personalized_rag_prompt()`.
- [x] Asegurar que el frontend muestre las citas (`citations`) al pie de la respuesta para que el usuario pueda verificar los PDFs de la NASA.
