from datetime import datetime, timezone
from typing import Optional, TYPE_CHECKING

from sqlalchemy import (
    String,
    Integer,
    Text,
    DateTime,
    ForeignKey
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.evidence import Evidence


class ExperimentDocument(Base):
    __tablename__ = "experiment_documents"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    original_filename: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    file_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        index=True
    )

    file_size_bytes: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    sha256: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        index=True
    )

    total_pages: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False
    )

    total_chunks: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False
    )

    evidence_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("evidences.id", ondelete="CASCADE"),
        nullable=True,
        index=True
    )

    experiment_name: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
        index=True
    )

    investigation: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
        index=True
    )

    title: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True
    )

    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relación con sus fragmentos (chunks)
    chunks: Mapped[list["DocumentChunk"]] = relationship(
        "DocumentChunk",
        back_populates="document",
        cascade="all, delete-orphan",
        order_by="DocumentChunk.chunk_index"
    )

    # Relación opcional con Evidence
    evidence: Mapped[Optional["Evidence"]] = relationship(
        "Evidence",
        back_populates="documents"
    )


class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    document_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("experiment_documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    chunk_index: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        index=True
    )

    page_number: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
        index=True
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    char_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relación hacia el documento padre
    document: Mapped["ExperimentDocument"] = relationship(
        "ExperimentDocument",
        back_populates="chunks"
    )
