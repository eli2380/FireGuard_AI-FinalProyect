import io
import pytest

from app.bot.condition_extractor import extract_conditions_from_text


def test_condition_extractor_free_text():
    text = "Methane fire inside lunar habitat with 30% oxygen and low flow"
    conditions = extract_conditions_from_text(text)

    assert conditions.fuel == "Methane"
    assert conditions.oxygen_percentage == 30.0
    assert conditions.gravity_level == "1/6 g"
    assert "Low" in (conditions.flow_velocity or "")

    # Gravity should be tagged as inferred because of "lunar habitat"
    grav_item = next(i for i in conditions.items if i.variable == "gravity_level")
    assert grav_item.source == "inferred"


def test_condition_extractor_with_overrides():
    text = "Fuego en cabina"
    overrides = {
        "fuel": "Heptane",
        "oxygen_percentage": 25.5,
        "gravity_level": "Microgravity"
    }
    conditions = extract_conditions_from_text(text, overrides=overrides)

    assert conditions.fuel == "Heptane"
    assert conditions.oxygen_percentage == 25.5
    assert conditions.gravity_level == "Microgravity"


@pytest.fixture
def populated_dataset_for_bot(client):
    csv_content = (
        b"Investigation,Experiment,Fuel,O2,Pressure_kPa,Flow_Rate,Gravity,Result\n"
        b"BRE,BRE-01,Methane,21.0,101.3,5.0,Microgravity,sustained\n"
        b"BRE,BRE-02,Methane,30.0,101.3,0.0,Microgravity,sustained\n"
        b"FLEX,FLEX-01,Heptane,18.0,95.0,2.5,Microgravity,extinguished\n"
    )
    files = {"file": ("bot_test_data.csv", io.BytesIO(csv_content), "text/csv")}
    upload_res = client.post("/api/files/analyze", files=files)
    assert upload_res.status_code == 200
    return upload_res.json()["dataset_id"]


def test_assistant_ask_with_matching_evidence(client, populated_dataset_for_bot):
    payload = {
        "question": "What is the behavior of a methane fire in microgravity with 21% oxygen?",
        "max_evidence_count": 3
    }
    res = client.post("/api/assistant/ask", json=payload)
    assert res.status_code == 200
    data = res.json()

    assert data["sufficiency_status"] == "SUFFICIENT"
    assert data["confidence"] in ("HIGH", "MEDIUM")
    assert data["detected_conditions"]["fuel"] == "Methane"
    assert data["detected_conditions"]["oxygen_percentage"] == 21.0
    assert len(data["evidence_used"]) >= 1

    # Verify epistemic honesty in claims
    assert len(data["claims"]) > 0
    valid_statuses = {"OBSERVED", "INFERRED", "PREDICTED", "UNKNOWN"}
    for claim in data["claims"]:
        assert claim["epistemic_status"] in valid_statuses
        assert len(claim["statement"]) > 5

    # Check answers exist
    assert len(data["plain_language_answer"]) > 20
    assert len(data["technical_view"]) > 20
    assert data["outcome_tendency"] in ("sustained", "unstable", "extinguished")


def test_assistant_ask_no_data(client, populated_dataset_for_bot):
    payload = {
        "question": "How does kerosene burn in 80% oxygen under martian gravity?"
    }
    res = client.post("/api/assistant/ask", json=payload)
    assert res.status_code == 200
    data = res.json()

    # Should report no data or insufficient data
    assert data["sufficiency_status"] in ("NO_DATA", "INSUFFICIENT")
    assert data["confidence"] in ("NO_DATA", "LOW")
    assert len(data["knowledge_gaps"]) >= 1


def test_assistant_models_endpoint(client):
    res = client.get("/api/assistant/models")
    assert res.status_code == 200
    data = res.json()
    assert "configured_fallback_models" in data
    assert len(data["configured_fallback_models"]) >= 2
    assert "gemini-3.8-flash" in data["configured_fallback_models"]


def test_assistant_colloquial_and_vague_query(client, populated_dataset_for_bot):
    # Pregunta vaga y coloquial exactamente como la planteó el usuario
    payload = {
        "question": "Oe decime algunos experimentos que se caractericen con fuego de metano en microgravedad con oxigeno d bajo porcentaje al igual que el flujo"
    }
    res = client.post("/api/assistant/ask", json=payload)
    assert res.status_code == 200
    data = res.json()

    assert data["sufficiency_status"] == "SUFFICIENT"
    assert data["detected_conditions"]["fuel"] == "Methane"
    assert data["detected_conditions"]["gravity_level"] == "Microgravity"
    assert data["detected_conditions"]["oxygen_level"] == "low"
    assert "Low" in (data["detected_conditions"]["flow_velocity"] or "")
    assert data["overall_match_percentage"] > 70

    # Verificar que el mensaje es conversacional y menciona el porcentaje de coincidencia
    plain = data["plain_language_answer"]
    assert "Claro" in plain or "coinciden" in plain or "experimento" in plain
    assert "%" in plain
    assert len(data["evidence_used"]) >= 1
    assert data["evidence_used"][0]["match_percentage"] > 70
