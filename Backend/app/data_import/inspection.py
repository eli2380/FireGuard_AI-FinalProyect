
from pathlib import Path
from hashlib import sha256


def inspect_source_file(file_path: str) -> dict:

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"No se encontró el archivo: {file_path}"
        )

    if not path.is_file():
        raise ValueError("La ruta indicada no corresponde a un archivo.")

    file_hash = sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            file_hash.update(chunk)

    return {
        "filename": path.name,
        "extension": path.suffix.lower(),
        "size_bytes": path.stat().st_size,
        "sha256": file_hash.hexdigest()
    }
