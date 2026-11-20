#!/usr/bin/env python3
"""
ETL and Data Cleaning Script for NASA Physical Sciences Informatics (PSI-159)
Study: ACME Cool Flames Investigation with Gases (CFI-G) aboard the International Space Station (ISS)

Standardizes low-temperature 'cool flames', normal and inverse spherical diffusion flames.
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


def standardize_cfig_fuel(fuel_str: str) -> str:
    if pd.isna(fuel_str):
        return "Unspecified gaseous alkane"
    
    f = str(fuel_str).strip().lower()
    if "propane" in f or "c3h8" in f:
        return "Propane (C3H8)"
    elif "butane" in f or "c4h10" in f:
        return "n-Butane (C4H10)"
    elif "ethane" in f or "c2h6" in f:
        return "Ethane (C2H6)"
    return f.capitalize()


def determine_cfig_outcome(ext_val, cool_flame_val, comments_val, burn_time: float | None) -> tuple[str, str]:
    """
    Determines scientific flame outcome and extinction mode:
    - 'FT' (Flow terminated): Operator terminated flow after sustained steady burning -> 'sustained'
    - 'SE' (Self-extinguished): Flame extinguished on its own due to radiative loss or chemical kinetic quenching -> 'extinguished'
    - '-' or failed ignition or burn time <= 0: -> 'extinguished'
    - Cool flame with transitions / oscillations -> 'unstable'
    """
    ext_str = str(ext_val).strip().upper() if pd.notna(ext_val) else ""
    comm_str = str(comments_val).strip().lower() if pd.notna(comments_val) else ""
    cool_str = str(cool_flame_val).strip().upper() if pd.notna(cool_flame_val) else ""
    
    if "failed" in comm_str or "no ignition" in comm_str or ext_str == "-" or (burn_time is not None and burn_time <= 0):
        return "extinguished", "No ignition / immediate quench"
    
    if ext_str == "SE":
        # If cool flame was sustained for some time but self-extinguished
        if cool_str in ["Y", "YES"] and burn_time is not None and burn_time > 15:
            return "unstable", "Cool flame self-extinguished"
        return "extinguished", "Self-extinguished"
    
    if ext_str == "FT":
        return "sustained", "Flow terminated (operator cut off)"
    
    if burn_time is not None and burn_time > 10:
        return "sustained", "Sustained burn"
        
    return "extinguished", "Extinguished"


def process_psi159_data() -> pd.DataFrame:
    repo_root = Path(__file__).resolve().parents[2]
    raw_dir = repo_root / "data-science" / "data" / "raw" / "PSI-159"
    norm_csv = raw_dir / "PSI-159_Experimental table_CFI-G_Normal Flames.csv"
    inv_csv = raw_dir / "PSI-159_Experimental table_CFI-G_Inverse Flames.csv"
    processed_dir = repo_root / "data-science" / "data" / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)

    if not norm_csv.exists() or not inv_csv.exists():
        raise FileNotFoundError("Raw CFI-G CSV files not found in PSI-159")

    records = []

    # ---------------------------------------------------------
    # 1. Process Normal Flames (179 tests)
    # ---------------------------------------------------------
    df_norm = pd.read_csv(norm_csv).dropna(subset=["Test"])
    for idx, row in df_norm.iterrows():
        test_raw = str(row["Test"]).strip().replace(" ", "-")
        test_id = f"CFIG-NORM-{test_raw}"

        fuel_std = standardize_cfig_fuel(row.get("Fuel"))
        
        # Oxygen concentration
        o2_val = row.get(" XO2 before test")
        o2_pct = round(float(o2_val) * 100.0, 2) if pd.notna(o2_val) else None

        # Pressure in bar -> kPa (1 bar = 100 kPa)
        p_bar = row.get("approx p (bar)")
        pressure_kpa = round(float(p_bar) * 100.0, 2) if pd.notna(p_bar) else None

        # Burn time
        bt_val = row.get("burn time (sec)")
        burn_time = float(bt_val) if pd.notna(bt_val) else None

        # Outcome
        ext_val = row.get("Self-ext or flow term")
        cool_val = row.get("Cool flame?")
        comm_val = row.get("Comments")
        outcome, ext_mode = determine_cfig_outcome(ext_val, cool_val, comm_val, burn_time)

        # Flow velocity: quiescent chamber (forced cross-flow = 0.0 cm/s)
        # Reactant mass flow through burner
        mhc_val = row.get("mHC (mg/s)")
        flow_mgs = float(mhc_val) if pd.notna(mhc_val) else None

        peak_t = to_float_or_none(row.get("Peak burner T (C )"))

        records.append({
            "test_id": test_id,
            "investigation": "CFI-G",
            "fuel": fuel_std,
            "oxygen_percentage": o2_pct,
            "pressure_kpa": pressure_kpa,
            "flow_velocity_cms": 0.0,  # Quiescent microgravity CIR chamber
            "gravity_level": "Microgravity",
            "outcome": outcome,
            "flame_configuration": "Normal (fuel into oxidizer)",
            "cool_flame_observed": True if str(cool_val).strip().upper() in ["Y", "YES"] else False,
            "reactant_mass_flow_mgs": flow_mgs,
            "burn_time_s": burn_time,
            "extinction_mode": ext_mode,
            "peak_burner_temp_c": peak_t,
            "notes": str(comm_val).strip() if pd.notna(comm_val) else None
        })

    # ---------------------------------------------------------
    # 2. Process Inverse Flames (154 valid executed tests)
    # ---------------------------------------------------------
    df_inv = pd.read_csv(inv_csv).dropna(subset=["Test"])
    for idx, row in df_inv.iterrows():
        test_raw = str(row["Test"]).strip().replace(" ", "-")
        test_id = f"CFIG-INV-{test_raw}"

        fuel_std = standardize_cfig_fuel(row.get("Fuel"))

        # Oxygen concentration (in oxidizer stream)
        o2_val = row.get("XO2")
        o2_pct = round(float(o2_val) * 100.0, 2) if pd.notna(o2_val) else None

        # Pressure in bar -> kPa
        p_bar = row.get("approx p (bar)")
        pressure_kpa = round(float(p_bar) * 100.0, 2) if pd.notna(p_bar) else None

        bt_val = row.get("burn time (sec)")
        burn_time = float(bt_val) if pd.notna(bt_val) else None

        ext_val = row.get("Self -ext or flow term")
        comm_val = row.get("Comments")
        color_val = str(row.get("Color")).strip().lower() if pd.notna(row.get("Color")) else ""
        
        # In inverse flames, if color is '-' or blue, indicates cool/blue flame behavior
        comm_str = str(comm_val).lower() if pd.notna(comm_val) else ""
        is_cool = (color_val == "-" or "cool" in comm_str)
        outcome, ext_mode = determine_cfig_outcome(ext_val, "Y" if is_cool else "N", comm_val, burn_time)

        o2_flow = to_float_or_none(row.get("O2 flow rate (mg/s)"))
        peak_t = to_float_or_none(row.get("Peak burner Temp (C)"))

        records.append({
            "test_id": test_id,
            "investigation": "CFI-G",
            "fuel": fuel_std,
            "oxygen_percentage": o2_pct,
            "pressure_kpa": pressure_kpa,
            "flow_velocity_cms": 0.0,  # Quiescent microgravity CIR chamber
            "gravity_level": "Microgravity",
            "outcome": outcome,
            "flame_configuration": "Inverse (oxidizer into fuel)",
            "cool_flame_observed": is_cool,
            "reactant_mass_flow_mgs": o2_flow,
            "burn_time_s": burn_time,
            "extinction_mode": ext_mode,
            "peak_burner_temp_c": peak_t,
            "notes": str(comm_val).strip() if pd.notna(comm_val) else None
        })

    clean_df = pd.DataFrame(records)

    # Save tidy CSV conforming to Elizabeth's schema
    output_csv = processed_dir / "psi_159_cfig_clean.csv"
    clean_df.to_csv(output_csv, index=False, encoding="utf-8")

    # Generate Data Dictionary
    dictionary = {
        "dataset_name": "NASA PSI-159 ACME Cool Flames Investigation with Gases (CFI-G)",
        "source": "NASA Physical Sciences Informatics (PSI) & Combustion Integrated Rack (CIR) aboard ISS",
        "description": "Standardized microgravity cool flames and low-temperature combustion dataset for normal and inverse diffusion flames.",
        "variables": {
            "test_id": {"type": "string", "description": "Unique test run identifier (CFIG-NORM-... or CFIG-INV-...)", "required": True},
            "investigation": {"type": "string", "description": "Campaign / project code (CFI-G)", "required": True},
            "fuel": {"type": "string", "description": "Standardized gaseous alkane fuel (Propane, n-Butane, Ethane)", "required": True},
            "oxygen_percentage": {"type": "float", "unit": "% volume", "description": "Oxygen concentration in ambient (Normal) or oxidizer stream (Inverse)", "required": True},
            "pressure_kpa": {"type": "float", "unit": "kPa", "description": "Chamber pressure in kPa (converted from raw bar readings: 1 bar = 100 kPa)", "required": True},
            "flow_velocity_cms": {"type": "float", "unit": "cm/s", "description": "Forced cross-flow velocity (strictly 0.0 for quiescent CIR chamber)", "required": True},
            "gravity_level": {"type": "string", "description": "Gravity condition ('Microgravity')", "required": True},
            "outcome": {"type": "string", "description": "Observed flame outcome ('sustained', 'unstable', 'extinguished')", "required": True},
            "flame_configuration": {"type": "string", "description": "Diffusion flame configuration ('Normal' or 'Inverse')", "required": False},
            "cool_flame_observed": {"type": "boolean", "description": "Whether low-temperature cool flame combustion was verified", "required": False},
            "reactant_mass_flow_mgs": {"type": "float", "unit": "mg/s", "description": "Reactant mass flow rate through spherical burner outlet", "required": False},
            "burn_time_s": {"type": "float", "unit": "seconds", "description": "Total duration of flame burning", "required": False},
            "extinction_mode": {"type": "string", "description": "Extinction cause ('Self-extinguished' vs 'Flow terminated')", "required": False},
            "peak_burner_temp_c": {"type": "float", "unit": "°C", "description": "Maximum temperature reached at burner surface", "required": False},
            "notes": {"type": "string", "description": "Operator comments and thermal limit warnings", "required": False}
        }
    }

    dict_json = processed_dir / "psi_159_cfig_dictionary.json"
    with open(dict_json, "w", encoding="utf-8") as f:
        json.dump(dictionary, f, indent=2)

    print(f"Processed PSI-159 CFI-G data successfully:")
    print(f" - Clean records: {len(clean_df)} rows ({len(df_norm)} Normal, {len(df_inv)} Inverse) -> {output_csv}")
    print(f" - Dictionary: -> {dict_json}")
    return clean_df


if __name__ == "__main__":
    process_psi159_data()
