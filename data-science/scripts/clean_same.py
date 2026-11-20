#!/usr/bin/env python3
"""
ETL and Data Cleaning Script for NASA Physical Sciences Informatics (PSI-101, PSI-102)
Studies: Smoke Aerosol Measurement Experiment (SAME and SAME-R) aboard the ISS

Standardizes spacecraft smoke detection, aerosol particle generation, and smoldering in microgravity.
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


def process_same_data() -> pd.DataFrame:
    repo_root = Path(__file__).resolve().parents[2]
    raw_dir = repo_root / "data-science" / "data" / "raw"
    processed_dir = repo_root / "data-science" / "data" / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)

    records = []

    # 1. SAME-R (PSI-101) - 109 tests
    p101_path = raw_dir / "PSI-101" / "PSI-101_Experimental table_SAME-R.csv"
    if p101_path.exists():
        df101 = pd.read_csv(p101_path).dropna(subset=["SAME Test #"])
        for idx, row in df101.iterrows():
            t_num = str(row["SAME Test #"]).strip()
            test_id = f"SAMER-T{t_num}"
            mat = str(row.get("Sample Type", "Overheated material")).strip()
            flow_vel = to_float_or_none(row.get("Inlet velocity (cm/s)"))
            dur = to_float_or_none(row.get("Duration (sec)"))

            records.append({
                "test_id": test_id,
                "investigation": "SAME-R",
                "fuel": f"{mat} (Overheated wire/insulation)",
                "oxygen_percentage": 21.0,  # ISS cabin atmosphere
                "pressure_kpa": 101.35,     # ISS cabin standard pressure
                "flow_velocity_cms": flow_vel or 8.1,
                "gravity_level": "Microgravity",
                "outcome": "extinguished",  # Smoldering pre-fire aerosol without open flame
                "particle_size_ratio_rt_r0": to_float_or_none(row.get("Rt/R0")),
                "heating_duration_s": dur,
                "notes": str(row.get("Description", "")).strip() if pd.notna(row.get("Description")) else None
            })

    # 2. SAME (PSI-102) - 8 tests
    p102_path = raw_dir / "PSI-102" / "PSI-102_Experimental table_SAME.csv"
    if p102_path.exists():
        df102 = pd.read_csv(p102_path).dropna(subset=["Sample #"])
        for idx, row in df102.iterrows():
            s_num = str(row["Sample #"]).strip()
            test_id = f"SAME-T{s_num}"
            mat = str(row.get("Sample Material  ", "Material")).strip()
            flow_vel = to_float_or_none(row.get("Air Flow (cm/s)"))
            w_loss = to_float_or_none(row.get("Weight loss rate (mg/min)"))

            records.append({
                "test_id": test_id,
                "investigation": "SAME",
                "fuel": f"{mat} (Smoldering Pyrolysis)",
                "oxygen_percentage": 21.0,
                "pressure_kpa": 101.35,
                "flow_velocity_cms": flow_vel or 5.0,
                "gravity_level": "Microgravity",
                "outcome": "extinguished",
                "particle_size_ratio_rt_r0": None,
                "heating_duration_s": to_float_or_none(row.get("Aging Duration (minutes)", 1.0)) * 60.0 if to_float_or_none(row.get("Aging Duration (minutes)")) else 60.0,
                "notes": f"Weight loss rate: {w_loss} mg/min" if w_loss else None
            })

    clean_df = pd.DataFrame(records)
    output_csv = processed_dir / "psi_same_clean.csv"
    clean_df.to_csv(output_csv, index=False, encoding="utf-8")

    dict_json = processed_dir / "psi_same_dictionary.json"
    with open(dict_json, "w", encoding="utf-8") as f:
        json.dump({
            "dataset_name": "NASA PSI-101/102 Smoke Aerosol Measurement Experiment (SAME / SAME-R)",
            "source": "NASA Physical Sciences Informatics & ISS cabin payload",
            "description": "Smoke particle size distribution and smoldering aerosol measurements in microgravity for spacecraft fire detection calibration."
        }, f, indent=2)

    print(f"Processed SAME (PSI-101/102): {len(clean_df)} rows -> {output_csv}")
    return clean_df


if __name__ == "__main__":
    process_same_data()
