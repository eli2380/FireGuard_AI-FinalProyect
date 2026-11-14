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
    - Normaliza test_id/experiment_name, fuel, O2%, presión, etc.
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

    # Detectar outcome
    out_col = None
    for cand in ["outcome", "resultado", "self-ext or flow term", "cool flame?", "flame_state"]:
        if cand in cols_lower:
            out_col = cols_lower[cand]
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

        # Normalizar combustible
        fuel = str(raw_row[fuel_col]) if fuel_col and raw_row.get(fuel_col) else None
        if not fuel and "emulated_material" in cols_lower and raw_row.get(cols_lower["emulated_material"]):
            fuel = str(raw_row[cols_lower["emulated_material"]])

        # Normalizar O2%
        o2_val = parse_float(raw_row.get(o2_col)) if o2_col else None
        if o2_val is not None:
            # Si viene en fracción molar (ej. 0.3939 -> 39.4%)
            if 0.0 < o2_val <= 1.0:
                o2_val = round(o2_val * 100.0, 2)

        # Normalizar Presión (kPa)
        pres_val = parse_float(raw_row.get(pres_col)) if pres_col else None
        if pres_val is not None:
            # Si viene en bar (ej. 0.94 bar -> 94.4 kPa)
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

        ev = Evidence(
            dataset_file_id=dataset.id,
            source_row_index=int(idx),
            experiment_name=exp_name,
            investigation=investigation_default,
            epistemic_status="OBSERVED",
            fuel=fuel,
            oxygen_percentage=o2_val,
            pressure_kpa=pres_val,
            flow_velocity_cms=flow_val,
            gravity_level="Microgravity",
            outcome=outcome_val or "sustained",
            raw_data=raw_row,
            metadata_info={"auto_ingested": True, "source": file_path.name}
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

    if existing_doc:
        logger.info(f"Documento ya registrado previamente: {file_path.name} (ID: {existing_doc.id})")
        return existing_doc.id

    # Buscar si hay un experimento representativo en la tabla Evidence para asociarlo
    lead_evidence = db.query(Evidence).filter(
        Evidence.investigation == investigation
    ).first()

    file_type, pages = extract_document_pages(content, file_path.name)
    chunks_data = chunk_document_pages(pages, chunk_size=800, overlap=120)

    doc = ExperimentDocument(
        original_filename=file_path.name,
        file_type=file_type,
        file_size_bytes=len(content),
        sha256=sha256_hash,
        total_pages=len(pages),
        total_chunks=len(chunks_data),
        evidence_id=lead_evidence.id if lead_evidence else None,
        experiment_name=lead_evidence.experiment_name if lead_evidence else f"{investigation}-DOC",
        investigation=investigation,
        title=title or file_path.stem.replace("_", " "),
        description=f"Documento técnico oficial de la investigación NASA {investigation}."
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
    logger.info(f"Documento {file_path.name} indexado con éxito ({len(pages)} págs, {len(chunks_data)} chunks).")
    return doc.id


def run_full_nasa_ingestion(db: Session) -> dict[str, Any]:
    """
    Ejecuta la ingesta completa de los datos de Jonathan (data-science):
    1. Crea tablas automáticamente si no existen en la base de datos.
    2. Ingesta CSVs procesados de PSI-20 (BRE), PSI-25 (BASS-II), PSI-159 (CFI-G) y el catálogo PSI 24.
    3. Ingesta PDFs y documentos conectándolos con su correspondiente investigación y experimentos.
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
        # Fallback a búsqueda local
        base_data = WORKSPACE_DIR / "data-science" / "data"

    logger.info(f"Iniciando ingesta de datos NASA desde: {base_data}")

    # ==========================================================
    # 1. TABULARES (CSVs) -> 1 Evidence por cada experimento
    # ==========================================================
    tabular_targets = [
        (base_data / "processed" / "psi_20_bre_clean.csv", "BRE"),
        (base_data / "processed" / "psi_25_bass2_clean.csv", "BASS-II"),
        (base_data / "processed" / "psi_26_bass_clean.csv", "BASS"),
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
    # 2. DOCUMENTOS (PDFs, DOCX, MD, JSON) -> Conectados a su experimento/investigación
    # ==========================================================
    doc_targets = [
        # PSI-20 (ACME BRE)
        (base_data / "raw" / "PSI-20" / "BRE_final_report_20220201.pdf", "BRE", "Reporte Final de la Investigación ACME BRE"),
        (base_data / "raw" / "PSI-20" / "BRE_data_interpretation_20220804.pdf", "BRE", "Guía de Interpretación de Datos BRE"),
        (base_data / "raw" / "PSI-20" / "ACME CSSCI paper 20220402.pdf", "BRE", "Artículo Científico ACME CSSCI"),
        (base_data / "raw" / "PSI-20" / "ACME_non-imaging_data_file_description.pdf", "BRE", "Descripción de Sensores No Ópticos ACME"),
        (base_data / "raw" / "PSI-20" / "ISS_Researchers_Guide_-_Combustion_In_Reduced_Gravity.pdf", "BRE", "Guía del Investigador ISS - Combustión en Gravedad Reducida (Manual Oficial NASA)"),
        (base_data / "raw" / "PSI-20" / "ACME-BRE_DoD.docx", "BRE", "Requisitos Operativos y Definición de Datos ACME BRE"),
        (base_data / "raw" / "PSI-20" / "ACME-BRE_Test_Summary.docx", "BRE", "Resumen Técnico de Ensayos Experimentales ACME BRE"),
        (base_data / "raw" / "PSI-20" / "i_Investigation.txt", "BRE", "Metadatos Oficiales de Investigación ACME BRE"),
        (base_data / "processed" / "psi_20_bre_dictionary.json", "BRE", "Diccionario de Datos y Variables Técnicas BRE"),

        # PSI-25 (BASS-II)
        (base_data / "raw" / "PSI-25" / "SRD_BASS-II.pdf", "BASS-II", "Documento de Requisitos Científicos (SRD) BASS-II"),
        (base_data / "raw" / "PSI-25" / "BASS-II Summary Report.pdf", "BASS-II", "Reporte de Síntesis de Resultados BASS-II"),
        (base_data / "raw" / "PSI-25" / "BASS-II data FAQ.docx", "BASS-II", "Guía y Preguntas Frecuentes de Datos BASS-II"),
        (base_data / "raw" / "PSI-25" / "i_Investigation.txt", "BASS-II", "Metadatos Oficiales de Investigación BASS-II"),
        (base_data / "processed" / "psi_25_bass2_dictionary.json", "BASS-II", "Diccionario de Datos y Variables BASS-II"),

        # PSI-26 (BASS)
        (base_data / "raw" / "PSI-26" / "SRD_BASS.pdf", "BASS", "Documento de Requisitos Científicos (SRD) BASS-I"),
        (base_data / "raw" / "PSI-26" / "CI US National Meeting-BASS SIBAL talk.pdf", "BASS", "Presentación Nacional CI - Ensayos BASS SIBAL"),
        (base_data / "raw" / "PSI-26" / "ISS Denver 2013-BASS.pdf", "BASS", "Resultados de Vuelo en ISS - Misión BASS Denver"),
        (base_data / "raw" / "PSI-26" / "i_Investigation.txt", "BASS", "Metadatos Oficiales de Investigación BASS-I"),

        # PSI-159 (ACME CFI-G)
        (base_data / "raw" / "PSI-159" / "PSI-159_Reports_FinalRpt_ACME.CFI-G.pdf", "CFI-G", "Reporte Final ACME Cool Flames with Gases (CFI-G)"),
        (base_data / "raw" / "PSI-159" / "i_Investigation.txt", "CFI-G", "Metadatos Oficiales de Investigación ACME CFI-G"),

        # Informes Científicos / EDA
        (WORKSPACE_DIR / "data-science" / "reports" / "PSI-20_DATA_ANALYSIS_REPORT.md", "BRE", "Informe de Análisis Exploratorio de Datos (EDA) ACME BRE"),
    ]

    for file_p, inv, title in doc_targets:
        if file_p.exists():
            doc_id = ingest_document_file(file_p, inv, db, title)
            if doc_id > 0:
                results["documents_ingested"].append({"file": file_p.name, "investigation": inv, "doc_id": doc_id})
                results["total_documents_created"] += 1

    return results


if __name__ == "__main__":
    db = SessionLocal()
    try:
        res = run_full_nasa_ingestion(db)
        print("Ingesta finalizada:", res)
    finally:
        db.close()
