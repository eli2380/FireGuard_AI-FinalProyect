"""
Tests for Space Habitats Ranking and Partial Gravity Engines
"""

import os
import sys
import json
import pytest

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(BASE_DIR, "scripts")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")

if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from rank_investigations import InvestigationRanker, HABITAT_PRESETS
from partial_gravity_scaling import PartialGravityPredictor, GRAVITY_REGIMES

def test_investigation_ranker():
    ranker = InvestigationRanker()
    ranked_moon = ranker.rank("moon_base_artemis")
    assert len(ranked_moon) == 24
    assert ranked_moon[0]["rank"] == 1
    assert ranked_moon[0]["relevance_score"] >= ranked_moon[-1]["relevance_score"]
    
    # Top investigations for Moon base must include high-O2 campaigns (BRE or CFI-G or SAFFIRE)
    top_ids = [r["id"] for r in ranked_moon[:5]]
    assert "PSI-159" in top_ids or "PSI-20" in top_ids or "PSI-98" in top_ids

def test_partial_gravity_predictor():
    pg = PartialGravityPredictor()
    # Test all 4 regimes
    for regime in ["Microgravity", "Moon", "Mars", "Earth"]:
        res = pg.evaluate(
            material="PMMA",
            oxygen_pct=34.0,
            pressure_kpa=56.0,
            forced_flow_cms=5.0,
            target_gravity=regime
        )
        assert res["gravity_regime"] == regime
        assert "risk_score_0_100" in res
        assert 0.0 <= res["risk_score_0_100"] <= 100.0
        assert "flame_spread_rate_mms" in res["physics_parameters"]

def test_earth_benefits_file():
    earth_path = os.path.join(PROCESSED_DIR, "earth_benefits_transfer.json")
    assert os.path.exists(earth_path)
    with open(earth_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert "earth_applications" in data
    assert len(data["earth_applications"]) >= 4
