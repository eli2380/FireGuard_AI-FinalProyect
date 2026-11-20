
from pathlib import Path
import pandas as pd


def load_tabular_file(file_path: str) -> pd.DataFrame:

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"No se encontró el archivo: {file_path}"
        )

    extension = path.suffix.lower()

    if extension == ".csv":
        try:
            dataframe = pd.read_csv(path)
        except pd.errors.EmptyDataError:
            # Archivo CSV vacío sin columnas ni filas
            dataframe = pd.DataFrame()
        except pd.errors.ParserError as e:
            raise ValueError(f"Error de formato al analizar el archivo CSV: {str(e)}")
        except UnicodeDecodeError:
            try:
                dataframe = pd.read_csv(path, encoding="latin1")
            except Exception as e:
                raise ValueError(f"Error de codificación en el archivo CSV: {str(e)}")
        except Exception as e:
            raise ValueError(f"No fue posible interpretar el archivo CSV: {str(e)}")

    elif extension in [".xlsx", ".xls"]:
        try:
            dataframe = pd.read_excel(path)
        except Exception as e:
            raise ValueError(f"Error al leer el archivo Excel: {str(e)}")

    else:
        raise ValueError(
            f"Formato no compatible: {extension}"
        )

    return dataframe


def validate_dataframe(dataframe: pd.DataFrame) -> dict:

    errors = []
    warnings = []

    # Comprobar si el archivo está vacío
    if dataframe.empty:
        errors.append("El archivo no contiene registros.")

    # Comprobar si existen columnas
    if len(dataframe.columns) == 0:
        errors.append("El archivo no contiene columnas.")

    # Detectar nombres de columnas duplicados
    if dataframe.columns.duplicated().any():
        errors.append("Existen nombres de columnas duplicados.")

    # Detectar columnas completamente vacías
    empty_columns = dataframe.columns[
        dataframe.isna().all()
    ].tolist()

    if empty_columns:
        warnings.append(
            f"Columnas completamente vacías: {empty_columns}"
        )

    # Detectar valores faltantes
    missing_values = int(dataframe.isna().sum().sum())

    if missing_values > 0:
        warnings.append(
            f"Se encontraron {missing_values} valores faltantes."
        )

    return {
        "valid": len(errors) == 0,
        "rows": len(dataframe),
        "columns": len(dataframe.columns),
        "errors": errors,
        "warnings": warnings
    }
