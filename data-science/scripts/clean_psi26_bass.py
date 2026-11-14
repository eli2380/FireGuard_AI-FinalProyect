#!/usr/bin/env python3
"""
ETL and Data Cleaning Script for NASA Physical Sciences Informatics (PSI-26)
Study: Burning and Suppression of Solids (BASS-I) aboard the International Space Station (ISS)
Source: data-science/data/raw/PSI-26/BASS test matrix.xlsx
Generates: data-science/data/processed/psi_26_bass_clean.csv
"""

from pathlib import Path
import re
import pandas as pd
import numpy as np


def parse_flow(val) -> float | None:
    if pd.isna(val):
        return None
    val_str = str(val).strip()
    nums = re.findall(r"[-+]?\d*\.?\d+", val_str)
    if nums:
        return float(nums[0])
    return None


def determine_outcome(obs_str: str) -> str:
    obs = obs_str.lower()
    if "extinguish" in obs or "quench" in obs or "not ignite" in obs or "fail to ignite" in obs:
        return "extinguished"
    if "ignited" in obs or "burn" in obs or "flame" in obs or "steady" in obs:
        return "sustained"
    return "observed"


def clean_psi26():
    root = Path(__file__).resolve().parents[2]
    xlsx_path = root / "data-science" / "data" / "raw" / "PSI-26" / "BASS test matrix.xlsx"
    out_csv = root / "data-science" / "data" / "processed" / "psi_26_bass_clean.csv"

    if not xlsx_path.exists():
        print(f"File not found: {xlsx_path}")
        return

    df = pd.read_excel(xlsx_path, sheet_name=0, header=2)
    valid = df.dropna(subset=['Test no.']).copy()

    records = []
    for _, r in valid.iterrows():
        try:
            t_no = int(float(r['Test no.']))
        except Exception:
            continue

        test_id = f"BASS1-{t_no:03d}"
        mat = str(r['material']).strip() if pd.notna(r['material']) else "Solid Material"
        
        # Oxygen %
        o2_raw = r['O2 % by volume']
        if pd.notna(o2_raw):
            o2_val = float(o2_raw)
            if o2_val <= 1.0:
                o2_val = round(o2_val * 100, 2)
        else:
            o2_val = 21.0

        # Pressure kPa
        p_atm = r['pressure, atm']
        if pd.notna(p_atm):
            p_kpa = round(float(p_atm) * 101.325, 2)
        else:
            p_kpa = 101.35

        # Flow velocity
        fan = r.get('Fan display')
        flow_vel = parse_flow(fan)

        obs = str(r.get('Test Observations and Anomalies (ignited, spread, extinguished, burn time, color, etc.) ', '')).strip()
        outcome = determine_outcome(obs)

        # Date
        date_raw = r.get('Actual Date  (for SPICE Display Date, add 1 for Leap Year)')
        try:
            test_date = pd.to_datetime(date_raw).strftime("%Y-%m-%d")
        except Exception:
            test_date = None

        sample_no = str(r.get('Sample no.', '')).strip()

        records.append({
            "test_id": test_id,
            "investigation": "BASS",
            "fuel": mat,
            "oxygen_percentage": o2_val,
            "pressure_kpa": p_kpa,
            "flow_velocity_cms": flow_vel,
            "gravity_level": "Microgravity",
            "outcome": outcome,
            "sample_id": sample_no,
            "test_date": test_date,
            "notes": obs
        })

    out_df = pd.DataFrame(records)
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    out_df.to_csv(out_csv, index=False)
    print(f"Generated {out_csv} with {len(out_df)} records.")


if __name__ == "__main__":
    clean_psi26()
