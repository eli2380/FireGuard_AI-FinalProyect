from typing import Optional, Any
from uuid import uuid4
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.schemas.assistant import (
    AssistantAskRequest,
    AssistantAskResponse,
    SessionInitRequest,
    SessionInitResponse,
    SessionFinalizePrompt,
    UIAction
)
from app.bot.condition_extractor import (
    extract_conditions_from_text,
    detect_user_discipline,
    extract_user_intents
)
from app.bot.retriever import retrieve_relevant_evidences
from app.bot.gemini_client import synthesize_with_gemini_fallback
from app.bot.rag_persona_engine import resolve_persona_from_area

# Cache de sesiones en memoria (para persistencia ágil de la interacción de voz y texto)
ACTIVE_SESSIONS: dict[str, dict[str, Any]] = {}


def init_curie_session(
    request: Optional[SessionInitRequest] = None
) -> SessionInitResponse:
    """
    Inicializa una nueva sesión con Curie:
    - Fija el idioma (español por defecto o inglés).
    - Emite el saludo inicial y pregunta de onboarding por voz.
    """
    session_id = uuid4().hex
    lang = (request.language.lower() if request and request.language else "es")
    if lang not in ("es", "en"):
        lang = "es"

    user_area = request.user_area if request else None
    user_role = request.user_role if request else None

    initial_persona = None
    if user_area or user_role:
        initial_persona = resolve_persona_from_area(user_area=user_area, user_role=user_role).value

    if lang == "es":
        greeting = "¡Hola! Gusto en conocerte, soy Curie."
        prompt_q = "Para proporcionarte una mejor experiencia personalizada de aprendizaje, ¿me podrías decir en qué área estás trabajando o estudiando? (docencia, estudiantil, carrera o investigación)"
        voice_text = "Hola, gusto en conocerte, soy Curie. Para proporcionarte una mejor experiencia de aprendizaje, ¿me podrías decir en qué área estás trabajando o estudiando?"
    else:
        greeting = "Hello! Nice to meet you, I'm Curie."
        prompt_q = "To provide you with a personalized learning experience, could you tell me what area you are working in or studying? (teaching, student, career, or research)"
        voice_text = "Hello, nice to meet you, I'm Curie. To provide you with a better learning experience, could you tell me what area you are working in or studying?"

    ACTIVE_SESSIONS[session_id] = {
        "session_id": session_id,
        "language": lang,
        "user_area": user_area,
        "user_role": user_role,
        "applied_persona": initial_persona,
        "history": [
            {
                "sender": "bot",
                "text": f"{greeting} {prompt_q}",
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        ],
        "created_at": datetime.now(timezone.utc).isoformat(),
        "last_response": None
    }

    return SessionInitResponse(
        session_id=session_id,
        language=lang,
        user_area=user_area,
        applied_persona=initial_persona,
        greeting_text=greeting,
        voice_text=voice_text,
        prompt_question=prompt_q,
        available_languages=["es", "en"]
    )


def finalize_curie_session(session_id: str) -> SessionFinalizePrompt:
    """
    Gestiona el evento 'Finalizar chat':
    Curie pregunta una última vez si el usuario desea un informe ejecutivo descargable en PDF.
    """
    session = ACTIVE_SESSIONS.get(session_id)
    lang = session["language"] if session else "es"

    if lang == "es":
        prompt_text = "¿Deseas un reporte de los datos compartidos en esta sesión?"
        voice_text = "¿Deseas un reporte de los datos compartidos en esta sesión?"
    else:
        prompt_text = "Would you like an executive report of the data shared in this session?"
        voice_text = "Would you like an executive report of the data shared in this session?"

    if session:
        session["history"].append({
            "sender": "bot",
            "text": prompt_text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "is_finalization_prompt": True
        })

    return SessionFinalizePrompt(
        session_id=session_id,
        prompt_text=prompt_text,
        voice_text=voice_text,
        can_generate_pdf=True
    )


def get_curie_session_data(session_id: str) -> Optional[dict[str, Any]]:
    """Obtiene los datos y el historial acumulado de la sesión."""
    return ACTIVE_SESSIONS.get(session_id)


def ask_fireguard_assistant(
    request: AssistantAskRequest,
    db: Session
) -> AssistantAskResponse:
    """
    Orquestador principal de Curie (RAG centralizado):
    1. Resuelve y mantiene la sesión (idioma, área del usuario, historial).
    2. Detecta si el usuario respondió a la pregunta de onboarding indicando su disciplina.
    3. Extrae condiciones físicas, variables y pilar de seguridad.
    4. Detecta peticiones reactivas (gráficas, comparaciones, debilidades, carrera).
    5. Recupera y rankea evidencias y documentos de la NASA con número de página exacto.
    6. Genera la síntesis multimodal (texto + voz) adaptada a su disciplina o responde con rigor si no hay datos.
    """
    session_id = request.session_id
    if not session_id or session_id not in ACTIVE_SESSIONS:
        # Inicializar sesión automática si no existía
        init_res = init_curie_session(
            SessionInitRequest(
                language=request.language or "es",
                user_area=request.user_area,
                user_role=request.user_role
            )
        )
        session_id = init_res.session_id

    session = ACTIVE_SESSIONS[session_id]

    # Actualizar idioma y área si vienen en el request o detectados en el texto
    if request.language:
        session["language"] = request.language

    detected_area = detect_user_discipline(request.user_area or "") or (
        detect_user_discipline(request.question) if not session.get("user_area") else None
    )
    if detected_area:
        session["user_area"] = detected_area
    elif request.user_area:
        session["user_area"] = request.user_area

    if request.user_role:
        session["user_role"] = request.user_role

    user_area = session.get("user_area")
    user_role = session.get("user_role")
    language = session.get("language", "es")

    # Registrar mensaje del usuario en el historial
    session["history"].append({
        "sender": "user",
        "text": request.question,
        "timestamp": datetime.now(timezone.utc).isoformat()
    })

    # Extraer intenciones interactivas
    intents = extract_user_intents(request.question)

    # 1. Extracción de condiciones experimentales y filtros
    conditions = extract_conditions_from_text(
        question=request.question,
        overrides=request.override_conditions
    )

    # 2. Recuperación y ranking de evidencias y fragmentos documentales
    evidences, sufficiency, confidence, knowledge_gaps, overall_match_percentage, document_citations, ui_action = retrieve_relevant_evidences(
        conditions=conditions,
        question=request.question,
        db=db,
        max_count=request.max_evidence_count
    )

    # Si el usuario pidió explícitamente una gráfica y no se armó una por condiciones
    if intents["is_chart_request"] and not ui_action and evidences:
        from app.schemas.assistant import ChartDataPoint
        data_points = [
            ChartDataPoint(
                label=e.experiment_name,
                value=float(e.key_variables.get("oxygen_percentage") or 21.0),
                secondary_value=float(e.key_variables.get("pressure_kpa") or 101.3),
                category=str(e.key_variables.get("outcome") or "observado"),
                experiment_id=e.evidence_id
            )
            for e in evidences
        ]
        ui_action = UIAction(
            action_type="SHOW_CHART",
            chart_type="BAR_COMPARISON",
            title="Comparativa de Ensayos Relevantes de la NASA",
            description="Nivel de oxígeno y desenlace observado en los experimentos seleccionados.",
            x_label="Experimento",
            y_label="Oxígeno (% O2)",
            data_points=data_points,
            applied_filters={"fuel": conditions.fuel, "gravity_level": conditions.gravity_level}
        )

    # 3. Síntesis científica con Gemini / fallback heurístico de Curie
    response = synthesize_with_gemini_fallback(
        question=request.question,
        conditions=conditions,
        evidences=evidences,
        document_citations=document_citations,
        sufficiency=sufficiency,
        confidence=confidence,
        knowledge_gaps=knowledge_gaps,
        overall_match_percentage=overall_match_percentage,
        ui_action=ui_action,
        user_area=user_area,
        user_role=user_role,
        language=language,
        session_id=session_id
    )

    # Guardar en sesión
    session["applied_persona"] = response.applied_persona
    session["last_response"] = response
    session["history"].append({
        "sender": "bot",
        "text": response.plain_language_answer,
        "voice_text": response.voice_text,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "matched_count": len(evidences),
        "applied_persona": response.applied_persona
    })

    return response
