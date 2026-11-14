import io
import pytest
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from pptx import Presentation


def create_sample_pdf(pages_text: list[str]) -> bytes:
    """Genera un archivo PDF válido en memoria con texto por página."""
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    for text in pages_text:
        c.drawString(72, 720, text)
        c.showPage()
    c.save()
    buffer.seek(0)
    return buffer.getvalue()


def create_sample_pptx(slides_text: list[str]) -> bytes:
    """Genera una presentación PPTX válida en memoria con diapositivas."""
    prs = Presentation()
    for text in slides_text:
        slide = prs.slides.add_slide(prs.slide_layouts[1])
        slide.shapes.title.text = text
    buf = io.BytesIO()
    prs.save(buf)
    buf.seek(0)
    return buf.getvalue()


@pytest.fixture
def evidence_for_documents(client):
    """Crea un dataset con un experimento para vincular documentos."""
    csv_content = (
        b"Investigation,Experiment,Fuel,O2,Pressure_kPa,Flow_Rate,Gravity,Result\n"
        b"BRE,BRE-01,Methane,21.0,101.3,5.0,Microgravity,sustained\n"
    )
    files = {"file": ("bre_sample.csv", io.BytesIO(csv_content), "text/csv")}
    upload_res = client.post("/api/files/analyze", files=files)
    assert upload_res.status_code == 200

    # Obtener el ID de la evidencia creada
    evidences_res = client.get("/api/evidence")
    assert evidences_res.status_code == 200
    ev_list = evidences_res.json()["items"]
    assert len(ev_list) > 0
    return ev_list[0]["id"]


def test_upload_pdf_linked_to_evidence(client, evidence_for_documents):
    ev_id = evidence_for_documents

    # Crear PDF de 2 páginas
    pdf_bytes = create_sample_pdf([
        "NASA Technical Report for Experiment BRE-01. Flame ignition under microgravity.",
        "Observation on Page 2: Spherically symmetric soot shell observed at 21% O2 under low flow."
    ])

    files = {"file": ("NASA_BRE01_Report.pdf", io.BytesIO(pdf_bytes), "application/pdf")}
    data = {
        "evidence_id": str(ev_id),
        "title": "Reporte de Extinción y Hollín BRE-01"
    }

    res = client.post("/api/documents/upload", files=files, data=data)
    assert res.status_code == 201
    res_json = res.json()

    assert res_json["status"] == "success"
    doc = res_json["document"]
    assert doc["original_filename"] == "NASA_BRE01_Report.pdf"
    assert doc["file_type"] == "pdf"
    assert doc["total_pages"] == 2
    assert doc["total_chunks"] >= 2
    assert doc["evidence_id"] == ev_id
    assert doc["experiment_name"] == "BRE-01"  # Auto-completado desde evidence
    assert doc["investigation"] == "BRE"      # Auto-completado desde evidence

    # Verificar que aparece en la lista de documentos
    list_res = client.get(f"/api/documents?evidence_id={ev_id}")
    assert list_res.status_code == 200
    assert len(list_res.json()) == 1

    # Consultar detalle del documento y sus chunks
    doc_id = doc["id"]
    detail_res = client.get(f"/api/documents/{doc_id}")
    assert detail_res.status_code == 200
    chunks = detail_res.json()["chunks"]
    assert len(chunks) >= 2
    assert chunks[0]["page_number"] == 1
    assert chunks[1]["page_number"] == 2

    # Búsqueda en fragmentos
    search_res = client.get("/api/documents/search/chunks?query=soot")
    assert search_res.status_code == 200
    search_results = search_res.json()
    assert len(search_results) > 0
    assert search_results[0]["page_number"] == 2
    assert "soot shell" in search_results[0]["content"].lower()


def test_upload_pptx_slides(client):
    pptx_bytes = create_sample_pptx([
        "NASA Slide 1: Overview of ACME Flame Stability Project",
        "NASA Slide 2: Radiative Loss and Extinction Boundaries",
        "NASA Slide 3: Recommendations for Partial Gravity Habitats"
    ])

    files = {"file": ("ACME_Presentation.pptx", io.BytesIO(pptx_bytes), "application/vnd.openxmlformats-officedocument.presentationml.presentation")}
    data = {
        "experiment_name": "ACME-05",
        "investigation": "ACME"
    }

    res = client.post("/api/documents/upload", files=files, data=data)
    assert res.status_code == 201
    doc = res.json()["document"]
    assert doc["file_type"] == "pptx"
    assert doc["total_pages"] == 3
    assert doc["experiment_name"] == "ACME-05"


def test_duplicate_document_upload_rejected(client):
    text_content = b"Documento de prueba para detectar duplicados por hash sha256."
    files = {"file": ("reporte_duplicado.txt", io.BytesIO(text_content), "text/plain")}

    # Primera subida exitosa
    res1 = client.post("/api/documents/upload", files=files)
    assert res1.status_code == 201

    # Segunda subida con idéntico contenido -> 409 Conflict
    files2 = {"file": ("reporte_duplicado_copia.txt", io.BytesIO(text_content), "text/plain")}
    res2 = client.post("/api/documents/upload", files=files2)
    assert res2.status_code == 409
    assert "ya fue subido previamente" in res2.json()["detail"]


def test_upload_validation_errors(client):
    # 1. Archivo vacío
    files_empty = {"file": ("vacio.pdf", io.BytesIO(b""), "application/pdf")}
    res_empty = client.post("/api/documents/upload", files=files_empty)
    assert res_empty.status_code == 400

    # 2. Extensión no permitida
    files_invalid = {"file": ("script.exe", io.BytesIO(b"binario"), "application/octet-stream")}
    res_invalid = client.post("/api/documents/upload", files=files_invalid)
    assert res_invalid.status_code == 400
    assert "no soportado" in res_invalid.json()["detail"]

    # 3. Evidence ID inexistente
    files_pdf = {"file": ("test.pdf", io.BytesIO(create_sample_pdf(["Test"])), "application/pdf")}
    res_not_found = client.post("/api/documents/upload", files=files_pdf, data={"evidence_id": "99999"})
    assert res_not_found.status_code == 404
    assert "No se encontró ningún experimento" in res_not_found.json()["detail"]


def test_delete_document_and_chunks(client):
    text_bytes = b"Capitulo 1: Mediciones termofisicas en combustores experimentales."
    files = {"file": ("doc_para_borrar.txt", io.BytesIO(text_bytes), "text/plain")}

    res = client.post("/api/documents/upload", files=files)
    assert res.status_code == 201
    doc_id = res.json()["document"]["id"]

    # Eliminar
    del_res = client.delete(f"/api/documents/{doc_id}")
    assert del_res.status_code == 200
    assert del_res.json()["status"] == "success"

    # Verificar que ya no existe
    get_res = client.get(f"/api/documents/{doc_id}")
    assert get_res.status_code == 404


def test_rag_bot_cites_uploaded_pdf(client, evidence_for_documents):
    ev_id = evidence_for_documents

    # Subir un reporte científico vinculado a esta evidencia
    pdf_bytes = create_sample_pdf([
        "NASA Glenn Technical Paper 2026: In experiment BRE-01, methane flame exhibited stable blue chemiluminescence at page 1.",
        "Crucial Observation on Page 2: Radiative cooling at low ambient flow velocity resulted in spherical flame geometry."
    ])
    files = {"file": ("NASA_BRE01_Chemiluminescence.pdf", io.BytesIO(pdf_bytes), "application/pdf")}
    upload_res = client.post(
        "/api/documents/upload",
        files=files,
        data={"evidence_id": str(ev_id)}
    )
    assert upload_res.status_code == 201

    # Preguntar al bot por este experimento o condiciones de combustión
    ask_payload = {
        "question": "What happened with the methane flame chemiluminescence in BRE-01?",
        "max_evidence_count": 3
    }
    bot_res = client.post("/api/assistant/ask", json=ask_payload)
    assert bot_res.status_code == 200
    bot_data = bot_res.json()

    # Verificar que el bot cita el documento y la página
    citations = bot_data.get("document_citations", [])
    assert len(citations) > 0
    first_citation = citations[0]
    assert first_citation["document_name"] == "NASA_BRE01_Chemiluminescence.pdf"
    assert first_citation["page_number"] in (1, 2)
    assert "chemiluminescence" in first_citation["snippet"].lower()
    assert first_citation["evidence_id"] == ev_id

    # La respuesta en lenguaje plano y técnico debe mencionar la página o el reporte
    plain_text = bot_data["plain_language_answer"]
    assert "NASA_BRE01_Chemiluminescence.pdf" in plain_text or "Página" in plain_text or "página" in plain_text
