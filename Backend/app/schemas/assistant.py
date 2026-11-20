from typing import Optional, Any
from pydantic import BaseModel, Field


class ConditionItem(BaseModel):
    variable: str
    value: Any
    source: str = Field(..., description="'user' si lo mencionó el usuario, 'inferred' si fue deducido")


class DetectedConditions(BaseModel):
    investigation: Optional[str] = Field(None, description="Nombre de la investigación oficial (ej: 'CFI-G', 'BRE', 'BASS-II')")
    investigation_psi_id: Optional[str] = Field(None, description="Identificador PSI de la NASA (ej: 'PSI-159', 'PSI-20')")
    fuel: Optional[str] = None
    oxygen_percentage: Optional[float] = None
    oxygen_level: Optional[str] = None
    pressure_kpa: Optional[float] = None
    pressure_level: Optional[str] = None
    flow_velocity: Optional[str] = None
    flow_level: Optional[str] = None
    gravity_level: Optional[str] = None
    outcome_filter: Optional[str] = None  # 'extinguished', 'sustained', 'unstable', 'low_combustion'
    safety_pillar: Optional[str] = None  # Prevention, Detection, Suppression
    requested_count: Optional[int] = Field(None, description="Cantidad exacta de experimentos o investigaciones solicitada por el usuario")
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


class ChartDataPoint(BaseModel):
    label: str
    value: float
    secondary_value: Optional[float] = None
    category: Optional[str] = None
    experiment_id: Optional[int] = None
    notes: Optional[str] = None


class UIAction(BaseModel):
    action_type: str = Field(..., description="'SHOW_CHART', 'UPDATE_FILTERS', 'HIGHLIGHT_EXPERIMENTS', 'PROMPT_REPORT'")
    chart_type: Optional[str] = Field(None, description="'BAR_COMPARISON', 'SCATTER_CONDITION_MAP', 'RADAR_PARAMETERS', 'PIE_OUTCOME'")
    title: Optional[str] = None
    description: Optional[str] = None
    x_label: Optional[str] = None
    y_label: Optional[str] = None
    data_points: list[ChartDataPoint] = Field(default_factory=list)
    applied_filters: dict[str, Any] = Field(default_factory=dict)


class ResearchIdea(BaseModel):
    title: str = Field(..., description="Título de la propuesta o línea de investigación")
    target_area: str = Field(..., description="Área científica/técnica del usuario (e.g. Computación, Química, Materiales)")
    problem_statement: str = Field(..., description="Desafío que aborda respecto al fuego en microgravedad")
    methodology: str = Field(..., description="Enfoque tecnológico o metodológico sugerido")
    nasa_connection: str = Field(..., description="Cómo se conecta directamente con los experimentos de NASA analizados")


class AssistantAskRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        description="Pregunta libre, consulta por voz o respuesta del usuario"
    )
    session_id: Optional[str] = Field(
        default=None,
        description="ID de sesión para persistir historial y perfil"
    )
    language: str = Field(
        default="es",
        description="Idioma seleccionado ('es' o 'en')"
    )
    user_area: Optional[str] = Field(
        default=None,
        description="Área de estudio/trabajo del usuario (ej: 'Ingeniería en Computación', 'Química', 'Materiales')"
    )
    user_role: Optional[str] = Field(
        default=None,
        description="'student', 'professional', 'researcher'"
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
    session_id: Optional[str] = None
    language: str = "es"
    user_area: Optional[str] = None
    question: str
    detected_conditions: DetectedConditions
    active_filters: dict[str, Any] = Field(default_factory=dict, description="Filtros activos derivados del diálogo para el frontend")
    sufficiency_status: str = Field(..., description="'SUFFICIENT', 'INSUFFICIENT' o 'NO_DATA'")
    confidence: str = Field(..., description="'HIGH', 'MEDIUM', 'LOW' o 'NO_DATA'")
    overall_match_percentage: int = Field(default=100, description="Porcentaje de coincidencia general con la descripción del usuario")
    plain_language_answer: str = Field(..., description="Respuesta clara en lenguaje natural para la tripulación o usuario")
    voice_text: str = Field(..., description="Texto sintetizado optimizado para locución por voz (TTS)")
    technical_view: str = Field(..., description="Detalle técnico y justificación física para ingenieros")
    outcome_tendency: Optional[str] = Field(
        default=None,
        description="Tendencia estimada de la llama ('sustained', 'unstable', 'extinguished', 'insufficient_data')"
    )
    matched_evidence_ids: list[int] = Field(default_factory=list, description="IDs de evidencias que coinciden con los filtros")
    ui_action: Optional[UIAction] = Field(default=None, description="Acción reactiva enviada al frontend (ej. dibujar gráfica)")
    research_ideas: list[ResearchIdea] = Field(default_factory=list, description="Ideas de investigación y aplicaciones personalizadas para la carrera del usuario")
    claims: list[Claim] = Field(default_factory=list, description="Afirmaciones etiquetadas epistémicamente")
    evidence_used: list[EvidenceSummaryItem] = Field(default_factory=list, description="Experimentos de soporte")
    document_citations: list[DocumentCitation] = Field(default_factory=list, description="Citas textuales con número de página extraídas de PDFs y reportes")
    knowledge_gaps: list[str] = Field(default_factory=list, description="Avisos de vacío de datos o extrapolaciones no verificadas (ej. gravedad lunar)")
    weaknesses_and_strengthening: list[str] = Field(default_factory=list, description="Debilidades de los experimentos analizados y cómo fortalecerlos")
    model_used: str = Field(..., description="Modelo de Gemini que generó la respuesta o motor de respaldo")
    applied_persona: Optional[str] = Field(default=None, description="Perfil adaptativo de Curie aplicado ('student', 'teacher', 'aerospace_engineer', 'researcher', 'chemist', 'physicist', 'mathematician')")
    fallback_occurred: bool = False
    models_attempted: list[str] = []


class SessionInitRequest(BaseModel):
    language: str = Field(default="es", description="'es' o 'en'")
    user_area: Optional[str] = Field(default=None, description="Área previa si el usuario ya la indicó")
    user_role: Optional[str] = Field(default=None, description="student, professional, researcher")


class SessionInitResponse(BaseModel):
    session_id: str
    language: str
    user_area: Optional[str] = None
    applied_persona: Optional[str] = Field(default=None, description="Perfil adaptativo inicial si ya fue definido")
    greeting_text: str
    voice_text: str
    prompt_question: str
    available_languages: list[str] = ["es", "en"]


class SessionFinalizePrompt(BaseModel):
    session_id: str
    prompt_text: str
    voice_text: str
    can_generate_pdf: bool = True


class SessionFinalizeDecisionRequest(BaseModel):
    wants_report: bool = Field(..., description="True si el usuario desea el PDF, False si prefiere cerrar sin reporte")


class SessionFinalizeDecisionResponse(BaseModel):
    session_id: str
    wants_report: bool
    message: str
    voice_text: str
    pdf_download_url: Optional[str] = None
    chat_reset: bool = True


class SessionResetResponse(BaseModel):
    session_id: str
    message: str
    chat_reset: bool = True


class LiveTokenResponse(BaseModel):
    token: str = Field(..., description="Token efímero de corta duración para autenticar la conexión WebSockets de Gemini Live API")
    model: str = Field(..., description="Modelo de Gemini Live configurado")
    ws_url: str = Field(..., description="URL WebSocket directa de Google Gemini Live API")
    expires_at: Optional[str] = Field(None, description="Fecha/hora ISO de expiración del token efímero")
