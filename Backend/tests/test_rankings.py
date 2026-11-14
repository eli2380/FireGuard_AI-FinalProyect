import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_get_all_habitats_ranking():
    response = client.get("/api/v1/rankings/habitats")
    assert response.status_code == 200
    data = response.json()
    assert "available_habitats" in data
    assert "moon_base_artemis" in data["available_habitats"]
    assert "pressurized_rover" in data["available_habitats"]


def test_get_specific_habitat_ranking():
    response = client.get("/api/v1/rankings/habitats?habitat=moon_base_artemis")
    assert response.status_code == 200
    data = response.json()
    assert data["habitat_id"] == "moon_base_artemis"
    assert "habitat_info" in data
    assert data["habitat_info"]["oxygen_pct"] == 34.0
    assert len(data["top_investigations"]) >= 3
    # Check top 1
    top1 = data["top_investigations"][0]
    assert "relevance_score" in top1
    assert "justification" in top1


def test_get_invalid_habitat_returns_404():
    response = client.get("/api/v1/rankings/habitats?habitat=non_existent_habitat")
    assert response.status_code == 404


def test_rank_experiments_by_custom_environment():
    payload = {
        "environment_name": "Base Lunar Artemis - Módulo Hábitat",
        "oxygen_percentage": 34.0,
        "pressure_kpa": 56.0,
        "flow_velocity_cms": 5.0,
        "gravity_level": "1/6 g",
        "material": "PMMA",
        "safety_pillar": "prevenir",
        "weight_fuel": 0.35,
        "weight_oxygen": 0.30,
        "weight_gravity": 0.20,
        "weight_flow": 0.15,
        "limit": 5
    }
    response = client.post("/api/v1/rankings/environment", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["environment_name"] == "Base Lunar Artemis - Módulo Hábitat"
    assert len(data["ranked_experiments"]) <= 5
    assert len(data["ranked_experiments"]) > 0

    first_item = data["ranked_experiments"][0]
    assert first_item["rank"] == 1
    assert "match_percentage" in first_item
    assert "score_breakdown" in first_item
    assert "justification" in first_item
    assert len(data["knowledge_gaps"]) > 0  # Flags partial gravity gap


def test_get_catalog_and_simulation_matrix():
    # Catalog
    r_cat = client.get("/api/v1/catalog")
    assert r_cat.status_code == 200
    cat_data = r_cat.json()
    assert len(cat_data) == 24

    # Simulation matrix
    r_sim = client.get("/api/v1/simulation/matrix")
    assert r_sim.status_code == 200
    sim_data = r_sim.json()
    assert "scenarios" in sim_data

    # Earth benefits
    r_eb = client.get("/api/v1/earth-benefits")
    assert r_eb.status_code == 200
    eb_data = r_eb.json()
    assert "earth_applications" in eb_data
