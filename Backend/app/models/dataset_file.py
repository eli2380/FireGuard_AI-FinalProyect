
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import String, Integer, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.evidence import Evidence


class DatasetFile(Base):
    __tablename__ = "dataset_files"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    original_filename: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    stored_filename: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    extension: Mapped[str] = mapped_column(
        String(10),
        nullable=False
    )

    size_bytes: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    sha256: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        index=True
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    rows: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    columns_count: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    report: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relación uno-a-muchos con evidencias científicas extraídas
    evidences: Mapped[list["Evidence"]] = relationship(
        "Evidence",
        back_populates="dataset_file",
        cascade="all, delete-orphan"
    )
