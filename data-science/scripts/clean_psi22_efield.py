#!/usr/bin/env python3
"""
ETL and Data Cleaning Script for NASA Physical Sciences Informatics (PSI-22)
Study: ACME Electric-Field Effects on Laminar Diffusion Flames (E-FIELD) aboard the ISS

Standardizes electric field suppression and flame dynamics under electrical mesh polarities.
Strictly complies with FireGuard AI Backend & Database schema requirements.
"""

from pathlib import Path
import json
import re
import pandas as pd
import numpy as np


def process_psi22_data() -> pd.DataFrame:
    repo_root = Path(__file__).resolve().parents[2]
    raw_csv = repo_root / "data-science" / "data" / "raw" / "PSI-22" / "PSI-22_Experimental table_ACME E-FIELD Flames.csv"
    processed_dir = repo_root / "data-science" / "data" / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)

    if not raw_csv.exists():
        raise FileNotFoundError(f"Raw CSV not found at {raw_csv}")

    df = pd.read_csv(raw_csv).dropna(subset=["Test Day"])
    records = []

    for idx, row in df.iterrows():
        test_day = int(row["Test Day"])
        test_id = f"EFIELD-{test_day}-{idx+1:02d}"

        fuel_raw = str(row["Fuel Bottle"]).strip()
        fuel_std = "Methane (100% CH4)" if "CH4" in fuel_raw else "Ethylene (100% C2H4)" if "C2H4" in fuel_raw else fuel_raw
        
        flames_ignited = int(row["Flames Ignited"]) if pd.notna(row.get("Flames Ignited")) else 0
        outcome = "sustained" if flames_ignited > 0 else "extinguished"

        polarity = str(row.get("Mesh Polarity")).strip() if pd.notna(row.get("Mesh Polarity")) else "none"
        test_type = str(row.get("Test Type")).strip() if pd.notna(row.get("Test Type")) else ""
        notes = str(row.get("Notes")).strip() if pd.notna(row.get("Notes")) else ""

        records.append({
            "test_id": test_id,
            "investigation": "E-FIELD",
            "fuel": fuel_std,
            "oxygen_percentage": 21.0,  # Ambient ISS CIR air
            "pressure_kpa": 101.35,     # Ambient CIR chamber pressure
            "flow_velocity_cms": 0.0,   # Quiescent coflow/gas jet chamber
            "gravity_level": "Microgravity",
            "outcome": outcome,
            "mesh_polarity": polarity,
            "test_type": test_type,
            "flames_ignited": flames_ignited,
            "notes": notes if notes else None
        })

    clean_df = pd.DataFrame(records)
    output_csv = processed_dir / "psi_22_efield_clean.csv"
    clean_df.to_csv(output_csv, index=False, encoding="utf-8")

    dict_json = processed_dir / "psi_22_efield_dictionary.json"
    with open(dict_json, "w", encoding="utf-8") as f:
        json.dump({
            "dataset_name": "NASA PSI-22 ACME E-FIELD Flames",
            "source": "NASA Physical Sciences Informatics & Glenn Research Center",
            "description": "Microgravity flame control and soot suppression via high-voltage electric fields."
        }, f, indent=2)

    print(f"Processed PSI-22 E-FIELD: {len(clean_df)} rows -> {output_csv}")
    return clean_df


if __name__ == "__main__":
    process_psi22_data()
