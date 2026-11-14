from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class DocumentChunkItem(BaseModel):
    id: int
    chunk_index: int
    page_number: int
    content: str
    char_count: int

    model_config = ConfigDict(from_attributes=True)


class ExperimentDocumentResponse(BaseModel):
    id: int
    original_filename: str
    file_type: str
    file_size_bytes: int
    sha256: str
    total_pages: int
    total_chunks: int
    evidence_id: Optional[int] = None
    experiment_name: Optional[str] = None
    investigation: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DocumentUploadResponse(BaseModel):
    status: str
    message: str
    document: ExperimentDocumentResponse
    chunks_sample: list[DocumentChunkItem]


class DocumentChunkSearchResult(BaseModel):
    chunk_id: int
    document_id: int
    filename: str
    page_number: int
    evidence_id: Optional[int] = None
    experiment_name: Optional[str] = None
    investigation: Optional[str] = None
    content: str
    relevance_score: float

    model_config = ConfigDict(from_attributes=True)
