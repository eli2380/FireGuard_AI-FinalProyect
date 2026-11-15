"""
Exploratory Data Analysis for PSI-22 (ACME E-FIELD)
FireGuard AI - Data Science Pipeline

Analyzes electric field effects on microgravity diffusion flames (Methane, Ethylene).
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    clean_csv = os.path.join(base_dir, "data", "processed", "psi_22_efield_clean.csv")
    fig_dir = os.path.join(base_dir, "reports", "figures")
    os.makedirs(fig_dir, exist_ok=True)
    
    print(f"Loading PSI-22 E-FIELD data from: {clean_csv}")
    df = pd.read_csv(clean_csv)
    print(f"Total tests: {len(df)}")
    print(df.info())
    
    # 1. Fuel and Outcome breakdown
    plt.figure(figsize=(8, 5))
    sns.countplot(data=df, x="fuel", hue="outcome", palette="Set2")
    plt.title("PSI-22 (ACME E-FIELD) - Outcomes by Fuel Gas Under Electric Fields")
    plt.xlabel("Gaseous Fuel")
    plt.ylabel("Number of Tests")
    plt.xticks(rotation=15)
    plt.tight_layout()
    p1 = os.path.join(fig_dir, "psi22_fuel_outcomes.png")
    plt.savefig(p1, dpi=300)
    plt.close()
    print(f"Saved: {p1}")
    
    # 2. Oxygen vs Pressure Scatter
    plt.figure(figsize=(8, 5))
    sns.scatterplot(
        data=df,
        x="oxygen_percentage",
        y="pressure_kpa",
        hue="outcome",
        style="fuel",
        s=120,
        palette={"sustained": "forestgreen", "extinguished": "crimson", "unstable": "orange"}
    )
    plt.title("PSI-22 (ACME E-FIELD) - Atmospheric Envelope (O2 vs Pressure)")
    plt.xlabel("Oxygen Percentage (%)")
    plt.ylabel("Chamber Pressure (kPa)")
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.tight_layout()
    p2 = os.path.join(fig_dir, "psi22_atmosphere_envelope.png")
    plt.savefig(p2, dpi=300)
    plt.close()
    print(f"Saved: {p2}")

if __name__ == "__main__":
    main()
