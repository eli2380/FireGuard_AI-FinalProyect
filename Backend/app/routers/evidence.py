from typing import Optional, Any
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_, cast, String, func

from app.database.connection import get_db
from app.models.dataset_file import DatasetFile
from app.models.evidence import Evidence
from app.schemas.evidence import (
    EvidenceRead,
    EvidenceDetail,
    EvidenceIngestReport
)
from app.services.evidence_service import ingest_dataset_evidences

router = APIRouter(prefix="/evidence", tags=["Evidence Intelligence"])

BASE_DIR = Path(__file__).resolve().parents[2]
RAW_DIR = BASE_DIR / "data" / "raw"


# ==================================================
# ESQUEMAS DE SOLICITUD Y RESPUESTA PARA CONSULTAS
# ==================================================

class EvidenceListResponse(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[EvidenceRead]


class VariableStats(BaseModel):
    variable: str
    data_type: str
    total_records: int
    unreported_count: int
    zeros_count: int
    distinct_sample_values: list[Any]
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    avg_value: Optional[float] = None


class DatasetVariablesSummary(BaseModel):
    dataset_id: Optional[int] = None
    total_evidences: int
    physical_variables: dict[str, dict[str, Any]]
    generic_columns: list[VariableStats]


class CompareRequest(BaseModel):
    evidence_ids: list[int] = Field(..., min_length=2, max_length=5, description="Lista de 2 a 5 IDs de evidencias a comparar")


class CompareResponse(BaseModel):
    compared_count: int
    evidences: list[EvidenceDetail]
    shared_variables: dict[str, Any]
    variable_matrix: list[dict[str, Any]]


class IngestEvidenceRequest(BaseModel):
    mapping: Optional[dict[str, str]] = Field(default=None, description="Mapeo personalizado de columnas origen -> campo normalizado")


# ==================================================
# 1. LISTADO Y FILTRADO GENÉRICO DE EVIDENCIAS
# ==================================================

@router.get("", response_model=EvidenceListResponse)
def list_and_filter_evidence(
    db: Session = Depends(get_db),
    # Búsqueda libre
    q: Optional[str] = Query(default=None, description="Término de búsqueda libre sobre textos y datos brutos"),
    # Filtro por dataset
    dataset_id: Optional[int] = Query(default=None, description="Filtrar por ID de dataset"),
    # Filtros científicos estándar
    investigation: Optional[str] = Query(default=None, description="Filtrar por investigación (BRE, FLEX, BASS, etc.)"),
    fuel: Optional[str] = Query(default=None, description="Filtrar por tipo de combustible"),
    gravity_level: Optional[str] = Query(default=None, description="Nivel de gravedad (microgravity, 1/6 g, 1 g)"),
    outcome: Optional[str] = Query(default=None, description="Resultado observado (sustained, unstable, extinguished)"),
    epistemic_status: Optional[str] = Query(default=None, description="OBSERVED, INFERRED, PREDICTED, UNKNOWN"),
    # Rangos numéricos
    min_oxygen: Optional[float] = Query(default=None, description="Concentración mínima de O2 (%)"),
    max_oxygen: Optional[float] = Query(default=None, description="Concentración máxima de O2 (%)"),
    min_pressure: Optional[float] = Query(default=None, description="Presión mínima en kPa"),
    max_pressure: Optional[float] = Query(default=None, description="Presión máxima en kPa"),
    min_flow: Optional[float] = Query(default=None, description="Velocidad de flujo mínima en cm/s"),
    max_flow: Optional[float] = Query(default=None, description="Velocidad de flujo máxima en cm/s"),
    # Filtro dinámico/genérico para columnas arbitrarias no estandarizadas
    raw_filter_key: Optional[str] = Query(default=None, description="Nombre de cualquier columna del archivo original"),
    raw_filter_value: Optional[str] = Query(default=None, description="Valor esperado para la columna indicada"),
    # Paginación
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0)
):
    query = db.query(Evidence)

    if dataset_id is not None:
        query = query.filter(Evidence.dataset_file_id == dataset_id)

    if investigation:
        query = query.filter(Evidence.investigation.ilike(f"%{investigation}%"))

    if fuel:
        query = query.filter(Evidence.fuel.ilike(f"%{fuel}%"))

    if gravity_level:
        query = query.filter(Evidence.gravity_level.ilike(f"%{gravity_level}%"))

    if outcome:
        query = query.filter(Evidence.outcome.ilike(f"%{outcome}%"))

    if epistemic_status:
        query = query.filter(Evidence.epistemic_status == epistemic_status.upper())

    # Filtros de rango
    if min_oxygen is not None:
        query = query.filter(Evidence.oxygen_percentage >= min_oxygen)
    if max_oxygen is not None:
        query = query.filter(Evidence.oxygen_percentage <= max_oxygen)

    if min_pressure is not None:
        query = query.filter(Evidence.pressure_kpa >= min_pressure)
    if max_pressure is not None:
        query = query.filter(Evidence.pressure_kpa <= max_pressure)

    if min_flow is not None:
        query = query.filter(Evidence.flow_velocity_cms >= min_flow)
    if max_flow is not None:
        query = query.filter(Evidence.flow_velocity_cms <= max_flow)

    # Filtro genérico sobre raw_data JSON (independiente de NASA)
    if raw_filter_key and raw_filter_value:
        # Búsqueda en JSON casteado a string para compatibilidad universal (PostgreSQL y SQLite)
        query = query.filter(
            cast(Evidence.raw_data, String).ilike(f'%"{raw_filter_key}"%: %{raw_filter_value}%')
        )

    # Búsqueda en texto libre
    if q:
        search_pattern = f"%{q}%"
        query = query.filter(
            or_(
                Evidence.experiment_name.ilike(search_pattern),
                Evidence.investigation.ilike(search_pattern),
                Evidence.fuel.ilike(search_pattern),
                Evidence.gravity_level.ilike(search_pattern),
                Evidence.outcome.ilike(search_pattern),
                cast(Evidence.raw_data, String).ilike(search_pattern)
            )
        )

    total = query.count()
    items = query.order_by(Evidence.id.asc()).offset(offset).limit(limit).all()

    return EvidenceListResponse(
        total=total,
        limit=limit,
        offset=offset,
        items=items
    )


# ==================================================
# 2. RESUMEN DE VARIABLES Y AUDITORÍA DE DATOS
# ==================================================

@router.get("/variables/summary", response_model=DatasetVariablesSummary)
def get_variables_summary(
    dataset_id: Optional[int] = Query(default=None, description="ID del dataset a inspeccionar (opcional)"),
    db: Session = Depends(get_db)
):
    query = db.query(Evidence)
    if dataset_id is not None:
        query = query.filter(Evidence.dataset_file_id == dataset_id)

    total_evidences = query.count()
    if total_evidences == 0:
        return DatasetVariablesSummary(
            dataset_id=dataset_id,
            total_evidences=0,
            physical_variables={},
            generic_columns=[]
        )

    evidences = query.all()

    # 1. Variables físicas normalizadas
    phys_summary: dict[str, dict[str, Any]] = {}
    for var_name, attr in [
        ("oxygen_percentage", "oxygen_percentage"),
        ("pressure_kpa", "pressure_kpa"),
        ("flow_velocity_cms", "flow_velocity_cms"),
    ]:
        vals = [getattr(e, attr) for e in evidences if getattr(e, attr) is not None]
        if vals:
            phys_summary[var_name] = {
                "count": len(vals),
                "min": float(min(vals)),
                "max": float(max(vals)),
                "avg": round(float(sum(vals) / len(vals)), 2)
            }
        else:
            phys_summary[var_name] = {"count": 0, "status": "unreported"}

    # Resumen categórico
    fuels = {e.fuel for e in evidences if e.fuel}
    outcomes = {e.outcome for e in evidences if e.outcome}
    gravities = {e.gravity_level for e in evidences if e.gravity_level}

    phys_summary["fuel_types"] = {"count": len(fuels), "distinct_values": sorted(list(fuels))}
    phys_summary["outcomes"] = {"count": len(outcomes), "distinct_values": sorted(list(outcomes))}
    phys_summary["gravity_levels"] = {"count": len(gravities), "distinct_values": sorted(list(gravities))}

    # 2. Columnas genéricas extraídas de raw_data
    all_keys: set[str] = set()
    for e in evidences:
        if isinstance(e.raw_data, dict):
            all_keys.update(e.raw_data.keys())

    generic_stats: list[VariableStats] = []
    for key in sorted(all_keys):
        unreported = 0
        zeros = 0
        numeric_vals = []
        samples = set()

        for e in evidences:
            if not isinstance(e.raw_data, dict):
                continue
            val = e.raw_data.get(key)
            if val is None or str(val).strip() == "":
                unreported += 1
            else:
                if str(val) in ("0", "0.0", 0, 0.0):
                    zeros += 1
                if len(samples) < 5:
                    samples.add(str(val))
                try:
                    num = float(val)
                    numeric_vals.append(num)
                except (ValueError, TypeError):
                    pass

        stat = VariableStats(
            variable=key,
            data_type="numeric" if len(numeric_vals) > len(evidences) * 0.7 else "text",
            total_records=total_evidences,
            unreported_count=unreported,
            zeros_count=zeros,
            distinct_sample_values=list(samples),
            min_value=min(numeric_vals) if numeric_vals else None,
            max_value=max(numeric_vals) if numeric_vals else None,
            avg_value=round(sum(numeric_vals) / len(numeric_vals), 2) if numeric_vals else None
        )
        generic_stats.append(stat)

    return DatasetVariablesSummary(
        dataset_id=dataset_id,
        total_evidences=total_evidences,
        physical_variables=phys_summary,
        generic_columns=generic_stats
    )


# ==================================================
# 3. COMPARAR EXPERIMENTOS (LADO A LADO)
# ==================================================

@router.post("/compare", response_model=CompareResponse)
def compare_evidences(
    payload: CompareRequest,
    db: Session = Depends(get_db)
):
    evidences = db.query(Evidence).filter(Evidence.id.in_(payload.evidence_ids)).all()

    if len(evidences) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Se solicitaron {len(payload.evidence_ids)} IDs, pero solo se encontraron {len(evidences)} en la base de datos."
        )

    # Armar lista de detalle
    evidence_details: list[EvidenceDetail] = []
    for e in evidences:
        detail = EvidenceDetail(
            id=e.id,
            dataset_file_id=e.dataset_file_id,
            source_row_index=e.source_row_index,
            experiment_name=e.experiment_name,
            investigation=e.investigation,
            epistemic_status=e.epistemic_status,
            fuel=e.fuel,
            oxygen_percentage=e.oxygen_percentage,
            pressure_kpa=e.pressure_kpa,
            flow_velocity_cms=e.flow_velocity_cms,
            gravity_level=e.gravity_level,
            outcome=e.outcome,
            raw_data=e.raw_data,
            metadata_info=e.metadata_info,
            created_at=e.created_at,
            updated_at=e.updated_at,
            original_filename=e.dataset_file.original_filename if e.dataset_file else None,
            dataset_sha256=e.dataset_file.sha256 if e.dataset_file else None
        )
        evidence_details.append(detail)

    # Identificar variables compartidas en raw_data
    all_raw_keys = set()
    for e in evidences:
        if isinstance(e.raw_data, dict):
            all_raw_keys.update(e.raw_data.keys())

    variable_matrix = []
    # Comparativa de variables clave
    standard_keys = [
        "investigation", "fuel", "oxygen_percentage",
        "pressure_kpa", "flow_velocity_cms", "gravity_level", "outcome"
    ]

    for key in standard_keys:
        row = {"variable": key, "category": "standard_physics"}
        for e in evidences:
            row[f"evidence_{e.id}"] = getattr(e, key, None)
        variable_matrix.append(row)

    for key in sorted(all_raw_keys):
        row = {"variable": key, "category": "raw_data"}
        for e in evidences:
            row[f"evidence_{e.id}"] = e.raw_data.get(key) if isinstance(e.raw_data, dict) else None
        variable_matrix.append(row)

    shared_summary = {
        "experiments": [e.experiment_name for e in evidences],
        "common_investigations": list({e.investigation for e in evidences if e.investigation}),
        "common_fuels": list({e.fuel for e in evidences if e.fuel})
    }

    return CompareResponse(
        compared_count=len(evidences),
        evidences=evidence_details,
        shared_variables=shared_summary,
        variable_matrix=variable_matrix
    )


# ==================================================
# 4. CONSULTA DETALLADA DE UNA EVIDENCIA
# ==================================================

@router.get("/{evidence_id}", response_model=EvidenceDetail)
def get_evidence_by_id(
    evidence_id: int,
    db: Session = Depends(get_db)
):
    evidence = db.query(Evidence).filter(Evidence.id == evidence_id).first()
    if evidence is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontró la evidencia con ID {evidence_id}."
        )

    return EvidenceDetail(
        id=evidence.id,
        dataset_file_id=evidence.dataset_file_id,
        source_row_index=evidence.source_row_index,
        experiment_name=evidence.experiment_name,
        investigation=evidence.investigation,
        epistemic_status=evidence.epistemic_status,
        fuel=evidence.fuel,
        oxygen_percentage=evidence.oxygen_percentage,
        pressure_kpa=evidence.pressure_kpa,
        flow_velocity_cms=evidence.flow_velocity_cms,
        gravity_level=evidence.gravity_level,
        outcome=evidence.outcome,
        raw_data=evidence.raw_data,
        metadata_info=evidence.metadata_info,
        created_at=evidence.created_at,
        updated_at=evidence.updated_at,
        original_filename=evidence.dataset_file.original_filename if evidence.dataset_file else None,
        dataset_sha256=evidence.dataset_file.sha256 if evidence.dataset_file else None
    )


# ==================================================
# 5. INGESTA / RE-PROCESAMIENTO DE EVIDENCIAS DE UN DATASET
# ==================================================

@router.post("/ingest/{dataset_id}", response_model=EvidenceIngestReport)
def ingest_evidence_for_dataset(
    dataset_id: int,
    payload: Optional[IngestEvidenceRequest] = None,
    db: Session = Depends(get_db)
):
    dataset = db.query(DatasetFile).filter(DatasetFile.id == dataset_id).first()
    if dataset is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontró el dataset con ID {dataset_id}."
        )

    file_path = RAW_DIR / dataset.stored_filename
    if not file_path.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El archivo original asociado no se encuentra en el almacenamiento."
        )

    custom_mapping = payload.mapping if payload else None
    report = ingest_dataset_evidences(
        dataset=dataset,
        file_path=file_path,
        db=db,
        custom_mapping=custom_mapping
    )

    return report
