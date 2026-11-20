#!/usr/bin/env python3
"""
ETL and Data Cleaning Script for NASA Physical Sciences Informatics (PSI-69)
Study: Flame Extinguishment Experiment (FLEX) aboard the ISS

Standardizes liquid fuel droplet extinction diameters and burning rates in microgravity.
Strictly complies with FireGuard AI Backend & Database schema requirements.
"""

from pathlib import Path
import json
import re
import pandas as pd
import numpy as np


def to_float_or_none(val) -> float | None:
    if pd.isna(val):
        return None
    try:
        return float(val)
    except (ValueError, TypeError):
        nums = re.findall(r"[-+]?\d*\.?\d+", str(val))
        if nums:
            return float(nums[0])
        return None


def process_psi69_data() -> pd.DataFrame:
    repo_root = Path(__file__).resolve().parents[2]
    raw_csv = repo_root / "data-science" / "data" / "raw" / "PSI-69" / "PSI-69_Experimental table_FLEX.csv"
    processed_dir = repo_root / "data-science" / "data" / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)

    if not raw_csv.exists():
        raise FileNotFoundError(f"Raw CSV not found at {raw_csv}")

    # Encoding is CP1252 due to Windows special dash characters in raw NASA files
    df = pd.read_csv(raw_csv, encoding="cp1252").dropna(subset=["FLEX Identifier"])
    records = []

    for idx, row in df.iterrows():
        ident = str(row["FLEX Identifier"]).strip()
        test_no = row.get("FLEX Test #")
        test_id = f"FLEX-{ident}-{test_no}" if pd.notna(test_no) else f"FLEX-{ident}"

        fuel_raw = str(row["Fuel"]).strip()
        fuel_std = f"Liquid Droplet ({fuel_raw})"

        # Oxygen mole fraction -> percentage
        o2_raw = row.get("O initial ambient composition; mole fraction")
        o2_pct = round(float(o2_raw) * 100.0, 2) if pd.notna(o2_raw) else None

        # Ambient pressure in mmHg -> kPa (1 mmHg = 0.133322 kPa)
        p_mmhg = row.get("Ambient pressure; mmHg")
        pressure_kpa = round(float(p_mmhg) * 0.133322, 2) if pd.notna(p_mmhg) else None

        # Droplet extinction parameters
        d_ext = to_float_or_none(row.get("Visible flame extinction diameter; mm"))
        test_end = str(row.get("Test end")).strip().lower() if pd.notna(row.get("Test end")) else ""
        
        # Outcome determination
        # If extinction diameter was reached or test ended in disruption/extinction -> 'extinguished'
        # If burned to completion without visible flame extinction -> 'sustained'
        outcome = "extinguished" if (d_ext is not None and d_ext > 0) or "extinct" in test_end or "disrupt" in test_end else "sustained"

        burn_time = to_float_or_none(row.get("Burn time; s"))
        d_init = to_float_or_none(row.get("Droplet initial diameter; mm"))
        burn_rate = to_float_or_none(row.get("Burning rate; mm"))

        records.append({
            "test_id": test_id,
            "investigation": "FLEX",
            "fuel": fuel_std,
            "oxygen_percentage": o2_pct,
            "pressure_kpa": pressure_kpa,
            "flow_velocity_cms": 0.0,  # Quiescent droplet combustion chamber
            "gravity_level": "Microgravity",
            "outcome": outcome,
            "droplet_initial_dia_mm": d_init,
            "extinction_dia_mm": d_ext,
            "burn_rate_mm_s": burn_rate,
            "burn_time_s": burn_time,
            "test_end_cause": str(row.get("Test end")).strip() if pd.notna(row.get("Test end")) else None
        })

    clean_df = pd.DataFrame(records)
    output_csv = processed_dir / "psi_69_flex_clean.csv"
    clean_df.to_csv(output_csv, index=False, encoding="utf-8")

    dict_json = processed_dir / "psi_69_flex_dictionary.json"
    with open(dict_json, "w", encoding="utf-8") as f:
        json.dump({
            "dataset_name": "NASA PSI-69 Flame Extinguishment Experiment (FLEX)",
            "source": "NASA Physical Sciences Informatics & CIR facility aboard ISS",
            "description": "Comprehensive microgravity droplet burning rates and extinction diameters for alkane and alcohol fuels."
        }, f, indent=2)

    print(f"Processed PSI-69 FLEX: {len(clean_df)} rows -> {output_csv}")
    return clean_df


if __name__ == "__main__":
    process_psi69_data()
