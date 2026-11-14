from typing import Optional, Any
from pydantic import BaseModel, Field


class ConditionItem(BaseModel):
    variable: str
    value: Any
    source: str = Field(..., description="'user' si lo mencionó el usuario, 'inferred' si fue deducido")


class DetectedConditions(BaseModel):
    fuel: Optional[str] = None
    oxygen_percentage: Optional[float] = None
    oxygen_level: Optional[str] = None
    pressure_kpa: Optional[float] = None
    flow_velocity: Optional[str] = None
    flow_level: Optional[str] = None
    gravity_level: Optional[str] = None
    items: list[ConditionItem] = []


class Claim(BaseModel):
    statement: str
    epistemic_status: str = Field(..., description="OBSERVED, INFERRED, PREDICTED o UNKNOWN")
    evidence_citations: list[str] = Field(default_factory=list, description="IDs o nombres de experimentos que sustentan la afirmación")


class DocumentCitation(BaseModel):
    document_name: str = Field(..., description="Nombre del archivo de reporte o paper")
    page_number: int = Field(..., description="Número de página o diapositiva exacta")
    snippet: str = Field(..., description="Fragmento textual relevante citado")
    experiment_name: Optional[str] = Field(None, description="Experimento asociado")
    evidence_id: Optional[int] = Field(None, description="ID del experimento asociado")


class EvidenceSummaryItem(BaseModel):
    evidence_id: int
    experiment_name: str
    investigation: Optional[str] = None
    relevance_score: float
    match_percentage: int = Field(default=100, description="Porcentaje de coincidencia del experimento con la consulta (0-100%)")
    key_variables: dict[str, Any]
    source_file: str
    source_row: int
    raw_data: dict[str, Any]


class AssistantAskRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=2,
        description="Pregunta libre o descripción de la situación de incendio (ej: 'Methane fire, lunar habitat, 30% oxygen')"
    )
    override_conditions: Optional[dict[str, Any]] = Field(
        default=None,
        description="Condiciones editadas por el usuario desde la interfaz ('+ Add information')"
    )
    max_evidence_count: int = Field(
        default=5,
        ge=1,
        le=15,
        description="Número máximo de experimentos citados como evidencia"
    )


class AssistantAskResponse(BaseModel):
    question: str
    detected_conditions: DetectedConditions
    sufficiency_status: str = Field(..., description="'SUFFICIENT', 'INSUFFICIENT' o 'NO_DATA'")
    confidence: str = Field(..., description="'HIGH', 'MEDIUM', 'LOW' o 'NO_DATA'")
    overall_match_percentage: int = Field(default=100, description="Porcentaje de coincidencia general con la descripción del usuario")
    plain_language_answer: str = Field(..., description="Respuesta clara en lenguaje natural para la tripulación")
    technical_view: str = Field(..., description="Detalle técnico y justificación física para ingenieros")
    outcome_tendency: Optional[str] = Field(
        default=None,
        description="Tendencia estimada de la llama ('sustained', 'unstable', 'extinguished', 'insufficient_data')"
    )
    claims: list[Claim] = Field(default_factory=list, description="Afirmaciones etiquetadas epistémicamente")
    evidence_used: list[EvidenceSummaryItem] = Field(default_factory=list, description="Experimentos de soporte")
    document_citations: list[DocumentCitation] = Field(default_factory=list, description="Citas textuales con número de página extraídas de PDFs y reportes de soporte")
    knowledge_gaps: list[str] = Field(default_factory=list, description="Avisos de vacío de datos o extrapolaciones no verificadas")
    model_used: str = Field(..., description="Modelo de Gemini que generó la respuesta o motor de respaldo")
    fallback_occurred: bool = False
    models_attempted: list[str] = []
