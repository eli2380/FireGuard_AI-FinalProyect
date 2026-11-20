"""
Exploratory Data Analysis for PSI-68 & PSI-69 (FLEX & FLEX-2)
FireGuard AI - Data Science Pipeline

Analyzes microgravity isolated liquid droplet combustion (Methanol, Heptane, Ethanol, Decane)
and radiative/kinetic extinction boundaries.
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    p68_csv = os.path.join(base_dir, "data", "processed", "psi_68_flex2_clean.csv")
    p69_csv = os.path.join(base_dir, "data", "processed", "psi_69_flex_clean.csv")
    fig_dir = os.path.join(base_dir, "reports", "figures")
    os.makedirs(fig_dir, exist_ok=True)
    
    df68 = pd.read_csv(p68_csv)
    df69 = pd.read_csv(p69_csv)
    df = pd.concat([df68, df69], ignore_index=True)
    print(f"Total FLEX & FLEX-2 Droplet Tests: {len(df)}")
    print(df["fuel"].value_counts().head(8))
    
    # 1. Droplet fuel test distribution
    plt.figure(figsize=(10, 5))
    top_fuels = df["fuel"].value_counts().head(6).index
    df_top = df[df["fuel"].isin(top_fuels)]
    sns.countplot(data=df_top, y="fuel", hue="outcome", palette="Set1")
    plt.title("PSI-68 & PSI-69 (FLEX/FLEX-2) - Liquid Droplet Combustion Outcomes")
    plt.xlabel("Test Count")
    plt.ylabel("Liquid Fuel")
    plt.tight_layout()
    p1 = os.path.join(fig_dir, "flex_droplet_outcomes.png")
    plt.savefig(p1, dpi=300)
    plt.close()
    print(f"Saved: {p1}")
    
    # 2. Oxygen vs Pressure in Droplet Experiments
    plt.figure(figsize=(8, 5))
    sns.scatterplot(
        data=df,
        x="oxygen_percentage",
        y="pressure_kpa",
        hue="outcome",
        alpha=0.7,
        s=70,
        palette={"sustained": "forestgreen", "extinguished": "crimson", "unstable": "orange"}
    )
    plt.title("FLEX / FLEX-2 Droplet Extinction Boundary (O2 vs Pressure)")
    plt.xlabel("Oxygen Concentration (%)")
    plt.ylabel("Chamber Pressure (kPa)")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    p2 = os.path.join(fig_dir, "flex_droplet_envelope.png")
    plt.savefig(p2, dpi=300)
    plt.close()
    print(f"Saved: {p2}")

if __name__ == "__main__":
    main()
