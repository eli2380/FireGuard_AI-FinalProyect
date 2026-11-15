#!/usr/bin/env python3
"""
Master Dataset Builder for FireGuard AI / Curie-X Platform
Consolidates all NASA Physical Sciences Informatics (PSI) cleaned datasets into a single unified table.

Directly compatible with PostgreSQL (Neon DB) COPY command and FastAPI endpoints.
"""

from pathlib import Path
import json
import pandas as pd


def build_master_dataset() -> pd.DataFrame:
    repo_root = Path(__file__).resolve().parents[2]
    processed_dir = repo_root / "data-science" / "data" / "processed"
    
    # List of all cleaned datasets
    dataset_files = [
        "psi_20_bre_clean.csv",
        "psi_22_efield_clean.csv",
        "psi_25_bass2_clean.csv",
        "psi_26_bass_clean.csv",
        "psi_68_flex2_clean.csv",
        "psi_69_flex_clean.csv",
        "psi_saffire_clean.csv",
        "psi_same_clean.csv",
        "psi_159_cfig_clean.csv",
    ]

    core_columns = [
        "test_id",
        "investigation",
        "fuel",
        "oxygen_percentage",
        "pressure_kpa",
        "flow_velocity_cms",
        "gravity_level",
        "outcome",
        "notes"
    ]

    all_dfs = []
    summary_stats = []

    for fname in dataset_files:
        fpath = processed_dir / fname
        if not fpath.exists():
            print(f"Warning: {fname} does not exist, skipping.")
            continue
        
        df = pd.read_csv(fpath)
        # Ensure core columns exist
        for col in core_columns:
            if col not in df.columns:
                df[col] = None

        df_core = df[core_columns].copy()
        all_dfs.append(df_core)

        inv_name = df_core["investigation"].iloc[0] if len(df_core) > 0 else fname
        summary_stats.append({
            "file": fname,
            "investigation": inv_name,
            "test_count": len(df_core),
            "sustained": int((df_core["outcome"] == "sustained").sum()),
            "unstable": int((df_core["outcome"] == "unstable").sum()),
            "extinguished": int((df_core["outcome"] == "extinguished").sum())
        })

    master_df = pd.concat(all_dfs, ignore_index=True)
    
    # Save unified master CSV
    master_csv = processed_dir / "fireguard_master_experiments.csv"
    master_df.to_csv(master_csv, index=False, encoding="utf-8")

    # Save summary stats JSON for Backend & Frontend
    stats_json = processed_dir / "fireguard_investigations_summary.json"
    with open(stats_json, "w", encoding="utf-8") as f:
        json.dump({
            "total_investigations": len(summary_stats),
            "total_experimental_tests": len(master_df),
            "investigations": summary_stats
        }, f, indent=2)

    print("\n==================================================")
    print(f"FireGuard Master Experiments Dataset Built Successfully!")
    print(f" - Total Standardized Experiments: {len(master_df)}")
    print(f" - Investigations Unified: {len(summary_stats)}")
    print(f" - Target CSV: {master_csv}")
    print(f" - Summary JSON: {stats_json}")
    print("==================================================\n")
    return master_df


if __name__ == "__main__":
    build_master_dataset()
