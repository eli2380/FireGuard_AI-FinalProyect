
from pathlib import Path
from uuid import uuid4
import json

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
    Depends,
    Query
)

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.data_import.pipeline import analyze_tabular_file
from app.data_import.processor import load_tabular_file
from app.database.connection import get_db
from app.models.dataset_file import DatasetFile
from app.schemas.dataset_file import (
    DatasetFileRead,
    DatasetFileDetail
)
from app.services.evidence_service import ingest_dataset_evidences


router = APIRouter()

BASE_DIR = Path(__file__).resolve().parents[2]
RAW_DIR = BASE_DIR / "data" / "raw"

MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB


# ==================================================
# 1. SUBIR Y ANALIZAR UN DATASET
# ==================================================

@router.post("/files/analyze")
async def upload_dataset(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    allowed_extensions = [".csv", ".xlsx"]

    original_filename = file.filename or "archivo"

    extension = Path(original_filename).suffix.lower()

    if extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Formato no compatible. Utilice CSV o XLSX."
        )

    RAW_DIR.mkdir(parents=True, exist_ok=True)

    stored_filename = f"{uuid4().hex}{extension}"
    file_path = RAW_DIR / stored_filename

    total_size = 0

    try:

        with file_path.open("wb") as destination:

            while True:

                chunk = await file.read(1024 * 1024)

                if not chunk:
                    break

                total_size += len(chunk)

                if total_size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="El archivo supera el límite de 50 MB."
                    )

                destination.write(chunk)

        report = analyze_tabular_file(str(file_path))

        validation = report["validation"]

        dataset = DatasetFile(
            original_filename=original_filename,
            stored_filename=stored_filename,
            extension=extension,
            size_bytes=total_size,
            sha256=report["file"]["sha256"],
            status="valid" if validation["valid"] else "invalid",
            rows=validation["rows"],
            columns_count=validation["columns"],
            report=report
        )

        db.add(dataset)
        db.commit()
        db.refresh(dataset)

        evidences_count = 0
        if validation["valid"]:
            try:
                ingest_report = ingest_dataset_evidences(
                    dataset=dataset,
                    file_path=file_path,
                    db=db
                )
                evidences_count = ingest_report.evidences_created
            except Exception:
                # Si falla la ingesta automática, el archivo se conserva como dataset
                pass

        return {
            "message": "Archivo analizado correctamente.",
            "dataset_id": dataset.id,
            "stored_filename": stored_filename,
            "status": dataset.status,
            "evidences_count": evidences_count,
            "report": report
        }

    except HTTPException:
        if file_path.exists():
            file_path.unlink()
        raise

    except ValueError as e:
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except SQLAlchemyError:
        if file_path.exists():
            file_path.unlink()
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Error al guardar la información en la base de datos."
        )

    except Exception as e:
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(
            status_code=500,
            detail=f"Ocurrió un error al procesar el archivo: {str(e)}"
        )

    finally:
        await file.close()


# ==================================================
# 2. LISTAR DATASETS REGISTRADOS
# ==================================================

@router.get("/files", response_model=list[DatasetFileRead])
def list_datasets(
    db: Session = Depends(get_db),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0)
):

    datasets = (
        db.query(DatasetFile)
        .order_by(DatasetFile.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return datasets


# ==================================================
# 3. CONSULTAR DETALLES DE UN DATASET
# ==================================================

@router.get("/files/{dataset_id}", response_model=DatasetFileDetail)
def get_dataset(
    dataset_id: int,
    db: Session = Depends(get_db)
):

    dataset = (
        db.query(DatasetFile)
        .filter(DatasetFile.id == dataset_id)
        .first()
    )

    if dataset is None:
        raise HTTPException(
            status_code=404,
            detail="No se encontró el dataset solicitado."
        )

    return dataset


# ==================================================
# 4. PREVISUALIZAR REGISTROS DE UN DATASET
# ==================================================

@router.get("/files/{dataset_id}/preview")
def preview_dataset(
    dataset_id: int,
    db: Session = Depends(get_db),
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0)
):

    dataset = (
        db.query(DatasetFile)
        .filter(DatasetFile.id == dataset_id)
        .first()
    )

    if dataset is None:
        raise HTTPException(
            status_code=404,
            detail="No se encontró el dataset solicitado."
        )

    file_path = (RAW_DIR / dataset.stored_filename).resolve()

    if file_path.parent != RAW_DIR.resolve():
        raise HTTPException(
            status_code=400,
            detail="La ruta del archivo no es válida."
        )

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="El archivo original no se encuentra almacenado."
        )

    try:

        dataframe = load_tabular_file(str(file_path))

        preview = dataframe.iloc[offset:offset + limit]

        records = json.loads(
            preview.to_json(
                orient="records",
                date_format="iso"
            )
        )

        return {
            "dataset_id": dataset.id,
            "filename": dataset.original_filename,
            "total_rows": len(dataframe),
            "columns": dataframe.columns.tolist(),
            "limit": limit,
            "offset": offset,
            "records": records
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Ocurrió un error al previsualizar el dataset."
        )


# ==================================================
# 5. BUSCAR INFORMACIÓN DENTRO DE UN DATASET
# ==================================================

@router.get("/files/{dataset_id}/search")
def search_dataset(
    dataset_id: int,
    q: str = Query(..., min_length=1),
    column: str | None = Query(default=None),
    db: Session = Depends(get_db),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0)
):

    dataset = (
        db.query(DatasetFile)
        .filter(DatasetFile.id == dataset_id)
        .first()
    )

    if dataset is None:
        raise HTTPException(
            status_code=404,
            detail="No se encontró el dataset solicitado."
        )

    file_path = (RAW_DIR / dataset.stored_filename).resolve()

    if file_path.parent != RAW_DIR.resolve():
        raise HTTPException(
            status_code=400,
            detail="La ruta del archivo no es válida."
        )

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="El archivo original no se encuentra almacenado."
        )

    try:

        dataframe = load_tabular_file(str(file_path))

        available_columns = [str(c) for c in dataframe.columns]

        if column is not None:
            target_col = None
            if column in available_columns:
                target_col = column
            else:
                for col in available_columns:
                    if col.strip().lower() == column.strip().lower():
                        target_col = col
                        break

            if target_col is None:
                raise HTTPException(
                    status_code=400,
                    detail=f"No existe la columna '{column}'. Columnas disponibles: {available_columns}"
                )

            matches = dataframe[target_col].astype("string").str.contains(
                q,
                case=False,
                na=False,
                regex=False
            )
            searched_column_label = target_col

        else:

            matches = dataframe.astype("string").apply(
                lambda col: col.str.contains(
                    q,
                    case=False,
                    na=False,
                    regex=False
                )
            ).any(axis=1)
            searched_column_label = "all"

        results = dataframe[matches]

        total_matches = len(results)

        results = results.iloc[offset:offset + limit]

        records = json.loads(
            results.to_json(
                orient="records",
                date_format="iso"
            )
        )

        return {
            "dataset_id": dataset.id,
            "filename": dataset.original_filename,
            "search_term": q,
            "searched_column": searched_column_label,
            "total_matches": total_matches,
            "limit": limit,
            "offset": offset,
            "results": records
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Ocurrió un error al buscar en el dataset."
        )


# ==================================================
# 6. ELIMINAR UN DATASET
# ==================================================

@router.delete("/files/{dataset_id}")
def delete_dataset(
    dataset_id: int,
    db: Session = Depends(get_db)
):

    dataset = (
        db.query(DatasetFile)
        .filter(DatasetFile.id == dataset_id)
        .first()
    )

    if dataset is None:
        raise HTTPException(
            status_code=404,
            detail="No se encontró el dataset solicitado."
        )

    file_path = RAW_DIR / dataset.stored_filename
    if file_path.is_file():
        try:
            file_path.unlink()
        except OSError:
            pass

    db.delete(dataset)
    db.commit()

    return {
        "message": f"Dataset {dataset_id} eliminado exitosamente."
    }


# ==================================================
# 7. INGESTA MASIVA DE ARCHIVOS DE LA NASA (DATA-SCIENCE)
# ==================================================

@router.post("/files/ingest-nasadata")
def trigger_nasa_ingestion(
    db: Session = Depends(get_db)
):
    """
    Ingesta masiva automatizada de los datasets y reportes de la NASA preparados por el equipo de ciencia de datos:
    - Ingesta archivos CSV creando registros Evidence con ID por experimento (test_id individual).
    - Ingesta PDFs y reportes técnicos vinculándolos a su correspondiente campaña y experimento.
    """
    from app.data_import.ingest_nasadata import run_full_nasa_ingestion
    try:
        report = run_full_nasa_ingestion(db=db)
        return {
            "status": "success",
            "message": "Ingesta de datos de la NASA completada correctamente.",
            "report": report
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error durante la ingesta de datos NASA: {str(e)}"
        )

