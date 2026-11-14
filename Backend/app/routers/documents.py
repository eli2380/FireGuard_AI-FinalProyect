import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.evidence import Evidence
from app.models.experiment_document import ExperimentDocument, DocumentChunk
from app.data_import.document_processor import (
    compute_sha256,
    extract_document_pages,
    chunk_document_pages
)
from app.schemas.experiment_document import (
    ExperimentDocumentResponse,
    DocumentUploadResponse,
    DocumentChunkItem,
    DocumentChunkSearchResult
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/documents", tags=["Documentos Científicos y Reportes"])


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Subir PDF, PPTX o texto de reporte científico vinculado a un experimento"
)
async def upload_experiment_document(
    file: UploadFile = File(..., description="Archivo PDF, PPTX, TXT o MD de la NASA"),
    evidence_id: Optional[int] = Form(None, description="ID del experimento en la tabla evidences (opcional)"),
    experiment_name: Optional[str] = Form(None, description="Nombre del experimento (ej. BRE-01, FLEX-11)"),
    investigation: Optional[str] = Form(None, description="Nombre de la campaña (ej. BRE, FLEX, ACME)"),
    title: Optional[str] = Form(None, description="Título descriptivo del documento"),
    description: Optional[str] = Form(None, description="Notas u observaciones adicionales"),
    db: Session = Depends(get_db)
):
    """
    Sube y procesa un reporte científico o presentación de diapositivas:
    - Extrae el texto página por página / slide por slide.
    - Trocea el contenido en fragmentos contextuales (chunks) preservando el número de página.
    - Asocia el documento al experimento (evidence_id), campaña (investigation) o contexto general.
    - Previene duplicados calculando el hash SHA-256 del archivo.
    """
    filename = file.filename or "documento_sin_nombre"
    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El archivo proporcionado está vacío."
        )

    # 1. Verificar duplicados por SHA-256
    sha256_hash = compute_sha256(content)
    existing_doc = db.query(ExperimentDocument).filter(
        ExperimentDocument.sha256 == sha256_hash
    ).first()

    if existing_doc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                f"El archivo '{filename}' ya fue subido previamente "
                f"(Documento ID: {existing_doc.id}, subido el {existing_doc.created_at.strftime('%Y-%m-%d %H:%M:%S')})."
            )
        )

    # 2. Validar evidence_id si fue proporcionado
    if evidence_id is not None:
        evidence = db.query(Evidence).filter(Evidence.id == evidence_id).first()
        if not evidence:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No se encontró ningún experimento registrado con evidence_id={evidence_id}."
            )
        # Auto-completar metadatos si no fueron provistos explícitamente
        if not experiment_name and evidence.experiment_name:
            experiment_name = evidence.experiment_name
        if not investigation and evidence.investigation:
            investigation = evidence.investigation

    # 3. Procesar y extraer páginas
    try:
        file_type, pages = extract_document_pages(content, filename)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error procesando documento '{filename}': {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al analizar el contenido del archivo '{filename}': {str(e)}"
        )

    # 4. Trocear en fragmentos con solapamiento
    chunks_data = chunk_document_pages(pages, chunk_size=800, overlap=120)

    # 5. Persistir documento y fragmentos en base de datos
    doc = ExperimentDocument(
        original_filename=filename,
        file_type=file_type,
        file_size_bytes=len(content),
        sha256=sha256_hash,
        total_pages=len(pages),
        total_chunks=len(chunks_data),
        evidence_id=evidence_id,
        experiment_name=experiment_name,
        investigation=investigation,
        title=title or filename,
        description=description
    )
    db.add(doc)
    db.flush()

    db_chunks = []
    for c in chunks_data:
        chunk_obj = DocumentChunk(
            document_id=doc.id,
            chunk_index=c["chunk_index"],
            page_number=c["page_number"],
            content=c["content"],
            char_count=c["char_count"]
        )
        db.add(chunk_obj)
        db_chunks.append(chunk_obj)

    db.commit()
    db.refresh(doc)

    sample_items = [
        DocumentChunkItem.model_validate(chunk)
        for chunk in doc.chunks[:5]
    ]

    return DocumentUploadResponse(
        status="success",
        message=(
            f"Documento '{filename}' procesado e indexado correctamente "
            f"({len(pages)} páginas/slides, {len(chunks_data)} fragmentos generados)."
        ),
        document=ExperimentDocumentResponse.model_validate(doc),
        chunks_sample=sample_items
    )


@router.get(
    "",
    response_model=list[ExperimentDocumentResponse],
    summary="Listar documentos científicos registrados"
)
def list_documents(
    evidence_id: Optional[int] = Query(None, description="Filtrar por ID de experimento"),
    experiment_name: Optional[str] = Query(None, description="Filtrar por nombre de experimento"),
    investigation: Optional[str] = Query(None, description="Filtrar por campaña (BRE, FLEX, etc.)"),
    file_type: Optional[str] = Query(None, description="Filtrar por tipo de archivo (pdf, pptx, txt)"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Retorna la lista de reportes y documentos indexados en el sistema."""
    query = db.query(ExperimentDocument)

    if evidence_id is not None:
        query = query.filter(ExperimentDocument.evidence_id == evidence_id)
    if experiment_name:
        query = query.filter(ExperimentDocument.experiment_name.ilike(f"%{experiment_name}%"))
    if investigation:
        query = query.filter(ExperimentDocument.investigation.ilike(f"%{investigation}%"))
    if file_type:
        query = query.filter(ExperimentDocument.file_type == file_type.lower())

    docs = query.order_by(ExperimentDocument.created_at.desc()).offset(offset).limit(limit).all()
    return [ExperimentDocumentResponse.model_validate(d) for d in docs]


@router.get(
    "/{document_id}",
    summary="Consultar detalle de un documento con sus fragmentos"
)
def get_document_detail(
    document_id: int,
    limit_chunks: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """Retorna los metadatos y fragmentos indexados de un documento específico."""
    doc = db.query(ExperimentDocument).filter(ExperimentDocument.id == document_id).first()
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Documento con ID {document_id} no encontrado."
        )

    chunks = doc.chunks[:limit_chunks]
    return {
        "document": ExperimentDocumentResponse.model_validate(doc),
        "total_chunks_loaded": len(chunks),
        "chunks": [DocumentChunkItem.model_validate(c) for c in chunks]
    }


@router.delete(
    "/{document_id}",
    summary="Eliminar un documento científico y sus fragmentos"
)
def delete_document(
    document_id: int,
    db: Session = Depends(get_db)
):
    """Elimina en cascada un documento y todos sus fragmentos indexados."""
    doc = db.query(ExperimentDocument).filter(ExperimentDocument.id == document_id).first()
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Documento con ID {document_id} no encontrado."
        )

    filename = doc.original_filename
    db.delete(doc)
    db.commit()

    return {
        "status": "success",
        "message": f"Documento '{filename}' (ID: {document_id}) y sus fragmentos eliminados correctamente."
    }


@router.get(
    "/search/chunks",
    response_model=list[DocumentChunkSearchResult],
    summary="Buscar fragmentos por palabras clave o términos científicos"
)
def search_document_chunks(
    query: str = Query(..., min_length=2, description="Texto o palabra clave a buscar"),
    evidence_id: Optional[int] = Query(None, description="Filtrar por experimento"),
    experiment_name: Optional[str] = Query(None, description="Filtrar por nombre de experimento"),
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """
    Busca fragmentos específicos dentro de los PDFs y reportes subidos,
    devolviendo la página exacta y el texto correspondiente.
    """
    terms = [t.strip().lower() for t in query.split() if len(t.strip()) > 2]
    if not terms:
        terms = [query.strip().lower()]

    q = db.query(DocumentChunk).join(ExperimentDocument)

    if evidence_id is not None:
        q = q.filter(ExperimentDocument.evidence_id == evidence_id)
    if experiment_name:
        q = q.filter(ExperimentDocument.experiment_name.ilike(f"%{experiment_name}%"))

    # Búsqueda por coincidencia en contenido
    results = []
    candidates = q.all()

    for chunk in candidates:
        content_lower = chunk.content.lower()
        match_score = 0.0
        for term in terms:
            if term in content_lower:
                match_score += 1.0

        if match_score > 0:
            doc = chunk.document
            results.append((
                match_score,
                DocumentChunkSearchResult(
                    chunk_id=chunk.id,
                    document_id=chunk.document_id,
                    filename=doc.original_filename,
                    page_number=chunk.page_number,
                    evidence_id=doc.evidence_id,
                    experiment_name=doc.experiment_name,
                    investigation=doc.investigation,
                    content=chunk.content,
                    relevance_score=round(match_score, 2)
                )
            ))

    # Ordenar por relevancia descendente
    results.sort(key=lambda x: x[0], reverse=True)
    return [r[1] for r in results[:limit]]
