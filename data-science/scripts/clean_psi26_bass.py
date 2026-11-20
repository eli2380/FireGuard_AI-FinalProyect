#!/usr/bin/env python3
"""
ETL and Data Cleaning Script for NASA Physical Sciences Informatics (PSI-26)
Study: Burning and Suppression of Solids (BASS) aboard the International Space Station (ISS)

Standardizes solid fuel flammability, opposed/concurrent flame spread and extinction
in the Microgravity Science Glovebox (MSG).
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


def parse_flow_velocity_bass(air_val) -> float | None:
    """
    Parses Air display into nominal initial flow velocity in cm/s.
    Distinguishes explicit 0 (0.0 cm/s, fan off) from missing/unreported (None/NaN).
    """
    if pd.isna(air_val):
        return None
    
    val_str = str(air_val).strip()
    if val_str in ["0", "0.0", "off"]:
        return 0.0
    
    nums = re.findall(r"[-+]?\d*\.?\d+", val_str)
    if nums:
        return float(nums[0])
    return None


def standardize_bass_material(mat_val: str) -> tuple[str, str, str]:
    """
    Standardizes BASS material descriptions and categories.
    """
    if pd.isna(mat_val):
        return "Unspecified solid fuel", "solid", "Other"
    
    m = str(mat_val).strip()
    m_lower = m.lower()
    
    if "pmma" in m_lower or "acrylic" in m_lower or "sphere" in m_lower:
        if "sphere" in m_lower:
            size = "2 cm" if "2" in m_lower else "1 cm"
            return f"PMMA Sphere ({size})", "Solid polymer sphere", "PMMA"
        elif "slab" in m_lower:
            return f"PMMA Slab ({m})", "Solid polymer slab", "PMMA"
        else:
            return f"PMMA Solid ({m})", "Solid polymer", "PMMA"
    elif "sibal" in m_lower or "cotton" in m_lower:
        width = "2 cm" if "2" in m_lower else "1 cm"
        return f"SIBAL Fabric (75% Cotton / 25% Fiberglass, {width})", "Composite fabric sheet", "Cellulose / Cotton"
    elif "nomex" in m_lower:
        return f"Nomex III Flame-Resistant Fabric ({m})", "Aramid fabric sheet", "Nomex"
    elif "ultem" in m_lower:
        return f"Ultem Polyetherimide Thermoplastic Sheet", "Aerospace thermoplastic sheet", "Ultem (PEI)"
    elif "candle" in m_lower or "wax" in m_lower:
        wax_type = "Japan Wax" if "japan" in m_lower else "Paraffin Wax"
        geom = "Candle cylinder" if "candle" in m_lower else "Flat wax slab"
        return f"{wax_type} ({geom})", geom, "Wax"
    
    return m, "Solid fuel", "Other"


def determine_bass_outcome(obs_val, frames_val, o2_pct: float | None) -> str:
    """
    Determines scientific flame outcome from observation notes and frame counts:
    - 'extinguished': failed ignition, rapid quenching, blowoff, died quickly
    - 'unstable': strong vapor jetting, severe oscillations, flickering, partial extinction
    - 'sustained': steady spreading, sustained burn for tens of seconds
    """
    obs_str = str(obs_val).strip().lower() if pd.notna(obs_val) else ""
    frames_str = str(frames_val).strip().lower() if pd.notna(frames_val) else ""
    
    # Severe extinction keywords
    ext_indicators = [
        "died when igniter turned off", "did not ignite", "failed",
        "blew off", "extinguished", "quenched", "only 2 s", "only 1 s",
        "only 3 s", "died", "went out", "no flame"
    ]
    if any(ind in obs_str for ind in ext_indicators):
        return "extinguished"
    
    if frames_str in ["none", "0"]:
        return "extinguished"
    
    if o2_pct is not None and o2_pct < 16.0:
        return "extinguished"
    
    # Unstable indicators
    unstable_indicators = [
        "vapor jetting", "dim", "oscillat", "flicker", "unsteady",
        "flash", "hard to see", "weak"
    ]
    if any(ind in obs_str for ind in unstable_indicators):
        return "unstable"
    
    # Sustained indicators
    sustained_indicators = [
        "steady", "symmetric burn", "spread", "burn", "nice",
        "s burn", "grew"
    ]
    if any(ind in obs_str for ind in sustained_indicators):
        return "sustained"
    
    # Default fallback based on frame count
    nums = re.findall(r"\d+", frames_str)
    if nums and int(nums[0]) > 40:
        return "sustained"
    elif nums and int(nums[0]) == 0:
        return "extinguished"
        
    return "sustained"


def process_psi26_data() -> pd.DataFrame:
    repo_root = Path(__file__).resolve().parents[2]
    excel_path = repo_root / "data-science" / "data" / "raw" / "PSI-26" / "BASS test matrix.xlsx"
    processed_dir = repo_root / "data-science" / "data" / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)

    if not excel_path.exists():
        raise FileNotFoundError(f"Excel file not found at {excel_path}")

    # Read sheet 'as run matrix' (header is at row index 2, 3rd row)
    raw_df = pd.read_excel(excel_path, sheet_name="as run matrix", header=2)
    # Filter only rows with valid numeric test numbers (excluding crew operational notes / STOW)
    is_numeric_test = pd.to_numeric(raw_df["As run test no."], errors="coerce").notna()
    valid_df = raw_df[is_numeric_test].copy()

    records = []

    for idx, row in valid_df.iterrows():
        as_run_num = int(row["As run test no."])
        test_id = f"BASS-T{as_run_num:03d}"

        # Date parsing
        date_val = row.get("Actual Date  (for SPICE Display Date, add 1 for Leap Year)")
        test_date = None
        if pd.notna(date_val):
            try:
                test_date = pd.to_datetime(date_val).strftime("%Y-%m-%d")
            except Exception:
                test_date = str(date_val)[:10]

        # Material standardization
        mat_raw = row.get("material")
        fuel_std, sample_geom, mat_cat = standardize_bass_material(mat_raw)

        # Oxygen concentration: raw is mole fraction (e.g. 0.217) -> convert to percentage (21.7%)
        o2_raw = row.get("O2 % by volume")
        oxygen_pct = None
        if pd.notna(o2_raw):
            val = float(o2_raw)
            oxygen_pct = round(val * 100.0, 2) if val <= 1.0 else round(val, 2)

        # Pressure: raw is atm -> convert to kPa (1 atm = 101.325 kPa)
        # Empty cells are left strictly as None / NaN per Elizabeth's rule
        p_atm_raw = row.get("pressure, atm")
        pressure_kpa = None
        if pd.notna(p_atm_raw):
            try:
                p_atm = float(p_atm_raw)
                pressure_kpa = round(p_atm * 101.325, 2)
            except (ValueError, TypeError):
                pressure_kpa = None

        # Flow velocity in duct (cm/s)
        air_raw = row.get("Air display")
        flow_vel = parse_flow_velocity_bass(air_raw)

        # Observations and outcomes
        obs_raw = row.get("Test Observations and Anomalies (ignited, spread, extinguished, burn time, color, etc.) ")
        notes = str(obs_raw).strip() if pd.notna(obs_raw) else ""
        frames_raw = row.get("total frames shot")

        outcome = determine_bass_outcome(notes, frames_raw, oxygen_pct)

        records.append({
            "test_id": test_id,
            "investigation": "BASS",
            "fuel": fuel_std,
            "oxygen_percentage": oxygen_pct,
            "pressure_kpa": pressure_kpa,
            "flow_velocity_cms": flow_vel,
            "gravity_level": "Microgravity",
            "outcome": outcome,
            "sample_geometry": sample_geom,
            "material_category": mat_cat,
            "test_date": test_date,
            "notes": notes if notes else None
        })

    clean_df = pd.DataFrame(records)

    # Save clean dataset conforming strictly to Elizabeth's backend schema
    output_csv = processed_dir / "psi_26_bass_clean.csv"
    clean_df.to_csv(output_csv, index=False, encoding="utf-8")

    # Generate Data Dictionary
    dictionary = {
        "dataset_name": "NASA PSI-26 Burning and Suppression of Solids (BASS)",
        "source": "NASA Physical Sciences Informatics (PSI) & Microgravity Science Glovebox (MSG) aboard ISS",
        "description": "Foundational space station solid materials flammability dataset examining opposed and concurrent flame spread on polymers, fabrics and spheres.",
        "variables": {
            "test_id": {"type": "string", "description": "Unique test run identifier (BASS-T001 to BASS-T129)", "required": True},
            "investigation": {"type": "string", "description": "Campaign / project code (BASS)", "required": True},
            "fuel": {"type": "string", "description": "Standardized solid material name and geometry", "required": True},
            "oxygen_percentage": {"type": "float", "unit": "% volume", "description": "Oxygen concentration in MSG cabin (converted from mole fraction)", "required": True},
            "pressure_kpa": {"type": "float", "unit": "kPa", "description": "Ambient pressure in MSG chamber in kPa (converted from raw atm readings: 1 atm = 101.325 kPa)", "required": True},
            "flow_velocity_cms": {"type": "float", "unit": "cm/s", "description": "Forced air flow velocity in duct (0.0 to 15.0 cm/s; null if unmeasured)", "required": True},
            "gravity_level": {"type": "string", "description": "Gravity condition ('Microgravity')", "required": True},
            "outcome": {"type": "string", "description": "Observed flame outcome ('sustained', 'unstable', 'extinguished')", "required": True},
            "sample_geometry": {"type": "string", "description": "Sample geometry (sphere, slab, fabric sheet, candle)", "required": False},
            "material_category": {"type": "string", "description": "Base polymer/material (PMMA, Cellulose / Cotton, Nomex, Ultem, Wax)", "required": False},
            "test_date": {"type": "date", "unit": "YYYY-MM-DD", "description": "Test execution date aboard ISS", "required": False},
            "notes": {"type": "string", "description": "Original NASA observation logs and astronaut operational notes", "required": False}
        }
    }

    dict_json = processed_dir / "psi_26_bass_dictionary.json"
    with open(dict_json, "w", encoding="utf-8") as f:
        json.dump(dictionary, f, indent=2)

    print(f"Processed PSI-26 BASS data successfully:")
    print(f" - Clean records: {len(clean_df)} rows -> {output_csv}")
    print(f" - Dictionary: -> {dict_json}")
    return clean_df


if __name__ == "__main__":
    process_psi26_data()
