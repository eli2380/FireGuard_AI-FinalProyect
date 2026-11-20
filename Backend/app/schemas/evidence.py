from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel, ConfigDict, Field


class EvidenceBase(BaseModel):
    experiment_name: Optional[str] = Field(default=None, description="Identificador del experimento/ensayo (ej. BRE-01)")
    investigation: Optional[str] = Field(default=None, description="Investigación o programa científico (BRE, FLEX, BASS, etc.)")
    epistemic_status: str = Field(default="OBSERVED", description="OBSERVED, INFERRED, PREDICTED, UNKNOWN")
    fuel: Optional[str] = Field(default=None, description="Combustible utilizado")
    oxygen_percentage: Optional[float] = Field(default=None, description="Porcentaje de concentración de O2")
    pressure_kpa: Optional[float] = Field(default=None, description="Presión ambiental en kPa")
    flow_velocity_cms: Optional[float] = Field(default=None, description="Velocidad del flujo de aire en cm/s")
    gravity_level: Optional[str] = Field(default=None, description="Nivel de gravedad (microgravity, 1/6 g, 1 g)")
    outcome: Optional[str] = Field(default=None, description="Resultado (sustained, unstable, extinguished)")
    raw_data: dict[str, Any] = Field(default_factory=dict, description="Copia íntegra de la fila original en formato clave-valor")
    metadata_info: Optional[dict[str, Any]] = Field(default=None, description="Metadatos de calidad, unidades y auditoría")


class EvidenceCreate(EvidenceBase):
    dataset_file_id: int
    source_row_index: int


class EvidenceUpdate(BaseModel):
    experiment_name: Optional[str] = None
    investigation: Optional[str] = None
    epistemic_status: Optional[str] = None
    fuel: Optional[str] = None
    oxygen_percentage: Optional[float] = None
    pressure_kpa: Optional[float] = None
    flow_velocity_cms: Optional[float] = None
    gravity_level: Optional[str] = None
    outcome: Optional[str] = None
    metadata_info: Optional[dict[str, Any]] = None


class EvidenceRead(EvidenceBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    dataset_file_id: int
    source_row_index: int
    created_at: datetime
    updated_at: datetime


class EvidenceDetail(EvidenceRead):
    original_filename: Optional[str] = None
    dataset_sha256: Optional[str] = None


class EvidenceIngestReport(BaseModel):
    dataset_id: int
    total_rows_processed: int
    evidences_created: int
    detected_columns: list[str]
    mapped_fields: dict[str, str]
    unreported_values_count: int
    zero_values_count: int
