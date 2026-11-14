from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.core.config import settings
from app.schemas.assistant import AssistantAskRequest, AssistantAskResponse
from app.bot.assistant_service import ask_fireguard_assistant

router = APIRouter(prefix="/assistant", tags=["AI Evidence Assistant"])


@router.post("/ask", response_model=AssistantAskResponse)
def ask_assistant(
    request: AssistantAskRequest,
    db: Session = Depends(get_db)
):
    """
    Endpoint del Asistente Científico RAG de FIREGUARD AI.
    - Analiza la situación descrita por el usuario en lenguaje natural.
    - Extrae condiciones físicas (combustible, O2, flujo, gravedad).
    - Recupera y rankea los experimentos más parecidos en la base de datos.
    - Valida suficiencia de evidencia y honestidad epistémica.
    - Genera la respuesta mediante Gemini con fallback automático entre modelos
      para maximizar cuota/tokens disponibles.
    """
    try:
        response = ask_fireguard_assistant(request=request, db=db)
        return response
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error en el motor del asistente: {str(e)}"
        )


@router.get("/models")
def get_assistant_models():
    """
    Informa sobre la cadena de modelos de Gemini configurada para fallback y rotación.
    """
    has_api_key = bool(settings.GEMINI_API_KEY or settings.GEMINI_API_KEYS)
    return {
        "status": "ready" if has_api_key else "offline_fallback_only",
        "has_api_key": has_api_key,
        "configured_fallback_models": settings.GEMINI_MODELS,
        "fallback_strategy": "priority_sequential_on_rate_limit_or_token_exhaustion",
        "description": "Si un modelo agota tokens o cuota, el motor conmuta automáticamente al siguiente modelo de la lista."
    }
