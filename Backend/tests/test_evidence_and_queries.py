import io
import pytest


@pytest.fixture
def populated_dataset_and_evidence(client):
    # CSV con variables conocidas y columnas no estándar arbitrarias
    csv_content = (
        b"Investigation,Experiment,Fuel,O2,Pressure_kPa,Flow_Rate,Gravity,Result,Burn_Rate,Custom_Sensor_X\n"
        b"BRE,BRE-01,Methane,21.0,101.3,5.0,Microgravity,sustained,12.5,0\n"
        b"BRE,BRE-02,Methane,30.0,101.3,0.0,Microgravity,sustained,18.2,100\n"
        b"FLEX,FLEX-01,Heptane,18.0,95.0,2.5,Microgravity,extinguished,0.0,none\n"
        b"BASS,BASS-01,Wax,25.0,105.0,10.0,1/6 g,unstable,,250\n"
    )
    files = {"file": ("nasa_experiment_data.csv", io.BytesIO(csv_content), "text/csv")}
    upload_res = client.post("/api/files/analyze", files=files)
    assert upload_res.status_code == 200
    dataset_id = upload_res.json()["dataset_id"]
    return dataset_id


def test_automatic_evidence_creation_on_upload(client, populated_dataset_and_evidence):
    dataset_id = populated_dataset_and_evidence

    # List evidences created for this dataset
    res = client.get(f"/api/evidence?dataset_id={dataset_id}")
    assert res.status_code == 200
    data = res.json()
    assert data["total"] == 4
    assert len(data["items"]) == 4

    # Verify first item fields
    item = data["items"][0]
    assert item["dataset_file_id"] == dataset_id
    assert item["source_row_index"] == 0
    assert item["fuel"] == "Methane"
    assert item["oxygen_percentage"] == 21.0
    assert item["outcome"] == "sustained"
    assert item["epistemic_status"] == "OBSERVED"
    assert "Burn_Rate" in item["raw_data"]
    assert item["raw_data"]["Burn_Rate"] == "12.5" or item["raw_data"]["Burn_Rate"] == 12.5


def test_filter_evidence_by_physical_parameters(client, populated_dataset_and_evidence):
    # Filter by fuel
    res_fuel = client.get("/api/evidence?fuel=Heptane")
    assert res_fuel.status_code == 200
    assert res_fuel.json()["total"] == 1
    assert res_fuel.json()["items"][0]["investigation"] == "FLEX"

    # Filter by oxygen range (>= 25%)
    res_o2 = client.get("/api/evidence?min_oxygen=25.0")
    assert res_o2.status_code == 200
    assert res_o2.json()["total"] == 2  # BRE-02 (30%) and BASS-01 (25%)

    # Filter by gravity
    res_grav = client.get("/api/evidence?gravity_level=1/6")
    assert res_grav.status_code == 200
    assert res_grav.json()["total"] == 1
    assert res_grav.json()["items"][0]["experiment_name"] == "BASS-01"

    # Filter by outcome
    res_out = client.get("/api/evidence?outcome=extinguished")
    assert res_out.status_code == 200
    assert res_out.json()["total"] == 1


def test_generic_raw_filter_independent_of_nasa_columns(client, populated_dataset_and_evidence):
    # Filter by arbitrary column not in standard physical schema
    res_raw = client.get("/api/evidence?raw_filter_key=Custom_Sensor_X&raw_filter_value=100")
    assert res_raw.status_code == 200
    assert res_raw.json()["total"] == 1
    assert res_raw.json()["items"][0]["experiment_name"] == "BRE-02"


def test_free_text_search(client, populated_dataset_and_evidence):
    res = client.get("/api/evidence?q=Wax")
    assert res.status_code == 200
    assert res.json()["total"] == 1
    assert res.json()["items"][0]["fuel"] == "Wax"


def test_evidence_detail_with_source_reference(client, populated_dataset_and_evidence):
    # Get all evidences to grab one ID
    list_res = client.get("/api/evidence?limit=1")
    evidence_id = list_res.json()["items"][0]["id"]

    detail_res = client.get(f"/api/evidence/{evidence_id}")
    assert detail_res.status_code == 200
    detail = detail_res.json()
    assert detail["id"] == evidence_id
    assert detail["original_filename"] == "nasa_experiment_data.csv"
    assert detail["source_row_index"] == 0
    assert "unreported_fields" in detail["metadata_info"]


def test_variables_summary_and_audit(client, populated_dataset_and_evidence):
    dataset_id = populated_dataset_and_evidence
    res = client.get(f"/api/evidence/variables/summary?dataset_id={dataset_id}")
    assert res.status_code == 200
    data = res.json()
    assert data["total_evidences"] == 4

    # Check physical variables summary
    phys = data["physical_variables"]
    assert "oxygen_percentage" in phys
    assert phys["oxygen_percentage"]["min"] == 18.0
    assert phys["oxygen_percentage"]["max"] == 30.0

    # Check generic columns audit: distinguishing 0 vs unreported
    generic_cols = {c["variable"]: c for c in data["generic_columns"]}
    assert "Burn_Rate" in generic_cols
    # BASS-01 had empty Burn_Rate
    assert generic_cols["Burn_Rate"]["unreported_count"] == 1

    assert "Custom_Sensor_X" in generic_cols
    # BRE-01 had 0, FLEX-01 had 'none' (unreported)
    assert generic_cols["Custom_Sensor_X"]["zeros_count"] >= 1


def test_compare_experiments(client, populated_dataset_and_evidence):
    list_res = client.get("/api/evidence?limit=3")
    items = list_res.json()["items"]
    ids = [item["id"] for item in items[:2]]

    payload = {"evidence_ids": ids}
    res = client.post("/api/evidence/compare", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["compared_count"] == 2
    assert len(data["evidences"]) == 2
    assert len(data["variable_matrix"]) > 0


def test_compare_insufficient_or_invalid_ids(client):
    # Less than 2 IDs fails with 422 (validation error)
    res_few = client.post("/api/evidence/compare", json={"evidence_ids": [1]})
    assert res_few.status_code == 422

    # Non-existent IDs fail with 400
    res_missing = client.post("/api/evidence/compare", json={"evidence_ids": [99991, 99992]})
    assert res_missing.status_code == 400


def test_cors_preflight(client):
    response = client.options(
        "/api/evidence",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "Content-Type",
        }
    )
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") in ("http://localhost:3000", "*")
