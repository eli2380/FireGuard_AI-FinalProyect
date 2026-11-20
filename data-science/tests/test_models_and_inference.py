"""
Unit & Integration Tests for ML Model and Inference Pipelines
"""

import os
import sys
import json
import pytest
import joblib

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(BASE_DIR, "scripts")
MODELS_DIR = os.path.join(BASE_DIR, "models")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")

if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from predict_flammability import predict_flammability, FlammabilityPredictor

def test_model_artifact_exists_and_loads():
    model_path = os.path.join(MODELS_DIR, "flammability_model.joblib")
    assert os.path.exists(model_path), "Model artifact flammability_model.joblib missing"
    
    model = joblib.load(model_path)
    assert hasattr(model, "predict"), "Loaded model does not have a predict method"
    assert hasattr(model, "predict_proba"), "Loaded model does not have a predict_proba method"

def test_predict_flammability_inference():
    res = predict_flammability(
        fuel="PMMA",
        oxygen_percentage=26.5,
        pressure_kpa=70.3,
        flow_velocity_cms=5.0
    )
    assert "prediction" in res
    assert res["prediction"] in ["sustained", "unstable", "extinguished"]
    assert "risk_score_0_100" in res
    assert 0.0 <= res["risk_score_0_100"] <= 100.0
    assert "probabilities" in res
    prob_sum = sum(res["probabilities"].values())
    assert abs(prob_sum - 1.0) < 0.01, f"Probabilities do not sum to 1: {prob_sum}"
    assert "recommendation" in res
    assert len(res["recommendation"]) > 10

def test_simulation_matrix_structure():
    matrix_path = os.path.join(PROCESSED_DIR, "flammability_simulation_matrix.json")
    assert os.path.exists(matrix_path), "flammability_simulation_matrix.json missing"
    
    with open(matrix_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    assert "scenarios" in data
    assert len(data["scenarios"]) == 540, f"Expected 540 simulation scenarios, got {len(data['scenarios'])}"
    first = data["scenarios"][0]
    assert "material_id" in first
    assert "oxygen_pct" in first
    assert "risk_score" in first
    assert "sim_params" in first
    assert "flame_color_hex" in first["sim_params"]
