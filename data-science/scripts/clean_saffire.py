#!/usr/bin/env python3
"""
ETL and Data Cleaning Script for NASA Physical Sciences Informatics (PSI-98, PSI-99, PSI-100)
Studies: Spacecraft Fire Safety Demonstration (SAFFIRE I, II, III) aboard Cygnus cargo spacecraft

Standardizes large-scale material flammability and vehicle fire behavior in low gravity.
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


def process_saffire_data() -> pd.DataFrame:
    repo_root = Path(__file__).resolve().parents[2]
    raw_dir = repo_root / "data-science" / "data" / "raw"
    processed_dir = repo_root / "data-science" / "data" / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)

    records = []

    # 1. SAFFIRE-1 (PSI-98)
    p98_path = raw_dir / "PSI-98" / "PSI-98_Experimental table_SAFFIRE-1.csv"
    if p98_path.exists():
        df1 = pd.read_csv(p98_path).dropna(subset=["Sample Number "])
        for idx, row in df1.iterrows():
            s_num = str(row["Sample Number "]).strip()
            test_id = f"SAFFIRE1-{s_num}"
            mat = str(row["Material"]).strip()
            flow_vel = to_float_or_none(row.get("Air Flow (cm/s)"))
            burn_time = to_float_or_none(row.get("Burn Time (s)"))
            o2_pct = to_float_or_none(row.get("Percent O2")) or 21.6

            records.append({
                "test_id": test_id,
                "investigation": "SAFFIRE-I",
                "fuel": f"{mat} (Large-Scale Sheet)",
                "oxygen_percentage": o2_pct,
                "pressure_kpa": 101.35,  # Cygnus vehicle atmospheric pressure
                "flow_velocity_cms": flow_vel or 20.0,
                "gravity_level": "Microgravity",
                "outcome": "sustained",  # Complete large-scale burn (420 seconds!)
                "sample_length_cm": to_float_or_none(row.get("Sample Length (cm)")),
                "sample_width_cm": to_float_or_none(row.get("Sample Width (cm)")),
                "burn_time_s": burn_time,
                "flow_direction": str(row.get("Flow Direction ")).strip()
            })

    # 2. SAFFIRE-2 (PSI-99)
    p99_path = raw_dir / "PSI-99" / "PSI-99_Experimental table_SAFFIRE-2.csv"
    if p99_path.exists():
        df2 = pd.read_csv(p99_path).dropna(subset=["Sample Number"])
        for idx, row in df2.iterrows():
            s_num = str(row["Sample Number"]).strip()
            test_id = f"SAFFIRE2-{s_num}"
            mat = str(row["Material"]).strip()
            flow_vel = to_float_or_none(row.get("Air Flow (cm/s)")) or 20.0
            burn_time_str = str(row.get("Burn Time (s)")).strip().lower()
            burn_time = to_float_or_none(burn_time_str)

            # Outcome based on burn length / observation
            burn_len = str(row.get("?-g Burn Length")).strip().lower()
            if "insignificant" in burn_time_str or burn_len in ["~ 0", "0", "none"]:
                outcome = "extinguished"
            else:
                outcome = "sustained"

            records.append({
                "test_id": test_id,
                "investigation": "SAFFIRE-II",
                "fuel": f"{mat} (Material Flammability Sample)",
                "oxygen_percentage": 21.5,
                "pressure_kpa": 101.35,
                "flow_velocity_cms": flow_vel,
                "gravity_level": "Microgravity",
                "outcome": outcome,
                "sample_length_cm": to_float_or_none(row.get("Sample Length ")),
                "sample_width_cm": to_float_or_none(row.get("Sample Width (cm)")),
                "burn_time_s": burn_time,
                "flow_direction": str(row.get("Flow Direction")).strip()
            })

    # 3. SAFFIRE-3 (PSI-100)
    p100_path = raw_dir / "PSI-100" / "PSI-100_Experimental table_SAFFIRE-3.csv"
    if p100_path.exists():
        df3 = pd.read_csv(p100_path).dropna(subset=["Sample Number "])
        for idx, row in df3.iterrows():
            s_num = str(row["Sample Number "]).strip()
            test_id = f"SAFFIRE3-{s_num}"
            mat = str(row["Material"]).strip()
            flow_vel = to_float_or_none(row.get("Air Flow ")) or 30.0

            records.append({
                "test_id": test_id,
                "investigation": "SAFFIRE-III",
                "fuel": f"{mat} (Large-Scale Sheet Repeat)",
                "oxygen_percentage": 21.6,
                "pressure_kpa": 101.35,
                "flow_velocity_cms": flow_vel,
                "gravity_level": "Microgravity",
                "outcome": "sustained",
                "sample_length_cm": to_float_or_none(row.get("Sample Length")),
                "sample_width_cm": to_float_or_none(row.get("Sample Width")),
                "burn_time_s": None,
                "flow_direction": str(row.get("Direction")).strip()
            })

    clean_df = pd.DataFrame(records)
    output_csv = processed_dir / "psi_saffire_clean.csv"
    clean_df.to_csv(output_csv, index=False, encoding="utf-8")

    dict_json = processed_dir / "psi_saffire_dictionary.json"
    with open(dict_json, "w", encoding="utf-8") as f:
        json.dump({
            "dataset_name": "NASA PSI-98/99/100 Spacecraft Fire Safety Demonstration (SAFFIRE I-III)",
            "source": "NASA Physical Sciences Informatics & Cygnus Cargo Spacecraft",
            "description": "Large-scale spacecraft vehicle fire safety and material flammability in realistic microgravity forced ventilation."
        }, f, indent=2)

    print(f"Processed SAFFIRE (PSI-98/99/100): {len(clean_df)} rows -> {output_csv}")
    return clean_df


if __name__ == "__main__":
    process_saffire_data()
