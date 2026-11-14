from sqlalchemy.orm import Session

from app.schemas.assistant import AssistantAskRequest, AssistantAskResponse
from app.bot.condition_extractor import extract_conditions_from_text
from app.bot.retriever import retrieve_relevant_evidences
from app.bot.gemini_client import synthesize_with_gemini_fallback


def ask_fireguard_assistant(
    request: AssistantAskRequest,
    db: Session
) -> AssistantAskResponse:
    """
    Orquestador principal del Bot RAG de FIREGUARD AI:
    1. Extracción de condiciones experimentales (combustible, O2, gravedad, flujo).
    2. Recuperación y ranking de evidencias en base de datos.
    3. Evaluación de suficiencia de datos y detección de vacíos (Knowledge Gaps).
    4. Generación fundamentada mediante Gemini con fallback multinivel entre modelos.
    """
    # 1. Extraer condiciones de la pregunta y combinar con overrides manuales de la UI
    conditions = extract_conditions_from_text(
        question=request.question,
        overrides=request.override_conditions
    )

    # 2. Recuperar y evaluar evidencias y fragmentos de documentos en la base de datos
    evidences, sufficiency, confidence, knowledge_gaps, overall_match_percentage, document_citations = retrieve_relevant_evidences(
        conditions=conditions,
        question=request.question,
        db=db,
        max_count=request.max_evidence_count
    )

    # 3. Síntesis científica con rotación y fallback de modelos Gemini
    response = synthesize_with_gemini_fallback(
        question=request.question,
        conditions=conditions,
        evidences=evidences,
        document_citations=document_citations,
        sufficiency=sufficiency,
        confidence=confidence,
        knowledge_gaps=knowledge_gaps,
        overall_match_percentage=overall_match_percentage
    )

    return response
