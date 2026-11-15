"""
Exploratory Data Analysis for SAFFIRE & SAME
FireGuard AI - Data Science Pipeline

Analyzes:
- SAFFIRE I-III: Spacecraft-scale fabric burning in Cygnus resupply vehicle (PSI-98, 99, 100)
- SAME / SAME-R: Spacecraft Fire Smoke Particle Aerosol Monitoring Experiments (PSI-101, 102)
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    saffire_csv = os.path.join(base_dir, "data", "processed", "psi_saffire_clean.csv")
    same_csv = os.path.join(base_dir, "data", "processed", "psi_same_clean.csv")
    fig_dir = os.path.join(base_dir, "reports", "figures")
    os.makedirs(fig_dir, exist_ok=True)
    
    df_saffire = pd.read_csv(saffire_csv)
    df_same = pd.read_csv(same_csv)
    
    print(f"Total SAFFIRE tests: {len(df_saffire)}")
    print(f"Total SAME tests: {len(df_same)}")
    
    # 1. SAFFIRE Flow Velocity vs O2
    plt.figure(figsize=(8, 5))
    sns.scatterplot(
        data=df_saffire,
        x="flow_velocity_cms",
        y="oxygen_percentage",
        hue="outcome",
        style="investigation",
        s=120,
        palette={"sustained": "forestgreen", "extinguished": "crimson"}
    )
    plt.title("SAFFIRE I-III (Vehicle-Scale Fire) - Flow Velocity vs Oxygen")
    plt.xlabel("Forced Airflow Velocity (cm/s)")
    plt.ylabel("Oxygen Percentage (%)")
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.tight_layout()
    p1 = os.path.join(fig_dir, "saffire_flow_vs_oxygen.png")
    plt.savefig(p1, dpi=300)
    plt.close()
    print(f"Saved: {p1}")
    
    # 2. SAME Materials & Smoldering Pyrolysis Tests
    plt.figure(figsize=(9, 5))
    sns.countplot(
        data=df_same,
        y="fuel",
        hue="outcome",
        palette="magma"
    )
    plt.title("SAME / SAME-R - Spacecraft Aerosol Smoke Precursor Materials")
    plt.xlabel("Number of Tests")
    plt.ylabel("Overheated Wire / Insulation Material")
    plt.tight_layout()
    p2 = os.path.join(fig_dir, "same_pyrolysis_materials.png")
    plt.savefig(p2, dpi=300)
    plt.close()
    print(f"Saved: {p2}")

if __name__ == "__main__":
    main()
