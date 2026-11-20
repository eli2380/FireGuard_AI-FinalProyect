#!/usr/bin/env python3
"""
ETL and Data Cleaning Script for NASA Physical Sciences Informatics (PSI-68)
Study: Flame Extinguishment Experiment - 2 (FLEX-2) aboard the ISS

Standardizes liquid droplet combustion and radiative/straining extinction in microgravity.
Strictly complies with FireGuard AI Backend & Database schema requirements.
"""

from pathlib import Path
import json
import re
import pandas as pd
import numpy as np


def process_psi68_data() -> pd.DataFrame:
    repo_root = Path(__file__).resolve().parents[2]
    raw_csv = repo_root / "data-science" / "data" / "raw" / "PSI-68" / "PSI-68_Experimental table_Flex2.csv"
    processed_dir = repo_root / "data-science" / "data" / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)

    if not raw_csv.exists():
        raise FileNotFoundError(f"Raw CSV not found at {raw_csv}")

    raw_df = pd.read_csv(raw_csv).dropna(subset=["Sample (Fuel Type)"])
    records = []

    for idx, row in raw_df.iterrows():
        fuel_raw = str(row["Sample (Fuel Type)"]).strip()
        
        # Parse oxygen values (may be semicolon separated)
        o2_str = str(row.get("Oxygen Mole Fraction", "0.21"))
        o2_vals = [float(x.strip()) for x in o2_str.replace(";", " ").split() if re.match(r"^\d*\.?\d+$", x.strip())]
        if not o2_vals:
            o2_vals = [0.21]

        # Parse pressures (atm)
        p_str = str(row.get("Ambient Pressure (atm)", "1.0"))
        p_vals = [float(x.strip()) for x in p_str.replace(";", " ").replace("or", " ").split() if re.match(r"^\d*\.?\d+$", x.strip())]
        if not p_vals:
            p_vals = [1.0]

        # Flow velocity
        flow_str = str(row.get("Flow Velocity (cm/s)", "0.0"))
        flow_nums = [float(x) for x in re.findall(r"\d*\.?\d+", flow_str)]
        flow_vel = flow_nums[0] if flow_nums else 0.0

        for o_idx, o2 in enumerate(o2_vals):
            for p_idx, p_atm in enumerate(p_vals):
                test_id = f"FLEX2-{idx+1:02d}-{o_idx+1:02d}-{p_idx+1:02d}"
                p_kpa = round(p_atm * 101.325, 2)
                o2_pct = round(o2 * 100.0, 2) if o2 <= 1.0 else round(o2, 2)

                # Droplets extinguish at finite diameter (extinction study)
                records.append({
                    "test_id": test_id,
                    "investigation": "FLEX-2",
                    "fuel": f"Liquid Droplet ({fuel_raw})",
                    "oxygen_percentage": o2_pct,
                    "pressure_kpa": p_kpa,
                    "flow_velocity_cms": flow_vel,
                    "gravity_level": "Microgravity",
                    "outcome": "extinguished",  # Droplet radiative/straining extinction
                    "initial_droplet_diameter_mm": str(row.get("Initial Droplet Diameter (mm)")).strip(),
                    "ambient_diluent": str(row.get("Ambient Gas Mixture ")).strip()
                })

    clean_df = pd.DataFrame(records)
    output_csv = processed_dir / "psi_68_flex2_clean.csv"
    clean_df.to_csv(output_csv, index=False, encoding="utf-8")

    dict_json = processed_dir / "psi_68_flex2_dictionary.json"
    with open(dict_json, "w", encoding="utf-8") as f:
        json.dump({
            "dataset_name": "NASA PSI-68 Flame Extinguishment Experiment - 2 (FLEX-2)",
            "source": "NASA Physical Sciences Informatics & CIR facility aboard ISS",
            "description": "Microgravity liquid droplet burning and extinction limits across varying pressures and oxygen concentrations."
        }, f, indent=2)

    print(f"Processed PSI-68 FLEX-2: {len(clean_df)} rows -> {output_csv}")
    return clean_df


if __name__ == "__main__":
    process_psi68_data()
