from pathlib import Path
from typing import Optional, Any
import numpy as np
import pandas as pd
from sqlalchemy.orm import Session

from app.models.dataset_file import DatasetFile
from app.models.evidence import Evidence
from app.schemas.evidence import EvidenceIngestReport
from app.data_import.processor import load_tabular_file


DEFAULT_COLUMN_MAPPINGS = {
    "experiment_name": ["experimento", "experiment", "test_id", "sample_id", "sample", "run_id", "ensayo", "id_prueba"],
    "investigation": ["investigation", "investigacion", "campana", "mission", "mision", "project", "programa"],
    "fuel": ["fuel", "combustible", "material", "sample_fuel", "sustancia"],
    "oxygen_percentage": ["oxigeno", "oxygen", "o2", "o2_pct", "o2_percentage", "conc_o2"],
    "pressure_kpa": ["presion", "pressure", "p_kpa", "presion_kpa", "press"],
    "flow_velocity_cms": ["flujo", "flow", "airflow", "velocity", "flujo_aire", "flow_rate_cms", "flow_velocity"],
    "gravity_level": ["gravedad", "gravity", "gravity_level", "g_level", "g"],
    "outcome": ["resultado", "outcome", "result", "flame_state", "estado_llama", "estado", "observacion"],
}


def sanitize_value(val: Any) -> Any:
    """Convierte tipos numpy/pandas a tipos estándar serializables en JSON, distinguiendo null de cero."""
    if pd.isna(val) or val is None:
        return None
    if isinstance(val, (np.floating, float)):
        if np.isnan(val) or np.isinf(val):
            return None
        return float(val)
    if isinstance(val, (np.integer, int)):
        return int(val)
    if isinstance(val, (np.bool_, bool)):
        return bool(val)
    s = str(val).strip()
    if s.lower() in ("nan", "none", "null", "n/a", "no reportado", "unreported", ""):
        return None
    return s


def parse_numeric(val: Any) -> Optional[float]:
    """Intenta extraer un float válido; si no es posible o es None, retorna None."""
    sanitized = sanitize_value(val)
    if sanitized is None:
        return None
    try:
        return float(sanitized)
    except (ValueError, TypeError):
        return None


def resolve_column_mapping(columns: list[str], custom_mapping: Optional[dict[str, str]] = None) -> dict[str, str]:
    """Asocia columnas del dataset con campos normalizados del modelo Evidence."""
    resolved: dict[str, str] = {}
    normalized_cols = {str(c).strip().lower(): str(c) for c in columns}

    if custom_mapping:
        for target_field, source_col in custom_mapping.items():
            if source_col in columns:
                resolved[target_field] = source_col
            elif source_col.strip().lower() in normalized_cols:
                resolved[target_field] = normalized_cols[source_col.strip().lower()]

    for target_field, candidates in DEFAULT_COLUMN_MAPPINGS.items():
        if target_field in resolved:
            continue
        for candidate in candidates:
            # Coincidencia exacta insensible a mayúsculas
            if candidate in normalized_cols:
                resolved[target_field] = normalized_cols[candidate]
                break
            # Coincidencia parcial (subcadena)
            matched = next((orig for norm, orig in normalized_cols.items() if candidate in norm), None)
            if matched:
                resolved[target_field] = matched
                break

    return resolved


def ingest_dataset_evidences(
    dataset: DatasetFile,
    file_path: Path,
    db: Session,
    custom_mapping: Optional[dict[str, str]] = None
) -> EvidenceIngestReport:
    """
    Lee las filas de un dataset, genera instancias del modelo Evidence conservando
    íntegros los datos originales en JSON, distingue ceros de valores no reportados
    y los almacena asociados a su archivo fuente.
    """
    df = load_tabular_file(str(file_path))
    columns = [str(c) for c in df.columns]
    mapping = resolve_column_mapping(columns, custom_mapping)

    evidences_to_create: list[Evidence] = []
    total_unreported = 0
    total_zeros = 0

    for idx, row in df.iterrows():
        raw_row_dict: dict[str, Any] = {}
        unreported_cols: list[str] = []
        zero_cols: list[str] = []

        for col in columns:
            raw_val = row[col]
            cleaned_val = sanitize_value(raw_val)
            raw_row_dict[col] = cleaned_val

            if cleaned_val is None:
                unreported_cols.append(col)
                total_unreported += 1
            elif cleaned_val == 0 or cleaned_val == 0.0 or cleaned_val == "0":
                zero_cols.append(col)
                total_zeros += 1

        # Extracción de campos normalizados
        exp_col = mapping.get("experiment_name")
        exp_name = str(raw_row_dict[exp_col]) if exp_col and raw_row_dict.get(exp_col) is not None else f"{dataset.original_filename}#R{idx + 1}"

        inv_col = mapping.get("investigation")
        investigation = str(raw_row_dict[inv_col]) if inv_col and raw_row_dict.get(inv_col) is not None else None

        fuel_col = mapping.get("fuel")
        fuel = str(raw_row_dict[fuel_col]) if fuel_col and raw_row_dict.get(fuel_col) is not None else None

        o2_col = mapping.get("oxygen_percentage")
        o2 = parse_numeric(raw_row_dict.get(o2_col)) if o2_col else None

        pres_col = mapping.get("pressure_kpa")
        pres = parse_numeric(raw_row_dict.get(pres_col)) if pres_col else None

        flow_col = mapping.get("flow_velocity_cms")
        flow = parse_numeric(raw_row_dict.get(flow_col)) if flow_col else None

        grav_col = mapping.get("gravity_level")
        gravity = str(raw_row_dict[grav_col]) if grav_col and raw_row_dict.get(grav_col) is not None else None

        out_col = mapping.get("outcome")
        outcome = str(raw_row_dict[out_col]) if out_col and raw_row_dict.get(out_col) is not None else None

        metadata_info = {
            "source_file": dataset.original_filename,
            "source_row": int(idx),
            "unreported_fields": unreported_cols,
            "zero_fields": zero_cols,
            "detected_mappings": mapping
        }

        evidence = Evidence(
            dataset_file_id=dataset.id,
            source_row_index=int(idx),
            experiment_name=exp_name,
            investigation=investigation,
            epistemic_status="OBSERVED",
            fuel=fuel,
            oxygen_percentage=o2,
            pressure_kpa=pres,
            flow_velocity_cms=flow,
            gravity_level=gravity,
            outcome=outcome,
            raw_data=raw_row_dict,
            metadata_info=metadata_info
        )
        evidences_to_create.append(evidence)

    # Eliminar evidencias previas de este dataset si se está re-ingiriendo
    db.query(Evidence).filter(Evidence.dataset_file_id == dataset.id).delete()

    db.add_all(evidences_to_create)
    db.commit()

    return EvidenceIngestReport(
        dataset_id=dataset.id,
        total_rows_processed=len(df),
        evidences_created=len(evidences_to_create),
        detected_columns=columns,
        mapped_fields=mapping,
        unreported_values_count=total_unreported,
        zero_values_count=total_zeros
    )
