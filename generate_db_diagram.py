import matplotlib.pyplot as plt
import matplotlib.patches as patches
from pathlib import Path
import shutil

def draw_database_diagram(output_path: str, secondary_path: str = None):
    # Crear figura de alta resolución (16:9)
    fig, ax = plt.subplots(figsize=(18, 11), dpi=200)
    fig.patch.set_facecolor('#0B0F19')
    ax.set_facecolor('#0B0F19')
    ax.set_xlim(0, 1800)
    ax.set_ylim(0, 1100)
    ax.axis('off')

    # Paleta de colores
    c_bg = '#0B0F19'
    c_card_bg = '#131D31'
    c_card_border = '#1E293B'
    c_text_white = '#F8FAFC'
    c_text_muted = '#94A3B8'
    c_text_code = '#38BDF8'
    c_pk = '#FBBF24'
    c_fk = '#818CF8'

    # Colores temáticos por entidad
    col_ds = '#38BDF8'   # Sky Blue
    col_ev = '#FB923C'   # Flame Orange
    col_doc = '#C084FC'  # Purple Violet
    col_chk = '#34D399'  # Emerald Mint

    # 1. TÍTULO Y CABECERA
    ax.text(900, 1050, "FIREGUARD CURIE-X — ARQUITECTURA DE BASE DE DATOS", 
            ha='center', va='center', fontsize=22, fontweight='bold', color=c_text_white, fontfamily='sans-serif')
    ax.text(900, 1020, "Modelo Relacional Híbrido: Ensayos Físicos de Microgravedad NASA + Base Documental Vectorizable para RAG", 
            ha='center', va='center', fontsize=12, color='#38BDF8', fontfamily='sans-serif')

    # Función auxiliar para dibujar tarjetas de tablas
    def draw_table_card(x, y, w, h, title, subtitle, badge_text, theme_color, fields):
        # Sombra suave
        shadow = patches.FancyBboxPatch((x+4, y-4), w, h, boxstyle="round,pad=8,rounding_size=16",
                                        facecolor='#030712', edgecolor='none', alpha=0.5, zorder=1)
        ax.add_patch(shadow)

        # Fondo de la tarjeta
        card = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=8,rounding_size=16",
                                      facecolor=c_card_bg, edgecolor=theme_color, linewidth=2, zorder=2)
        ax.add_patch(card)

        # Cabecera de la tarjeta
        header_h = 55
        header_rect = patches.FancyBboxPatch((x, y + h - header_h), w, header_h, 
                                             boxstyle="round,pad=8,rounding_size=16",
                                             facecolor='#1E293B', edgecolor='none', zorder=3)
        ax.add_patch(header_rect)
        # Rectángulo inferior para recortar redondez en parte baja de header
        clip_rect = patches.Rectangle((x, y + h - header_h), w, 15, facecolor='#1E293B', edgecolor='none', zorder=3)
        ax.add_patch(clip_rect)

        # Título y badge
        ax.text(x + 20, y + h - 22, title, fontsize=15, fontweight='bold', color=theme_color, zorder=4)
        ax.text(x + 20, y + h - 42, subtitle, fontsize=9.5, color=c_text_muted, zorder=4)

        # Badge lateral en cabecera
        badge_w = len(badge_text) * 7.5 + 20
        badge = patches.FancyBboxPatch((x + w - badge_w - 15, y + h - 38), badge_w, 24,
                                       boxstyle="round,pad=3,rounding_size=8",
                                       facecolor=theme_color, edgecolor='none', alpha=0.25, zorder=4)
        ax.add_patch(badge)
        ax.text(x + w - 15 - badge_w/2, y + h - 26, badge_text, 
                ha='center', va='center', fontsize=9, fontweight='bold', color=theme_color, zorder=5)

        # Campos
        start_y = y + h - 75
        line_h = 24.5
        for i, (f_name, f_type, f_tag) in enumerate(fields):
            curr_y = start_y - (i * line_h)
            
            # Icono / Tag PK / FK
            if f_tag == 'PK':
                tag_box = patches.FancyBboxPatch((x + 20, curr_y - 3), 32, 17, boxstyle="round,pad=2,rounding_size=4",
                                                facecolor=c_pk, edgecolor='none', alpha=0.3, zorder=4)
                ax.add_patch(tag_box)
                ax.text(x + 36, curr_y + 5, "PK", ha='center', va='center', fontsize=8, fontweight='bold', color=c_pk, zorder=5)
            elif f_tag == 'FK':
                tag_box = patches.FancyBboxPatch((x + 20, curr_y - 3), 32, 17, boxstyle="round,pad=2,rounding_size=4",
                                                facecolor=c_fk, edgecolor='none', alpha=0.3, zorder=4)
                ax.add_patch(tag_box)
                ax.text(x + 36, curr_y + 5, "FK", ha='center', va='center', fontsize=8, fontweight='bold', color=c_fk, zorder=5)
            else:
                ax.plot(x + 36, curr_y + 5, marker='o', markersize=3, color=c_text_muted, zorder=4)

            # Nombre de columna
            ax.text(x + 65, curr_y + 5, f_name, ha='left', va='center', fontsize=10, fontweight='bold', color=c_text_white, zorder=4)
            # Tipo de dato
            ax.text(x + w - 20, curr_y + 5, f_type, ha='right', va='center', fontsize=9.5, fontfamily='monospace', color=c_text_code, zorder=4)

    # 2. DEFINICIÓN DE ENTIDADES

    # Tabla 1: DATASET_FILES
    ds_fields = [
        ("id", "Integer (Autoincrement)", "PK"),
        ("original_filename", "String(255)", ""),
        ("stored_filename", "String(255)", ""),
        ("extension", "String(20)", ""),
        ("size_bytes", "Integer", ""),
        ("sha256", "String(64) [Indexed]", ""),
        ("status", "String(50)", ""),
        ("rows", "Integer", ""),
        ("columns_count", "Integer", ""),
        ("report", "JSON (Metadatos/Auditoría)", ""),
        ("created_at", "DateTime (UTC)", ""),
    ]
    draw_table_card(70, 560, 420, 390, "dataset_files", "Archivos Tabulares de Origen (CSV)", "15 Datasets", col_ds, ds_fields)

    # Tabla 2: EVIDENCES
    ev_fields = [
        ("id", "Integer (Autoincrement)", "PK"),
        ("dataset_file_id", "Integer (FK dataset_files)", "FK"),
        ("source_row_index", "Integer [Indexed]", ""),
        ("experiment_name", "String(100) [Indexed]", ""),
        ("investigation", "String(100) [Indexed]", ""),
        ("epistemic_status", "String(20) [OBSERVED/INFERRED]", ""),
        ("fuel", "String(100) [Indexed]", ""),
        ("oxygen_percentage", "Float [Indexed]", ""),
        ("pressure_kpa", "Float [Indexed]", ""),
        ("flow_velocity_cms", "Float [Indexed]", ""),
        ("gravity_level", "String(50) [Microgravity]", ""),
        ("outcome", "String(50) [sustained/exting.]", ""),
        ("raw_data", "JSON (Fila Original Completa)", ""),
        ("metadata_info", "JSON (Auditoría/Notas)", ""),
        ("created_at / updated_at", "DateTime (UTC)", ""),
    ]
    draw_table_card(70, 70, 480, 460, "evidences", "Ensayos Experimentales Individuales", "3,798 Experimentos", col_ev, ev_fields)

    # Tabla 3: EXPERIMENT_DOCUMENTS
    doc_fields = [
        ("id", "Integer (Autoincrement)", "PK"),
        ("evidence_id", "Integer (FK evidences.id, Nullable)", "FK"),
        ("experiment_name", "String(100) [Indexed]", ""),
        ("investigation", "String(100) [Indexed]", ""),
        ("original_filename", "String(255)", ""),
        ("file_type", "String(20) [pdf, docx, pptx, json]", ""),
        ("file_size_bytes", "Integer", ""),
        ("sha256", "String(64) [Indexed]", ""),
        ("total_pages", "Integer (Conteo Oficial)", ""),
        ("total_chunks", "Integer (Fragmentos RAG)", ""),
        ("title", "String(255)", ""),
        ("description", "Text (Resumen Ejecutivo)", ""),
        ("created_at", "DateTime (UTC)", ""),
    ]
    draw_table_card(680, 560, 470, 390, "experiment_documents", "Documentos Técnicos y Reportes NASA", "44 Documentos", col_doc, doc_fields)

    # Tabla 4: DOCUMENT_CHUNKS
    chk_fields = [
        ("id", "Integer (Autoincrement)", "PK"),
        ("document_id", "Integer (FK experiment_documents)", "FK"),
        ("chunk_index", "Integer [Indexed]", ""),
        ("page_number", "Integer [Página Exacta Citada]", ""),
        ("content", "Text (Texto Limpio RAG)", ""),
        ("char_count", "Integer (Tamaño de Fragmento)", ""),
        ("created_at", "DateTime (UTC)", ""),
    ]
    draw_table_card(1280, 560, 450, 270, "document_chunks", "Fragmentos Vectorizables con Citas", "4,225 Chunks RAG", col_chk, chk_fields)

    # 3. FLECHAS Y RELACIONES

    # Relación 1: dataset_files -> evidences (1 a N)
    arrow1 = patches.FancyArrowPatch((280, 560), (280, 530),
                                     arrowstyle='-|>', mutation_scale=20,
                                     color=col_ds, linewidth=2.5, zorder=5)
    ax.add_patch(arrow1)
    # Badge relación 1 a N
    ax.text(295, 545, "1 : N (CASCADE)", fontsize=10, fontweight='bold', color=col_ds, zorder=6)

    # Relación 2: evidences -> experiment_documents (1 a N vinculación)
    # Conexión curvada entre evidences y experiment_documents
    conn_style_2 = "angle,angleA=0,angleB=90,rad=15"
    arrow2 = patches.FancyArrowPatch((550, 450), (680, 750),
                                     connectionstyle="arc3,rad=-0.15",
                                     arrowstyle='-|>', mutation_scale=20,
                                     color=col_ev, linewidth=2.5, linestyle='--', zorder=5)
    ax.add_patch(arrow2)
    ax.text(560, 600, "1 : N (Vinculación Técnica\npor evidence_id o test_id)", 
            fontsize=10, fontweight='bold', color=col_ev, zorder=6,
            bbox=dict(boxstyle="round,pad=4", facecolor='#1E293B', edgecolor=col_ev, alpha=0.9))

    # Relación 3: experiment_documents -> document_chunks (1 a N)
    arrow3 = patches.FancyArrowPatch((1150, 700), (1280, 700),
                                     arrowstyle='-|>', mutation_scale=20,
                                     color=col_doc, linewidth=2.5, zorder=5)
    ax.add_patch(arrow3)
    ax.text(1215, 715, "1 : N (CASCADE)", ha='center', fontsize=10, fontweight='bold', color=col_doc, zorder=6)

    # 4. PANEL INFORMATIVO INFERIOR (Métricas y Beneficios de la Arquitectura)
    info_box = patches.FancyBboxPatch((600, 70), 1130, 460, boxstyle="round,pad=8,rounding_size=16",
                                       facecolor='#0F172A', edgecolor='#334155', linewidth=1.5, zorder=2)
    ax.add_patch(info_box)

    # Título panel
    ax.text(630, 490, "CAPACIDADES INTEGRADAS DEL SISTEMA RAG & ANÁLISIS DE DATOS", 
            fontsize=14, fontweight='bold', color='#38BDF8', zorder=4)

    # Métricas destacadas en cuadrícula de tarjetas
    metric_cards = [
        (630, 370, 250, 95, "3,798", "EXPERIMENTOS NASA", "10 Campañas Microgravedad", col_ev),
        (900, 370, 250, 95, "44", "DOCUMENTOS TÉCNICOS", "PDFs, DOCXs, PPTXs, JSON", col_doc),
        (1170, 370, 250, 95, "4,225", "CHUNKS CON PÁGINA", "Citas científicas verificables", col_chk),
        (1440, 370, 250, 95, "100%", "HONESTIDAD EPISTÉMICA", "Cero vs no reportado (auditado)", col_ds),
    ]

    for mx, my, mw, mh, num, label, sub, color in metric_cards:
        m_card = patches.FancyBboxPatch((mx, my), mw, mh, boxstyle="round,pad=6,rounding_size=10",
                                        facecolor='#1E293B', edgecolor=color, linewidth=1.5, zorder=3)
        ax.add_patch(m_card)
        ax.text(mx + mw/2, my + mh - 25, num, ha='center', va='center', fontsize=22, fontweight='bold', color=color, zorder=4)
        ax.text(mx + mw/2, my + mh - 55, label, ha='center', va='center', fontsize=10, fontweight='bold', color=c_text_white, zorder=4)
        ax.text(mx + mw/2, my + mh - 75, sub, ha='center', va='center', fontsize=8.5, color=c_text_muted, zorder=4)

    # Puntos clave explicativos
    key_points = [
        ("Base Tabular Científica (100% de ensayos):", "Unifica los 1,219 ensayos de 'fireguard_master_experiments.csv' y las tablas de CFI-G (1860), FLEX (548), BASS (348), FLEX-2 (320), BASS-II (258), SAME-R (218), BRE (122), E-FIELD (42), SAFFIRE (42) y SAME (16). Cada fila tiene su ID individual."),
        ("Indexación RAG con Citación Exacta:", "Los 25 documentos de 'rag_docs' están segmentados por página exacta. Curie puede citar el reporte oficial ('PSI-25_BASS-II Summary Report.pdf') indicando el número de página donde se demostró el hallazgo."),
        ("Vinculación Bidireccional de Evidencia:", "Cada documento técnico está conectado a su ID de experimento ('BRE-19039-01', 'BASS2-BHA-B1', etc.) permitiendo cruzar instantáneamente datos numéricos con la explicación teórica del paper."),
        ("Modelos de Transferencia y Simulación:", "Incluye tablas analíticas de ranking por hábitat espacial ('habitat_investigations_ranking.json'), matriz de simulación 3D para Three.js y envolvente de gravedad parcial (Luna/Marte).")
    ]

    for j, (p_title, p_desc) in enumerate(key_points):
        py = 320 - (j * 62)
        ax.text(630, py, p_title, fontsize=11, fontweight='bold', color='#F8FAFC', zorder=4)
        ax.text(630, py - 20, p_desc, fontsize=9.5, color=c_text_muted, zorder=4, 
                wrap=True, linespacing=1.3)

    plt.tight_layout()
    plt.savefig(output_path, dpi=200, bbox_inches='tight', facecolor=fig.get_facecolor(), edgecolor='none')
    if secondary_path:
        shutil.copyfile(output_path, secondary_path)
    plt.close()
    print(f"Diagrama guardado exitosamente en: {output_path}")

if __name__ == '__main__':
    workspace_img = Path("diagrama_base_de_datos.png").resolve()
    # Artifact directory path
    artifact_dir = Path(r"C:\Users\PROBOOK\.gemini\antigravity\brain\65b768df-86ae-46cb-8574-cad9a2ee9df8")
    artifact_img = artifact_dir / "diagrama_base_de_datos.png"
    draw_database_diagram(str(workspace_img), str(artifact_img))
