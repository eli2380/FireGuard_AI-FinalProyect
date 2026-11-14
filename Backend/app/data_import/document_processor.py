import hashlib
import io
import re
from typing import Optional


def compute_sha256(content: bytes) -> str:
    """Calcula el hash SHA256 para integridad y detección de duplicados."""
    hasher = hashlib.sha256()
    hasher.update(content)
    return hasher.hexdigest()


def sanitize_surrogates(text: str) -> str:
    """Elimina o reemplaza caracteres surrogate huérfanos provenientes de fuentes matemáticas en PDFs."""
    if not text:
        return ""
    try:
        return text.encode('utf-16', 'surrogatepass').decode('utf-16', 'replace')
    except Exception:
        return text.encode('ascii', 'ignore').decode('ascii')


def extract_pages_from_pdf(content: bytes) -> list[tuple[int, str]]:
    """Extrae el texto de un PDF página por página (1-based index)."""
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(content))
    pages_data: list[tuple[int, str]] = []

    for idx, page in enumerate(reader.pages, start=1):
        try:
            text = page.extract_text() or ""
            text = sanitize_surrogates(text)
        except Exception:
            text = ""
        # Normalizar espacios en blanco repetitivos
        cleaned_text = re.sub(r"[ \t]+", " ", text).strip()
        pages_data.append((idx, cleaned_text))

    return pages_data


def extract_pages_from_pptx(content: bytes) -> list[tuple[int, str]]:
    """Extrae el texto de una presentación PPTX diapositiva por diapositiva (1-based index)."""
    from pptx import Presentation

    prs = Presentation(io.BytesIO(content))
    slides_data: list[tuple[int, str]] = []

    for idx, slide in enumerate(prs.slides, start=1):
        texts: list[str] = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                for paragraph in shape.text_frame.paragraphs:
                    para = paragraph.text.strip()
                    if para:
                        texts.append(para)
        slide_text = "\n".join(texts).strip()
        cleaned_text = re.sub(r"[ \t]+", " ", slide_text).strip()
        slides_data.append((idx, cleaned_text))

    return slides_data


def extract_pages_from_text(content: bytes) -> list[tuple[int, str]]:
    """Extrae texto de archivos .txt o .md."""
    try:
        raw_text = content.decode("utf-8")
    except UnicodeDecodeError:
        raw_text = content.decode("latin-1", errors="replace")

    # Si contiene saltos de página estándar ASCII Form Feed (\x0c)
    if "\x0c" in raw_text:
        parts = raw_text.split("\x0c")
        return [
            (idx, re.sub(r"[ \t]+", " ", p).strip())
            for idx, p in enumerate(parts, start=1)
            if p.strip()
        ]

    # De lo contrario, dividir en bloques lógicos de ~2500 caracteres
    cleaned = re.sub(r"[ \t]+", " ", raw_text).strip()
    if not cleaned:
        return [(1, "")]

    page_len = 2500
    pages_data: list[tuple[int, str]] = []
    start = 0
    page_num = 1
    while start < len(cleaned):
        end = min(start + page_len, len(cleaned))
        pages_data.append((page_num, cleaned[start:end].strip()))
        start = end
        page_num += 1

    return pages_data


def extract_pages_from_docx(content: bytes) -> list[tuple[int, str]]:
    """Extrae texto de archivos de Microsoft Word .docx dividiéndolo en páginas lógicas."""
    import zipfile
    import xml.etree.ElementTree as ET

    try:
        with zipfile.ZipFile(io.BytesIO(content)) as z:
            xml_content = z.read("word/document.xml")
            root = ET.fromstring(xml_content)
            paragraphs = []
            for p in root.iter():
                if p.tag.endswith("}p"):
                    p_text = "".join([e.text for e in p.iter() if e.tag.endswith("}t") and e.text])
                    if p_text.strip():
                        paragraphs.append(p_text.strip())

            full_text = "\n\n".join(paragraphs)
            full_text = sanitize_surrogates(full_text)
            return extract_pages_from_text(full_text.encode("utf-8"))
    except Exception as e:
        return [(1, f"Error extrayendo texto docx: {str(e)}")]


def extract_document_pages(content: bytes, filename: str) -> tuple[str, list[tuple[int, str]]]:
    """
    Detecta la extensión y extrae el texto del archivo página por página.
    Retorna: (file_type, [(pagina_num, texto), ...])
    """
    ext = filename.lower().split(".")[-1] if "." in filename else ""

    if ext == "pdf":
        file_type = "pdf"
        pages = extract_pages_from_pdf(content)
    elif ext in ("pptx", "ppt"):
        file_type = "pptx"
        pages = extract_pages_from_pptx(content)
    elif ext in ("docx", "doc"):
        file_type = "docx"
        pages = extract_pages_from_docx(content)
    elif ext in ("txt", "md", "csv", "json"):
        file_type = ext
        pages = extract_pages_from_text(content)
    else:
        raise ValueError(
            f"Formato de archivo '.{ext}' no soportado. "
            f"Formatos permitidos: .pdf, .pptx, .docx, .txt, .md, .json"
        )

    if not pages:
        pages = [(1, "")]

    return file_type, pages


def chunk_document_pages(
    pages: list[tuple[int, str]],
    chunk_size: int = 800,
    overlap: int = 120
) -> list[dict]:
    """
    Divide las páginas en fragmentos (chunks) con solapamiento,
    preservando siempre el número de página/diapositiva de origen.
    """
    all_chunks: list[dict] = []
    global_index = 0

    for page_num, text in pages:
        text = text.strip()
        if not text:
            continue

        if len(text) <= chunk_size:
            all_chunks.append({
                "chunk_index": global_index,
                "page_number": page_num,
                "content": text,
                "char_count": len(text)
            })
            global_index += 1
        else:
            start = 0
            while start < len(text):
                end = min(start + chunk_size, len(text))
                chunk_slice = text[start:end].strip()

                if chunk_slice:
                    all_chunks.append({
                        "chunk_index": global_index,
                        "page_number": page_num,
                        "content": chunk_slice,
                        "char_count": len(chunk_slice)
                    })
                    global_index += 1

                if end >= len(text):
                    break
                start += max(chunk_size - overlap, 50)

    return all_chunks
