#!/usr/bin/env python3
"""
ETL and Data Cleaning Script for NASA Physical Sciences Informatics (PSI-25)
Study: Burning and Suppression of Solids - II (BASS-II) aboard the International Space Station (ISS)

Standardizes solid fuel flammability in forced low-speed airflow within the Microgravity Science Glovebox (MSG).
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


def parse_flow_velocity(val) -> tuple[float | None, str]:
    """
    Parses Air display into nominal initial flow velocity in cm/s (float)
    and extracts any flame dynamics keywords (blowoff, ext, etc.).
    """
    if pd.isna(val):
        return None, ""
    
    val_str = str(val).strip().lower()
    
    # Check for keyword outcomes
    keyword = ""
    if "ext" in val_str or "quench" in val_str:
        keyword = "extinction"
    elif "blowoff" in val_str or "blow off" in val_str:
        keyword = "blowoff"
    
    # Extract numeric values
    nums = re.findall(r"[-+]?\d*\.?\d+", val_str)
    if not nums:
        if "0" in val_str or "off" in val_str:
            return 0.0, keyword
        return None, keyword
    
    # The first number typically indicates the initial ignition/test velocity
    flow_init = float(nums[0])
    return flow_init, keyword


def standardize_solid_fuel(mat_str: str) -> tuple[str, str, str]:
    """
    Standardizes solid fuel material, physical form, and category.
    """
    if pd.isna(mat_str):
        return "Unspecified solid fuel", "solid", "other"
    
    m = str(mat_str).strip()
    m_lower = m.lower()
    
    if "pmma" in m_lower or "plexiglas" in m_lower or "acrylic" in m_lower:
        if "film" in m_lower:
            return f"PMMA Film ({m})", "Solid polymer film", "PMMA"
        elif "rod" in m_lower or '1/4"' in m_lower or '3/8"' in m_lower or '1/2"' in m_lower:
            return f"PMMA Cylindrical Rod ({m})", "Solid polymer cylinder", "PMMA"
        elif "slab" in m_lower or "thick" in m_lower:
            return f"PMMA Slab ({m})", "Solid polymer slab", "PMMA"
        elif "spherical" in m_lower:
            return f"PMMA Spherical Section ({m})", "Solid polymer sphere", "PMMA"
        return f"PMMA ({m})", "Solid polymer", "PMMA"
    elif "sibal" in m_lower or "cotton" in m_lower:
        return f"SIBAL Fabric (75% Cotton / 25% Fiberglass)", "Composite fabric sheet", "Cellulose / Cotton"
    elif "nomex" in m_lower:
        return f"Nomex III Fabric", "Flame-resistant aramid fabric", "Aramid"
    elif "wax" in m_lower or "candle" in m_lower:
        return f"Japan Wax Candle", "Hydrocarbon wax cylinder", "Wax"
    
    return m, "Solid fuel", "Other"


def determine_bass2_outcome(frames_val, air_keyword: str, o2_val: float) -> str:
    """
    Determines scientific flame outcome:
    - 'extinguished': failed ignition, frames='none', blowoff, forced step-down extinction, or O2 < 14%
    - 'unstable': near-limit oscillations or partial blowoff
    - 'sustained': steady burning with significant frames shot without extinction
    """
    frames_str = str(frames_val).strip().lower() if pd.notna(frames_val) else ""
    
    if frames_str in ["none", "0"] or "postburn only" in frames_str:
        return "extinguished"
    
    if air_keyword in ["extinction", "blowoff"]:
        return "extinguished"
    
    if pd.notna(o2_val) and o2_val < 14.5:
        return "extinguished"
    
    # Try converting frames to integer
    nums = re.findall(r"\d+", frames_str)
    if nums:
        frame_count = int(nums[0])
        if frame_count > 40:
            return "sustained"
        elif frame_count > 0:
            return "unstable"
            
    return "sustained"


def process_psi25_data() -> pd.DataFrame:
    repo_root = Path(__file__).resolve().parents[2]
    excel_path = repo_root / "data-science" / "data" / "raw" / "PSI-25" / "BASS-II Test Matrix by PI Final.xlsx"
    processed_dir = repo_root / "data-science" / "data" / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)

    if not excel_path.exists():
        raise FileNotFoundError(f"Excel file not found at {excel_path}")

    xl = pd.ExcelFile(excel_path)
    records = []

    for sheet in xl.sheet_names:
        raw_df = pd.read_excel(excel_path, sheet_name=sheet)
        valid_df = raw_df.dropna(subset=["Test no."]).copy()

        for idx, row in valid_df.iterrows():
            test_no_raw = str(row["Test no."]).strip()
            # Standardize test ID
            test_id = f"BASS2-{sheet[:3].upper()}-{test_no_raw}"
            
            # Date parsing
            date_val = row.get("Actual Date  (for Video Display Date, add 1 for Leap Year)")
            test_date = None
            if pd.notna(date_val):
                try:
                    test_date = pd.to_datetime(date_val).strftime("%Y-%m-%d")
                except Exception:
                    test_date = str(date_val)[:10]

            # Material & Fuel
            mat_raw = row.get("Material")
            fuel_std, sample_geom, mat_cat = standardize_solid_fuel(mat_raw)

            # Oxygen percentage
            o2_val = row.get("calibrated  initial O2 % by vol ")
            oxygen_pct = float(o2_val) if pd.notna(o2_val) else None

            # Flow velocity (Air display)
            air_raw = row.get("Air display")
            flow_vel, air_keyword = parse_flow_velocity(air_raw)

            # Pressure in Microgravity Science Glovebox (MSG): 101.35 kPa (1 atm nominal)
            pressure_kpa = 101.35

            # Frames & Outcome
            frames_raw = row.get("total frames shot")
            outcome = determine_bass2_outcome(frames_raw, air_keyword, oxygen_pct if oxygen_pct else 21.0)

            # Sensor readings if available
            co2_init = to_float_or_none(row.get("Initial CO2 % by vol"))
            co_init = to_float_or_none(row.get("Initial CO (ppm)"))

            records.append({
                "test_id": test_id,
                "investigation": "BASS-II",
                "fuel": fuel_std,
                "oxygen_percentage": oxygen_pct,
                "pressure_kpa": pressure_kpa,
                "flow_velocity_cms": flow_vel,
                "gravity_level": "Microgravity",
                "outcome": outcome,
                "principal_investigator": sheet,
                "sample_geometry": sample_geom,
                "material_category": mat_cat,
                "test_date": test_date,
                "initial_co2_pct": co2_init,
                "initial_co_ppm": co_init
            })

    clean_df = pd.DataFrame(records)

    # Save tidy CSV strictly conforming to Elizabeth's backend schema
    output_csv = processed_dir / "psi_25_bass2_clean.csv"
    clean_df.to_csv(output_csv, index=False, encoding="utf-8")

    # Generate Data Dictionary
    dictionary = {
        "dataset_name": "NASA PSI-25 Burning and Suppression of Solids - II (BASS-II)",
        "source": "NASA Physical Sciences Informatics (PSI) & Microgravity Science Glovebox (MSG) aboard ISS",
        "description": "Standardized microgravity solid materials flammability dataset examining opposed and concurrent flame spread in forced low-speed airflow.",
        "variables": {
            "test_id": {"type": "string", "description": "Unique test identifier (BASS2-<PI>-<TestNo>)", "required": True},
            "investigation": {"type": "string", "description": "Campaign / project code (BASS-II)", "required": True},
            "fuel": {"type": "string", "description": "Standardized solid material name and geometry", "required": True},
            "oxygen_percentage": {"type": "float", "unit": "% volume", "description": "Calibrated initial oxygen concentration in MSG chamber", "required": True},
            "pressure_kpa": {"type": "float", "unit": "kPa", "description": "Ambient pressure in MSG chamber (101.35 kPa / 1 atm)", "required": True},
            "flow_velocity_cms": {"type": "float", "unit": "cm/s", "description": "Forced oxidizer flow speed imposed in duct (0.0 to 20.0 cm/s)", "required": True},
            "gravity_level": {"type": "string", "description": "Gravity condition ('Microgravity')", "required": True},
            "outcome": {"type": "string", "description": "Observed flame outcome ('sustained', 'unstable', 'extinguished')", "required": True},
            "principal_investigator": {"type": "string", "description": "Lead PI team for the test series (Bhattacharjee, Ferkul, Miller, Olson, Fernandez-Pello, T'ien)", "required": False},
            "sample_geometry": {"type": "string", "description": "Physical form factor of sample (film, slab, rod, fabric sheet)", "required": False},
            "material_category": {"type": "string", "description": "Base polymer/material (PMMA, Cellulose / Cotton, Nomex, Wax)", "required": False},
            "test_date": {"type": "date", "unit": "YYYY-MM-DD", "description": "Test execution date aboard ISS", "required": False}
        }
    }

    dict_json = processed_dir / "psi_25_bass2_dictionary.json"
    with open(dict_json, "w", encoding="utf-8") as f:
        json.dump(dictionary, f, indent=2)

    print(f"Processed PSI-25 BASS-II data successfully:")
    print(f" - Clean records: {len(clean_df)} rows -> {output_csv}")
    print(f" - Dictionary: -> {dict_json}")
    return clean_df


if __name__ == "__main__":
    process_psi25_data()
