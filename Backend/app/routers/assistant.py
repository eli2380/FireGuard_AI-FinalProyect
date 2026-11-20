import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.responses import Response as FastAPIResponse
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.core.config import settings
from app.schemas.assistant import (
    AssistantAskRequest,
    AssistantAskResponse,
    SessionInitRequest,
    SessionInitResponse,
    SessionFinalizePrompt,
    SessionFinalizeDecisionRequest,
    SessionFinalizeDecisionResponse,
    SessionResetResponse,
    LiveTokenResponse
)

# Self-healing guard para recuperación automática si el archivo fue vaciado en el editor
import os
import shutil

_bot_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bot")
_svc_p = os.path.join(_bot_dir, "assistant_service.py")
_bak_p = os.path.join(_bot_dir, "assistant_service_backup.py")
if (not os.path.exists(_svc_p) or os.path.getsize(_svc_p) == 0) and os.path.exists(_bak_p) and os.path.getsize(_bak_p) > 0:
    shutil.copyfile(_bak_p, _svc_p)

from app.bot.assistant_service import (
    ask_fireguard_assistant,
    init_curie_session,
    finalize_curie_session,
    decide_curie_session_report,
    reset_curie_session,
    get_curie_session_data
)
from app.bot.gemini_client import create_live_ephemeral_token
from app.services.pdf_report_service import (
    generate_executive_learning_pdf,
    generate_executive_learning_html
)
from app.services.voice_test_ui import get_voice_test_ui_html

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/assistant", tags=["AI Evidence Assistant"])


# ==================================================
# 1. INICIALIZACIÓN DE SESIÓN Y ONBOARDING POR VOZ
# ==================================================

@router.post("/live/token", response_model=LiveTokenResponse)
def get_live_ephemeral_token():
    """
    Genera un token efímero de corta duración para conectar el Frontend (Next.js)
    directamente con la Gemini Live API vía WebSockets sin exponer la API key maestra.
    """
    try:
        data = create_live_ephemeral_token()
        return LiveTokenResponse(**data)
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except RuntimeError as re:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(re))
    except Exception as e:
        logger.error(f"Error generando live token: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error inesperado al emitir token: {str(e)}")


@router.post("/session/start", response_model=SessionInitResponse)
def start_curie_session(
    request: Optional[SessionInitRequest] = None
):
    """
    Inicializa la sesión con Curie activando el flujo de bienvenida por voz:
    - Fija el idioma seleccionado (español por defecto o inglés).
    - Emite el saludo auditivo: "Hola, gusto en conocerte, soy Curie. Para proporcionarte
      una mejor experiencia de aprendizaje ¿me podrías decir en qué área estás trabajando/estudiando?"
    """
    return init_curie_session(request)


# ==================================================
# 2. CONSULTA RAG PRINCIPAL (TEXTO Y VOZ)
# ==================================================

@router.post("/ask", response_model=AssistantAskResponse)
def ask_assistant(
    request: AssistantAskRequest,
    db: Session = Depends(get_db)
):
    """
    Núcleo del Asistente Científico RAG de FIREGUARD AI (Curie):
    - Extrae variables físicas del mensaje por voz o texto y genera filtros reactivos para la UI.
    - Adapta explicaciones e ideas de investigación si el usuario indicó su área (e.g. Computación, Química).
    - Si no hay información suficiente en la base de datos de NASA, responde con rigor: 'no poseo la información necesaria'.
    - Genera respuestas en texto y 'voice_text' para síntesis de voz (TTS).
    - Emite acciones de interfaz ('ui_action') como gráficas automáticas según lo solicitado.
    """
    try:
        response = ask_fireguard_assistant(request=request, db=db)
        return response
    except Exception as e:
        logger.error(f"Error en el motor de Curie: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error en el motor del asistente: {str(e)}"
        )


@router.post("/session/message", response_model=AssistantAskResponse)
def session_message(
    request: AssistantAskRequest,
    db: Session = Depends(get_db)
):
    """Alias para enviar mensajes dentro de una sesión establecida."""
    return ask_assistant(request=request, db=db)


# ==================================================
# 3. FINALIZAR CHAT Y PREGUNTAR POR REPORTE
# ==================================================

@router.post("/session/{session_id}/finalize", response_model=SessionFinalizePrompt)
def finalize_session(
    session_id: str
):
    """
    Manejador del evento 'Finalizar chat':
    Curie pregunta una última vez al usuario por voz y texto si desea generar un reporte ejecutivo en PDF
    con los datos, gráficos y recomendaciones discutidas en la sesión.
    """
    session = get_curie_session_data(session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontró la sesión activa con ID '{session_id}'."
        )
    return finalize_curie_session(session_id)


@router.post("/session/{session_id}/finalize-decision", response_model=SessionFinalizeDecisionResponse)
def decide_finalize_report(
    session_id: str,
    request: SessionFinalizeDecisionRequest
):
    """
    Procesa la decisión del usuario (Sí/No) sobre si desea el reporte PDF tras finalizar el chat.
    - Si wants_report=True: genera enlace de descarga al PDF.
    - Si wants_report=False: Curie se despide cordialmente y restaura el chat para una nueva consulta.
    """
    session = get_curie_session_data(session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontró la sesión activa con ID '{session_id}'."
        )
    return decide_curie_session_report(session_id=session_id, wants_report=request.wants_report)


@router.post("/session/{session_id}/reset", response_model=SessionResetResponse)
def reset_session(
    session_id: str
):
    """Restaura y limpia el historial del chat de la sesión."""
    session = get_curie_session_data(session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontró la sesión activa con ID '{session_id}'."
        )
    return reset_curie_session(session_id)


# ==================================================
# 4. GENERACIÓN Y DESCARGA DEL REPORTE EJECUTIVO PDF
# ==================================================

@router.get("/session/{session_id}/report-pdf")
def download_executive_report_pdf(
    session_id: str
):
    """
    Genera y descarga el informe ejecutivo limpio y estructurado en PDF:
    - NO incluye el chat escrito plano.
    - Contiene el resumen científico, tablas de ensayos analizados, debilidades,
      vacíos epistémicos (e.g. Luna 1/6 g), recomendaciones y hoja de ruta para el área del usuario.
    """
    session = get_curie_session_data(session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontró la sesión activa con ID '{session_id}'."
        )

    pdf_bytes = generate_executive_learning_pdf(
        session_data=session,
        last_response=session.get("last_response")
    )

    # Si se generó PDF binario con ReportLab
    if pdf_bytes.startswith(b"%PDF"):
        return FastAPIResponse(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=Reporte_Margaret_NASA_FireGuard_{session_id[:8]}.pdf"
            }
        )
    else:
        # Fallback a HTML imprimible de alta calidad
        return FastAPIResponse(
            content=pdf_bytes,
            media_type="text/html; charset=utf-8",
            headers={
                "Content-Disposition": f"inline; filename=Reporte_Margaret_NASA_FireGuard_{session_id[:8]}.html"
            }
        )


@router.get("/session/{session_id}/report-html")
def view_executive_report_html(
    session_id: str
):
    """Visualización interactiva e imprimible en navegador del reporte ejecutivo."""
    session = get_curie_session_data(session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontró la sesión activa con ID '{session_id}'."
        )

    html_content = generate_executive_learning_html(
        session_data=session,
        last_response=session.get("last_response")
    )
    return FastAPIResponse(content=html_content, media_type="text/html; charset=utf-8")


# ==================================================
# 5. ESTADO DE MODELOS Y TEST COCKPIT
# ==================================================

@router.get("/test-ui", response_class=FastAPIResponse)
def get_voice_and_rag_test_ui():
    """
    Interfaz interactiva en navegador para pruebas de voz en tiempo real:
    - Reconocimiento de voz por micrófono (STT).
    - Síntesis de voz natural en español (TTS).
    - Selección interactiva de áreas de especialización.
    - Detección de variables físicas y lenguaje coloquial.
    - Descarga de reportes ejecutivos en PDF y reseteo de sesión.
    """
    html_content = get_voice_test_ui_html()
    return FastAPIResponse(content=html_content, media_type="text/html; charset=utf-8")


@router.get("/models")
def get_assistant_models():
    """Informa sobre la cadena de modelos de Gemini configurada para fallback y rotación."""
    has_api_key = bool(settings.GEMINI_API_KEY or settings.GEMINI_API_KEYS)
    return {
        "status": "ready" if has_api_key else "offline_fallback_only",
        "has_api_key": has_api_key,
        "configured_fallback_models": settings.GEMINI_MODELS,
        "fallback_strategy": "priority_sequential_on_rate_limit_or_token_exhaustion",
        "description": "Si un modelo agota tokens o cuota, Curie conmuta automáticamente al siguiente modelo de la lista."
    }
