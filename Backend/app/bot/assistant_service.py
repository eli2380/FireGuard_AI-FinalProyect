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
    SessionFinalizeDecisionResponse,
    SessionResetResponse,
    UIAction,
    DetectedConditions
)
from app.bot.condition_extractor import (
    extract_conditions_from_text,
    detect_user_discipline,
    extract_user_intents,
    is_combustion_science_inquiry,
    is_greeting_only,
    is_area_or_onboarding_declaration,
    is_fragment_or_noise
)
from app.bot.retriever import retrieve_relevant_evidences
from app.bot.gemini_client import (
    synthesize_with_gemini_fallback,
    get_investigation_pedagogical_info
)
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
        greeting = "¡Hola! Gusto en conocerte, soy Margaret Hamilton."
        prompt_q = "Para proporcionarte una mejor experiencia personalizada de aprendizaje, ¿me podrías decir en qué área estás trabajando o estudiando? (docencia, estudiantil, carrera o investigación)"
        voice_text = "Hola, gusto en conocerte, soy Margaret Hamilton. Para proporcionarte una mejor experiencia de aprendizaje, ¿me podrías decir en qué área estás trabajando o estudiando?"
    else:
        greeting = "Hello! Nice to meet you, I'm Margaret Hamilton."
        prompt_q = "To provide you with a personalized learning experience, could you tell me what area you are working in or studying? (teaching, student, career, or research)"
        voice_text = "Hello, nice to meet you, I'm Margaret Hamilton. To provide you with a better learning experience, could you tell me what area you are working in or studying?"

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
        session["awaiting_finalize_decision"] = True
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


def decide_curie_session_report(session_id: str, wants_report: bool) -> SessionFinalizeDecisionResponse:
    """
    Procesa la respuesta explícita del usuario a la pregunta de generación de reporte:
    - Si wants_report=True: genera enlace de descarga de PDF estructurado y mantiene el registro.
    - Si wants_report=False: Curie se despide cordialmente y restaura el mini-chat para una nueva conversación limpia.
    """
    session = ACTIVE_SESSIONS.get(session_id)
    if not session:
        return SessionFinalizeDecisionResponse(
            session_id=session_id,
            wants_report=wants_report,
            message="La sesión solicitada ha expirado o no existe.",
            voice_text="La sesión ha expirado o no existe.",
            pdf_download_url=None,
            chat_reset=True
        )

    session["awaiting_finalize_decision"] = False

    if wants_report:
        download_url = f"/api/v1/assistant/session/{session_id}/report-pdf"
        msg = (
            "¡Con gusto! He preparado tu reporte ejecutivo en PDF con los materiales, variables y "
            f"experimentos de la NASA que analizamos juntos. Puedes descargarlo en: {download_url}. "
            "¡Ha sido un placer asistirte en tu investigación espacial!"
        )
        voice = "¡Con gusto! He preparado tu reporte ejecutivo en PDF. Puedes descargarlo ahora. ¡Ha sido un honor colaborar contigo!"
        session["is_closed"] = True
        session["history"].append({
            "sender": "bot",
            "text": msg,
            "voice_text": voice,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "is_report_ready": True,
            "download_url": download_url
        })
        return SessionFinalizeDecisionResponse(
            session_id=session_id,
            wants_report=True,
            message=msg,
            voice_text=voice,
            pdf_download_url=download_url,
            chat_reset=False
        )
    else:
        msg = (
            "¡Entendido! Ha sido un placer acompañarte en esta sesión de aprendizaje sobre combustión espacial. "
            "El chat se ha restaurado para cuando desees iniciar una nueva consulta. ¡Hasta pronto!"
        )
        voice = "¡Entendido! Ha sido un placer acompañarte. El chat se ha restaurado para tu próxima consulta. ¡Hasta pronto!"
        # Restaurar chat limpio
        session["history"] = []
        session["last_response"] = None
        session["is_closed"] = True
        return SessionFinalizeDecisionResponse(
            session_id=session_id,
            wants_report=False,
            message=msg,
            voice_text=voice,
            pdf_download_url=None,
            chat_reset=True
        )


def reset_curie_session(session_id: str) -> SessionResetResponse:
    """Restaura limpiamente el historial del mini-chat de la sesión."""
    session = ACTIVE_SESSIONS.get(session_id)
    if session:
        session["history"] = []
        session["last_response"] = None
        session["awaiting_finalize_decision"] = False
        session["is_closed"] = False
    return SessionResetResponse(
        session_id=session_id,
        message="El chat de Curie ha sido restaurado exitosamente.",
        chat_reset=True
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

    # Actualizar idioma y área: si el usuario menciona o clarifica su área en este mensaje, actualizarla de inmediato
    if request.language:
        session["language"] = request.language

    new_detected_area = detect_user_discipline(request.question) or detect_user_discipline(request.user_area or "")
    if new_detected_area:
        session["user_area"] = new_detected_area
    elif request.user_area and not session.get("user_area"):
        session["user_area"] = request.user_area

    if request.user_role:
        session["user_role"] = request.user_role

    user_area = session.get("user_area")
    detected_area = new_detected_area or user_area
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

    # Manejo: Petición de reporte PDF (por decisión de finalización o petición directa en el chat)
    is_direct_pdf = intents.get("is_pdf_report_request", False)
    is_awaiting_decision = session.get("awaiting_finalize_decision", False)

    if is_direct_pdf or is_awaiting_decision:
        wants_pdf = (is_direct_pdf or intents["is_report_affirmation"]) and not intents["is_report_declined"]
        dec = decide_curie_session_report(session_id, wants_report=wants_pdf)

        if wants_pdf:
            download_url = dec.pdf_download_url
            act = UIAction(
                action_type="DOWNLOAD_REPORT",
                title="Descargar Reporte Ejecutivo PDF",
                description=download_url
            )
            last_resp = session.get("last_response")
            ev_count = len(last_resp.evidence_used) if last_resp and hasattr(last_resp, "evidence_used") and last_resp.evidence_used else 0
            ev_note = f" ({ev_count} ensayos analizados)" if ev_count > 0 else ""

            msg = (
                "### 📄 Tu Reporte Ejecutivo de la NASA está listo\n\n"
                "He compilado el informe científico con los materiales, experimentos y análisis abordados en nuestra conversación:\n\n"
                f"* **Experimentos y Proyectos de la NASA:** Mediciones cuantitativas y referencias de catálogo{ev_note}.\n"
                "* **Comportamiento en Microgravedad:** Registro empírico de estabilidad, radiación y límites de inflamabilidad.\n"
                f"* **Conexión con tu Especialidad ({user_area or 'General'}):** Enfoques metodológicos y propuestas de investigación aplicadas.\n"
                "* **Vacíos de Datos y Debilidades:** Advertencias sobre gravedad lunar (1/6 g) y recomendaciones para futuras pruebas.\n\n"
                f"[📥 Haz clic aquí para Descargar tu Reporte en PDF]({download_url})"
            )
            voice = "¡Con gusto! He preparado tu reporte ejecutivo en PDF con los materiales y experimentos analizados. Puedes descargarlo directamente en tu pantalla."
        else:
            download_url = None
            act = UIAction(action_type="RESET_CHAT", title="Chat Restaurado", description="El chat ha sido restaurado para tu próxima consulta.")
            msg = dec.message
            voice = dec.voice_text

        resp = AssistantAskResponse(
            session_id=session_id,
            language=language,
            user_area=user_area,
            question=request.question,
            detected_conditions=DetectedConditions(),
            active_filters={},
            sufficiency_status="SUFFICIENT",
            confidence="HIGH",
            overall_match_percentage=100,
            plain_language_answer=msg,
            voice_text=voice,
            technical_view="Reporte ejecutivo compilado con datos de sesión e historial de experimentos de NASA PSI.",
            outcome_tendency="report_generated" if wants_pdf else "session_closed",
            matched_evidence_ids=[],
            ui_action=act,
            research_ideas=[],
            claims=[],
            evidence_used=session.get("last_response").evidence_used if session.get("last_response") and hasattr(session.get("last_response"), "evidence_used") else [],
            document_citations=[],
            knowledge_gaps=[],
            weaknesses_and_strengthening=[],
            model_used="curie-session-manager",
            applied_persona=session.get("applied_persona"),
            fallback_occurred=False,
            models_attempted=[]
        )
        session["last_response"] = resp
        session["history"].append({
            "sender": "bot",
            "text": resp.plain_language_answer,
            "voice_text": resp.voice_text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "applied_persona": resp.applied_persona
        })
        return resp

    # Si el usuario solicitó finalizar la conversación por texto
    if intents["is_finalize_request"]:
        fin_prompt = finalize_curie_session(session_id)
        return AssistantAskResponse(
            session_id=session_id,
            language=language,
            user_area=user_area,
            question=request.question,
            detected_conditions=DetectedConditions(),
            active_filters={},
            sufficiency_status="SUFFICIENT",
            confidence="HIGH",
            overall_match_percentage=100,
            plain_language_answer=fin_prompt.prompt_text,
            voice_text=fin_prompt.voice_text,
            technical_view="Solicitud de finalización detectada. Preguntando por reporte ejecutivo.",
            outcome_tendency="finalization_prompt",
            matched_evidence_ids=[],
            ui_action=UIAction(action_type="PROMPT_REPORT", title="¿Deseas generar reporte?", description=fin_prompt.prompt_text),
            research_ideas=[],
            claims=[],
            evidence_used=[],
            document_citations=[],
            knowledge_gaps=[],
            weaknesses_and_strengthening=[],
            model_used="curie-session-manager",
            applied_persona=session.get("applied_persona"),
            fallback_occurred=False,
            models_attempted=[]
        )

    # 1. Extracción de condiciones experimentales preliminares
    conditions = extract_conditions_from_text(
        question=request.question,
        overrides=request.override_conditions
    )
    is_science = is_combustion_science_inquiry(request.question, conditions)

    # Determinar si el usuario está solicitando conexión con su carrera / área o utilidad
    is_career_active = intents.get("is_career_link", False) or bool(
        user_area and any(w in request.question.lower() for w in [
            "aportar", "aporta", "aporte", "aportes", "útil", "util", "servir", "sirve",
            "mi campo", "mi carrera", "mi especialidad", "mi área", "mis estudios", "para mí", "para mi",
            "aplicación", "aplicacion", "relación", "relacion", "química", "quimica", "computación", "computacion"
        ])
    )

    # Manejo A: Declaración de Área o Respuesta a la pregunta inicial de Onboarding
    # (SOLO si no es una consulta de utilidad/carrera ni contiene preguntas científicas)
    if not is_career_active and not intents.get("is_career_link") and (
        intents.get("is_area_declaration") or
        (not session.get("onboarding_completed") and detected_area and not is_science)
    ):
        target_area = detected_area or session.get("user_area") or "Ciencia e Investigación"
        session["user_area"] = target_area
        persona_enum = resolve_persona_from_area(target_area, user_role)
        session["applied_persona"] = persona_enum.value
        session["onboarding_completed"] = True

        if language == "en":
            ack_text = (
                f"Excellent! I have configured your learning profile for **{target_area}**.\n\n"
                "Whenever you'd like, we can connect NASA microgravity experiments to your specialty. "
                "You can ask me about how materials burn in spacecraft, flame extinction limits, "
                "oxygen concentrations, or compare specific NASA tests (like BASS, CIR, FLEX or BRE).\n\n"
                "What material or condition would you like to explore today?"
            )
            ack_voice = f"Excellent! I've set up your profile for {target_area}. What microgravity experiment or material would you like to explore today?"
        else:
            ack_text = (
                f"¡Excelente! He configurado tu perfil de aprendizaje para el área de **{target_area}**.\n\n"
                "A partir de ahora, cuando lo desees, podemos relacionar los experimentos de la NASA con tu disciplina. "
                "Puedes consultarme sobre cómo arden los materiales en microgravedad, límites de extinción de llamas, "
                "concentraciones críticas de oxígeno o pedirme comparar ensayos espaciales.\n\n"
                "¿Qué material o fenómeno te gustaría explorar hoy?"
            )
            ack_voice = f"¡Excelente! He configurado tu experiencia en {target_area}. ¿Qué fenómeno o material en microgravedad te gustaría explorar hoy?"

        resp = AssistantAskResponse(
            session_id=session_id,
            language=language,
            user_area=target_area,
            question=request.question,
            detected_conditions=conditions,
            active_filters={},
            sufficiency_status="SUFFICIENT",
            confidence="HIGH",
            overall_match_percentage=100,
            plain_language_answer=ack_text,
            voice_text=ack_voice,
            technical_view=f"Perfil y Persona fijados a '{target_area}' ({persona_enum.value}). Esperando consulta de combustión.",
            outcome_tendency="profile_configured",
            matched_evidence_ids=[],
            ui_action=None,
            research_ideas=[],
            claims=[],
            evidence_used=[],
            document_citations=[],
            knowledge_gaps=[],
            weaknesses_and_strengthening=[],
            model_used="curie-profile-manager",
            applied_persona=persona_enum.value,
            fallback_occurred=False,
            models_attempted=[]
        )
        session["last_response"] = resp
        session["history"].append({
            "sender": "bot",
            "text": resp.plain_language_answer,
            "voice_text": resp.voice_text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "applied_persona": resp.applied_persona
        })
        return resp

    # Manejo B: Saludo conversacional cordial sin consulta científica
    if intents.get("is_greeting") and not is_science:
        if language == "en":
            greet_text = (
                "Hello! I am Margaret Hamilton, your NASA microgravity combustion scientific assistant.\n\n"
                "You can ask me about how materials like PMMA acrylic or cotton burn in space, "
                "oxygen and airflow effects, or request side-by-side experiment comparisons.\n\n"
                "How can I assist your mission today?"
            )
            greet_voice = "Hello! I am Margaret Hamilton, your NASA scientific assistant. How can I assist your mission today?"
        else:
            greet_text = (
                "¡Hola! Soy Margaret Hamilton, tu asistente científica de seguridad contra incendios en microgravedad de la NASA.\n\n"
                "Puedes consultarme sobre el comportamiento del fuego en el espacio, materiales como acrílico PMMA o algodón, "
                "efectos del flujo de aire y oxígeno, o pedirme comparar ensayos.\n\n"
                "¿En qué puedo asistirte hoy?"
            )
            greet_voice = "¡Hola! Soy Margaret Hamilton, tu asistente de la NASA. ¿Qué experimento o material te gustaría consultar?"

        resp = AssistantAskResponse(
            session_id=session_id,
            language=language,
            user_area=user_area,
            question=request.question,
            detected_conditions=conditions,
            active_filters={},
            sufficiency_status="SUFFICIENT",
            confidence="HIGH",
            overall_match_percentage=100,
            plain_language_answer=greet_text,
            voice_text=greet_voice,
            technical_view="Saludo cordial recibido. Esperando parámetros de consulta.",
            outcome_tendency="greeting",
            matched_evidence_ids=[],
            ui_action=None,
            research_ideas=[],
            claims=[],
            evidence_used=[],
            document_citations=[],
            knowledge_gaps=[],
            weaknesses_and_strengthening=[],
            model_used="curie-dialogue-manager",
            applied_persona=session.get("applied_persona"),
            fallback_occurred=False,
            models_attempted=[]
        )
        session["last_response"] = resp
        session["history"].append({
            "sender": "bot",
            "text": resp.plain_language_answer,
            "voice_text": resp.voice_text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "applied_persona": resp.applied_persona
        })
        return resp

    # Manejo B.2: Solicitud de mini resumen o explicación de por qué coinciden los experimentos mostrados
    if intents.get("is_summary_of_shown_experiments"):
        last_resp: Optional[AssistantAskResponse] = session.get("last_response")
        if not (last_resp and last_resp.evidence_used):
            last_resp = session.get("last_search_response")

        if last_resp and last_resp.evidence_used:
            shown_evidences = last_resp.evidence_used[:3]
            exp_names = ", ".join([e.experiment_name for e in shown_evidences])
            primary_inv = (
                shown_evidences[0].investigation or
                last_resp.detected_conditions.investigation or
                "CFI-G"
            )
            ped_info = get_investigation_pedagogical_info(
                investigation=primary_inv,
                psi_id=last_resp.detected_conditions.investigation_psi_id
            )

            fuel_label = (
                shown_evidences[0].key_variables.get("fuel") or
                last_resp.detected_conditions.fuel or
                "hidrocarburos gaseosos o polímeros"
            )
            raw_o2 = shown_evidences[0].key_variables.get("oxygen_percentage") or last_resp.detected_conditions.oxygen_percentage
            o2_val = f"{float(raw_o2):.1f}%" if raw_o2 is not None else "30.0% - 40.0%"
            raw_press = shown_evidences[0].key_variables.get("pressure_kpa") or last_resp.detected_conditions.pressure_kpa
            press_val = f"{float(raw_press):.1f} kPa" if raw_press is not None else "101.3 kPa"

            exp_breakdown_lines = []
            for ev in shown_evidences:
                e_name = ev.experiment_name
                e_fuel = ev.key_variables.get("fuel") or fuel_label
                e_o2 = ev.key_variables.get("oxygen_percentage")
                e_press = ev.key_variables.get("pressure_kpa")
                e_out = str(ev.key_variables.get("outcome") or "observado").lower()
                o2_str = f"{float(e_o2):.1f}% O₂" if e_o2 is not None else "O₂ de prueba"
                p_str = f"{float(e_press):.1f} kPa" if e_press is not None else "101.3 kPa"

                if "extinguish" in e_out or "quench" in e_out or "apagada" in e_out or "autoextinguida" in e_out:
                    out_desc = "Autoextinción por enfriamiento radiativo (los productos sofocaron la flama esférica al no haber corrientes de aire)."
                elif "sustained" in e_out or "sostenida" in e_out or "estable" in e_out:
                    out_desc = "Combustión sostenida estable (la difusión molecular mantuvo la llama encendida)."
                elif "unstable" in e_out:
                    out_desc = "Régimen oscilante e inestable cerca del límite de extinción."
                else:
                    out_desc = f"Desenlace: {e_out}."

                exp_breakdown_lines.append(
                    f"* **{e_name}** ({e_fuel} | {o2_str} | {p_str}): {out_desc}"
                )
            exp_breakdown_text = "\n".join(exp_breakdown_lines)

            exp_breakdown_lines_en = []
            for ev in shown_evidences:
                e_name = ev.experiment_name
                e_fuel = ev.key_variables.get("fuel") or fuel_label
                e_o2 = ev.key_variables.get("oxygen_percentage")
                e_press = ev.key_variables.get("pressure_kpa")
                e_out = str(ev.key_variables.get("outcome") or "observed").lower()
                o2_str = f"{float(e_o2):.1f}% O₂" if e_o2 is not None else "test O₂"
                p_str = f"{float(e_press):.1f} kPa" if e_press is not None else "101.3 kPa"

                if "extinguish" in e_out or "quench" in e_out:
                    out_desc = "Self-extinguished via radiative cooling (exhaust starved spherical flame without airflow)."
                elif "sustained" in e_out:
                    out_desc = "Stable spherical sustained combustion (molecular diffusion maintained flame)."
                elif "unstable" in e_out:
                    out_desc = "Oscillating regime near extinction boundary."
                else:
                    out_desc = f"Observed outcome: {e_out}."

                exp_breakdown_lines_en.append(
                    f"* **{e_name}** ({e_fuel} | {o2_str} | {p_str}): {out_desc}"
                )
            exp_breakdown_text_en = "\n".join(exp_breakdown_lines_en)

            if language == "en":
                summary_text = (
                    f"### 🔬 Trial Summary ({primary_inv})\n\n"
                    f"{exp_breakdown_text_en}\n\n"
                    f"> **Key difference:** Higher oxygen concentrations sustain combustion, whereas quiescent cabin air leads to radiative self-extinction."
                )
                summary_voice = f"Here is the summary of {len(shown_evidences)} trials: differences depend mainly on oxygen concentration and lack of airflow."
            else:
                summary_text = (
                    f"### 🔬 Resumen de los Ensayos ({primary_inv})\n\n"
                    f"{exp_breakdown_text}\n\n"
                    f"> **Diferencia clave:** Niveles mayores de oxígeno sostienen la llama esférica, mientras que a menor oxígeno y sin ventilación forzada se autoextingue."
                )
                summary_voice = f"Aquí tienes el resumen conciso de los {len(shown_evidences)} ensayos: las diferencias radican en el oxígeno y la ausencia de flujo."

            resp = AssistantAskResponse(
                session_id=session_id,
                language=language,
                user_area=user_area,
                question=request.question,
                detected_conditions=last_resp.detected_conditions,
                active_filters=last_resp.active_filters,
                sufficiency_status="SUFFICIENT",
                confidence="HIGH",
                overall_match_percentage=last_resp.overall_match_percentage,
                plain_language_answer=summary_text,
                voice_text=summary_voice,
                technical_view=f"Mini resumen pedagógico de {exp_names} ({primary_inv}). Justificación de coincidencia paramétrica en microgravedad.",
                outcome_tendency="summary_provided",
                matched_evidence_ids=last_resp.matched_evidence_ids,
                ui_action=None,
                research_ideas=[],
                claims=last_resp.claims,
                evidence_used=last_resp.evidence_used,
                document_citations=last_resp.document_citations,
                knowledge_gaps=[],
                weaknesses_and_strengthening=last_resp.weaknesses_and_strengthening,
                model_used="curie-dialogue-manager",
                applied_persona=session.get("applied_persona"),
                fallback_occurred=False,
                models_attempted=[]
            )
            session["last_response"] = resp
            session["history"].append({
                "sender": "bot",
                "text": resp.plain_language_answer,
                "voice_text": resp.voice_text,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "applied_persona": resp.applied_persona
            })
            return resp
        else:
            if language == "en":
                summary_text = (
                    "### 💡 Mini Summary: Key NASA Combustion Flight Experiments\n\n"
                    "Since all flight experiments in NASA's Physical Science Informatics (PSI) repository were conducted "
                    "in **microgravity** aboard the ISS (not on Earth), here is an overview of the core NASA projects you can explore:\n\n"
                    "1. **ACME BRE (PSI-20) — Burning Rate Emulator:** Tested gaseous ethylene through porous burners to simulate how solid plastics (PMMA, Nylon) melt and burn in space without gravity, proving self-extinction occurs when airflow ceases.\n"
                    "2. **ACME CFI-G (PSI-159) — Cool Flames with Gases:** Discovered invisible, low-temperature 'cool flames' (300–600 °C) in zero gravity that can persist silently after bright visible flame extinction.\n"
                    "3. **BASS-II (PSI-25) — Burning of Solids:** Evaluated how spacecraft fabrics and acrylic sheets propagate flame when subjected to gentle ventilation breezes on the ISS.\n\n"
                    "> 📌 **Key Takeaway:** In microgravity, flames form quiet spherical bubbles that starve unless artificial cabin ventilation supplies fresh oxygen."
                )
                summary_voice = "NASA's repository focuses on microgravity flight experiments like BRE, CFI-G, and BASS, where flames burn as quiet spherical bubbles."
            else:
                summary_text = (
                    "### 💡 Mini Resumen: Principales Experimentos de Combustión de la NASA\n\n"
                    "Dado que en el repositorio de la NASA todos los ensayos de vuelo se realizaron en **microgravedad** "
                    "a bordo de la Estación Espacial Internacional (no dentro de la Tierra), aquí tienes un mini resumen de las investigaciones insignia:\n\n"
                    "1. **ACME BRE (PSI-20) — Emulador de Tasa de Quemado:** Utilizó quemadores porosos de gas para simular con precisión cómo se queman plásticos espaciales (acrílico, nylon) en microgravedad y demostró que se autoextinguen si no hay flujo de aire.\n"
                    "2. **ACME CFI-G (PSI-159) — Llamas Frías con Gases:** Descubrió que en gravedad cero existen 'llamas frías' invisibles (300 °C a 600 °C) que siguen ardiendo sin luz visible tras apagarse la llama brillante.\n"
                    "3. **BASS-II (PSI-25) — Combustión y Supresión de Sólidos:** Probó muestras reales de telas de trajes y acrílicos en conductos de ventilación de la ISS, demostrando que una brisa suave puede mantener el fuego propagándose.\n\n"
                    "> 📌 **Conclusión clave:** En microgravedad el fuego forma esferas azules sin corrientes ascendentes; sin ventilación forzada que renueve el oxígeno, la flama se ahoga con su propio dióxido de carbono."
                )
                summary_voice = "Los experimentos insignia de la NASA son BRE, CFI-G y BASS, donde se demostró que en microgravedad el fuego flota en esferas y se autoextingue sin ventilación forzada."

            resp = AssistantAskResponse(
                session_id=session_id,
                language=language,
                user_area=user_area,
                question=request.question,
                detected_conditions=conditions,
                active_filters={},
                sufficiency_status="SUFFICIENT",
                confidence="HIGH",
                overall_match_percentage=100,
                plain_language_answer=summary_text,
                voice_text=summary_voice,
                technical_view="Mini resumen pedagógico de las principales investigaciones de microgravedad de la NASA PSI (BRE, CFI-G, BASS).",
                outcome_tendency="summary_provided",
                matched_evidence_ids=[],
                ui_action=None,
                research_ideas=[],
                claims=[],
                evidence_used=[],
                document_citations=[],
                knowledge_gaps=[],
                weaknesses_and_strengthening=[],
                model_used="curie-dialogue-manager",
                applied_persona=session.get("applied_persona"),
                fallback_occurred=False,
                models_attempted=[]
            )
            session["last_response"] = resp
            session["history"].append({
                "sender": "bot",
                "text": resp.plain_language_answer,
                "voice_text": resp.voice_text,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "applied_persona": resp.applied_persona
            })
            return resp

    # Manejo B.3: Solicitud de profundizar en una sola investigación
    if intents.get("is_deepen_single_investigation"):
        last_resp: Optional[AssistantAskResponse] = session.get("last_response")
        if not (last_resp and last_resp.evidence_used):
            last_resp = session.get("last_search_response")

        primary_inv = "BRE"
        primary_psi_id = "PSI-20"
        if last_resp and last_resp.evidence_used:
            primary_inv = (
                last_resp.evidence_used[0].investigation or
                (last_resp.detected_conditions.investigation if last_resp.detected_conditions else None) or
                "BRE"
            )
            if last_resp.detected_conditions and last_resp.detected_conditions.investigation_psi_id:
                primary_psi_id = last_resp.detected_conditions.investigation_psi_id

        ped_info = get_investigation_pedagogical_info(investigation=primary_inv, psi_id=primary_psi_id)
        if not ped_info:
            ped_info = get_investigation_pedagogical_info(investigation="BRE") or {}

        inv_title = ped_info.get("title", f"{primary_inv} (NASA PSI)")
        inv_summary = ped_info.get("summary_es" if language == "es" else "summary_en", "")
        inv_voice = ped_info.get("voice_es" if language == "es" else "voice_en", "")
        inv_tech = ped_info.get("tech_es" if language == "es" else "tech_en", "")

        if language == "es":
            deepen_text = (
                f"### 🔬 Profundizando en la investigación: {inv_title}\n\n"
                f"{inv_summary}\n\n"
                f"#### 🛰️ ¿Por qué es crucial para la seguridad espacial?\n"
                f"* **El problema en microgravedad:** Sin corrientes ascendentes de convección natural, el calor y los gases no se disipan como en la Tierra. Si no hay ventilación, el fuego se sofoca lentamente; pero con corrientes artificiales de cabina, puede quemarse de forma invisible y continua.\n"
                f"* **Técnica del quemador poroso:** En lugar de arriesgarse quemando trozos sólidos de plástico en órbita, los científicos inyectaron gas a través de un quemador de cobre poroso para imitar con exactitud cómo se evaporan polímeros como el polietileno (PE) y polipropileno (PP).\n"
                f"* **Aplicación práctica:** Los resultados de esta investigación definieron los límites máximos permitidos de oxígeno (≤24%) y las velocidades de flujo para los sistemas de ventilación de los módulos de la ISS y el programa lunar Artemis.\n\n"
                f"> 💡 *Si deseas explorar otra investigación como BASS-II (sólidos reales), CFI-G (llamas frías) o SAFFIRE (incendios a gran escala), solo pídemelo.*"
            )
            deepen_voice = f"Profundizando en {primary_inv}: esta investigación de la NASA simuló cómo arden los plásticos en el espacio mediante quemadores de gas poroso, demostrando la autoextinción por falta de ventilación y fijando normas de seguridad para naves tripuladas."
        else:
            deepen_text = (
                f"### 🔬 Deep Dive: {inv_title}\n\n"
                f"{inv_summary}\n\n"
                f"#### 🛰️ Why is this critical for spacecraft fire safety?\n"
                f"* **Microgravity dynamic:** Without natural buoyancy convection, heat and combustion gases accumulate around the flame. Without airflow, flames self-extinguish; but artificial drafts can sustain steady burning.\n"
                f"* **Porous burner technique:** Instead of igniting real solid plastics inside the ISS, gas was injected through porous burners to emulate polymer degradation (such as polyethylene).\n"
                f"* **Operational impact:** Data directly informed flammability safety limits (oxygen index ≤24%) for Artemis lunar habitats and the ISS.\n\n"
                f"> 💡 *Feel free to ask for deep dives into BASS-II (solid fuels), CFI-G (cool flames), or SAFFIRE (large-scale fires).*"
            )
            deepen_voice = f"Diving into {primary_inv}: this NASA investigation emulated solid polymer fires in orbit using porous gas burners to establish spacecraft safety protocols."

        resp = AssistantAskResponse(
            session_id=session_id,
            language=language,
            user_area=user_area,
            question=request.question,
            detected_conditions=DetectedConditions(investigation=primary_inv),
            active_filters={"investigation": primary_inv},
            sufficiency_status="SUFFICIENT",
            confidence="HIGH",
            overall_match_percentage=100,
            plain_language_answer=deepen_text,
            voice_text=deepen_voice,
            technical_view=inv_tech or f"Profundización analítica en {primary_inv}.",
            outcome_tendency="investigation_deep_dive",
            matched_evidence_ids=last_resp.matched_evidence_ids if last_resp else [],
            ui_action=None,
            research_ideas=[],
            claims=last_resp.claims if last_resp else [],
            evidence_used=last_resp.evidence_used if last_resp else [],
            document_citations=last_resp.document_citations if last_resp else [],
            knowledge_gaps=[],
            weaknesses_and_strengthening=last_resp.weaknesses_and_strengthening if last_resp else [],
            model_used="curie-dialogue-manager",
            applied_persona=session.get("applied_persona"),
            fallback_occurred=False,
            models_attempted=[]
        )
        session["last_response"] = resp
        session["history"].append({
            "sender": "bot",
            "text": resp.plain_language_answer,
            "voice_text": resp.voice_text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "applied_persona": resp.applied_persona
        })
        return resp

    # Manejo C: Fragmento vago, ruido de micrófono o texto incompleto sin concepto físico
    if intents.get("is_fragment_or_noise") and not is_science:
        if language == "en":
            clarify_text = (
                "Sorry, I couldn't catch your full question. "
                "Could you please tell me which material, gravity condition, or NASA experiment you would like to explore?"
            )
            clarify_voice = "Sorry, I couldn't catch your full question. Which material or experiment would you like to explore?"
        else:
            clarify_text = (
                "Disculpa, no logré captar tu consulta con claridad. "
                "¿Podrías indicarme qué material, condición de gravedad o experimento de la NASA te gustaría analizar?"
            )
            clarify_voice = "Disculpa, no logré captar tu consulta con claridad. ¿Podrías indicarme qué material o condición deseas analizar?"

        resp = AssistantAskResponse(
            session_id=session_id,
            language=language,
            user_area=user_area,
            question=request.question,
            detected_conditions=conditions,
            active_filters={},
            sufficiency_status="INSUFFICIENT",
            confidence="MEDIUM",
            overall_match_percentage=0,
            plain_language_answer=clarify_text,
            voice_text=clarify_voice,
            technical_view="Fragmento textual insuficiente o ruido acústico detectado. Solicitando clarificación.",
            outcome_tendency="clarification_needed",
            matched_evidence_ids=[],
            ui_action=None,
            research_ideas=[],
            claims=[],
            evidence_used=[],
            document_citations=[],
            knowledge_gaps=["Consulta fragmentada o sin parámetros físicos."],
            weaknesses_and_strengthening=[],
            model_used="curie-dialogue-manager",
            applied_persona=session.get("applied_persona"),
            fallback_occurred=False,
            models_attempted=[]
        )
        session["last_response"] = resp
        session["history"].append({
            "sender": "bot",
            "text": resp.plain_language_answer,
            "voice_text": resp.voice_text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "applied_persona": resp.applied_persona
        })
        return resp

    # Manejo D: Consultas explícitas sobre incendios en la Tierra / 1 g
    is_earth_query = bool(conditions.gravity_level and ("1 g" in conditions.gravity_level.lower() or "tierra" in conditions.gravity_level.lower()))
    if is_earth_query:
        if language == "en":
            earth_msg = (
                "In NASA's official flight catalog (**Physical Science Informatics - PSI**), all flight experiments "
                "were conducted exclusively in **microgravity** (aboard the International Space Station or in drop towers) "
                "to isolate combustion physics by removing buoyant convection.\n\n"
                "Therefore, **there are no 1 g terrestrial fire tests** in this orbital repository. "
                "If you would like, we can explore how those materials (such as PMMA, ethylene, or cotton) behave in microgravity."
            )
            earth_voice = "In NASA's database all flight tests were conducted in microgravity to eliminate buoyancy, so there are no Earth 1 g fire tests here."
        else:
            earth_msg = (
                "En el catálogo oficial de la NASA (**Physical Science Informatics - PSI**), todos los experimentos de vuelo "
                "se realizaron exclusivamente en **microgravedad** (a bordo de la Estación Espacial Internacional o en torres de caída libre) "
                "con el objetivo de eliminar la flotabilidad térmica y estudiar la difusión pura.\n\n"
                "Por este motivo, **no disponemos de ensayos tabulares de incendios dentro de la Tierra (1 g)** en este repositorio espacial. "
                "Si deseas, podemos analizar cómo se comportan esos mismos materiales (como PMMA, algodón o etileno) en microgravedad."
            )
            earth_voice = "En el catálogo de la NASA todos los experimentos se realizaron en microgravedad para eliminar la flotabilidad, por lo que no disponemos de ensayos terrestres en este conjunto de datos."

        resp = AssistantAskResponse(
            session_id=session_id,
            language=language,
            user_area=user_area,
            question=request.question,
            detected_conditions=conditions,
            active_filters={},
            sufficiency_status="NO_DATA",
            confidence="HIGH",
            overall_match_percentage=0,
            plain_language_answer=earth_msg,
            voice_text=earth_voice,
            technical_view="Consulta de 1 g terrestre. Repositorio de NASA PSI exclusivo de microgravedad en órbita (Gr = 0).",
            outcome_tendency="insufficient_data",
            matched_evidence_ids=[],
            ui_action=None,
            research_ideas=[],
            claims=[],
            evidence_used=[],
            document_citations=[],
            knowledge_gaps=["No existen ensayos terrestres (1 g) en el repositorio de vuelos de NASA PSI."],
            weaknesses_and_strengthening=[],
            model_used="curie-dialogue-manager",
            applied_persona=session.get("applied_persona"),
            fallback_occurred=False,
            models_attempted=[]
        )
        session["last_response"] = resp
        session["history"].append({
            "sender": "bot",
            "text": resp.plain_language_answer,
            "voice_text": resp.voice_text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "applied_persona": resp.applied_persona
        })
        return resp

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
    elif intents.get("is_simulation_request") and evidences:
        primary_ev = evidences[0]
        ui_action = UIAction(
            action_type="SHOW_SIMULATION",
            title=f"Simulación 3D: {primary_ev.experiment_name}",
            description=f"Simulación en 4 gravedades para {primary_ev.key_variables.get('fuel', 'combustible espacial')}",
            applied_filters={"fuel": primary_ev.key_variables.get("fuel"), "experiment_id": primary_ev.evidence_id}
        )

    # 3. Síntesis científica con Gemini / fallback heurístico de Curie
    is_career_active = intents.get("is_career_link", False) or bool(
        user_area and any(w in request.question.lower() for w in [
            "aportar", "aporta", "aporte", "aportes", "útil", "util", "servir", "sirve",
            "mi campo", "mi carrera", "mi especialidad", "mi área", "mis estudios", "para mí", "para mi",
            "aplicación", "aplicacion", "relación", "relacion", "química", "quimica", "computación", "computacion"
        ])
    )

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
        session_id=session_id,
        is_career_link=is_career_active,
        history=session.get("history")
    )

    # Guardar en sesión
    session["applied_persona"] = response.applied_persona
    session["last_response"] = response
    if response.evidence_used:
        session["last_search_response"] = response
    session["history"].append({
        "sender": "bot",
        "text": response.plain_language_answer,
        "voice_text": response.voice_text,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "matched_count": len(evidences),
        "applied_persona": response.applied_persona
    })

    return response
