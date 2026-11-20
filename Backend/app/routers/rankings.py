import json
import logging
from pathlib import Path
from typing import Optional, Any
from fastapi import APIRouter, Depends, Query, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.evidence import Evidence

logger = logging.getLogger(__name__)

router = APIRouter(prefix="", tags=["Rankings & Espacio"])

# Rutas de datos
BACKEND_DIR = Path(__file__).resolve().parents[2]
WORKSPACE_DIR = BACKEND_DIR.parent
DATA_PROCESSED_DIR = WORKSPACE_DIR / "data-science" / "data" / "processed"


# ==========================================================
# ESQUEMAS PYDANTIC
# ==========================================================

class RankedInvestigationItem(BaseModel):
    rank: int
    id: str
    name: str
    relevance_score: float
    safety_pillar: str
    fuel_category: str
    priority_tier: str
    justification: str
    source_url: Optional[str] = None


class HabitatInfo(BaseModel):
    name: str
    oxygen_pct: float
    pressure_kpa: float
    gravity: str
    primary_pillar: str
    critical_materials: list[str]
    description: str


class HabitatRankingResponse(BaseModel):
    habitat_id: str
    habitat_info: HabitatInfo
    top_investigations: list[RankedInvestigationItem]
    full_ranking: Optional[list[dict[str, Any]]] = None


class EnvironmentScoreBreakdown(BaseModel):
    fuel_score: float
    oxygen_score: float
    gravity_score: float
    flow_score: float
    pressure_score: float
    total_raw_score: float


class RankedExperimentItem(BaseModel):
    evidence_id: int
    test_id: str
    investigation: str
    relevance_score: float
    match_percentage: int
    rank: int
    justification: str
    score_breakdown: EnvironmentScoreBreakdown
    tested_conditions: dict[str, Any]
    outcome: Optional[str] = None
    epistemic_status: str = "OBSERVED"


class EnvironmentRankingRequest(BaseModel):
    environment_name: Optional[str] = Field(default="Entorno Personalizado", description="Nombre del hábitat o misión")
    oxygen_percentage: Optional[float] = Field(default=21.0, ge=0.0, le=100.0, description="Concentración de oxígeno (%)")
    pressure_kpa: Optional[float] = Field(default=101.3, ge=0.0, le=200.0, description="Presión ambiental en kPa")
    flow_velocity_cms: Optional[float] = Field(default=0.0, ge=0.0, le=100.0, description="Velocidad de flujo forzado en cm/s")
    gravity_level: Optional[str] = Field(default="Microgravity", description="Microgravity, 1/6 g (Luna), 3/8 g (Marte), 1 g")
    material: Optional[str] = Field(default=None, description="Combustible o material analizado (ej. PMMA, Polietileno, Methane)")
    safety_pillar: Optional[str] = Field(default="prevenir", description="prevenir (Prevention), detectar (Detection), apagar (Suppression)")
    # Pesos ajustables por el usuario (normalizados a 100%)
    weight_fuel: float = Field(default=0.35, ge=0.0, le=1.0)
    weight_oxygen: float = Field(default=0.30, ge=0.0, le=1.0)
    weight_gravity: float = Field(default=0.20, ge=0.0, le=1.0)
    weight_flow: float = Field(default=0.15, ge=0.0, le=1.0)
    limit: int = Field(default=10, ge=1, le=50)


class EnvironmentRankingResponse(BaseModel):
    environment_name: str
    target_conditions: dict[str, Any]
    total_experiments_evaluated: int
    matched_count: int
    overall_confidence: str
    knowledge_gaps: list[str]
    ranked_experiments: list[RankedExperimentItem]


# ==========================================================
# 1. RANKING POR HÁBITAT ESPACIAL (NASA Precalculado)
# ==========================================================

@router.get("/rankings/habitats", summary="Rankings de investigaciones según hábitat espacial")
def get_habitat_rankings(
    habitat: Optional[str] = Query(
        default=None,
        description="moon_base_artemis, pressurized_rover, space_station_gateway, mars_surface_habitat, early_detection_sensor_design"
    )
):
    """
    Retorna el ranking multicriterio de investigaciones de la NASA para misiones espaciales.
    Si se especifica `habitat`, devuelve el desglose de ese hábitat. Si no, devuelve el catálogo completo.
    """
    file_path = DATA_PROCESSED_DIR / "habitat_investigations_ranking.json"
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Archivo de rankings de hábitats no encontrado en data-science/data/processed."
        )

    try:
        data = json.loads(file_path.read_text(encoding="utf-8"))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error leyendo rankings: {str(e)}")

    habitats_dict = data.get("habitats", {})

    if habitat:
        if habitat not in habitats_dict:
            available = list(habitats_dict.keys())
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Hábitat '{habitat}' no reconocido. Opciones válidas: {available}"
            )
        h_data = habitats_dict[habitat]
        return {
            "habitat_id": habitat,
            "metadata": data.get("metadata", {}),
            "habitat_info": h_data.get("habitat_info", {}),
            "top_investigations": h_data.get("top_investigations", []),
            "full_ranking": h_data.get("full_ranking", [])
        }

    return {
        "metadata": data.get("metadata", {}),
        "available_habitats": list(habitats_dict.keys()),
        "habitats": habitats_dict
    }


# ==========================================================
# 2. RANKING DINÁMICO POR ENTORNO PERSONALIZADO (Usuario)
# ==========================================================

@router.post("/rankings/environment", response_model=EnvironmentRankingResponse, summary="Ranking dinámico de experimentos según ambiente del usuario")
def rank_experiments_by_environment(
    req: EnvironmentRankingRequest,
    db: Session = Depends(get_db)
):
    """
    Ordena los 3,798 experimentos de la NASA según qué tan parecidos fueron sus ensayos
    al ambiente descrito por el usuario (O2%, Presión, Combustible, Flujo, Gravedad).
    Muestra el puntaje visible de cada uno, el desglose de afinidad y los vacíos de conocimiento.
    """
    all_evs = db.query(Evidence).all()
    if not all_evs:
        raise HTTPException(status_code=404, detail="No hay experimentos registrados en la base de datos.")

    # Normalizar pesos
    w_sum = req.weight_fuel + req.weight_oxygen + req.weight_gravity + req.weight_flow
    if w_sum <= 0:
        w_sum = 1.0
    w_fuel = req.weight_fuel / w_sum
    w_o2 = req.weight_oxygen / w_sum
    w_grav = req.weight_gravity / w_sum
    w_flow = req.weight_flow / w_sum

    scored_list = []

    for ev in all_evs:
        # 1. Combustible / Material (Base 100 * w_fuel)
        fuel_pts = 0.0
        if req.material and ev.fuel:
            req_mat = req.material.lower().strip()
            ev_fuel = ev.fuel.lower().strip()
            if req_mat == ev_fuel:
                fuel_pts = 100.0
            elif req_mat in ev_fuel or ev_fuel in req_mat:
                fuel_pts = 75.0
            elif any(sub in ev_fuel for sub in ["solid", "plastic", "pmma", "polietileno", "fabric", "nomex"]) and any(sub in req_mat for sub in ["solid", "plastic", "pmma", "polietileno", "fabric", "nomex"]):
                fuel_pts = 55.0
            elif any(sub in ev_fuel for sub in ["gas", "metano", "ch4", "etileno", "c2h4"]) and any(sub in req_mat for sub in ["gas", "metano", "ch4", "etileno", "c2h4"]):
                fuel_pts = 55.0
            else:
                fuel_pts = 15.0
        elif not req.material:
            fuel_pts = 70.0  # Neutro si el usuario no especificó material

        # 2. Concentración de Oxígeno (Base 100 * w_o2)
        o2_pts = 0.0
        if ev.oxygen_percentage is not None and req.oxygen_percentage is not None:
            diff_o2 = abs(ev.oxygen_percentage - req.oxygen_percentage)
            if diff_o2 <= 1.0:
                o2_pts = 100.0
            elif diff_o2 <= 3.0:
                o2_pts = 85.0
            elif diff_o2 <= 6.0:
                o2_pts = 65.0
            elif diff_o2 <= 12.0:
                o2_pts = 40.0
            else:
                o2_pts = max(10.0, 100.0 - (diff_o2 * 4.0))
        elif ev.oxygen_percentage is not None:
            o2_pts = 50.0

        # 3. Gravedad (Base 100 * w_grav)
        grav_pts = 0.0
        req_g = (req.gravity_level or "").lower()
        ev_g = (ev.gravity_level or "").lower()
        if "micro" in req_g and "micro" in ev_g:
            grav_pts = 100.0
        elif ("1/6" in req_g or "lunar" in req_g) and ("1/6" in ev_g or "lunar" in ev_g):
            grav_pts = 100.0
        elif ("1/6" in req_g or "lunar" in req_g or "3/8" in req_g or "marte" in req_g) and "micro" in ev_g:
            # Análogo más cercano disponible en la NASA
            grav_pts = 60.0
        elif "1 g" in req_g and "1 g" in ev_g:
            grav_pts = 100.0
        else:
            grav_pts = 40.0

        # 4. Flujo de Ventilación (Base 100 * w_flow)
        flow_pts = 0.0
        req_flow = req.flow_velocity_cms if req.flow_velocity_cms is not None else 0.0
        ev_flow = ev.flow_velocity_cms if ev.flow_velocity_cms is not None else 0.0
        diff_flow = abs(ev_flow - req_flow)
        if diff_flow <= 0.5:
            flow_pts = 100.0
        elif diff_flow <= 2.0:
            flow_pts = 80.0
        elif diff_flow <= 5.0:
            flow_pts = 60.0
        elif diff_flow <= 10.0:
            flow_pts = 40.0
        else:
            flow_pts = max(10.0, 100.0 - (diff_flow * 3.0))

        # 5. Presión (Ajuste menor bonificación hasta 10 pts)
        pres_pts = 0.0
        if ev.pressure_kpa is not None and req.pressure_kpa is not None:
            diff_p = abs(ev.pressure_kpa - req.pressure_kpa)
            if diff_p <= 5.0:
                pres_pts = 10.0
            elif diff_p <= 15.0:
                pres_pts = 6.0
            elif diff_p <= 30.0:
                pres_pts = 3.0

        # Cálculo ponderado total
        final_score = (
            (fuel_pts * w_fuel) +
            (o2_pts * w_o2) +
            (grav_pts * w_grav) +
            (flow_pts * w_flow) +
            pres_pts
        )
        final_score = min(round(final_score, 1), 100.0)
        match_pct = int(round(final_score))

        breakdown = EnvironmentScoreBreakdown(
            fuel_score=round(fuel_pts * w_fuel, 1),
            oxygen_score=round(o2_pts * w_o2, 1),
            gravity_score=round(grav_pts * w_grav, 1),
            flow_score=round(flow_pts * w_flow, 1),
            pressure_score=round(pres_pts, 1),
            total_raw_score=final_score
        )

        # Generar justificación en lenguaje natural
        reasons = []
        if o2_pts >= 85:
            reasons.append(f"Oxígeno idéntico o muy cercano ({ev.oxygen_percentage}% O2)")
        elif o2_pts >= 60:
            reasons.append(f"Rango de oxígeno comparable ({ev.oxygen_percentage}% O2)")

        if fuel_pts >= 75:
            reasons.append(f"Material compatible ({ev.fuel})")

        if flow_pts >= 80:
            reasons.append(f"Flujo forzado similar ({ev.flow_velocity_cms} cm/s)")

        if "1/6" in req_g and "micro" in ev_g:
            reasons.append("Ensayo en microgravedad empleado como análogo por ausencia de gravedad parcial")

        justification_str = " | ".join(reasons) if reasons else f"Ensayo experimental NASA en campaña {ev.investigation}."

        scored_list.append((final_score, match_pct, ev, breakdown, justification_str))

    # Ordenar por puntaje descendente
    scored_list.sort(key=lambda x: x[0], reverse=True)
    top_items = scored_list[:req.limit]

    ranked_experiments: list[RankedExperimentItem] = []
    for rank_idx, (score_val, match_val, ev_obj, b_down, just_text) in enumerate(top_items, start=1):
        tested_conds = {
            "fuel": ev_obj.fuel,
            "oxygen_percentage": ev_obj.oxygen_percentage,
            "pressure_kpa": ev_obj.pressure_kpa,
            "flow_velocity_cms": ev_obj.flow_velocity_cms,
            "gravity_level": ev_obj.gravity_level,
            "outcome": ev_obj.outcome
        }
        item = RankedExperimentItem(
            evidence_id=ev_obj.id,
            test_id=ev_obj.experiment_name or f"EXP-{ev_obj.id}",
            investigation=ev_obj.investigation or "NASA",
            relevance_score=score_val,
            match_percentage=match_val,
            rank=rank_idx,
            justification=just_text,
            score_breakdown=b_down,
            tested_conditions=tested_conds,
            outcome=ev_obj.outcome,
            epistemic_status=ev_obj.epistemic_status
        )
        ranked_experiments.append(item)

    # Identificación de vacíos de conocimiento (Knowledge Gaps)
    knowledge_gaps: list[str] = []
    req_grav_lower = (req.gravity_level or "").lower()
    if "1/6" in req_grav_lower or "lunar" in req_grav_lower:
        knowledge_gaps.append(
            "Vacío de datos crítico en Gravedad Parcial: La NASA aún no dispone de ensayos físicos directos en la superficie lunar (1/6 g). "
            "El ranking utiliza ensayos análogos en microgravedad (ISS) ajustados teóricamente mediante boyamiento."
        )
    if "3/8" in req_grav_lower or "marte" in req_grav_lower or "mars" in req_grav_lower:
        knowledge_gaps.append(
            "Vacío de datos en Marte (3/8 g): No existen pruebas empíricas de combustión in situ en suelo marciano."
        )

    top_score = ranked_experiments[0].match_percentage if ranked_experiments else 0
    confidence = "HIGH" if top_score >= 80 else ("MEDIUM" if top_score >= 55 else "LOW")

    return EnvironmentRankingResponse(
        environment_name=req.environment_name or "Entorno Consultado",
        target_conditions={
            "oxygen_percentage": req.oxygen_percentage,
            "pressure_kpa": req.pressure_kpa,
            "flow_velocity_cms": req.flow_velocity_cms,
            "gravity_level": req.gravity_level,
            "material": req.material,
            "safety_pillar": req.safety_pillar
        },
        total_experiments_evaluated=len(all_evs),
        matched_count=len(ranked_experiments),
        overall_confidence=confidence,
        knowledge_gaps=knowledge_gaps,
        ranked_experiments=ranked_experiments
    )


# ==========================================================
# 3. CATÁLOGO OFICIAL DE 24 INVESTIGACIONES NASA PSI
# ==========================================================

@router.get("/catalog", summary="Catálogo consolidado de las 24 investigaciones de combustión NASA PSI")
def get_nasa_catalog():
    """
    Retorna el catálogo oficial con las 24 investigaciones científicas de la NASA,
    sus pilares de seguridad, áreas de investigación y etiquetas de evidencia.
    """
    cat_file = DATA_PROCESSED_DIR / "psi_24_catalog.json"
    if not cat_file.exists():
        raise HTTPException(status_code=404, detail="Archivo psi_24_catalog.json no encontrado.")
    return json.loads(cat_file.read_text(encoding="utf-8"))


# ==========================================================
# 4. MATRIZ DE SIMULACIÓN 3D PARA THREE.JS
# ==========================================================

@router.get("/simulation/matrix", summary="Matriz de simulación física 3D para el visor Three.js")
def get_simulation_matrix():
    """
    Retorna los 540 estados físicos precalculados con parámetros de llama (forma, color, temperatura)
    para el visor interactivo 3D del Frontend.
    """
    sim_file = DATA_PROCESSED_DIR / "flammability_simulation_matrix.json"
    if not sim_file.exists():
        raise HTTPException(status_code=404, detail="Archivo flammability_simulation_matrix.json no encontrado.")
    return json.loads(sim_file.read_text(encoding="utf-8"))


# ==========================================================
# 5. BENEFICIOS TECNOLÓGICOS EN LA TIERRA
# ==========================================================

@router.get("/earth-benefits", summary="Transferencia de tecnologías de la NASA a la Tierra")
def get_earth_benefits():
    """
    Retorna las aplicaciones prácticas derivadas de las misiones espaciales
    (trajes de bomberos NFPA 1971, supresión por niebla de agua, detectores de minas, etc.).
    """
    eb_file = DATA_PROCESSED_DIR / "earth_benefits_transfer.json"
    if not eb_file.exists():
        raise HTTPException(status_code=404, detail="Archivo earth_benefits_transfer.json no encontrado.")
    return json.loads(eb_file.read_text(encoding="utf-8"))
