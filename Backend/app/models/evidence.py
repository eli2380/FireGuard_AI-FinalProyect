from datetime import datetime, timezone
from typing import Optional, TYPE_CHECKING

from sqlalchemy import (
    String,
    Integer,
    Float,
    DateTime,
    JSON,
    ForeignKey,
    CheckConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.dataset_file import DatasetFile
    from app.models.experiment_document import ExperimentDocument


class Evidence(Base):
    __tablename__ = "evidences"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    @property
    def evidence_id(self) -> int:
        """Alias para compatibilidad de esquemas API y bots."""
        return self.id

    @evidence_id.setter
    def evidence_id(self, val: int) -> None:
        self.id = val

    dataset_file_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("dataset_files.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Referencia a la fila original del archivo (0-based)
    source_row_index: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        index=True
    )

    # Identificación del experimento o ensayo (ej. BRE-01, FLEX-11, BASS-07)
    experiment_name: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
        index=True
    )

    # Nombre de la investigación o campaña (BRE, FLEX, BASS, ACME, SAFFIRE, etc.)
    investigation: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
        index=True
    )

    # Honestidad epistémica: OBSERVED, INFERRED, PREDICTED, UNKNOWN
    epistemic_status: Mapped[str] = mapped_column(
        String(20),
        default="OBSERVED",
        nullable=False,
        index=True
    )

    # Variables físicas normalizadas (cuando se puedan inferir o mapear)
    fuel: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
        index=True
    )

    oxygen_percentage: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
        index=True
    )

    pressure_kpa: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
        index=True
    )

    flow_velocity_cms: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
        index=True
    )

    gravity_level: Mapped[Optional[str]] = mapped_column(
        String(50),
        nullable=True,
        index=True
    )

    # Resultado del ensayo (sustained, unstable, extinguished, unknown, etc.)
    outcome: Mapped[Optional[str]] = mapped_column(
        String(50),
        nullable=True,
        index=True
    )

    # Conservación total de la fila original en formato JSON (independiente del esquema)
    raw_data: Mapped[dict] = mapped_column(
        JSON,
        nullable=False
    )

    # Metadatos adicionales de auditoría (distinción cero vs no reportado, notas de calidad)
    metadata_info: Mapped[Optional[dict]] = mapped_column(
        JSON,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=True
    )

    # Relación bidireccional con el archivo dataset de origen
    dataset_file: Mapped["DatasetFile"] = relationship(
        "DatasetFile",
        back_populates="evidences"
    )

    # Documentos técnicos, papers y diapositivas asociados al experimento
    documents: Mapped[list["ExperimentDocument"]] = relationship(
        "ExperimentDocument",
        back_populates="evidence",
        cascade="all, delete-orphan"
    )

    __table_args__ = (
        CheckConstraint(
            "epistemic_status IN ('OBSERVED', 'INFERRED', 'PREDICTED', 'UNKNOWN')",
            name="check_epistemic_status"
        ),
    )
