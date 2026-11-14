import json
import logging
import re
from pathlib import Path
from typing import Optional, Any
from sqlalchemy.orm import Session

from app.database.connection import SessionLocal
from app.models.dataset_file import DatasetFile
from app.models.evidence import Evidence
from app.models.experiment_document import ExperimentDocument, DocumentChunk
from app.data_import.processor import load_tabular_file
from app.data_import.inspection import inspect_source_file
from app.data_import.document_processor import (
    compute_sha256,
    sanitize_surrogates,
    extract_document_pages,
    chunk_document_pages
)

logger = logging.getLogger(__name__)

# Rutas estándar del proyecto
BACKEND_DIR = Path(__file__).resolve().parents[2]
WORKSPACE_DIR = BACKEND_DIR.parent
DATA_SCIENCE_DIR = WORKSPACE_DIR / "data-science" / "data"

# Mapeo canónico de IDs de PSI a nombres de investigación/campaña
PSI_TO_INV_MAP = {
    "PSI-20": "BRE",
    "PSI-22": "E-FIELD",
    "PSI-25": "BASS-II",
    "PSI-26": "BASS",
    "PSI-68": "FLEX-2",
    "PSI-69": "FLEX",
    "PSI-99": "SAFFIRE-II",
    "PSI-101": "SAME-R",
    "PSI-102": "SAME",
    "PSI-159": "CFI-G",
}


def sanitize_val(val: Any) -> Any:
    if val is None or (isinstance(val, float) and (val != val or val == float('inf') or val == float('-inf'))):
        return None
    s = str(val).strip()
    if s.lower() in ("nan", "none", "null", "n/a", "no reportado", "unreported", ""):
        return None
    return s


def parse_float(val: Any) -> Optional[float]:
    s = sanitize_val(val)
    if s is None:
        return None
    try:
        return float(s)
    except (ValueError, TypeError):
        return None


def ingest_tabular_csv(
    file_path: Path,
    investigation_default: str,
    db: Session
) -> tuple[int, int]:
    """
    Ingesta un archivo CSV con múltiples experimentos:
    - Crea/recupera el DatasetFile con SHA-256.
    - Crea un registro de Evidence por cada fila (ID por experimento, NO por archivo).
    - Normaliza test_id/experiment_name, fuel, O2%, presión, gravedad, outcome, etc.
    Retorna: (dataset_id, count_evidences_created)
    """
    if not file_path.exists():
        logger.warning(f"Archivo tabular no encontrado: {file_path}")
        return 0, 0

    content = file_path.read_bytes()
    sha256_hash = compute_sha256(content)

    df = load_tabular_file(str(file_path))
    df.columns = [str(c).strip() for c in df.columns]

    dataset = db.query(DatasetFile).filter(DatasetFile.sha256 == sha256_hash).first()
    if not dataset:
        dataset = DatasetFile(
            original_filename=file_path.name,
            stored_filename=file_path.name,
            extension=file_path.suffix.lower(),
            size_bytes=len(content),
            sha256=sha256_hash,
            status="valid",
            rows=len(df),
            columns_count=len(df.columns),
            report={"auto_ingest": True, "source_path": str(file_path)}
        )
        db.add(dataset)
        db.commit()
        db.refresh(dataset)

    # 2. Ingestar cada fila como Evidence individual (id por experimento)
    evidences_created = 0
    cols = list(df.columns)
    cols_lower = {str(c).lower(): str(c) for c in df.columns}

    # Detectar columna de ID de experimento
    exp_col = None
    for cand in ["test_id", "test", "experiment_name", "sample_id", "flame type", "run_id", "id_prueba"]:
        if cand in cols_lower:
            exp_col = cols_lower[cand]
            break

    # Detectar columna de investigación/campaña
    inv_col = None
    for cand in ["investigation", "campaña", "campaign", "investigacion"]:
        if cand in cols_lower:
            inv_col = cols_lower[cand]
            break

    # Detectar columna de combustible
    fuel_col = None
    for cand in ["fuel", "combustible", "material", "sample_fuel", "emulated_material"]:
        if cand in cols_lower:
            fuel_col = cols_lower[cand]
            break

    # Detectar columna de O2
    o2_col = None
    for cand in ["oxygen_percentage", "xo2 before test", "oxigeno", "o2", "o2_pct", "conc_o2"]:
        if cand in cols_lower:
            o2_col = cols_lower[cand]
            break

    # Detectar columna de presión
    pres_col = None
    for cand in ["pressure_kpa", "approx p (bar)", "presion", "pressure", "p_kpa"]:
        if cand in cols_lower:
            pres_col = cols_lower[cand]
            break

    # Detectar columna de flujo
    flow_col = None
    for cand in ["flow_velocity_cms", "flujo", "flow", "airflow", "velocity"]:
        if cand in cols_lower:
            flow_col = cols_lower[cand]
            break

    # Detectar gravedad
    grav_col = None
    for cand in ["gravity_level", "gravedad", "gravity"]:
        if cand in cols_lower:
            grav_col = cols_lower[cand]
            break

    # Detectar outcome
    out_col = None
    for cand in ["outcome", "resultado", "self-ext or flow term", "cool flame?", "flame_state"]:
        if cand in cols_lower:
            out_col = cols_lower[cand]
            break

    # Detectar notas
    notes_col = None
    for cand in ["notes", "notas", "comentarios", "description"]:
        if cand in cols_lower:
            notes_col = cols_lower[cand]
            break

    for idx, row in df.iterrows():
        raw_row = {}
        for col in cols:
            raw_row[col] = sanitize_val(row[col])

        # Nombre del experimento
        if exp_col and raw_row.get(exp_col):
            exp_name = str(raw_row[exp_col])
        else:
            exp_name = f"{investigation_default}-R{idx + 1}"

        # Comprobar si ya existe este experimento para este dataset
        existing_ev = db.query(Evidence).filter(
            Evidence.dataset_file_id == dataset.id,
            Evidence.source_row_index == int(idx)
        ).first()

        if existing_ev:
            continue

        # Investigación dinámica por fila si existe en el CSV
        if inv_col and raw_row.get(inv_col):
            inv_val = str(raw_row[inv_col]).strip()
        else:
            inv_val = investigation_default

        # Gravedad
        if grav_col and raw_row.get(grav_col):
            grav_val = str(raw_row[grav_col]).strip()
        else:
            grav_val = "Microgravity"

        # Normalizar combustible
        fuel = str(raw_row[fuel_col]) if fuel_col and raw_row.get(fuel_col) else None
        if not fuel and "emulated_material" in cols_lower and raw_row.get(cols_lower["emulated_material"]):
            fuel = str(raw_row[cols_lower["emulated_material"]])

        # Normalizar O2%
        o2_val = parse_float(raw_row.get(o2_col)) if o2_col else None
        if o2_val is not None:
            if 0.0 < o2_val <= 1.0:
                o2_val = round(o2_val * 100.0, 2)

        # Normalizar Presión (kPa)
        pres_val = parse_float(raw_row.get(pres_col)) if pres_col else None
        if pres_val is not None:
            if "bar" in (pres_col or "").lower() and pres_val < 10.0:
                pres_val = round(pres_val * 100.0, 2)

        # Normalizar Flujo
        flow_val = parse_float(raw_row.get(flow_col)) if flow_col else 0.0

        # Normalizar Desenlace (outcome)
        outcome_val = str(raw_row.get(out_col)).lower() if out_col and raw_row.get(out_col) else None
        if outcome_val:
            if "se" in outcome_val or "extin" in outcome_val:
                outcome_val = "extinguished"
            elif "sus" in outcome_val:
                outcome_val = "sustained"
            elif "ft" in outcome_val or "term" in outcome_val:
                outcome_val = "sustained"
            elif "unstable" in outcome_val:
                outcome_val = "unstable"

        notes_val = str(raw_row[notes_col]) if notes_col and raw_row.get(notes_col) else None

        ev = Evidence(
            dataset_file_id=dataset.id,
            source_row_index=int(idx),
            experiment_name=exp_name,
            investigation=inv_val,
            epistemic_status="OBSERVED",
            fuel=fuel,
            oxygen_percentage=o2_val,
            pressure_kpa=pres_val,
            flow_velocity_cms=flow_val,
            gravity_level=grav_val,
            outcome=outcome_val or "sustained",
            raw_data=raw_row,
            metadata_info={"auto_ingested": True, "source": file_path.name, "notes": notes_val}
        )
        db.add(ev)
        evidences_created += 1

    db.commit()
    return dataset.id, evidences_created


def ingest_document_file(
    file_path: Path,
    investigation: str,
    db: Session,
    title: Optional[str] = None
) -> int:
    """
    Ingesta un archivo PDF o documento técnico:
    - Extrae el texto página por página.
    - Genera fragmentos (chunks) preservando el número de página exacto.
    - Asocia el documento a su campaña/investigación y experimentos correspondientes.
    Retorna: ID del documento creado o existente
    """
    if not file_path.exists():
        logger.warning(f"Documento no encontrado: {file_path}")
        return 0

    content = file_path.read_bytes()
    sha256_hash = compute_sha256(content)

    existing_doc = db.query(ExperimentDocument).filter(
        ExperimentDocument.sha256 == sha256_hash
    ).first()

    # Si ya existía, verificar si necesita actualizar su vinculación a Evidence
    if existing_doc:
        if existing_doc.evidence_id is None or (existing_doc.experiment_name and existing_doc.experiment_name.endswith("-DOC")):
            lead_evidence = db.query(Evidence).filter(
                Evidence.investigation == investigation
            ).first()
            if lead_evidence:
                existing_doc.evidence_id = lead_evidence.id
                existing_doc.experiment_name = lead_evidence.experiment_name
                db.commit()
                logger.info(f"Documento ID {existing_doc.id} actualizado con Evidence ID {lead_evidence.id} ({lead_evidence.experiment_name})")
        return existing_doc.id

    # Buscar candidatos de Evidence para esta investigación
    candidate_evidences = db.query(Evidence).filter(
        Evidence.investigation == investigation
    ).all()

    file_type, pages = extract_document_pages(content, file_path.name)
    chunks_data = chunk_document_pages(pages, chunk_size=800, overlap=120)

    # Identificar el experimento más relevante para este documento
    best_ev = None
    if candidate_evidences:
        sample_text = " ".join([p[1] for p in pages[:15]])
        for cand in candidate_evidences:
            if cand.experiment_name:
                # Comprobar mención directa en nombre de archivo o primeras páginas
                if cand.experiment_name in file_path.name or cand.experiment_name in sample_text:
                    best_ev = cand
                    break
        if not best_ev:
            best_ev = candidate_evidences[0]

    lead_id = best_ev.id if best_ev else None
    lead_name = best_ev.experiment_name if best_ev else f"{investigation}-01"

    doc = ExperimentDocument(
        original_filename=file_path.name,
        file_type=file_type,
        file_size_bytes=len(content),
        sha256=sha256_hash,
        total_pages=len(pages),
        total_chunks=len(chunks_data),
        evidence_id=lead_id,
        experiment_name=lead_name,
        investigation=investigation,
        title=title or file_path.stem.replace("_", " "),
        description=f"Documento técnico oficial de la investigación NASA {investigation} (experimento de referencia: {lead_name})."
    )
    db.add(doc)
    db.flush()

    for c in chunks_data:
        clean_chunk_content = sanitize_surrogates(c["content"])
        chunk_obj = DocumentChunk(
            document_id=doc.id,
            chunk_index=c["chunk_index"],
            page_number=c["page_number"],
            content=clean_chunk_content,
            char_count=len(clean_chunk_content)
        )
        db.add(chunk_obj)

    db.commit()
    db.refresh(doc)
    logger.info(f"Documento {file_path.name} indexado con éxito ({len(pages)} págs, {len(chunks_data)} chunks) -> Vinculado a {lead_name} (ID: {lead_id}).")
    return doc.id


def ingest_rag_docs_from_manifest(db: Session, results: dict[str, Any]) -> None:
    """
    Lee e ingesta todos los documentos descritos en rag_documents/manifest.json
    (o rag_docs/manifest.json) vinculando cada uno al experimento correspondiente.
    """
    manifest_paths = [
        WORKSPACE_DIR / "rag_documents" / "manifest.json",
        WORKSPACE_DIR / "rag_docs" / "manifest.json",
    ]

    manifest_file = None
    for mp in manifest_paths:
        if mp.exists():
            manifest_file = mp
            break

    if not manifest_file:
        logger.warning("No se encontró el archivo manifest.json en rag_documents ni rag_docs.")
        return

    try:
        manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    except Exception as e:
        logger.error(f"Error leyendo manifest.json: {e}")
        return

    logger.info(f"Manifest encontrado con {len(manifest)} documentos técnicos.")

    for item in manifest:
        inv_id = item.get("investigation_id", "")
        inv = PSI_TO_INV_MAP.get(inv_id, inv_id)
        filename = item.get("filename", "")
        rel_path = item.get("relative_path", "")

        file_candidate = WORKSPACE_DIR / rel_path
        if not file_candidate.exists():
            # Intentar a través de rag_docs
            if rel_path.startswith("rag_documents/"):
                suffix = rel_path.replace("rag_documents/", "")
                file_candidate = WORKSPACE_DIR / "rag_docs" / suffix

        if not file_candidate.exists():
            # Búsqueda por nombre en carpetas
            matches = list((WORKSPACE_DIR / "rag_documents").glob(f"**/{filename}"))
            if not matches:
                matches = list((WORKSPACE_DIR / "rag_docs").glob(f"**/{filename}"))
            if matches:
                file_candidate = matches[0]

        if file_candidate.exists():
            doc_id = ingest_document_file(file_candidate, inv, db, title=filename)
            if doc_id > 0:
                results["documents_ingested"].append({
                    "file": filename,
                    "investigation": inv,
                    "doc_id": doc_id,
                    "format": item.get("format", "")
                })
                results["total_documents_created"] += 1
        else:
            logger.warning(f"No se pudo resolver el archivo para el documento: {filename}")


def run_full_nasa_ingestion(db: Session) -> dict[str, Any]:
    """
    Ejecuta la ingesta completa de los datos de Jonathan (data-science):
    1. Asegura la creación de tablas en la base de datos SQLite.
    2. Ingesta todos los CSVs procesados (incluyendo fireguard_master_experiments con 1,219 experimentos).
    3. Ingesta los 25 documentos de rag_docs / rag_documents con vinculación a cada experimento y campaña.
    4. Ingesta análisis de ingeniería, diccionarios de datos y mapas de transferencia a la Tierra.
    """
    from app.database.base import Base
    from app.database.connection import engine
    Base.metadata.create_all(bind=engine)

    results = {
        "datasets_ingested": [],
        "documents_ingested": [],
        "total_evidences_created": 0,
        "total_documents_created": 0
    }

    base_data = DATA_SCIENCE_DIR
    if not base_data.exists():
        base_data = WORKSPACE_DIR / "data-science" / "data"

    logger.info(f"Iniciando ingesta de datos NASA desde: {base_data}")

    # ==========================================================
    # 1. TABULARES (CSVs) -> 1 Evidence por cada experimento
    # ==========================================================
    tabular_targets = [
        # Dataset maestro unificado con 1,219 experimentos individuales
        (base_data / "processed" / "fireguard_master_experiments.csv", "NASA-Master-Experiments"),
        # Datasets individuales limpios por campaña
        (base_data / "processed" / "psi_20_bre_clean.csv", "BRE"),
        (base_data / "processed" / "psi_22_efield_clean.csv", "E-FIELD"),
        (base_data / "processed" / "psi_25_bass2_clean.csv", "BASS-II"),
        (base_data / "processed" / "psi_26_bass_clean.csv", "BASS"),
        (base_data / "processed" / "psi_68_flex2_clean.csv", "FLEX-2"),
        (base_data / "processed" / "psi_69_flex_clean.csv", "FLEX"),
        (base_data / "processed" / "psi_159_cfig_clean.csv", "CFI-G"),
        (base_data / "processed" / "psi_saffire_clean.csv", "SAFFIRE-II"),
        (base_data / "processed" / "psi_same_clean.csv", "SAME-R"),
        (base_data / "raw" / "PSI-159" / "PSI-159_Experimental table_CFI-G_Normal Flames.csv", "CFI-G"),
        (base_data / "raw" / "PSI-159" / "PSI-159_Experimental table_CFI-G_Inverse Flames.csv", "CFI-G"),
        (base_data / "raw" / "PSI-20" / "PSI-20_Experimental table_ACME BRE.csv", "BRE"),
        (base_data / "processed" / "psi_20_bre_sessions.csv", "BRE"),
        (base_data / "processed" / "psi_24_catalog.csv", "NASA-PSI-Catalog"),
    ]

    for file_p, inv in tabular_targets:
        if file_p.exists():
            d_id, ev_count = ingest_tabular_csv(file_p, inv, db)
            results["datasets_ingested"].append({"file": file_p.name, "investigation": inv, "evidences": ev_count})
            results["total_evidences_created"] += ev_count

    # ==========================================================
    # 2. DOCUMENTOS RAG (rag_documents/manifest.json y rag_docs/)
    # ==========================================================
    ingest_rag_docs_from_manifest(db, results)

    # ==========================================================
    # 3. DICCIONARIOS, ANÁLISIS CIENTÍFICOS Y MODELOS ANALÍTICOS
    # ==========================================================
    analytical_targets = [
        # Diccionarios de datos de cada investigación
        (base_data / "processed" / "psi_20_bre_dictionary.json", "BRE", "Diccionario de Datos y Variables Técnicas BRE"),
        (base_data / "processed" / "psi_22_efield_dictionary.json", "E-FIELD", "Diccionario de Datos y Variables Técnicas E-FIELD"),
        (base_data / "processed" / "psi_25_bass2_dictionary.json", "BASS-II", "Diccionario de Datos y Variables BASS-II"),
        (base_data / "processed" / "psi_26_bass_dictionary.json", "BASS", "Diccionario de Datos y Variables BASS"),
        (base_data / "processed" / "psi_68_flex2_dictionary.json", "FLEX-2", "Diccionario de Datos y Variables FLEX-2"),
        (base_data / "processed" / "psi_69_flex_dictionary.json", "FLEX", "Diccionario de Datos y Variables FLEX"),
        (base_data / "processed" / "psi_159_cfig_dictionary.json", "CFI-G", "Diccionario de Datos y Variables CFI-G"),
        (base_data / "processed" / "psi_saffire_dictionary.json", "SAFFIRE-II", "Diccionario de Datos y Variables SAFFIRE"),
        (base_data / "processed" / "psi_same_dictionary.json", "SAME-R", "Diccionario de Datos y Variables SAME"),

        # Modelos analíticos avanzados desarrollados por ciencia de datos
        (base_data / "processed" / "habitat_investigations_ranking.json", "NASA-Habitat", "Ranking de Investigaciones según Similitud de Hábitat"),
        (base_data / "processed" / "partial_gravity_flammability_envelope.json", "NASA-Partial-Gravity", "Envolvente de Inflamabilidad en Gravedad Parcial Lunar"),
        (base_data / "processed" / "earth_benefits_transfer.json", "NASA-Earth-Benefits", "Matriz de Transferencia de Beneficios a la Tierra"),
        (base_data / "processed" / "flammability_simulation_matrix.json", "NASA-Simulation", "Matriz de Simulación de Inflamabilidad"),
        (base_data / "processed" / "fireguard_investigations_summary.json", "NASA-Summary", "Resumen Consolidado de Investigaciones NASA"),

        # Informes Científicos / EDA
        (WORKSPACE_DIR / "data-science" / "reports" / "PSI-20_DATA_ANALYSIS_REPORT.md", "BRE", "Informe de Análisis Exploratorio de Datos (EDA) ACME BRE"),
    ]

    for file_p, inv, title in analytical_targets:
        if file_p.exists():
            doc_id = ingest_document_file(file_p, inv, db, title)
            if doc_id > 0:
                results["documents_ingested"].append({"file": file_p.name, "investigation": inv, "doc_id": doc_id})
                results["total_documents_created"] += 1

    return results


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    db = SessionLocal()
    try:
        res = run_full_nasa_ingestion(db)
        print("Ingesta finalizada con éxito:")
        print(f"- Total evidencias creadas/procesadas: {res['total_evidences_created']}")
        print(f"- Total documentos técnicos creados/procesados: {res['total_documents_created']}")
        print(f"- Datasets procesados: {len(res['datasets_ingested'])}")
        print(f"- Documentos procesados: {len(res['documents_ingested'])}")
    finally:
        db.close()
