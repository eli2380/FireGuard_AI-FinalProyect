
from app.data_import.inspection import inspect_source_file
from app.data_import.processor import (
    load_tabular_file,
    validate_dataframe
)


def analyze_tabular_file(file_path: str) -> dict:

    # 1. Obtener información del archivo original
    file_info = inspect_source_file(file_path)

    # 2. Leer los datos
    dataframe = load_tabular_file(file_path)

    # 3. Validar la estructura
    validation = validate_dataframe(dataframe)

    # 4. Describir las columnas
    columns_info = []

    for column in dataframe.columns:
        columns_info.append({
            "name": str(column),
            "data_type": str(dataframe[column].dtype),
            "missing_values": int(dataframe[column].isna().sum())
        })

    # 5. Construir el informe
    report = {
        "file": file_info,
        "validation": validation,
        "data_structure": {
            "columns": columns_info
        }
    }

    return report
