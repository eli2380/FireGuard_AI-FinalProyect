from typing import Optional
from sqlalchemy.orm import Session

from app.models.evidence import Evidence
from app.models.experiment_document import ExperimentDocument, DocumentChunk
from app.schemas.assistant import (
    DetectedConditions,
    EvidenceSummaryItem,
    DocumentCitation,
    UIAction,
    ChartDataPoint
)


def build_chart_payload(
    question: str,
    evidences: list[EvidenceSummaryItem],
    conditions: DetectedConditions
) -> Optional[UIAction]:
    """
    Construye una acción de UI con datos de gráfica si la consulta lo amerita
    (por ejemplo, comparar oxígeno, presión, flujos o mapa de condiciones).
    """
    if not evidences:
        return None

    q_lower = question.lower()
    is_chart_requested = any(w in q_lower for w in ["grafica", "gráfica", "grafico", "gráfico", "chart", "plot", "comparar", "diferencia", "oxigeno", "oxígeno"])

    # 1. Gráfica de comparación de Oxígeno
    if "oxigeno" in q_lower or "oxígeno" in q_lower or "o2" in q_lower or is_chart_requested:
        data_points = []
        for ev in evidences:
            o2_val = ev.key_variables.get("oxygen_percentage")
            if o2_val is not None:
                data_points.append(
                    ChartDataPoint(
                        label=ev.experiment_name,
                        value=float(o2_val),
                        secondary_value=ev.key_variables.get("pressure_kpa"),
                        category=str(ev.key_variables.get("outcome") or "desconocido"),
                        experiment_id=ev.evidence_id,
                        notes=f"Combustible: {ev.key_variables.get('fuel')}, Gravedad: {ev.key_variables.get('gravity_level')}"
                    )
                )
        if data_points:
            return UIAction(
                action_type="SHOW_CHART",
                chart_type="BAR_COMPARISON",
                title="Comparación de Concentración de Oxígeno (% O2) en Ensayos",
                description="Muestra los niveles de oxígeno probados y el desenlace de la llama en cada experimento análogo.",
                x_label="Experimento NASA",
                y_label="Concentración de Oxígeno (% O2)",
                data_points=data_points,
                applied_filters={
                    "fuel": conditions.fuel,
                    "gravity_level": conditions.gravity_level,
                    "target_oxygen": conditions.oxygen_percentage
                }
            )

    # 2. Mapa de condiciones (Scatter: Oxígeno vs Presión o Flujo)
    if "mapa" in q_lower or "condicion" in q_lower or "condición" in q_lower or "presion" in q_lower or "presión" in q_lower:
        data_points = []
        for ev in evidences:
            o2_val = ev.key_variables.get("oxygen_percentage")
            p_val = ev.key_variables.get("pressure_kpa")
            if o2_val is not None:
                data_points.append(
                    ChartDataPoint(
                        label=ev.experiment_name,
                        value=float(o2_val),
                        secondary_value=float(p_val) if p_val is not None else 101.3,
                        category=str(ev.key_variables.get("outcome") or "observado"),
                        experiment_id=ev.evidence_id,
                        notes=f"P: {p_val or '101.3'} kPa, G: {ev.key_variables.get('gravity_level')}"
                    )
                )
        if data_points:
            return UIAction(
                action_type="SHOW_CHART",
                chart_type="SCATTER_CONDITION_MAP",
                title="Mapa de Condiciones Experimentales (O2 vs Presión)",
                description="Espacio de condiciones exploradas en microgravedad frente al ambiente consultado.",
                x_label="Oxígeno (%)",
                y_label="Presión (kPa)",
                data_points=data_points,
                applied_filters={
                    "fuel": conditions.fuel,
                    "pressure_kpa": conditions.pressure_kpa
                }
            )

    # 3. Gráfica comparativa automática cuando se recuperan 2 o más experimentos
    if len(evidences) >= 2:
        data_points = []
        for ev in evidences:
            o2_val = ev.key_variables.get("oxygen_percentage")
            p_val = ev.key_variables.get("pressure_kpa")
            data_points.append(
                ChartDataPoint(
                    label=ev.experiment_name,
                    value=float(o2_val) if o2_val is not None else 21.0,
                    secondary_value=float(p_val) if p_val is not None else 101.35,
                    category=str(ev.key_variables.get("outcome") or "observado"),
                    experiment_id=ev.evidence_id,
                    notes=f"Combustible: {ev.key_variables.get('fuel')}, Gravedad: {ev.key_variables.get('gravity_level')}"
                )
            )
        return UIAction(
            action_type="SHOW_CHART",
            chart_type="BAR_COMPARISON",
            title="Comparativa de Ensayos Relevantes de la NASA",
            description="Muestra los niveles de oxígeno (% O2), presión de cámara (kPa) y desenlace de llama observados.",
            x_label="Experimento NASA",
            y_label="Oxígeno (% O2)",
            data_points=data_points,
            applied_filters={
                "fuel": conditions.fuel,
                "gravity_level": conditions.gravity_level,
                "pressure_kpa": conditions.pressure_kpa,
                "target_oxygen": conditions.oxygen_percentage
            }
        )

    return None


def retrieve_relevant_evidences(
    conditions: DetectedConditions,
    question: str,
    db: Session,
    max_count: int = 5
) -> tuple[list[EvidenceSummaryItem], str, str, list[str], int, list[DocumentCitation], Optional[UIAction]]:
    """
    Recupera y rankea evidencias científicas y fragmentos de documentos (PDFs/PPTX) en la base de datos:
    - Compara condiciones físicas y términos en experimentos tabulares (Evidences).
    - Recupera fragmentos de documentos técnicos vinculados por evidence_id, experiment_name, investigation o palabras clave.
    - Preserva y cita el número de página exacto de cada reporte.
    Retorna: (evidencias, suficiencia, confianza, vacíos de conocimiento, porcentaje_coincidencia_global, citas_documentos, ui_action).
    """
    all_evidences = db.query(Evidence).all()

    colloquial_stopwords = {
        "oe", "decime", "dime", "algunos", "experimentos", "caractericen",
        "igual", "flujo", "fuego", "para", "como", "sobre", "cual", "cuales",
        "bajo", "alto", "porcentaje", "muestra", "muestrame", "quiero", "saber",
        "hola", "curie", "gusto", "estudio", "carrera", "area", "área"
    }
    words = [
        w.lower() for w in question.split()
        if len(w) > 3 and w.lower() not in colloquial_stopwords
    ]

    scored_candidates: list[tuple[float, int, Evidence]] = []

    # Cálculo dinámico de pesos según las variables presentes en la consulta
    active_weights = 0.0
    if conditions.investigation or conditions.investigation_psi_id:
        active_weights += 50.0
    if conditions.fuel:
        active_weights += 30.0
    if conditions.oxygen_percentage is not None or conditions.oxygen_level:
        active_weights += 25.0
    if conditions.gravity_level:
        active_weights += 25.0
    if conditions.pressure_kpa is not None or conditions.pressure_level:
        active_weights += 20.0
    if conditions.outcome_filter:
        active_weights += 20.0
    if conditions.flow_velocity is not None or conditions.flow_level:
        active_weights += 15.0

    max_possible_score = max(active_weights, 60.0)

    for ev in all_evidences:
        score = 0.0

        # 0. Coincidencia de Investigación / Proyecto NASA (peso prioritario)
        if conditions.investigation and ev.investigation:
            if conditions.investigation.lower() == ev.investigation.lower():
                score += 50.0
            elif conditions.investigation.lower() in ev.investigation.lower() or ev.investigation.lower() in conditions.investigation.lower():
                score += 40.0
        elif conditions.investigation_psi_id:
            source_fn = ev.dataset_file.original_filename.lower() if ev.dataset_file else ""
            if conditions.investigation_psi_id.lower() in source_fn:
                score += 50.0

        # 1. Combustible / Material (peso 30%)
        if conditions.fuel and ev.fuel:
            if conditions.fuel.lower() == ev.fuel.lower():
                score += 30.0
            elif conditions.fuel.lower() in ev.fuel.lower() or ev.fuel.lower() in conditions.fuel.lower():
                score += 22.0

        # 2. Concentración de Oxígeno (peso 25%)
        if ev.oxygen_percentage is not None:
            if conditions.oxygen_level == "low":
                if ev.oxygen_percentage <= 21.0:
                    score += 25.0
                elif ev.oxygen_percentage <= 25.0:
                    score += 15.0
                else:
                    score += 4.0
            elif conditions.oxygen_level == "high":
                if ev.oxygen_percentage >= 28.0:
                    score += 25.0
                elif ev.oxygen_percentage >= 23.0:
                    score += 14.0
            elif conditions.oxygen_percentage is not None:
                diff = abs(conditions.oxygen_percentage - ev.oxygen_percentage)
                if diff <= 2.0:
                    score += 25.0
                elif diff <= 5.0:
                    score += 18.0
                elif diff <= 10.0:
                    score += 10.0
                else:
                    score += 3.0

        # 3. Nivel de Gravedad (peso 25%)
        if conditions.gravity_level and ev.gravity_level:
            is_micro_query = "micro" in conditions.gravity_level.lower() or "cero" in conditions.gravity_level.lower() or "espacio" in conditions.gravity_level.lower()
            is_earth_query = "1 g" in conditions.gravity_level.lower() or "tierra" in conditions.gravity_level.lower()
            is_micro_ev = "micro" in str(ev.gravity_level).lower()
            is_earth_ev = "1 g" in str(ev.gravity_level).lower() or "tierra" in str(ev.gravity_level).lower()

            if is_micro_query and is_micro_ev:
                score += 25.0
            elif is_earth_query and is_earth_ev:
                score += 25.0
            elif conditions.gravity_level.lower() in str(ev.gravity_level).lower():
                score += 25.0
            elif is_micro_query and is_earth_ev:
                # Penalización si se solicitó fuera de la tierra y el ensayo es en tierra (1 g)
                score -= 40.0
            elif is_earth_query and is_micro_ev:
                # Penalización severa si se solicitó dentro de la tierra y el ensayo es en microgravedad
                score -= 40.0

        # 4. Presión Ambiental / Cabina (peso 20%)
        if conditions.pressure_kpa is not None and ev.pressure_kpa is not None:
            p_diff = abs(conditions.pressure_kpa - ev.pressure_kpa)
            if p_diff <= 3.0:
                score += 20.0
            elif p_diff <= 15.0:
                score += 15.0
            elif p_diff <= 35.0:
                score += 10.0
            else:
                score += 3.0
        elif conditions.pressure_level == "medium":
            if ev.pressure_kpa is not None and 85.0 <= ev.pressure_kpa <= 115.0:
                score += 20.0
            elif ev.pressure_kpa is None:
                score += 12.0
        elif conditions.pressure_level == "low":
            if ev.pressure_kpa is not None and ev.pressure_kpa <= 75.0:
                score += 20.0
        elif conditions.pressure_level == "high":
            if ev.pressure_kpa is not None and ev.pressure_kpa >= 140.0:
                score += 20.0

        # 5. Comportamiento / Tasa de Combustión deseada (peso 20%)
        if conditions.outcome_filter:
            ev_out = str(ev.outcome or "").lower()
            if conditions.outcome_filter in ("extinguished", "low_combustion"):
                if ev_out in ("extinguished", "quenched", "low", "apagada", "autoextinguida", "extincion"):
                    score += 20.0
                elif ev_out == "unstable":
                    score += 12.0
            elif conditions.outcome_filter == "sustained":
                if ev_out in ("sustained", "sostenida", "estable"):
                    score += 20.0
            elif conditions.outcome_filter == "unstable":
                if ev_out in ("unstable", "inestable", "oscilante"):
                    score += 20.0

        # 6. Flujo de Aire (peso 15%)
        if conditions.flow_level == "low":
            if ev.flow_velocity_cms is not None:
                if ev.flow_velocity_cms <= 5.0:
                    score += 15.0
                elif ev.flow_velocity_cms <= 10.0:
                    score += 8.0
            else:
                score += 10.0
        elif conditions.flow_level == "zero":
            if ev.flow_velocity_cms is not None and ev.flow_velocity_cms == 0.0:
                score += 15.0
            else:
                score += 5.0
        elif conditions.flow_velocity and ev.flow_velocity_cms is not None:
            score += 10.0

        # 7. Palabras clave adicionales en texto crudo (bonificación)
        raw_str = str(ev.raw_data).lower()
        keyword_hits = 0
        for word in words:
            if word in raw_str or (ev.experiment_name and word in ev.experiment_name.lower()):
                keyword_hits += 1
        score += min(keyword_hits * 3.0, 10.0)

        match_pct = max(min(int(round((score / max_possible_score) * 100)), 100), 0)

        if match_pct > 15:
            scored_candidates.append((score, match_pct, ev))

    # Si se especificó una investigación y no se alcanzó el umbral por filtros específicos
    if not scored_candidates and all_evidences and conditions.investigation:
        matching_inv = [e for e in all_evidences if e.investigation and conditions.investigation.lower() in e.investigation.lower()]
        for ev in matching_inv[:max_count]:
            scored_candidates.append((70.0, 85, ev))

    # Si es una consulta general de orientación, carrera o catálogo y no hubo coincidencia estricta
    is_earth_search = bool(conditions.gravity_level and ("1 g" in conditions.gravity_level.lower() or "tierra" in conditions.gravity_level.lower()))
    is_lunar_search = bool(conditions.gravity_level and ("1/6" in conditions.gravity_level or "lunar" in conditions.gravity_level.lower()))

    # Si se solicitó explícitamente gravedad terrestre (1 g / dentro de la Tierra) o lunar,
    # descartamos tajantemente cualquier candidato de microgravedad para evitar falsas coincidencias
    if is_earth_search:
        scored_candidates = [
            c for c in scored_candidates
            if "1 g" in str(c[2].gravity_level).lower() or "tierra" in str(c[2].gravity_level).lower()
        ]
    elif is_lunar_search:
        scored_candidates = [
            c for c in scored_candidates
            if "1/6" in str(c[2].gravity_level).lower() or "lunar" in str(c[2].gravity_level).lower()
        ]

    if not scored_candidates and all_evidences and not is_earth_search and not is_lunar_search and any(w in question.lower() for w in ["experimento", "experimentos", "investigacion", "investigaciones", "carrera", "estudio", "aplicar", "aprender"]):
        for ev in all_evidences[:max_count]:
            scored_candidates.append((30.0, 50, ev))

    # Ordenar por relevancia descendente
    scored_candidates.sort(key=lambda x: x[0], reverse=True)
    top_candidates = scored_candidates[:max_count]

    evidences_used: list[EvidenceSummaryItem] = []
    for score, match_pct, ev in top_candidates:
        item = EvidenceSummaryItem(
            evidence_id=ev.id,
            experiment_name=ev.experiment_name or f"EXP-{ev.id}",
            investigation=ev.investigation,
            relevance_score=round(score, 1),
            match_percentage=match_pct,
            key_variables={
                "fuel": ev.fuel,
                "oxygen_percentage": ev.oxygen_percentage,
                "pressure_kpa": ev.pressure_kpa,
                "flow_velocity_cms": ev.flow_velocity_cms,
                "gravity_level": ev.gravity_level,
                "outcome": ev.outcome,
                "epistemic_status": ev.epistemic_status
            },
            source_file=ev.dataset_file.original_filename if ev.dataset_file else "unknown",
            source_row=ev.source_row_index,
            raw_data=ev.raw_data or {}
        )
        evidences_used.append(item)

    if evidences_used:
        overall_match_percentage = int(round(sum(e.match_percentage for e in evidences_used) / len(evidences_used)))
    else:
        overall_match_percentage = 0

    # -------------------------------------------------------------
    # Recuperación de fragmentos de documentos (PDF/PPTX) con página
    # -------------------------------------------------------------
    document_citations: list[DocumentCitation] = []
    candidate_ev_ids = {e.evidence_id for e in evidences_used}
    candidate_exp_names = {e.experiment_name.lower() for e in evidences_used if e.experiment_name}
    candidate_investigations = {e.investigation.lower() for e in evidences_used if e.investigation}

    all_chunks = db.query(DocumentChunk).join(ExperimentDocument).all()
    scored_chunks: list[tuple[float, DocumentChunk]] = []

    for chunk in all_chunks:
        doc = chunk.document
        content_lower = chunk.content.lower()
        c_score = 0.0

        # Prioridad absoluta a la investigación solicitada
        if conditions.investigation:
            if doc.investigation and doc.investigation.lower() == conditions.investigation.lower():
                c_score += 50.0
            if conditions.investigation_psi_id and conditions.investigation_psi_id.lower() in doc.original_filename.lower():
                c_score += 60.0
            if conditions.investigation.lower() in content_lower:
                c_score += 25.0

        if doc.evidence_id and doc.evidence_id in candidate_ev_ids:
            c_score += 20.0
        elif doc.experiment_name and doc.experiment_name.lower() in candidate_exp_names:
            c_score += 15.0
        elif doc.investigation and doc.investigation.lower() in candidate_investigations:
            c_score += 12.0

        term_matches = sum(1 for w in words if w in content_lower)
        c_score += term_matches * 3.0

        # Si se consultó sobre la Tierra (1 g), priorizar reportes que explican la comparación con 1 g
        if is_earth_search and any(term in content_lower for term in ["1-g", "1 g", "terrestrial", "normal gravity", "tierra"]):
            c_score += 45.0

        if c_score > 0:
            scored_chunks.append((c_score, chunk))

    scored_chunks.sort(key=lambda x: x[0], reverse=True)
    top_chunks = scored_chunks[:4]

    for score_val, chunk in top_chunks:
        doc = chunk.document
        snippet_text = chunk.content.strip()
        if len(snippet_text) > 350:
            snippet_text = snippet_text[:350] + "..."

        citation = DocumentCitation(
            document_name=doc.original_filename,
            page_number=chunk.page_number,
            snippet=snippet_text,
            experiment_name=doc.experiment_name or doc.investigation,
            evidence_id=doc.evidence_id
        )
        document_citations.append(citation)

    # Evaluación de suficiencia de evidencia y vacíos de datos (Knowledge Gaps)
    knowledge_gaps: list[str] = []

    # Alerta especial para gravedad parcial (Luna / Marte)
    if conditions.gravity_level and ("1/6" in conditions.gravity_level or "lunar" in conditions.gravity_level.lower()):
        has_lunar_data = any("1/6" in str(e.key_variables.get("gravity_level")) for e in evidences_used)
        if not has_lunar_data:
            knowledge_gaps.append(
                "Vacío de datos crítico: Todavía NO existen datos empíricos de combustión en gravedad parcial lunar (1/6 g). "
                "Los datos disponibles provienen de microgravedad en caída libre (ISS); la NASA aún no cuenta con ensayos en la superficie lunar."
            )

    # Alerta especial para gravedad terrestre (1 g)
    if is_earth_search and not any("1 g" in str(e.key_variables.get("gravity_level")) or "tierra" in str(e.key_variables.get("gravity_level")).lower() for e in evidences_used):
        knowledge_gaps.append(
            "Vacío de catálogo: Todos los 3,798 ensayos tabulares del catálogo oficial de la NASA (PSI) corresponden exclusivamente a microgravedad orbital o caída libre. La base de datos no contiene ensayos cuantitativos tabulares en gravedad terrestre (1 g), ya que la misión de la NASA es estudiar el fuego en el espacio."
        )

    if not evidences_used and not document_citations:
        sufficiency = "NO_DATA"
        confidence = "NO_DATA"
        knowledge_gaps.append("No poseemos información ni experimentos registrados en el catálogo para responder con certeza sobre estas condiciones.")
    elif not evidences_used and document_citations:
        sufficiency = "INSUFFICIENT"
        confidence = "LOW"
        knowledge_gaps.append(
            "Se recuperaron documentos técnicos y diapositivas de soporte, pero no hay filas tabulares directas de ensayos cuantitativos."
        )
    elif len(evidences_used) < 2 or (top_candidates and top_candidates[0][1] < 40):
        sufficiency = "INSUFFICIENT"
        confidence = "LOW"
        knowledge_gaps.append(
            "Evidencia experimental limitada en el catálogo. Se recomienda proceder con cautela y no extrapolar directamente."
        )
    else:
        sufficiency = "SUFFICIENT"
        top_match = top_candidates[0][1] if top_candidates else 0
        confidence = "HIGH" if top_match >= 75 else "MEDIUM"

    # Construcción de acción reactiva de UI (Gráfica / Filtros)
    ui_action = build_chart_payload(question=question, evidences=evidences_used, conditions=conditions)

    return evidences_used, sufficiency, confidence, knowledge_gaps, overall_match_percentage, document_citations, ui_action
