#!/usr/bin/env python3
"""
ETL and Data Cleaning Script for NASA Physical Sciences Informatics (PSI-20)
Study: ACME Burning Rate Emulator (BRE) aboard the International Space Station (ISS)

Standardizes raw data to match the FireGuard AI Backend & Database schema requirements.
"""

from pathlib import Path
import json
import re
import pandas as pd
import numpy as np


def clean_oxygen_values(raw_val: str) -> list[float]:
    """
    Parses and cleans the raw oxygen concentration string.
    Fixes typos (e.g. '3400%' -> 34.0, '2100%' -> 21.0) and splits semicolons.
    """
    if pd.isna(raw_val):
        return []
    
    parts = [p.strip() for p in str(raw_val).split(";")]
    cleaned = []
    for p in parts:
        # Remove trailing % and clean whitespace
        p_clean = re.sub(r"[^\d.]", "", p)
        if not p_clean:
            continue
        val = float(p_clean)
        # Fix known NASA data entry typo where 34% was typed as 3400%
        if val > 100.0:
            val = val / 100.0
        cleaned.append(val)
    return cleaned


def standardize_fuel(fuel_str: str) -> tuple[str, str]:
    """
    Standardizes fuel description and provides emulated material mapping.
    Based on NASA PSI-20 BRE Technical Report Table 4:
    - 100% C2H4 emulates Polyethylene (PE) and Polypropylene (PP)
    - 50% C2H4 emulates Polymethyl methacrylate (PMMA / Plexiglas) and Nylon
    - 100% CH4 represents pure gaseous alkane baseline
    """
    f = str(fuel_str).strip()
    f = re.sub(r"\s+", " ", f)
    if "50%" in f and "C2H4" in f:
        return "Ethylene (50% C2H4 in N2)", "PMMA (Plexiglas) / Nylon"
    elif "100%" in f and "C2H4" in f:
        return "Ethylene (100% C2H4)", "Polyethylene (PE) / Polypropylene (PP)"
    elif "CH4" in f:
        return "Methane (100% CH4)", "Baseline gaseous alkane"
    return f, "Unspecified condensed fuel surrogate"


def estimate_pressure_kpa(o2_pct: float) -> float | None:
    """
    Maps NASA Exploration Atmosphere pressure targets from PSI-20 protocols:
    - 21.0% O2: Normal sea-level / ISS standard (14.7 psia = 101.35 kPa)
    - 26.5% O2: NASA Exploration Atmosphere (10.2 psia = 70.33 kPa)
    - 34.0% O2: NASA Exploration Atmosphere (8.2 psia = 56.54 kPa)
    - 25.0% / 40.0%: If variable / not uniquely fixed in protocol, return None (null/NaN)
    """
    if np.isclose(o2_pct, 21.0, atol=0.2):
        return 101.35
    elif np.isclose(o2_pct, 26.5, atol=0.5):
        return 70.33
    elif np.isclose(o2_pct, 34.0, atol=0.5):
        return 56.54
    else:
        return None  # Explicitly None / NaN for unrecorded/variable pressures


def determine_flame_outcome(burner_size: int, fuel_std: str, o2_pct: float, flames_ignited: int) -> str:
    """
    Determines scientific flame outcome based on published ACME BRE conclusions:
    - CSSCI Paper (2022) & Final Report (2022):
      * Under 25% O2 (including 21%): Self-extinguishes rapidly in quiescent microgravity -> 'extinguished'
      * At 21% O2 with 0 ignitions: 'extinguished'
      * Burner 50mm: Larger flames extinguish within 1.5 min due to radiative loss -> 'unstable'
      * Methane (100% CH4): Self-extinguishes within 1 min -> 'unstable'
      * Ethylene (50% or 100%) on 25mm burner at elevated O2 (>= 26.5%): Quasi-steady burning sustained for minutes -> 'sustained'
    """
    if flames_ignited == 0 or o2_pct < 24.0:
        return "extinguished"
    if burner_size >= 50:
        return "unstable"
    if "CH4" in fuel_std:
        return "unstable"
    if o2_pct >= 26.0:
        return "sustained"
    return "extinguished"


def process_psi20_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    repo_root = Path(__file__).resolve().parents[2]
    raw_csv_path = repo_root / "data-science" / "data" / "raw" / "PSI-20" / "PSI-20_Experimental table_ACME BRE.csv"
    processed_dir = repo_root / "data-science" / "data" / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)

    if not raw_csv_path.exists():
        raise FileNotFoundError(f"Raw CSV not found at {raw_csv_path}")

    # Read original CSV
    raw_df = pd.read_csv(raw_csv_path)

    month_map = {
        "Jan": 1, "Feb": 2, "March": 3, "April": 4, "Sept": 9, "Oct": 10, "Dec": 12
    }

    tidy_records = []
    session_records = []

    for idx, row in raw_df.iterrows():
        session_num = idx + 1
        session_id = f"BRE-S{session_num:02d}"
        year = int(row["Year"])
        month_str = str(row["Month"]).strip()
        month = month_map.get(month_str, 1)
        day = int(row["Date"])
        test_date = f"{year}-{month:02d}-{day:02d}"

        burner_size = int(row["Burner Size (mm)"])
        fuel_raw = row["Fuel Bottle"]
        fuel_std, emulated_mat = standardize_fuel(fuel_raw)
        flames_ignited = int(row["Flames Ignited"])
        notes = str(row["Notes"]) if pd.notna(row["Notes"]) else ""

        # Day of year (GMT) for test_day naming convention (YYDDD)
        dt = pd.Timestamp(year=year, month=month, day=day)
        day_of_year = dt.day_of_year
        test_day_code = f"{str(year)[-2:]}{day_of_year:03d}"

        o2_list = clean_oxygen_values(row["Oxygen Conc (percent)"])

        session_records.append({
            "session_id": session_id,
            "test_day_code": test_day_code,
            "test_date": test_date,
            "investigation": "BRE",
            "burner_size_mm": burner_size,
            "fuel_raw": fuel_raw,
            "fuel": fuel_std,
            "emulated_material": emulated_mat,
            "oxygen_percentages_tested": o2_list,
            "flames_ignited_total": flames_ignited,
            "flow_velocity_cms": 0.0,
            "gravity_level": "Microgravity",
            "notes": notes
        })

        # Explode to atomic test conditions (Tidy format for Database & Models)
        for cond_idx, o2_val in enumerate(o2_list, start=1):
            test_id = f"BRE-{test_day_code}-{cond_idx:02d}"
            pressure = estimate_pressure_kpa(o2_val)
            outcome = determine_flame_outcome(burner_size, fuel_std, o2_val, flames_ignited)

            tidy_records.append({
                "test_id": test_id,
                "session_id": session_id,
                "investigation": "BRE",
                "fuel": fuel_std,
                "oxygen_percentage": float(o2_val),
                "pressure_kpa": pressure,
                "flow_velocity_cms": 0.0,  # Quiescent microgravity: strictly 0.0 cm/s
                "gravity_level": "Microgravity",
                "outcome": outcome,
                "burner_size_mm": burner_size,
                "emulated_material": emulated_mat,
                "test_date": test_date,
                "notes": notes if notes else None
            })

    tidy_df = pd.DataFrame(tidy_records)
    session_df = pd.DataFrame(session_records)

    # Save cleaned tidy dataset (matches Elizabeth's exact columns)
    tidy_csv_path = processed_dir / "psi_20_bre_clean.csv"
    tidy_df.to_csv(tidy_csv_path, index=False, encoding="utf-8")

    session_csv_path = processed_dir / "psi_20_bre_sessions.csv"
    session_df.to_csv(session_csv_path, index=False, encoding="utf-8")

    # Generate Data Dictionary
    dictionary = {
        "dataset_name": "NASA PSI-20 ACME Burning Rate Emulator (BRE)",
        "source": "NASA Physical Sciences Informatics (PSI) & Glenn Research Center",
        "description": "Standardized experimental flammability and steady burning dataset for microgravity fire safety analysis.",
        "variables": {
            "test_id": {"type": "string", "description": "Unique identifier for test condition (BRE-YYDDD-NN)", "required": True},
            "session_id": {"type": "string", "description": "Experimental session ID (BRE-S01 to S18)", "required": True},
            "investigation": {"type": "string", "description": "Campaign / project code (BRE)", "required": True},
            "fuel": {"type": "string", "description": "Standardized gaseous fuel and concentration", "required": True},
            "oxygen_percentage": {"type": "float", "unit": "% volume", "description": "Chamber oxygen concentration in N2 diluent", "required": True},
            "pressure_kpa": {"type": "float", "unit": "kPa", "description": "Chamber pressure (null if unrecorded/variable; 101.35 for 21% O2, 70.33 for 26.5% O2, 56.54 for 34% O2)", "required": False},
            "flow_velocity_cms": {"type": "float", "unit": "cm/s", "description": "Forced oxidizer flow velocity (strictly 0.0 for quiescent microgravity tests)", "required": True},
            "gravity_level": {"type": "string", "description": "Gravity condition ('Microgravity')", "required": True},
            "outcome": {"type": "string", "description": "Observed flame outcome ('sustained', 'unstable', 'extinguished')", "required": True},
            "burner_size_mm": {"type": "integer", "unit": "mm", "description": "Diameter of perforated circular burner outlet (25 or 50 mm)", "required": True},
            "emulated_material": {"type": "string", "description": "Real-world solid polymer emulated by the gas mixture and heat flux", "required": False},
            "test_date": {"type": "date", "unit": "YYYY-MM-DD", "description": "Test execution date aboard ISS", "required": False}
        }
    }

    dict_json_path = processed_dir / "psi_20_bre_dictionary.json"
    with open(dict_json_path, mode="w", encoding="utf-8") as f:
        json.dump(dictionary, f, indent=2)

    print(f"Processed PSI-20 data successfully:")
    print(f" - Tidy records: {len(tidy_df)} rows -> {tidy_csv_path}")
    print(f" - Sessions: {len(session_df)} rows -> {session_csv_path}")
    print(f" - Dictionary: -> {dict_json_path}")
    return tidy_df, session_df


if __name__ == "__main__":
    process_psi20_data()
