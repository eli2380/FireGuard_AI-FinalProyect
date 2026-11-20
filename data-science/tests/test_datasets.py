"""
Unit & Integration Tests for FireGuard Curie-X Datasets
Verifies schema, UTF-8 encoding, and Elizabeth's backend contract.
"""

import os
import json
import pytest
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")

EXPECTED_COLUMNS = [
    "test_id", "investigation", "fuel", "oxygen_percentage",
    "pressure_kpa", "flow_velocity_cms", "gravity_level", "outcome"
]
VALID_OUTCOMES = {"sustained", "unstable", "extinguished"}

def test_master_experiments_dataset():
    path = os.path.join(PROCESSED_DIR, "fireguard_master_experiments.csv")
    assert os.path.exists(path), f"Master dataset not found at {path}"
    
    df = pd.read_csv(path)
    assert len(df) == 1219, f"Expected 1,219 experiments, got {len(df)}"
    
    for col in EXPECTED_COLUMNS:
        assert col in df.columns, f"Missing required column: {col}"
        
    outcomes = set(df["outcome"].unique())
    assert outcomes.issubset(VALID_OUTCOMES), f"Invalid outcomes detected: {outcomes - VALID_OUTCOMES}"
    
    # Check that controlled zero is preserved
    zero_flows = (df["flow_velocity_cms"] == 0.0).sum()
    assert zero_flows > 50, f"Expected controlled zero flow entries, got {zero_flows}"

def test_psi_24_catalog():
    json_path = os.path.join(PROCESSED_DIR, "psi_24_catalog.json")
    csv_path = os.path.join(PROCESSED_DIR, "psi_24_catalog.csv")
    
    assert os.path.exists(json_path), "Catalog JSON missing"
    assert os.path.exists(csv_path), "Catalog CSV missing"
    
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert len(data) == 24, f"Expected 24 investigations, got {len(data)}"
    
    df_csv = pd.read_csv(csv_path)
    assert len(df_csv) == 24, f"Expected 24 investigations in CSV, got {len(df_csv)}"

def test_individual_clean_datasets():
    expected_files = [
        "psi_20_bre_clean.csv",
        "psi_22_efield_clean.csv",
        "psi_25_bass2_clean.csv",
        "psi_26_bass_clean.csv",
        "psi_68_flex2_clean.csv",
        "psi_69_flex_clean.csv",
        "psi_159_cfig_clean.csv",
        "psi_saffire_clean.csv",
        "psi_same_clean.csv"
    ]
    for filename in expected_files:
        path = os.path.join(PROCESSED_DIR, filename)
        assert os.path.exists(path), f"Clean dataset {filename} not found"
        df = pd.read_csv(path)
        assert len(df) > 0, f"Dataset {filename} is empty"
        for col in EXPECTED_COLUMNS:
            assert col in df.columns, f"Missing {col} in {filename}"
