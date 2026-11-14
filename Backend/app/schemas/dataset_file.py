
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DatasetFileRead(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    original_filename: str
    extension: str
    size_bytes: int
    sha256: str
    status: str
    rows: int | None
    columns_count: int | None
    created_at: datetime


class DatasetFileDetail(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    original_filename: str
    stored_filename: str
    extension: str
    size_bytes: int
    sha256: str
    status: str
    rows: int | None
    columns_count: int | None
    report: dict | None
    created_at: datetime
