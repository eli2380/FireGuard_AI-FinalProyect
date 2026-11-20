import io
import pytest


def test_health_check(client):
    response = client.get("/api/health")
    # Health check uses real engine, returns online or degraded
    assert response.status_code in (200, 503)


def test_upload_valid_csv(client):
    csv_content = b"experimento,oxigeno,presion,resultado\nBRE-01,21.0,101.3,sustained\nFLEX-02,30.0,95.0,extinguished\n"
    files = {"file": ("dataset_test.csv", io.BytesIO(csv_content), "text/csv")}

    response = client.post("/api/files/analyze", files=files)
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Archivo analizado correctamente."
    assert "dataset_id" in data
    assert data["status"] == "valid"
    assert data["report"]["validation"]["rows"] == 2
    assert data["report"]["validation"]["columns"] == 4


def test_upload_invalid_extension(client):
    content = b"Texto sin formato tabular"
    files = {"file": ("invalido.txt", io.BytesIO(content), "text/plain")}

    response = client.post("/api/files/analyze", files=files)
    assert response.status_code == 400
    assert "Formato no compatible" in response.json()["detail"]


def test_list_and_get_dataset(client):
    csv_content = b"col1,col2\n10,20\n30,40\n"
    files = {"file": ("list_test.csv", io.BytesIO(csv_content), "text/csv")}
    upload_res = client.post("/api/files/analyze", files=files)
    dataset_id = upload_res.json()["dataset_id"]

    # List datasets
    list_res = client.get("/api/files?limit=10&offset=0")
    assert list_res.status_code == 200
    items = list_res.json()
    assert len(items) >= 1
    assert any(d["id"] == dataset_id for d in items)

    # Get single dataset detail
    detail_res = client.get(f"/api/files/{dataset_id}")
    assert detail_res.status_code == 200
    detail = detail_res.json()
    assert detail["id"] == dataset_id
    assert detail["original_filename"] == "list_test.csv"
    assert "report" in detail


def test_preview_dataset(client):
    csv_content = b"fuel,temp\nmethane,800\nhydrogen,1200\npropane,750\n"
    files = {"file": ("preview_test.csv", io.BytesIO(csv_content), "text/csv")}
    upload_res = client.post("/api/files/analyze", files=files)
    dataset_id = upload_res.json()["dataset_id"]

    # Preview with limit 2
    preview_res = client.get(f"/api/files/{dataset_id}/preview?limit=2&offset=0")
    assert preview_res.status_code == 200
    data = preview_res.json()
    assert data["dataset_id"] == dataset_id
    assert data["total_rows"] == 3
    assert len(data["records"]) == 2
    assert data["records"][0]["fuel"] == "methane"


def test_search_dataset_all_and_by_column(client):
    csv_content = b"investigation,fuel,gravity\nBRE,Methane,Microgravity\nFLEX,Heptane,Microgravity\nBASS,Wax,Lunar\n"
    files = {"file": ("search_test.csv", io.BytesIO(csv_content), "text/csv")}
    upload_res = client.post("/api/files/analyze", files=files)
    dataset_id = upload_res.json()["dataset_id"]

    # 1. Search all columns for "Methane"
    res_all = client.get(f"/api/files/{dataset_id}/search?q=Methane")
    assert res_all.status_code == 200
    data_all = res_all.json()
    assert data_all["total_matches"] == 1
    assert data_all["searched_column"] == "all"
    assert data_all["results"][0]["fuel"] == "Methane"

    # 2. Search specific column "gravity" for "Lunar"
    res_col = client.get(f"/api/files/{dataset_id}/search?q=Lunar&column=gravity")
    assert res_col.status_code == 200
    data_col = res_col.json()
    assert data_col["total_matches"] == 1
    assert data_col["searched_column"] == "gravity"
    assert data_col["results"][0]["investigation"] == "BASS"

    # 3. Search case-insensitive column name "FUEL"
    res_case = client.get(f"/api/files/{dataset_id}/search?q=heptane&column=FUEL")
    assert res_case.status_code == 200
    data_case = res_case.json()
    assert data_case["total_matches"] == 1
    assert data_case["results"][0]["investigation"] == "FLEX"

    # 4. Search in non-existent column returns 400
    res_bad_col = client.get(f"/api/files/{dataset_id}/search?q=test&column=columna_falsa")
    assert res_bad_col.status_code == 400
    assert "No existe la columna" in res_bad_col.json()["detail"]


def test_not_found_errors(client):
    res_get = client.get("/api/files/99999")
    assert res_get.status_code == 404

    res_preview = client.get("/api/files/99999/preview")
    assert res_preview.status_code == 404

    res_search = client.get("/api/files/99999/search?q=test")
    assert res_search.status_code == 404


def test_delete_dataset(client):
    csv_content = b"a,b\n1,2\n"
    files = {"file": ("delete_test.csv", io.BytesIO(csv_content), "text/csv")}
    upload_res = client.post("/api/files/analyze", files=files)
    dataset_id = upload_res.json()["dataset_id"]

    # Delete
    del_res = client.delete(f"/api/files/{dataset_id}")
    assert del_res.status_code == 200

    # Querying again gives 404
    get_res = client.get(f"/api/files/{dataset_id}")
    assert get_res.status_code == 404
