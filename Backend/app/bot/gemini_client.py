import json
import logging
from typing import Optional, Any

from app.core.config import settings
from app.schemas.assistant import (
    DetectedConditions,
    EvidenceSummaryItem,
    Claim,
    DocumentCitation,
    UIAction,
    ResearchIdea,
    AssistantAskResponse
)
from app.bot.rag_persona_engine import (
    resolve_persona_from_area,
    get_persona_system_prompt,
    get_persona_adaptive_text,
    UserPersona
)

logger = logging.getLogger(__name__)


def generate_research_ideas_for_area(
    user_area: Optional[str],
    evidences: list[EvidenceSummaryItem],
    conditions: DetectedConditions,
    language: str = "es"
) -> list[ResearchIdea]:
    """Genera propuestas de investigación y puentes interdisciplinarios según la carrera/área del usuario."""
    if not user_area:
        return []

    area_lower = user_area.lower()
    ideas: list[ResearchIdea] = []

    # 1. Ingeniería en Computación / Sistemas / IA / Software
    if any(k in area_lower for k in ["computacion", "computación", "sistemas", "informatica", "informática", "software", "ai", "artificial"]):
        if language == "es":
            ideas.append(
                ResearchIdea(
                    title="Modelado Predictivo de Extinción de Llama con Redes Neuronales Informadas por la Física (PINNs)",
                    target_area=user_area,
                    problem_statement="Predecir el momento exacto de autoextinción por asfixia radiativa sin resolver costosas simulaciones Navier-Stokes en tiempo real dentro de una nave espacial.",
                    methodology="Entrenar una arquitectura PINN utilizando los datos de temperatura de quemador y concentración de O2 del experimento ACME BRE (PSI-20) e incorporando las ecuaciones de difusión molecular como función de pérdida.",
                    nasa_connection="Utiliza directamente las series temporales de 43 ensayos de BRE y datos de BASS-II para validar la precisión del modelo subrogado."
                )
            )
            ideas.append(
                ResearchIdea(
                    title="Sistema de Visión por Computadora para Detección de Capas Esféricas de Hollín en Baja Luminosidad",
                    target_area=user_area,
                    problem_statement="Las llamas en microgravedad son casi invisibles (azules tenues o esferas oscuras de hollín) y engañan a los detectores ópticos convencionales de humo basados en flotabilidad.",
                    methodology="Algoritmo de segmentación semántica (YOLO / Mask R-CNN optimizado para Edge-AI) que procese video en el CIR de la ISS para clasificar en tiempo real si una llama se encuentra estable, inestable o en proceso de extinción.",
                    nasa_connection="Aplica sobre las secuencias de imagen y cámaras de alta velocidad de los experimentos BASS-II y CFI-G de la NASA."
                )
            )
        else:
            ideas.append(
                ResearchIdea(
                    title="Physics-Informed Neural Networks (PINNs) for Microgravity Flame Extinction Prediction",
                    target_area=user_area,
                    problem_statement="Predict radiative flame extinction in real-time inside spacecraft habitats without heavy CFD compute.",
                    methodology="Train a PINN surrogate model on ACME BRE burner temperature and oxygen data with conservation equations in loss.",
                    nasa_connection="Trained and validated on NASA PSI-20 BRE and BASS-II flight trials."
                )
            )

    # 2. Química / Ingeniería Química
    elif any(k in area_lower for k in ["quimica", "química", "chemistry", "quimico", "químico"]):
        if language == "es":
            ideas.append(
                ResearchIdea(
                    title="Cinética de Oxidación a Baja Temperatura y Llamas Frías en Hidrocarburos Gaseosos",
                    target_area=user_area,
                    problem_statement="Comprender por qué las llamas continúan ardiendo a temperaturas de 600 K - 800 K sin quimioluminiscencia visible en microgravedad, representando un riesgo invisible de reignición.",
                    methodology="Simulación cinética en Cantera con mecanismos detallados (USC Mech / San Diego) analizando la isomerización de radicales peroxi (RO2 -> QOOH) bajo condiciones de transporte puramente difusivo.",
                    nasa_connection="Se fundamenta en los datos de llamas frías obtenidos en el experimento ACME CFI-G (PSI-159) en la Estación Espacial Internacional."
                )
            )
            ideas.append(
                ResearchIdea(
                    title="Evaluación de Nuevos Supresores Químicos de Flama No Halogenados para Atmósferas Enriquecidas",
                    target_area=user_area,
                    problem_statement="En hábitats lunares con 34% de oxígeno y baja presión (8.2 psia), el CO2 convencional es ineficiente y tóxico para la tripulación.",
                    methodology="Modelado cinético de captura de radicales libres H y OH mediante compuestos organofosforados o nieblas microfinas inertizadas con nitrógeno.",
                    nasa_connection="Permite superar la limitación observada en BASS y BRE donde las concentraciones de O2 elevadas sostienen llamas incluso con ventilación apagada."
                )
            )

    # 3. Ciencia de Materiales / Ingeniería de Materiales
    elif any(k in area_lower for k in ["material", "materiales", "polimero", "polímero", "polymer"]):
        if language == "es":
            ideas.append(
                ResearchIdea(
                    title="Cinética de Pirólisis y Degradación Térmica de PMMA en Régimen de Transporte Difusivo Puro",
                    target_area=user_area,
                    problem_statement="Los ensayos de inflamabilidad en Tierra (NASA STD-6001 Test 1) no reproducen la acumulación de calor radiativo que ocurre en microgravedad sobre la superficie del polímero.",
                    methodology="Acoplar calorimetría de cono (Cone Calorimeter) con las curvas de flujo de calor del Burning Rate Emulator (BRE) para crear un mapa de inflamabilidad intrínseco independiente de la gravedad.",
                    nasa_connection="Resuelve directamente la brecha metodológica descrita en el reporte final de BRE (PSI-20) y los ensayos BASS-II."
                )
            )

    # 4. Estudiantes (General / Colegios / Grados iniciales)
    elif any(k in area_lower for k in ["estudiante", "colegio", "secundaria", "bachillerato", "preparatoria"]):
        if language == "es":
            ideas.append(
                ResearchIdea(
                    title="Simulador Educativo Interactivo del Comportamiento de una Vela en Microgravedad vs Tierra",
                    target_area=user_area,
                    problem_statement="Divulgar por qué las llamas en el espacio son esféricas y azules en lugar de alargadas y amarillas debido a la ausencia de corrientes de convección ascendente.",
                    methodology="Desarrollo de una maqueta virtual interactiva usando Python o Scratch que permita a los estudiantes cambiar la gravedad y ver cómo cambia la forma de la llama.",
                    nasa_connection="Basado en los principios de combustión por difusión observados en los experimentos BRE y BASS de la NASA."
                )
            )

    return ideas


def extract_experiment_weaknesses(evidences: list[EvidenceSummaryItem], language: str = "es") -> list[str]:
    """Genera un análisis honesto de las debilidades de los experimentos analizados y cómo fortalecerlos."""
    weaknesses = []
    invs = {e.investigation for e in evidences if e.investigation}

    if "BRE" in invs or any("BRE" in e.experiment_name for e in evidences):
        if language == "es":
            weaknesses.append(
                "Debilidad de ACME BRE (PSI-20): Emula materiales sólidos (como PMMA o Nylon) inyectando gases (etileno o metano) a través de un quemador de cobre poroso. No reproduce la regresión física del sólido ni la formación de carbonizado (char). Cómo fortalecerlo: Cruzar sus datos de flujo térmico con pruebas de combustión de muestras sólidas reales en BASS-II."
            )
        else:
            weaknesses.append(
                "Weakness in ACME BRE (PSI-20): Emulates solid fuels by burning gaseous fuels through porous burners. It lacks actual surface regression and charring. How to strengthen: Cross-reference heat flux with real solid burns from BASS-II."
            )

    if "BASS-II" in invs or "BASS" in invs or any("BASS" in e.experiment_name for e in evidences):
        if language == "es":
            weaknesses.append(
                "Debilidad de BASS / BASS-II (PSI-25/26): Las muestras eran pequeñas tiras planas (de 1 a 2 cm de ancho), por lo que los efectos de borde del soporte disipan calor y pueden acelerar la extinción prematura. Cómo fortalecerlo: Ensayos a mayor escala como el proyecto Saffire para estudiar la propagación en materiales dimensionalmente continuos."
            )
        else:
            weaknesses.append(
                "Weakness in BASS / BASS-II: Fuel strips were narrow (1-2 cm wide), leading to boundary heat losses. How to strengthen: Scale tests to continuous geometry as performed in NASA Saffire."
            )

    if not weaknesses:
        if language == "es":
            weaknesses.append(
                "Limitación general: Todos los ensayos fueron en microgravedad (caída libre orbital en ISS, g ≈ 0) o en Tierra (1 g). No existen datos empíricos intermedios para gravedad lunar (1/6 g) o marciana (0.38 g). Cómo fortalecerlo: Vuelos parabólicos con aceleración calibrada o centrífugas espaciales."
            )
        else:
            weaknesses.append(
                "General limitation: Tests were performed in microgravity (ISS, g ≈ 0) or Earth (1 g). Zero partial-gravity data exists for Moon (1/6 g) or Mars (0.38 g). How to strengthen: Calibrated parabolic flights and centrifuge racks."
            )

    return weaknesses


def generate_heuristic_response(
    question: str,
    conditions: DetectedConditions,
    evidences: list[EvidenceSummaryItem],
    sufficiency: str,
    confidence: str,
    knowledge_gaps: list[str],
    overall_match_percentage: int = 100,
    document_citations: Optional[list[DocumentCitation]] = None,
    ui_action: Optional[UIAction] = None,
    user_area: Optional[str] = None,
    user_role: Optional[str] = None,
    language: str = "es",
    session_id: Optional[str] = None,
    is_career_link: bool = False,
    model_name: str = "fireguard-curie-heuristic-engine (offline/fallback)"
) -> AssistantAskResponse:
    """
    Generador heurístico determinista de respaldo interactivo para Curie.
    Responde de forma natural y directa en conversación continua (sin repetir saludos como 'Hola, soy Curie').
    Solo conecta con la carrera/docencia o aporta ideas de investigación si el usuario lo solicita explícitamente.
    """
    persona = resolve_persona_from_area(user_area=user_area, user_role=user_role, question_text=question)
    claims: list[Claim] = []
    citations_list = document_citations or []
    research_ideas = generate_research_ideas_for_area(user_area, evidences, conditions, language) if is_career_link else []
    weaknesses = extract_experiment_weaknesses(evidences, language)

    # 1. Caso sin información / datos insuficientes
    if sufficiency == "NO_DATA" or not evidences:
        if citations_list:
            top_c = citations_list[0]
            if language == "es":
                plain = (
                    f"No encontré ensayos tabulares cuantitativos para esas condiciones exactas en el catálogo de la NASA, "
                    f"pero recuperé información del documento oficial '{top_c.document_name}' (Página {top_c.page_number}): "
                    f"\"{top_c.snippet[:180]}...\". "
                    f"Por honestidad científica, no puedo darte una conclusión definitiva sin datos directos. ¿Deseas explorar otro material o parámetro?"
                )
                voice = (
                    f"No poseo ensayos directos para esas condiciones exactas, pero encontré menciones en el reporte "
                    f"{top_c.document_name}. Prefiero ser honesta: no tenemos datos suficientes para asegurar el comportamiento de la flama."
                )
            else:
                plain = (
                    f"I found no quantitative tabular tests for those exact conditions in NASA's database, "
                    f"but I retrieved notes from official report '{top_c.document_name}' (Page {top_c.page_number}): "
                    f"\"{top_c.snippet[:180]}...\". With scientific honesty, I cannot speculate without direct evidence."
                )
                voice = "I do not have enough experimental data in our NASA database to give you a definitive answer."
            tech = f"Recuperación basada en documentación científica ({top_c.document_name}, pág {top_c.page_number}). Vacío de datos tabulares."
            outcome = "insufficient_data"
        else:
            if language == "es":
                plain = (
                    "Revisé todo nuestro catálogo de experimentos de combustión de la NASA y "
                    "no poseo la información necesaria para responder con certeza sobre esas condiciones específicas. "
                    "En el espacio la seguridad depende de datos reales comprobables; como no hay registros de ensayos con esos parámetros, "
                    "mi deber científico es decirte con total honestidad que no hay datos disponibles."
                )
                voice = (
                    "No poseo la información necesaria en el catálogo de la NASA para responder tu duda sobre esas condiciones. "
                    "Por seguridad y rigor científico, no debemos especular sin evidencia directa."
                )
            else:
                plain = (
                    "After searching NASA's combustion database, I do not have the required data "
                    "to answer your question for those conditions. Scientifically, I must honestly state that no test data exists."
                )
                voice = "I do not have enough data in our NASA database to answer your question."
            tech = "Búsqueda finalizada por honestidad epistémica. Vacío experimental en el catálogo de NASA."
            outcome = "insufficient_data"

        # Inyección adaptativa de perfil solo si el usuario pidió conectar a su carrera/estudios
        if is_career_link:
            fuel_name = conditions.fuel or "el material evaluado"
            grav_name = conditions.gravity_level or "microgravedad"
            tendency_text = "se carece de datos directos tabulares para certificar la estabilidad"
            adaptive = get_persona_adaptive_text(
                persona=persona,
                fuel_name=fuel_name,
                grav_name=grav_name,
                tendency_text=tendency_text,
                overall_match_percentage=overall_match_percentage,
                language=language
            )
            plain += adaptive["pedagogical_intro"]
            voice += adaptive["voice_summary"]
            tech += f" [{adaptive['technical_focus']}]"

        claims.append(
            Claim(
                statement="No existen ensayos científicos registrados en el catálogo para esta combinación de parámetros.",
                epistemic_status="UNKNOWN",
                evidence_citations=[]
            )
        )

    # 2. Caso con evidencia recuperada
    else:
        outcomes_list = [
            str(e.key_variables.get("outcome")).lower()
            for e in evidences
            if e.key_variables.get("outcome")
        ]
        exp_names = [e.experiment_name for e in evidences]
        exp_citations = ", ".join(exp_names[:3])

        if outcomes_list.count("sustained") > len(outcomes_list) / 2:
            outcome = "sustained"
            tendency_text = "la llama tiende a sostenerse de forma estable"
        elif outcomes_list.count("extinguished") > len(outcomes_list) / 2:
            outcome = "extinguished"
            tendency_text = "la llama tiende a extinguirse por asfixia radiativa y falta de renovación de oxidante"
        elif outcomes_list.count("unstable") > 0:
            outcome = "unstable"
            tendency_text = "la llama muestra un comportamiento inestable y oscilatorio"
        else:
            outcome = "unstable"
            tendency_text = "muestra una combustión difusiva lenta con riesgo de acumulación de gases calientes"

        fuel_name = conditions.fuel or (evidences[0].key_variables.get("fuel") or "el material evaluado")
        grav_name = conditions.gravity_level or (evidences[0].key_variables.get("gravity_level") or "microgravedad")
        o2_desc = f"{conditions.oxygen_percentage}% O2" if conditions.oxygen_percentage else (conditions.oxygen_level or "oxígeno evaluado")

        if conditions.investigation:
            inv_code = conditions.investigation_psi_id or conditions.investigation
            inv_name = conditions.investigation
            if language == "es":
                plain = (
                    f"La investigación **{inv_code}** de la NASA corresponde al proyecto oficial **{inv_name}** "
                    f"en el repositorio Physical Science Informatics (PSI). En nuestro catálogo disponemos de {len(evidences)} ensayos "
                    f"y mediciones cuantitativas ({exp_citations}). Estos experimentos evaluaron el comportamiento de la llama en microgravedad "
                    f"utilizando combustibles como {fuel_name}. Los datos demuestran que {tendency_text}."
                )
                voice = (
                    f"La investigación {inv_code} de la NASA corresponde al proyecto oficial {inv_name}. "
                    f"Disponemos de {len(evidences)} ensayos analizados en microgravedad con {fuel_name}. Los resultados demuestran que {tendency_text}."
                )
            else:
                plain = (
                    f"NASA investigation **{inv_code}** corresponds to the official **{inv_name}** project "
                    f"in the Physical Science Informatics (PSI) repository. We have {len(evidences)} quantitative trials in our database ({exp_citations}). "
                    f"These experiments evaluated microgravity flame behavior with fuels such as {fuel_name}. Results show that {tendency_text}."
                )
                voice = (
                    f"NASA investigation {inv_code} corresponds to the official {inv_name} project. "
                    f"We have {len(evidences)} experiments showing that {tendency_text}."
                )
        elif language == "es":
            plain = (
                f"Encontré {len(evidences)} experimento(s) en nuestro catálogo de la NASA que coinciden en un "
                f"{overall_match_percentage}% con las condiciones de tu ambiente ({exp_citations}). "
                f"En estos ensayos con {fuel_name} bajo {grav_name} y {o2_desc}, se comprobó que {tendency_text}. "
                f"Al no existir convección natural por gravedad, el oxígeno se transporta únicamente por difusión molecular lenta, "
                f"haciendo que el dióxido de carbono y el hollín envuelvan la zona activa."
            )
            voice = (
                f"Encontré {len(evidences)} experimentos en el catálogo de la NASA con un {overall_match_percentage} por ciento "
                f"de coincidencia. Con {fuel_name} en {grav_name}, {tendency_text}. "
                f"La falta de flotabilidad hace que la llama dependa exclusivamente de difusión lenta."
            )
        else:
            plain = (
                f"I found {len(evidences)} NASA experiment(s) with an overall {overall_match_percentage}% match "
                f"to your target environment ({exp_citations}). For {fuel_name} in {grav_name} at {o2_desc}, results demonstrate that {tendency_text}. "
                f"Without buoyant flow, heat and mass transfer rely entirely on molecular diffusion."
            )
            voice = (
                f"I matched {len(evidences)} NASA experiments with {overall_match_percentage} percent relevance. "
                f"Under these conditions, {tendency_text} due to diffusion dominance."
            )

        if citations_list:
            top_c = citations_list[0]
            plain += (
                f" Además, en el reporte oficial '{top_c.document_name}' (Página {top_c.page_number}) se destaca: "
                f"\"{top_c.snippet[:160]}...\"."
            )

        tech = (
            f"Análisis termofísico comparativo (coincidencia global: {overall_match_percentage}%). "
            f"Régimen difusivo caracterizado por número de Grashof Gr << 1 y Péclet Pe dependiente de la ventilación forzada. "
            f"En ausencia de convección natural, el enfriamiento radiativo por esferas de hollín domina sobre la disipación convectiva."
        )

        # Inyección adaptativa según el perfil/persona resuelto (docencia, estudiantil, carrera, investigación, etc.)
        # SOLO si el usuario solicitó explícitamente vincular su carrera o disciplina
        if is_career_link:
            adaptive = get_persona_adaptive_text(
                persona=persona,
                fuel_name=fuel_name,
                grav_name=grav_name,
                tendency_text=tendency_text,
                overall_match_percentage=overall_match_percentage,
                language=language
            )
            plain += adaptive["pedagogical_intro"]
            voice += adaptive["voice_summary"]
            tech += f" [{adaptive['technical_focus']}]"

            # Si el usuario preguntó por su carrera o ideas de investigación
            if research_ideas:
                idea_top = research_ideas[0]
                plain += (
                    f"\n\nRespecto a tu campo ({idea_top.target_area}), una aplicación directa muy prometedora es: "
                    f"**{idea_top.title}**. {idea_top.problem_statement} "
                    f"Enfoque sugerido: {idea_top.methodology} (apoyado en datos de {idea_top.nasa_connection})."
                )
                voice += f" Para tu área en {idea_top.target_area}, puedes investigar {idea_top.title}."

        for ev in evidences[:3]:
            obs_out = ev.key_variables.get("outcome") or "ensayo registrado"
            obs_o2 = ev.key_variables.get("oxygen_percentage")
            o2_txt = f" a {obs_o2}% O2" if obs_o2 else ""
            claims.append(
                Claim(
                    statement=f"En el ensayo {ev.experiment_name}{o2_txt} (coincidencia: {ev.match_percentage}%), se observó estado '{obs_out}'.",
                    epistemic_status="OBSERVED",
                    evidence_citations=[ev.experiment_name]
                )
            )

        claims.append(
            Claim(
                statement=f"Se predice una tendencia de llama '{outcome}' bajo estas condiciones.",
                epistemic_status="PREDICTED",
                evidence_citations=exp_names[:3]
            )
        )

    matched_ids = [e.evidence_id for e in evidences]
    active_filters = {
        "fuel": conditions.fuel,
        "oxygen_percentage": conditions.oxygen_percentage,
        "pressure_kpa": conditions.pressure_kpa,
        "flow_velocity": conditions.flow_velocity,
        "gravity_level": conditions.gravity_level,
        "safety_pillar": conditions.safety_pillar
    }
    # Limpiar nulos de active_filters
    active_filters = {k: v for k, v in active_filters.items() if v is not None}

    return AssistantAskResponse(
        session_id=session_id,
        language=language,
        user_area=user_area,
        question=question,
        detected_conditions=conditions,
        active_filters=active_filters,
        sufficiency_status=sufficiency,
        confidence=confidence,
        overall_match_percentage=overall_match_percentage,
        plain_language_answer=plain,
        voice_text=voice,
        technical_view=tech,
        outcome_tendency=outcome,
        matched_evidence_ids=matched_ids,
        ui_action=ui_action,
        research_ideas=research_ideas,
        claims=claims,
        evidence_used=evidences,
        document_citations=citations_list,
        knowledge_gaps=knowledge_gaps,
        weaknesses_and_strengthening=weaknesses,
        model_used=model_name,
        applied_persona=persona.value,
        fallback_occurred=False,
        models_attempted=[model_name]
    )


def synthesize_with_gemini_fallback(
    question: str,
    conditions: DetectedConditions,
    evidences: list[EvidenceSummaryItem],
    document_citations: Optional[list[DocumentCitation]] = None,
    sufficiency: str = "SUFFICIENT",
    confidence: str = "MEDIUM",
    knowledge_gaps: Optional[list[str]] = None,
    overall_match_percentage: int = 100,
    ui_action: Optional[UIAction] = None,
    user_area: Optional[str] = None,
    user_role: Optional[str] = None,
    language: str = "es",
    session_id: Optional[str] = None,
    is_career_link: bool = False
) -> AssistantAskResponse:
    """
    Genera la respuesta del Asistente RAG utilizando Gemini con fallback multinivel,
    manteniendo la personalidad de Curie, adaptando al perfil y área del usuario (rag_persona_engine),
    citando páginas exactas de reportes y emitiendo acciones reactivas para la UI.
    """
    persona = resolve_persona_from_area(user_area=user_area, user_role=user_role, question_text=question)
    persona_instructions = get_persona_system_prompt(persona, language)

    gaps = knowledge_gaps or []
    citations = document_citations or []
    api_key = settings.GEMINI_API_KEY
    keys_list = [api_key] if api_key else []
    if settings.GEMINI_API_KEYS:
        for k in settings.GEMINI_API_KEYS:
            if k and k not in keys_list:
                keys_list.append(k)

    if not keys_list:
        logger.info("No se encontró GEMINI_API_KEY en la configuración. Utilizando motor heurístico de Curie.")
        return generate_heuristic_response(
            question=question,
            conditions=conditions,
            evidences=evidences,
            sufficiency=sufficiency,
            confidence=confidence,
            knowledge_gaps=gaps,
            overall_match_percentage=overall_match_percentage,
            document_citations=citations,
            ui_action=ui_action,
            user_area=user_area,
            user_role=user_role,
            language=language,
            session_id=session_id,
            is_career_link=is_career_link,
            model_name="fireguard-curie-heuristic-engine (sin API key)"
        )

    try:
        from google import genai
        from google.genai import types
    except ImportError:
        logger.warning("SDK google-genai no disponible en tiempo de ejecución. Usando motor heurístico de Curie.")
        return generate_heuristic_response(
            question=question,
            conditions=conditions,
            evidences=evidences,
            sufficiency=sufficiency,
            confidence=confidence,
            knowledge_gaps=gaps,
            overall_match_percentage=overall_match_percentage,
            document_citations=citations,
            ui_action=ui_action,
            user_area=user_area,
            user_role=user_role,
            language=language,
            session_id=session_id,
            is_career_link=is_career_link,
            model_name="fireguard-curie-heuristic-engine (SDK no instalado)"
        )

    models_to_try = list(settings.GEMINI_MODELS)
    models_attempted: list[str] = []
    last_error: Optional[Exception] = None

    evidence_context = [
        {
            "id": ev.evidence_id,
            "experiment": ev.experiment_name,
            "investigation": ev.investigation,
            "match_percentage": ev.match_percentage,
            "fuel": ev.key_variables.get("fuel"),
            "oxygen_pct": ev.key_variables.get("oxygen_percentage"),
            "pressure_kpa": ev.key_variables.get("pressure_kpa"),
            "flow_velocity": ev.key_variables.get("flow_velocity_cms"),
            "gravity": ev.key_variables.get("gravity_level"),
            "outcome": ev.key_variables.get("outcome"),
            "raw_data": ev.raw_data
        }
        for ev in evidences
    ]

    citations_context = [
        {
            "document": c.document_name,
            "page": c.page_number,
            "experiment": c.experiment_name or "N/A",
            "snippet": c.snippet
        }
        for c in citations
    ]

    lang_instruction = "Responde en ESPAÑOL." if language == "es" else "Respond in ENGLISH."

    system_prompt = f"""
Eres Curie, la asistente científica con inteligencia artificial de FIREGUARD AI (NASA Space Apps Challenge 2026 - Flame in Freefall).
{lang_instruction}

DIRECTRICES DE CONVERSACIÓN NATURAL Y PERSONALIZACIÓN:
1. TONO FLUIDO Y NATURAL: NO inicies tus respuestas saludando ("Hola, soy Curie...", "¡Hola! Soy Curie...") ni te presentes en cada turno. La conversación ya está en marcha. Responde de forma directa, empática, fluida y conversacional.
2. CONEXIÓN CON EL ÁREA DEL USUARIO ({persona.value}):
   - El usuario tiene registrado el perfil/área: '{user_area or persona.value}'.
   - REGLA CRÍTICA: Responde a preguntas técnicas o generales con normalidad y rigor. SOLO relaciona la respuesta con su campo, carrera, docencia o ideas de investigación si el usuario lo solicita explícitamente en su mensaje (ejemplos: "¿cómo conecto esto a mi carrera?", "¿cómo lo explico en clase?", "¿qué ideas de investigación sugieres?").
   - Si no lo pide, NO fuerces analogías de su profesión ni generes secciones de carrera innecesarias.
3. HONESTIDAD EPISTÉMICA ABSOLUTA: Si no hay información o experimentos suficientes en la base de datos para responder a la duda del usuario, debes decir explícitamente que no se cuenta con datos experimentales directos para certificar ese comportamiento. NUNCA inventes experimentos ni datos que no estén en el contexto.
4. Identifica las debilidades de los experimentos analizados y vacíos (e.g. falta de datos en Luna 1/6 g).
5. Si citas reportes o papers, CITA SIEMPRE el nombre exacto del documento y la página/slide.
6. Genera 'voice_text': una versión sintetizada, natural y concisa, optimizada para locución por voz (sin markdown complejo, tablas ni saludos repetitivos).
7. Devuelve ÚNICAMENTE un objeto JSON válido con el esquema indicado.
"""

    user_prompt = f"""
Consulta del usuario: "{question}"
Idioma: {language}
Área del usuario: {user_area or 'No especificada'}
¿El usuario solicitó explícitamente conexión con su carrera o ideas de investigación?: {'SÍ' if is_career_link else 'NO'}

Condiciones detectadas:
- Investigación NASA solicitada: {conditions.investigation or 'Cualquiera'} ({conditions.investigation_psi_id or 'N/A'})
- Combustible: {conditions.fuel or 'No especificado'}
- Oxígeno: {conditions.oxygen_percentage or conditions.oxygen_level or 'No especificado'}
- Gravedad: {conditions.gravity_level or 'No especificado'}
- Flujo: {conditions.flow_velocity or conditions.flow_level or 'No especificado'}
- Presión: {conditions.pressure_kpa or 'No especificado'}
- Pilar: {conditions.safety_pillar or 'No especificado'}

Porcentaje de coincidencia global calculado: {overall_match_percentage}%
Suficiencia preliminar: {sufficiency} (Confianza: {confidence})

Experimentos análogos de la NASA recuperados:
{json.dumps(evidence_context, indent=2, ensure_ascii=False)}

Documentos técnicos y reportes vinculados (con número de página):
{json.dumps(citations_context, indent=2, ensure_ascii=False)}

Devuelve ÚNICAMENTE un JSON con este esquema exacto:
{{
  "plain_language_answer": "Respuesta directa, natural y conversacional (SIN repetir saludos como 'Hola, soy Curie'), indicando cuántos experimentos coinciden y en qué porcentaje ({overall_match_percentage}%), citando páginas de reportes si aplican",
  "voice_text": "Texto natural y conciso optimizado para voz / TTS (sin markdown complejo ni tablas, sin presentaciones repetitivas)",
  "technical_view": "Explicación física y termodinámica rigurosa para ingenieros",
  "outcome_tendency": "sustained | unstable | extinguished | insufficient_data",
  "claims": [
    {{
      "statement": "Afirmación concreta",
      "epistemic_status": "OBSERVED | INFERRED | PREDICTED | UNKNOWN",
      "evidence_citations": ["Nombre de los experimentos que la respaldan"]
    }}
  ],
  "knowledge_gaps": ["Vacíos de conocimiento o advertencias de extrapolación (e.g. Luna 1/6 g)"],
  "weaknesses_and_strengthening": ["Debilidades de los experimentos analizados y sugerencias para fortalecer futuras pruebas"],
  "research_ideas": [
    {{
      "title": "Título de propuesta de investigación para el área del usuario (dejar vacío si no fue solicitada conexión de carrera)",
      "target_area": "{user_area or 'General'}",
      "problem_statement": "Desafío a resolver",
      "methodology": "Enfoque metodológico sugerido",
      "nasa_connection": "Experimento de NASA con el que se conecta"
    }}
  ]
}}
"""

    for current_key in keys_list:
        client = genai.Client(api_key=current_key)
        for model_name in models_to_try:
            models_attempted.append(model_name)
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=user_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt,
                        response_mime_type="application/json",
                        temperature=0.2,
                        max_output_tokens=2048
                    )
                )

                if response and response.text:
                    raw_json = response.text.strip()
                    if raw_json.startswith("```json"):
                        raw_json = raw_json[7:]
                    if raw_json.startswith("```"):
                        raw_json = raw_json[3:]
                    if raw_json.endswith("```"):
                        raw_json = raw_json[:-3]
                    raw_json = raw_json.strip()

                    parsed = json.loads(raw_json)

                    claims = [
                        Claim(
                            statement=c.get("statement", ""),
                            epistemic_status=c.get("epistemic_status", "INFERRED"),
                            evidence_citations=c.get("evidence_citations", [])
                        )
                        for c in parsed.get("claims", [])
                    ]

                    weaknesses = parsed.get("weaknesses_and_strengthening", [])
                    if not weaknesses:
                        weaknesses = extract_experiment_weaknesses(evidences, language)

                    ideas = [
                        ResearchIdea(
                            title=i.get("title", ""),
                            target_area=i.get("target_area", user_area or "General"),
                            problem_statement=i.get("problem_statement", ""),
                            methodology=i.get("methodology", ""),
                            nasa_connection=i.get("nasa_connection", "")
                        )
                        for i in parsed.get("research_ideas", [])
                    ]
                    if not ideas and user_area:
                        ideas = generate_research_ideas_for_area(user_area, evidences, conditions, language)

                    matched_ids = [e.evidence_id for e in evidences]
                    active_filters = {
                        "fuel": conditions.fuel,
                        "oxygen_percentage": conditions.oxygen_percentage,
                        "pressure_kpa": conditions.pressure_kpa,
                        "flow_velocity": conditions.flow_velocity,
                        "gravity_level": conditions.gravity_level,
                        "safety_pillar": conditions.safety_pillar
                    }
                    active_filters = {k: v for k, v in active_filters.items() if v is not None}

                    return AssistantAskResponse(
                        session_id=session_id,
                        language=language,
                        user_area=user_area,
                        question=question,
                        detected_conditions=conditions,
                        active_filters=active_filters,
                        sufficiency_status=sufficiency,
                        confidence=confidence,
                        overall_match_percentage=overall_match_percentage,
                        plain_language_answer=parsed.get("plain_language_answer", ""),
                        voice_text=parsed.get("voice_text", parsed.get("plain_language_answer", "")),
                        technical_view=parsed.get("technical_view", ""),
                        outcome_tendency=parsed.get("outcome_tendency", "insufficient_data"),
                        matched_evidence_ids=matched_ids,
                        ui_action=ui_action,
                        research_ideas=ideas,
                        claims=claims,
                        evidence_used=evidences,
                        document_citations=citations,
                        knowledge_gaps=parsed.get("knowledge_gaps", gaps),
                        weaknesses_and_strengthening=weaknesses,
                        model_used=model_name,
                        applied_persona=persona.value,
                        fallback_occurred=(len(models_attempted) > 1),
                        models_attempted=models_attempted
                    )

            except Exception as e:
                logger.warning(f"Error generando con Gemini ({model_name}): {e}. Conmutando al siguiente modelo.")
                last_error = e
                continue

    logger.error(f"Se agotaron todos los modelos y claves de Gemini. Error: {last_error}. Conmutando a heurístico de Curie.")
    resp = generate_heuristic_response(
        question=question,
        conditions=conditions,
        evidences=evidences,
        sufficiency=sufficiency,
        confidence=confidence,
        knowledge_gaps=gaps,
        overall_match_percentage=overall_match_percentage,
        document_citations=citations,
        ui_action=ui_action,
        user_area=user_area,
        user_role=user_role,
        language=language,
        session_id=session_id,
        is_career_link=is_career_link,
        model_name="fireguard-curie-heuristic-engine (fallback por cuota agotada)"
    )
    resp.fallback_occurred = True
    resp.models_attempted = models_attempted
    resp.applied_persona = persona.value
    return resp
