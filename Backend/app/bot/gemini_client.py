import json
import logging
from typing import Optional, Any

from app.core.config import settings
from app.schemas.assistant import (
    DetectedConditions,
    EvidenceSummaryItem,
    Claim,
    DocumentCitation,
    AssistantAskResponse
)

logger = logging.getLogger(__name__)


def generate_heuristic_response(
    question: str,
    conditions: DetectedConditions,
    evidences: list[EvidenceSummaryItem],
    sufficiency: str,
    confidence: str,
    knowledge_gaps: list[str],
    overall_match_percentage: int = 100,
    document_citations: Optional[list[DocumentCitation]] = None,
    model_name: str = "fireguard-heuristic-engine (offline/fallback)"
) -> AssistantAskResponse:
    """
    Generador heurístico determinista de respaldo interactivo.
    Garantiza que el sistema responda con tono conversacional, empático y riguroso
    indicando el porcentaje de coincidencia con la consulta del usuario y citas de página de reportes.
    """
    claims: list[Claim] = []
    citations_list = document_citations or []

    if sufficiency == "NO_DATA" or not evidences:
        if citations_list:
            top_c = citations_list[0]
            plain = (
                f"No encontré filas tabulares exactas, pero recuperé información del reporte "
                f"'{top_c.document_name}' (Página {top_c.page_number}): \"{top_c.snippet[:180]}...\". "
                f"¿Deseas que analicemos más a fondo este experimento?"
            )
            tech = (
                f"Recuperación basada en documentos de investigación. "
                f"Reporte de referencia: {top_c.document_name}, página {top_c.page_number}."
            )
            outcome = "insufficient_data"
        else:
            plain = (
                f"No encontré experimentos en el catálogo que coincidan con las condiciones que me describes "
                f"(Combustible: {conditions.fuel or 'no especificado'}, Oxígeno: {conditions.oxygen_level or 'no especificado'}). "
                f"Por honestidad científica no puedo especular sin evidencia observable directa; ¿te gustaría probar con otro material o rango?"
            )
            tech = (
                f"Análisis descriptivo detenido por honestidad epistémica. Vacío de datos en el catálogo. "
                f"Condiciones detectadas: Combustible={conditions.fuel or 'No reportado'}, "
                f"O2={conditions.oxygen_percentage or conditions.oxygen_level or 'No reportado'}, "
                f"Gravedad={conditions.gravity_level or 'No reportado'}."
            )
            outcome = "insufficient_data"
        claims.append(
            Claim(
                statement="No existen ensayos científicos registrados en el catálogo para esta combinación de parámetros.",
                epistemic_status="UNKNOWN",
                evidence_citations=[]
            )
        )

    else:
        outcomes_list = [
            str(e.key_variables.get("outcome")).lower()
            for e in evidences
            if e.key_variables.get("outcome")
        ]
        exp_names = [e.experiment_name for e in evidences]
        exp_citations = ", ".join(exp_names[:3])

        # Determinar tendencia predominante
        if outcomes_list.count("sustained") > len(outcomes_list) / 2:
            outcome = "sustained"
            tendency_text = "la llama tiende a sostenerse de forma estable"
        elif outcomes_list.count("extinguished") > len(outcomes_list) / 2:
            outcome = "extinguished"
            tendency_text = "la llama tiende a extinguirse rápidamente por asfixia térmica"
        elif outcomes_list.count("unstable") > 0:
            outcome = "unstable"
            tendency_text = "la llama muestra un comportamiento inestable y oscilatorio"
        else:
            outcome = "unstable"
            tendency_text = "muestra una combustión limitada gobernada por difusión molecular"

        fuel_name = conditions.fuel or (evidences[0].key_variables.get("fuel") or "el combustible indicado")
        grav_name = conditions.gravity_level or (evidences[0].key_variables.get("gravity_level") or "microgravedad")
        o2_desc = f"{conditions.oxygen_percentage}% O2" if conditions.oxygen_percentage else (conditions.oxygen_level or "bajo oxígeno")

        plain = (
            f"¡Claro! Encontré {len(evidences)} experimento(s) en nuestro catálogo que coinciden en un "
            f"{overall_match_percentage}% con tu descripción ({exp_citations}). "
            f"En estos ensayos, con fuego de {fuel_name} en {grav_name} y {o2_desc}, {tendency_text}. "
            f"Al tener poco o nulo flujo, no hay corrientes de convección que renueven el oxidante, por lo que los productos de combustión rodean la zona activa."
        )

        tech = (
            f"Comparativa experimental multivariable (coincidencia del {overall_match_percentage}%). "
            f"Régimen de transporte dominado por difusión molecular lenta (Número de Grashof Gr << 1). "
            f"A bajos niveles de flujo y oxígeno, la acumulación esférica de hollín y dióxido de carbono reduce la temperatura de flama adiabática, "
            f"favoreciendo la autoextinción o combustiones incompletas a menos que se mantenga una alimentación forzada constante."
        )

        if citations_list:
            top_c = citations_list[0]
            plain += (
                f" Además, según el reporte técnico '{top_c.document_name}' (Página {top_c.page_number}): "
                f"\"{top_c.snippet[:160]}...\"."
            )
            tech += f" Evidencia documental complementaria: {top_c.document_name} [Pág. {top_c.page_number}]."

        # Construir afirmaciones etiquetadas epistémicamente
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

        if knowledge_gaps:
            claims.append(
                Claim(
                    statement=knowledge_gaps[0],
                    epistemic_status="UNKNOWN",
                    evidence_citations=[]
                )
            )

    return AssistantAskResponse(
        question=question,
        detected_conditions=conditions,
        sufficiency_status=sufficiency,
        confidence=confidence,
        overall_match_percentage=overall_match_percentage,
        plain_language_answer=plain,
        technical_view=tech,
        outcome_tendency=outcome,
        claims=claims,
        evidence_used=evidences,
        document_citations=citations_list,
        knowledge_gaps=knowledge_gaps,
        model_used=model_name,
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
    overall_match_percentage: int = 100
) -> AssistantAskResponse:
    """
    Genera la respuesta del Asistente RAG utilizando Gemini con fallback multinivel,
    manteniendo un tono interactivo, conversacional, citando el porcentaje de coincidencia
    y las páginas de documentos técnicos vinculados.
    """
    gaps = knowledge_gaps or []
    citations = document_citations or []
    api_key = settings.GEMINI_API_KEY
    keys_list = [api_key] if api_key else []
    if settings.GEMINI_API_KEYS:
        for k in settings.GEMINI_API_KEYS:
            if k and k not in keys_list:
                keys_list.append(k)

    if not keys_list:
        logger.info("No se encontró GEMINI_API_KEY en la configuración. Utilizando motor de respaldo heurístico.")
        return generate_heuristic_response(
            question=question,
            conditions=conditions,
            evidences=evidences,
            sufficiency=sufficiency,
            confidence=confidence,
            knowledge_gaps=gaps,
            overall_match_percentage=overall_match_percentage,
            document_citations=citations,
            model_name="fireguard-heuristic-engine (sin API key)"
        )

    try:
        from google import genai
        from google.genai import types
    except ImportError:
        logger.warning("SDK google-genai no disponible en tiempo de ejecución. Usando respaldo heurístico.")
        return generate_heuristic_response(
            question=question,
            conditions=conditions,
            evidences=evidences,
            sufficiency=sufficiency,
            confidence=confidence,
            knowledge_gaps=gaps,
            overall_match_percentage=overall_match_percentage,
            document_citations=citations,
            model_name="fireguard-heuristic-engine (SDK no instalado)"
        )

    models_to_try = list(settings.GEMINI_MODELS)
    models_attempted: list[str] = []
    last_error: Optional[Exception] = None

    evidence_context = []
    for ev in evidences:
        evidence_context.append({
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
        })

    system_prompt = (
        "Eres FIREGUARD AI, el asistente científico interactivo de seguridad contra incendios en microgravedad "
        "para el NASA Space Apps Challenge 2026.\n\n"
        "DIRECTRICES DE PERSONALIDAD Y FORMATO:\n"
        "1. Tu respuesta en 'plain_language_answer' debe ser interactiva, conversacional y empática. "
        "Inicia con una apertura natural en primera persona (ejemplo: '¡Claro! Encontré [N] experimentos en el catálogo que coinciden en un [X]% con tu descripción...'). "
        "Luego explica de forma clara y accesible qué muestra la evidencia y cómo se comporta la llama.\n"
        "2. Basa tus afirmaciones ÚNICAMENTE en los experimentos y documentos técnicos provistos.\n"
        "3. NUNCA inventes experimentos ni datos que no existan en el contexto.\n"
        "4. En 'claims', etiqueta cada afirmación con: OBSERVED, INFERRED, PREDICTED o UNKNOWN, citando los experimentos correspondientes.\n"
        "5. NUNCA recomiendes acciones operativas de emergencia a tripulaciones espaciales.\n"
        "6. Si utilizas información de los reportes técnicos o diapositivas, CITA SIEMPRE de forma explícita el nombre del documento y el número de página o diapositiva exacto (ejemplo: 'según se describe en la página 14 del reporte X').\n"
        "7. Responde estrictamente en formato JSON válido.\n"
    )

    citations_context = [
        {
            "document": c.document_name,
            "page": c.page_number,
            "experiment": c.experiment_name or "N/A",
            "snippet": c.snippet
        }
        for c in citations
    ]

    user_prompt = f"""
Consulta del usuario: "{question}"

Condiciones detectadas:
- Combustible: {conditions.fuel or 'No especificado'}
- Oxígeno: {conditions.oxygen_percentage or conditions.oxygen_level or 'No especificado'}
- Gravedad: {conditions.gravity_level or 'No especificado'}
- Flujo: {conditions.flow_velocity or conditions.flow_level or 'No especificado'}

Porcentaje de coincidencia global calculado: {overall_match_percentage}%
Suficiencia preliminar: {sufficiency} (Confianza: {confidence})

Experimentos análogos recuperados:
{json.dumps(evidence_context, indent=2, ensure_ascii=False)}

Documentos técnicos y reportes de soporte vinculados (con número de página):
{json.dumps(citations_context, indent=2, ensure_ascii=False)}

Devuelve ÚNICAMENTE un objeto JSON con este esquema exacto:
{{
  "plain_language_answer": "Respuesta conversacional e interactiva, comenzando por indicar cuántos experimentos coinciden y en qué porcentaje ({overall_match_percentage}%), citando páginas de reportes si aplican y explicando lo observado de forma clara",
  "technical_view": "Explicación termofísica rigurosa para ingenieros aeroespaciales",
  "outcome_tendency": "sustained | unstable | extinguished | insufficient_data",
  "claims": [
    {{
      "statement": "Afirmación concreta",
      "epistemic_status": "OBSERVED | INFERRED | PREDICTED | UNKNOWN",
      "evidence_citations": ["Nombre de los experimentos que la respaldan"]
    }}
  ],
  "knowledge_gaps": ["Vacíos de conocimiento o advertencias de extrapolación"]
}}
"""

    for model_name in models_to_try:
        models_attempted.append(model_name)
        for key in keys_list:
            try:
                client = genai.Client(api_key=key)

                response = client.models.generate_content(
                    model=model_name,
                    contents=user_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt,
                        response_mime_type="application/json",
                        temperature=0.3
                    )
                )

                if response.text:
                    parsed_json = json.loads(response.text)
                    claims_list = [
                        Claim(
                            statement=c.get("statement", ""),
                            epistemic_status=c.get("epistemic_status", "INFERRED"),
                            evidence_citations=c.get("evidence_citations", [])
                        )
                        for c in parsed_json.get("claims", [])
                    ]

                    return AssistantAskResponse(
                        question=question,
                        detected_conditions=conditions,
                        sufficiency_status=sufficiency,
                        confidence=confidence,
                        overall_match_percentage=overall_match_percentage,
                        plain_language_answer=parsed_json.get("plain_language_answer", ""),
                        technical_view=parsed_json.get("technical_view", ""),
                        outcome_tendency=parsed_json.get("outcome_tendency", "unstable"),
                        claims=claims_list,
                        evidence_used=evidences,
                        document_citations=citations,
                        knowledge_gaps=parsed_json.get("knowledge_gaps", gaps),
                        model_used=model_name,
                        fallback_occurred=(len(models_attempted) > 1),
                        models_attempted=models_attempted
                    )

            except Exception as e:
                logger.warning(
                    f"Fallo en modelo '{model_name}' con API key actual: {e}. "
                    f"Intentando siguiente modelo en la cadena de fallback..."
                )
                last_error = e
                continue

    # Fallback heurístico en caso de agotamiento de cuotas
    fallback_res = generate_heuristic_response(
        question=question,
        conditions=conditions,
        evidences=evidences,
        sufficiency=sufficiency,
        confidence=confidence,
        knowledge_gaps=gaps,
        overall_match_percentage=overall_match_percentage,
        document_citations=citations,
        model_name="fireguard-heuristic-engine (fallback por cuota agotada)"
    )
    fallback_res.fallback_occurred = True
    fallback_res.models_attempted = models_attempted
    return fallback_res
