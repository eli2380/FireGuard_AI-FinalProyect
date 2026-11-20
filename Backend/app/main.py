from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.database.connection import engine

from app.routers.upload import router as upload_router
from app.routers.evidence import router as evidence_router
from app.routers.assistant import router as assistant_router
from app.routers.documents import router as documents_router
from app.routers.rankings import router as rankings_router


openapi_tags = [
    {
        "name": "General",
        "description": "Estado del servicio y comprobaciones de salud del sistema."
    },
    {
        "name": "Datasets & Files",
        "description": "Ingesta, inspección, validación y gestión de archivos tabulares (CSV/XLSX)."
    },
    {
        "name": "Evidence Intelligence",
        "description": "Consultas genéricas, filtros por variables físicas/críticas, auditoría de datos y comparativa experimental."
    },
    {
        "name": "AI Evidence Assistant",
        "description": "Asistente RAG con citas a experimentos, honestidad epistémica (Observed/Inferred/Predicted/Unknown) y fallback de modelos Gemini."
    },
    {
        "name": "Documentos Científicos y Reportes",
        "description": "Ingesta, chunking e indexación de PDFs, diapositivas PPTX y reportes asociados a experimentos."
    }
]

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.PROJECT_VERSION,
    description=(
        "**FIREGUARD AI - Backend API**\n\n"
        "Plataforma de inteligencia de evidencia científica para seguridad contra incendios en microgravedad.\n"
        "Diseñado para NASA Space Apps Challenge 2026 - Reto *Flame in Freefall*.\n\n"
        "### Funcionalidades principales:\n"
        "- Ingesta y validación estricta de archivos CSV y XLSX con auditoría de datos.\n"
        "- Preservación total de datos originales (`raw_data`) y referencias de trazabilidad.\n"
        "- Filtrado genérico independiente de columnas fijas de NASA.\n"
        "- Resumen de variables y auditoría de calidad (distinción entre cero y dato no reportado).\n"
        "- Comparación lado a lado de 2 a 5 experimentos.\n"
    ),
    openapi_tags=openapi_tags
)

# Configuración de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Manejo estructurado de errores de validación (422)
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "error_code": "VALIDATION_ERROR",
            "message": "Los parámetros enviados no cumplen con el formato o tipos requeridos.",
            "details": exc.errors()
        }
    )

# Routers de la API (Soporta /api y /api/v1 para compatibilidad total con Frontend)
app.include_router(upload_router, prefix=settings.API_PREFIX, tags=["Datasets & Files"])
app.include_router(evidence_router, prefix=settings.API_PREFIX, tags=["Evidence Intelligence"])
app.include_router(assistant_router, prefix=settings.API_PREFIX, tags=["AI Evidence Assistant"])
app.include_router(documents_router, prefix=settings.API_PREFIX, tags=["Documentos Científicos y Reportes"])
app.include_router(rankings_router, prefix=settings.API_PREFIX, tags=["Rankings & Espacio"])

app.include_router(upload_router, prefix="/api/v1", tags=["Datasets & Files"])
app.include_router(evidence_router, prefix="/api/v1", tags=["Evidence Intelligence"])
app.include_router(assistant_router, prefix="/api/v1", tags=["AI Evidence Assistant"])
app.include_router(documents_router, prefix="/api/v1", tags=["Documentos Científicos y Reportes"])
app.include_router(rankings_router, prefix="/api/v1", tags=["Rankings & Espacio"])


@app.get("/", tags=["General"])
def home():
    return {
        "project": settings.PROJECT_NAME,
        "version": settings.PROJECT_VERSION,
        "message": "FIREGUARD AI backend is running",
        "documentation": "/docs",
        "redoc": "/redoc",
        "curie_voice_test_ui": "/api/v1/assistant/test-ui"
    }


@app.get("/curie", tags=["General"], include_in_schema=False)
@app.get("/test-ui", tags=["General"], include_in_schema=False)
def test_ui_shortcut():
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/api/v1/assistant/test-ui")


@app.get("/api/health", tags=["General"])
def health_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "online",
            "database": "connected",
            "version": settings.PROJECT_VERSION
        }

    except SQLAlchemyError as e:
        return JSONResponse(
            status_code=503,
            content={
                "status": "degraded",
                "database": "disconnected",
                "detail": str(e)
            }
        )
