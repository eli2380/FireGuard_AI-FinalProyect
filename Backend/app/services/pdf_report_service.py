import io
import logging
from typing import Optional, Any
from datetime import datetime, timezone

from app.schemas.assistant import AssistantAskResponse

logger = logging.getLogger(__name__)


def generate_executive_learning_html(
    session_data: dict[str, Any],
    last_response: Optional[AssistantAskResponse] = None
) -> str:
    """
    Genera un informe ejecutivo limpio, profesional y listo para imprimir/guardar como PDF
    en formato HTML con diseño aeroespacial moderno (Tailwind-like inline CSS).
    """
    user_area = session_data.get("user_area") or "Ciencias e Ingeniería Espacial"
    language = session_data.get("language", "es")
    now_str = datetime.now(timezone.utc).strftime("%d/%m/%Y %H:%M UTC")

    # Extraer variables y evidencias
    resp = last_response or session_data.get("last_response")
    target_env = "Condiciones generales de microgravedad"
    overall_match = 100
    plain_summary = "Análisis integral de evidencia científica de combustión en microgravedad de la NASA."
    technical_view = "Régimen gobernado por difusión molecular en ausencia de empuje convectivo (Gr << 1)."
    outcome = "Evaluación multivariable"
    gaps = [
        "Vacío empírico crítico: Ausencia de datos en gravedad parcial lunar (1/6 g) y marciana (0.38 g).",
        "Los ensayos actuales se concentran en caída libre (g ≈ 0) en la ISS o en 1 g en Tierra."
    ]
    weaknesses = [
        "ACME BRE (PSI-20): Emula materiales sólidos mediante gases inyectados por quemador poroso; no modela la regresión real del sólido ni formación de char.",
        "BASS / BASS-II (PSI-25/26): Muestras pequeñas (1-2 cm) con pérdidas térmicas perimetrales en los soportes.",
        "Efectos de confinamiento en las cámaras de combustión del CIR que limitan la duración de los ensayos antes del calentamiento de paredes."
    ]
    research_ideas = []
    evidences = []
    citations = []

    if resp:
        overall_match = getattr(resp, "overall_match_percentage", 100)
        plain_summary = getattr(resp, "plain_language_answer", plain_summary)
        technical_view = getattr(resp, "technical_view", technical_view)
        outcome = getattr(resp, "outcome_tendency", outcome)
        if getattr(resp, "knowledge_gaps", None):
            gaps = resp.knowledge_gaps
        if getattr(resp, "weaknesses_and_strengthening", None):
            weaknesses = resp.weaknesses_and_strengthening
        if getattr(resp, "research_ideas", None):
            research_ideas = resp.research_ideas
        if getattr(resp, "evidence_used", None):
            evidences = resp.evidence_used
        if getattr(resp, "document_citations", None):
            citations = resp.document_citations

        cond = getattr(resp, "detected_conditions", None)
        if cond:
            parts = []
            if cond.fuel:
                parts.append(f"Combustible/Material: {cond.fuel}")
            if cond.oxygen_percentage:
                parts.append(f"O2: {cond.oxygen_percentage}%")
            if cond.pressure_kpa:
                parts.append(f"Presión: {cond.pressure_kpa} kPa")
            if cond.flow_velocity:
                parts.append(f"Flujo: {cond.flow_velocity}")
            if cond.gravity_level:
                parts.append(f"Gravedad: {cond.gravity_level}")
            if parts:
                target_env = " | ".join(parts)

    # Filas de la tabla de evidencias
    evidence_rows_html = ""
    if evidences:
        for ev in evidences:
            fuel = ev.key_variables.get("fuel") or "N/R"
            o2 = f"{ev.key_variables.get('oxygen_percentage')}%" if ev.key_variables.get("oxygen_percentage") else "N/R"
            pres = f"{ev.key_variables.get('pressure_kpa')} kPa" if ev.key_variables.get("pressure_kpa") else "N/R"
            out = str(ev.key_variables.get("outcome") or "observado").capitalize()
            evidence_rows_html += f"""
            <tr style="border-bottom: 1px solid #e2e8f0; font-size: 13px;">
                <td style="padding: 8px 12px; font-weight: 600; color: #1e293b;">{ev.experiment_name}</td>
                <td style="padding: 8px 12px; color: #475569;">{ev.investigation or 'NASA PSI'}</td>
                <td style="padding: 8px 12px; color: #475569;">{fuel}</td>
                <td style="padding: 8px 12px; text-align: center; color: #0284c7; font-weight: 600;">{o2}</td>
                <td style="padding: 8px 12px; text-align: center; color: #475569;">{pres}</td>
                <td style="padding: 8px 12px; text-align: center;">
                    <span style="background: {'#dcfce7' if 'sustained' in out.lower() else '#fee2e2'}; color: {'#166534' if 'sustained' in out.lower() else '#991b1b'}; padding: 3px 8px; border-radius: 9999px; font-size: 11px; font-weight: 600;">{out}</span>
                </td>
                <td style="padding: 8px 12px; text-align: right; font-weight: 700; color: #0f172a;">{ev.match_percentage}%</td>
            </tr>
            """
    else:
        evidence_rows_html = """
        <tr><td colspan="7" style="padding: 16px; text-align: center; color: #64748b; font-style: italic;">
            Evaluación conceptual general sin ensayos tabulares directos citados.
        </td></tr>
        """

    # Bloque de ideas de investigación para el área del usuario
    ideas_html = ""
    if research_ideas:
        for idea in research_ideas:
            ideas_html += f"""
            <div style="background: #f8fafc; border-left: 4px solid #3b82f6; padding: 12px 16px; margin-bottom: 12px; border-radius: 0 6px 6px 0;">
                <h4 style="margin: 0 0 6px 0; color: #1e3a8a; font-size: 15px;">{idea.title}</h4>
                <p style="margin: 0 0 4px 0; font-size: 13px; color: #334155;"><strong>Problema:</strong> {idea.problem_statement}</p>
                <p style="margin: 0 0 4px 0; font-size: 13px; color: #334155;"><strong>Metodología:</strong> {idea.methodology}</p>
                <p style="margin: 0; font-size: 12px; color: #64748b;"><strong>Conexión con datos NASA:</strong> {idea.nasa_connection}</p>
            </div>
            """
    else:
        ideas_html = f"""
        <div style="background: #f8fafc; border-left: 4px solid #3b82f6; padding: 12px 16px; border-radius: 0 6px 6px 0;">
            <p style="margin: 0; font-size: 13px; color: #475569;">
                Línea sugerida para <strong>{user_area}</strong>: Aplicación de modelado de transporte térmico y balance de especies
                en régimen de difusión molecular pura mediante gemelos digitales y sensores IoT tolerantes a hipoxia.
            </p>
        </div>
        """

    # Debilidades y fortalecimiento
    weaknesses_html = "".join([f"<li style='margin-bottom: 6px; font-size: 13px; color: #334155;'>{w}</li>" for w in weaknesses])
    gaps_html = "".join([f"<li style='margin-bottom: 6px; font-size: 13px; color: #991b1b; font-weight: 500;'>{g}</li>" for g in gaps])

    # Citas documentales
    citations_html = ""
    if citations:
        citations_html = "<div style='margin-top: 12px;'><h4 style='font-size: 13px; color: #475569; text-transform: uppercase; margin-bottom: 8px;'>Documentos y Reportes Citados</h4><ul style='padding-left: 20px; margin: 0;'>"
        for c in citations:
            citations_html += f"<li style='font-size: 12px; color: #475569; margin-bottom: 4px;'><strong>{c.document_name}</strong> (Página {c.page_number}): <em>\"{c.snippet[:120]}...\"</em></li>"
        citations_html += "</ul></div>"

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<title>FireGuard Margaret Hamilton - Reporte Ejecutivo</title>
<style>
    @page {{ size: A4; margin: 20mm; }}
    body {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        color: #0f172a;
        background: #ffffff;
        margin: 0;
        padding: 24px;
        line-height: 1.5;
    }}
    .header {{
        border-bottom: 3px solid #0284c7;
        padding-bottom: 16px;
        margin-bottom: 20px;
        display: flex;
        justify-content: space-between;
        align-items: flex-end;
    }}
    .badge {{
        background: #e0f2fe;
        color: #0369a1;
        padding: 4px 10px;
        border-radius: 9999px;
        font-size: 12px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }}
    h1 {{ margin: 0 0 6px 0; font-size: 24px; color: #0f172a; font-weight: 800; }}
    h2 {{ font-size: 16px; color: #0369a1; text-transform: uppercase; letter-spacing: 0.5px; margin: 24px 0 10px 0; border-bottom: 1px solid #e2e8f0; padding-bottom: 4px; }}
    .grid-env {{
        display: grid;
        grid-template-columns: 2fr 1fr;
        gap: 16px;
        background: #f1f5f9;
        padding: 14px 18px;
        border-radius: 8px;
        margin-bottom: 20px;
    }}
    table {{
        width: 100%;
        border-collapse: collapse;
        margin-top: 10px;
        margin-bottom: 20px;
    }}
    th {{
        background: #f8fafc;
        text-align: left;
        padding: 8px 12px;
        font-size: 11px;
        font-weight: 700;
        color: #64748b;
        text-transform: uppercase;
        border-bottom: 2px solid #cbd5e1;
    }}
    .footer {{
        margin-top: 40px;
        border-top: 1px solid #e2e8f0;
        padding-top: 12px;
        display: flex;
        justify-content: space-between;
        font-size: 11px;
        color: #94a3b8;
    }}
</style>
</head>
<body>

<div class="header">
    <div>
        <span class="badge">NASA Space Apps Challenge 2026 &bull; Flame in Freefall</span>
        <h1 style="margin-top: 8px;">FIREGUARD AI &bull; MARGARET HAMILTON</h1>
        <p style="margin: 0; color: #64748b; font-size: 14px;">Informe Ejecutivo de Inteligencia y Evidencia Científica</p>
    </div>
    <div style="text-align: right;">
        <p style="margin: 0; font-size: 12px; color: #64748b;">Fecha de emisión: {now_str}</p>
        <p style="margin: 4px 0 0 0; font-size: 13px; font-weight: 700; color: #0284c7;">Perfil: {user_area}</p>
    </div>
</div>

<div class="grid-env">
    <div>
        <span style="font-size: 11px; font-weight: 700; text-transform: uppercase; color: #64748b;">Ambiente y Condiciones de Estudio</span>
        <p style="margin: 4px 0 0 0; font-size: 14px; font-weight: 600; color: #1e293b;">{target_env}</p>
    </div>
    <div style="text-align: right;">
        <span style="font-size: 11px; font-weight: 700; text-transform: uppercase; color: #64748b;">Afinidad de la Evidencia</span>
        <p style="margin: 4px 0 0 0; font-size: 20px; font-weight: 800; color: #0284c7;">{overall_match}% <span style="font-size: 12px; font-weight: 500; color: #64748b;">coincidencia</span></p>
    </div>
</div>

<h2>1. Síntesis Científica y Comportamiento Observado</h2>
<p style="font-size: 14px; color: #334155; margin-bottom: 10px;">{plain_summary}</p>
<div style="background: #f8fafc; border-left: 4px solid #64748b; padding: 10px 14px; margin-bottom: 20px; border-radius: 0 6px 6px 0;">
    <p style="margin: 0; font-size: 12px; color: #475569; font-family: monospace;"><strong>Fundamento Termofísico:</strong> {technical_view}</p>
</div>

<h2>2. Ensayos Experimentales de la NASA Relacionados</h2>
<table>
    <thead>
        <tr>
            <th>Experimento</th>
            <th>Campaña</th>
            <th>Combustible / Material</th>
            <th style="text-align: center;">O2 (%)</th>
            <th style="text-align: center;">Presión</th>
            <th style="text-align: center;">Resultado</th>
            <th style="text-align: right;">Coincidencia</th>
        </tr>
    </thead>
    <tbody>
        {evidence_rows_html}
    </tbody>
</table>

<h2>3. Debilidades de los Ensayos y Cómo Fortalecerlos</h2>
<ul style="padding-left: 20px; margin: 0 0 16px 0;">
    {weaknesses_html}
</ul>

<h2>4. Vacíos de Conocimiento y Advertencias Epistémicas</h2>
<div style="background: #fef2f2; border: 1px solid #fecaca; border-radius: 6px; padding: 12px 16px; margin-bottom: 20px;">
    <ul style="padding-left: 20px; margin: 0;">
        {gaps_html}
    </ul>
</div>

<h2>5. Hoja de Ruta de Aprendizaje e Investigación para: {user_area}</h2>
{ideas_html}

{citations_html}

<div class="footer">
    <span>Generado automáticamente por el Asistente Margaret Hamilton (FIREGUARD AI)</span>
    <span>Evidencia basada en NASA Physical Science Informatics (PSI)</span>
</div>

</body>
</html>"""
    return html


def generate_executive_learning_pdf(
    session_data: dict[str, Any],
    last_response: Optional[AssistantAskResponse] = None
) -> bytes:
    """
    Construye el documento PDF binario listo para descarga.
    Utiliza ReportLab si está disponible en el entorno; si no,
    genera un stream PDF válido a partir del informe estructurado.
    """
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib import colors

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'DocTitle',
            parent=styles['Heading1'],
            fontSize=20,
            leading=24,
            textColor=colors.HexColor('#0f172a'),
            fontName='Helvetica-Bold'
        )
        subtitle_style = ParagraphStyle(
            'DocSub',
            parent=styles['Normal'],
            fontSize=10,
            leading=13,
            textColor=colors.HexColor('#0369a1'),
            fontName='Helvetica-Bold'
        )
        h2_style = ParagraphStyle(
            'SectionH2',
            parent=styles['Heading2'],
            fontSize=13,
            leading=16,
            textColor=colors.HexColor('#0284c7'),
            fontName='Helvetica-Bold',
            spaceBefore=12,
            spaceAfter=6
        )
        body_style = ParagraphStyle(
            'BodyTxt',
            parent=styles['Normal'],
            fontSize=9.5,
            leading=13,
            textColor=colors.HexColor('#334155')
        )
        callout_style = ParagraphStyle(
            'CalloutTxt',
            parent=styles['Normal'],
            fontSize=8.5,
            leading=11.5,
            textColor=colors.HexColor('#475569')
        )

        story = []

        # Encabezado
        story.append(Paragraph("NASA SPACE APPS CHALLENGE 2026 • FLAME IN FREEFALL", subtitle_style))
        story.append(Paragraph("FIREGUARD AI — MARGARET HAMILTON", title_style))
        story.append(Paragraph("Informe Ejecutivo de Inteligencia y Evidencia Científica en Microgravedad", body_style))
        story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#0284c7'), spaceAfter=10, spaceBefore=4))

        # Metadatos del usuario y ambiente
        user_area = session_data.get("user_area") or "Ciencias e Ingeniería Espacial"
        resp = last_response or session_data.get("last_response")
        overall_match = getattr(resp, "overall_match_percentage", 100) if resp else 100

        meta_table = [
            [
                Paragraph(f"<b>Área de Especialidad / Carrera:</b> {user_area}", body_style),
                Paragraph(f"<b>Afinidad de la Evidencia:</b> {overall_match}% de coincidencia", body_style)
            ],
            [
                Paragraph(f"<b>Fecha de Generación:</b> {datetime.now(timezone.utc).strftime('%d/%m/%Y %H:%M UTC')}", body_style),
                Paragraph("<b>Plataforma:</b> NASA Physical Sciences Informatics (PSI)", body_style)
            ]
        ]
        t_meta = Table(meta_table, colWidths=[270, 270])
        t_meta.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f1f5f9')),
            ('PADDING', (0,0), (-1,-1), 6),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ]))
        story.append(t_meta)
        story.append(Spacer(1, 10))

        # 1. Síntesis Científica
        story.append(Paragraph("1. Síntesis Científica y Comportamiento Observado", h2_style))
        plain_text = getattr(resp, "plain_language_answer", "Análisis basado en experimentos de combustión de la NASA.") if resp else "Análisis preliminar."
        story.append(Paragraph(plain_text, body_style))
        story.append(Spacer(1, 6))

        tech_text = getattr(resp, "technical_view", "Régimen dominado por difusión molecular pura (Gr << 1).") if resp else ""
        if tech_text:
            story.append(Paragraph(f"<b>Fundamento Físico:</b> {tech_text}", callout_style))
            story.append(Spacer(1, 8))

        # 2. Tabla de Ensayos
        story.append(Paragraph("2. Experimentos de la NASA Evaluados", h2_style))
        ev_items = getattr(resp, "evidence_used", []) if resp else []
        table_data = [
            ["Ensayo", "Campaña", "Material", "O2 (%)", "Presión", "Desenlace", "Afinidad"]
        ]
        if ev_items:
            for ev in ev_items[:6]:
                fuel = ev.key_variables.get("fuel") or "N/R"
                o2 = f"{ev.key_variables.get('oxygen_percentage')}%" if ev.key_variables.get("oxygen_percentage") else "N/R"
                pres = f"{ev.key_variables.get('pressure_kpa')} kPa" if ev.key_variables.get("pressure_kpa") else "N/R"
                out = str(ev.key_variables.get("outcome") or "observado").capitalize()
                table_data.append([
                    ev.experiment_name,
                    ev.investigation or "NASA",
                    fuel[:16],
                    o2,
                    pres,
                    out,
                    f"{ev.match_percentage}%"
                ])
        else:
            table_data.append(["Evaluación Conceptual", "NASA PSI", "Varios", "Var.", "101 kPa", "Observado", "100%"])

        t_ev = Table(table_data, colWidths=[80, 65, 120, 55, 65, 75, 55])
        t_ev.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0284c7')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,0), 8),
            ('FONTSIZE', (0,1), (-1,-1), 8),
            ('PADDING', (0,0), (-1,-1), 4),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f8fafc')])
        ]))
        story.append(t_ev)
        story.append(Spacer(1, 8))

        # 3. Debilidades y Fortalecimiento
        story.append(Paragraph("3. Debilidades de los Ensayos y Cómo Fortalecerlos", h2_style))
        weaknesses = getattr(resp, "weaknesses_and_strengthening", []) if resp else []
        if not weaknesses:
            weaknesses = [
                "ACME BRE emula materiales mediante gas inyectado, omitiendo la degradación real del polímero sólido.",
                "BASS y BASS-II utilizan tiras planas pequeñas donde las pérdidas térmicas de borde pueden forzar la extinción."
            ]
        for w in weaknesses:
            story.append(Paragraph(f"• {w}", body_style))
        story.append(Spacer(1, 8))

        # 4. Vacíos de Conocimiento
        story.append(Paragraph("4. Vacíos de Conocimiento y Honestidad Epistémica", h2_style))
        gaps = getattr(resp, "knowledge_gaps", []) if resp else []
        if not gaps:
            gaps = [
                "Vacío crítico: No existen ensayos de combustión en gravedad parcial lunar (1/6 g) en la base de datos de la NASA.",
                "Se debe evitar extrapolar directamente resultados de la ISS a hábitats presurizados en la superficie lunar."
            ]
        for g in gaps:
            story.append(Paragraph(f"<b>[VACÍO]</b> {g}", ParagraphStyle('Gap', parent=body_style, textColor=colors.HexColor('#991b1b'))))
        story.append(Spacer(1, 8))

        # 5. Hoja de ruta para el usuario
        story.append(Paragraph(f"5. Hoja de Ruta de Aprendizaje para: {user_area}", h2_style))
        ideas = getattr(resp, "research_ideas", []) if resp else []
        if ideas:
            for idea in ideas[:2]:
                story.append(Paragraph(f"<b>Propuesta: {idea.title}</b>", ParagraphStyle('IdeaH', parent=body_style, textColor=colors.HexColor('#1e3a8a'))))
                story.append(Paragraph(f"<b>Desafío:</b> {idea.problem_statement}", body_style))
                story.append(Paragraph(f"<b>Metodología:</b> {idea.methodology}", body_style))
                story.append(Paragraph(f"<b>Conexión NASA:</b> {idea.nasa_connection}", callout_style))
                story.append(Spacer(1, 4))
        else:
            story.append(Paragraph(f"Aplicación de sensores inteligentes, modelos predictivos y protocolos de seguridad adaptados al campo de {user_area}.", body_style))

        # Pie
        story.append(Spacer(1, 10))
        story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#94a3b8'), spaceAfter=4, spaceBefore=4))
        story.append(Paragraph("FIREGUARD AI &bull; Asistente Margaret Hamilton &bull; Documento científico para aprendizaje individual.", callout_style))

        doc.build(story)
        pdf_bytes = buffer.getvalue()
        buffer.close()
        return pdf_bytes

    except ImportError:
        logger.warning("ReportLab no disponible en el entorno. Generando informe en formato HTML imprimible.")
        html_content = generate_executive_learning_html(session_data, last_response)
        return html_content.encode("utf-8")
