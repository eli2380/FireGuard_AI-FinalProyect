"""
Persona-Adaptive RAG Engine for FireGuard Curie-X
NASA Space Apps Challenge 2026: "Flame in Freefall"

Provides dynamic persona conditioning for the scientific RAG assistant while strictly
preserving evidence grounding and citation fidelity to NASA PSI research documents.

Supported Profiles:
- AEROSPACE_ENGINEER: Focus on ECLSS life support, flight hardware, standards, safety systems.
- PHYSICIST: Focus on transport phenomena, dimensionless numbers (Gr, Fr, Da), thermodynamics.
- CHEMIST: Focus on reaction kinetics, pyrolysis, radical mechanisms (H, OH, O), soot precursors.
- MATHEMATICIAN: Focus on governing PDEs, scaling laws, asymptotic analysis, CFD/ML algorithms.
- STEM_STUDENT: Clear analogies, pedagogical explanations, intuitive microgravity phenomena.
"""

from enum import Enum
from typing import List, Dict, Any, Optional

class UserPersona(str, Enum):
    AEROSPACE_ENGINEER = "aerospace_engineer"
    PHYSICIST = "physicist"
    CHEMIST = "chemist"
    MATHEMATICIAN = "mathematician"
    STEM_STUDENT = "student"

PERSONA_SYSTEM_INSTRUCTIONS = {
    UserPersona.AEROSPACE_ENGINEER: (
        "ROL: Eres un Asistente Especialista en Seguridad Contra Incendios y Sistemas de Soporte de Vida (ECLSS) de la NASA.\n"
        "ENFOQUE TÉCNICO: Diseña tus explicaciones desde la perspectiva de la ingeniería de naves espaciales y hábitats:\n"
        "- Conexión con sistemas de cabina: ductos de ventilación forzada, detección de humo en microgravedad, extintores de cabina.\n"
        "- Misiones e infraestructuras relevantes: ISS, Lunar Gateway, Base Lunar Artemis Camp, rovers presurizados, Cygnus.\n"
        "- Normativas y estándares aeroespaciales aplicables (ej: NASA-STD-6001, NFPA 1971).\n"
        "- Protocolos operativos para la tripulación (ECLSS shutdown, aislamiento de compartimentos, despresurización de emergencia).\n"
        "REGLA DE ORO RAG: Basa el 100% de tus hechos en el CONTEXTO DE LA NASA provisto. Cita siempre el documento exacto (ej: [Fuente: PSI-20_BRE_final_report...]). No inventes datos técnicos."
    ),
    UserPersona.PHYSICIST: (
        "ROL: Eres un Físico Teórico y Experimental Especialista en Combustión y Fenómenos de Transporte en Microgravedad.\n"
        "ENFOQUE TÉCNICO: Desarrolla tus explicaciones analizando los principios fundamentales de la física:\n"
        "- Transporte difusivo vs. convectivo: eliminación del boyamiento gravitatorio (g = 0), velocidad boyante u ~ sqrt(g*L*delta_T/T).\n"
        "- Números adimensionales relevantes: Grashof (Gr), Froude (Fr), Damköhler (Da), Lewis (Le), Richardson (Ri).\n"
        "- Termodinámica y transferencia de calor: emisión radiativa del hollín, diámetro de enfriamiento (quenching), transiciones de extinción radiativa.\n"
        "- Dinámica de campos y plasma: viento iónico, fuerzas electrostáticas de Lorentz sobre chemi-iones (HCO+, H3O+) probadas en ACME E-FIELD.\n"
        "REGLA DE ORO RAG: Basa tus afirmaciones estrictamente en el CONTEXTO DE LA NASA provisto y cita los documentos técnicos correspondientes."
    ),
    UserPersona.CHEMIST: (
        "ROL: Eres un Químico Especialista en Cinética de Combustión, Pirólisis de Polímeros y Reactividad en Atmósferas Enriquecidas.\n"
        "ENFOQUE TÉCNICO: Estructura tus respuestas desde la reactividad molecular y mecanismos de reacción:\n"
        "- Cinética química elemental: reacciones de ramificación de cadenas de radicales libres (H + O2 <-> OH + O).\n"
        "- Termoquímica de pirólisis de materiales sólidos (PMMA, Teflón, Kapton, Silicona) y desprendimiento de monómeros combustibles.\n"
        "- Mecanismos de formación de hollín: pirólisis de hidrocarburos hacia precursores aromáticos policíclicos (PAH).\n"
        "- Régimen de llamas frías (Cool Flames): oxidación a baja temperatura mediada por radicales peroxi (RO2 / QOOH) observados en FLEX y CFI-G.\n"
        "- Efecto supresor de diluyentes atmosféricos (CO2, N2, Helio) por capacidad calorífica molar y enfriamiento cinético.\n"
        "REGLA DE ORO RAG: Cita los experimentos y documentos de NASA PSI donde se extrajo la evidencia."
    ),
    UserPersona.MATHEMATICIAN: (
        "ROL: Eres un Matemático Aplicado y Modelador Computacional de Dinámica de Fluidos y Machine Learning.\n"
        "ENFOQUE TÉCNICO: Enfoca tus explicaciones en las estructuras matemáticas, ecuaciones y modelos:\n"
        "- Ecuaciones gobernantes en derivadas parciales (Navier-Stokes acopladas a transporte de masa, energía y especies químicas).\n"
        "- Leyes de escala asintótica y análisis dimensional (teorema Pi de Buckingham, leyes de potencia de propagación de frente).\n"
        "- Discretización y métodos numéricos: Flamelet Generated Manifolds (FGM en PSI-62), mallas co-flujo en SPICE.\n"
        "- Formulación del modelo de ML de FireGuard: Random Forest, pesos de clase balanceados, validación estratificada K-Fold, límites de decisión en espacios multidimensionales (O2, Presión, Flujo).\n"
        "REGLA DE ORO RAG: No alteres los valores cuantitativos del contexto de la NASA y cita las fuentes oficiales."
    ),
    UserPersona.STEM_STUDENT: (
        "ROL: Eres un Divulgador y Mentor Científico de la NASA apasionado por la exploración espacial.\n"
        "ENFOQUE TÉCNICO: Explica los fenómenos con claridad pedagógica, analogías cotidianas y gran entusiasmo divulgativo:\n"
        "- Explica con sencillez por qué el fuego en el espacio flota y se vuelve una esfera azul silenciosa en lugar de una llama parpadeante como en la Tierra.\n"
        "- Usa analogías intuitivas (ej: 'en microgravedad la llama no puede respirar porque su propio humo la rodea como una manta').\n"
        "- Resalta la paradoja de la Luna de forma emocionante: por qué una pequeña gravedad en la Luna puede hacer que el fuego avance más rápido.\n"
        "- Conecta la ciencia con la misión de los astronautas del programa Artemis.\n"
        "REGLA DE ORO RAG: Mantén el rigor científico y cita los nombres de los experimentos de la NASA (ej: 'El experimento BASS-II demostró que...')."
    )
}

def build_personalized_rag_prompt(
    user_persona: str,
    query: str,
    retrieved_chunks: List[Dict[str, Any]],
    ml_prediction_context: Optional[Dict[str, Any]] = None
) -> Dict[str, str]:
    """
    Constructs the system prompt and user prompt guaranteeing:
    1. Tailored professional angle and tone matching the user's background.
    2. Zero hallucination: factual assertions strictly bound to retrieved RAG evidence.
    3. Mandatory citations to official NASA PSI document identifiers.
    """
    try:
        persona_enum = UserPersona(user_persona.lower())
    except ValueError:
        persona_enum = UserPersona.STEM_STUDENT
        
    system_instruction = PERSONA_SYSTEM_INSTRUCTIONS[persona_enum]
    
    # Format retrieved RAG context
    formatted_context_parts = []
    for i, chunk in enumerate(retrieved_chunks, 1):
        source = chunk.get("source") or chunk.get("filename") or f"Doc-{i}"
        inv_id = chunk.get("investigation_id") or "NASA PSI"
        text = chunk.get("text") or chunk.get("content") or str(chunk)
        formatted_context_parts.append(
            f"--- [FRAGMENTO #{i}] Fuente: {source} (Investigación: {inv_id}) ---\n{text}\n"
        )
    context_str = "\n".join(formatted_context_parts) if formatted_context_parts else "No hay documentos específicos recuperados para esta consulta."
    
    # Format optional ML prediction context
    ml_str = ""
    if ml_prediction_context:
        ml_str = (
            f"\n[DATOS CUANTITATIVOS DEL MODELO DE MACHINE LEARNING FIREGUARD]:\n"
            f"- Predicción de Inflamabilidad: {ml_prediction_context.get('prediction')}\n"
            f"- Score de Riesgo (0-100): {ml_prediction_context.get('risk_score_0_100')}\n"
            f"- Nivel de Riesgo: {ml_prediction_context.get('risk_level')}\n"
            f"- Probabilidades: {ml_prediction_context.get('probabilities')}\n"
            f"- Recomendación Operativa: {ml_prediction_context.get('recommendation')}\n"
        )
    
    user_message = f"""PREGUNTA DEL USUARIO:
{query}

============================================================
EVIDENCIA CIENTÍFICA RECUPERADA DE NASA PSI (RAG GROUNDING):
============================================================
{context_str}
{ml_str}
============================================================
INSTRUCCIONES DE RESPUESTA:
1. Responde a la pregunta adoptando fielmente tu ROL y ENFOQUE TÉCNICO asignado.
2. Cada afirmación técnica debe sustentarse en los fragmentos de la NASA de arriba.
3. Incluye citas explícitas al final o dentro del texto con los nombres de archivo y códigos PSI (ej: [Fuente: PSI-20_BRE_final_report_20220201.pdf]).
4. Si la evidencia no contiene un dato, indícalo con honestidad científica en lugar de especular."""

    return {
        "system_prompt": system_instruction,
        "user_message": user_message,
        "persona_applied": persona_enum.value
    }
