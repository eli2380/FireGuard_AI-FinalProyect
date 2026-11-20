#!/usr/bin/env python3
"""
Exploratory Data Analysis (EDA) & Visualizations for NASA PSI-159 (ACME CFI-G)
Cool Flames Investigation with Gases aboard the ISS.
"""

from pathlib import Path
import os
import matplotlib
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np

os.environ["MPLCONFIGDIR"] = "/tmp/matplotlib-fireguard"
matplotlib.use("Agg")

plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
plt.rcParams["font.sans-serif"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#cccccc"
plt.rcParams["axes.linewidth"] = 0.8


def generate_cfig_figures():
    repo_root = Path(__file__).resolve().parents[2]
    clean_csv = repo_root / "data-science" / "data" / "processed" / "psi_159_cfig_clean.csv"
    fig_dir = repo_root / "data-science" / "reports" / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(clean_csv)

    palette = {
        "sustained": "#2ecc71",   # Green
        "unstable": "#f39c12",    # Orange
        "extinguished": "#e74c3c" # Red
    }

    # -------------------------------------------------------------
    # Figure 1: Pressure vs Oxygen Percentage by Outcome & Config
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(10, 6), dpi=300)
    
    valid_pts = df.dropna(subset=["oxygen_percentage", "pressure_kpa"])
    
    sns.scatterplot(
        data=valid_pts,
        x="oxygen_percentage",
        y="pressure_kpa",
        hue="outcome",
        style="flame_configuration",
        palette=palette,
        s=120,
        alpha=0.85,
        edgecolor="black",
        linewidth=0.7,
        ax=ax
    )

    ax.set_title("NASA PSI-159 (ACME CFI-G) — Pressure vs. Oxygen Concentration Regime", fontsize=13, weight="bold", pad=15)
    ax.set_xlabel("Oxygen Concentration (% vol)", fontsize=11, weight="bold")
    ax.set_ylabel("Chamber Pressure (kPa)", fontsize=11, weight="bold")
    ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left", frameon=True, fontsize=9)
    plt.tight_layout()
    fig1_path = fig_dir / "psi159_pressure_vs_oxygen.png"
    fig.savefig(fig1_path)
    plt.close(fig)
    print(f"Saved figure 1: {fig1_path}")

    # -------------------------------------------------------------
    # Figure 2: Flame Duration & Temperature by Fuel Type
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(10, 5), dpi=300)
    
    valid_burn = df.dropna(subset=["burn_time_s", "fuel"])
    
    sns.boxplot(
        data=valid_burn,
        x="fuel",
        y="burn_time_s",
        hue="outcome",
        palette=palette,
        ax=ax
    )

    ax.set_title("CFI-G: Burn Duration (seconds) Across Gaseous Alkane Fuels", fontsize=13, weight="bold", pad=15)
    ax.set_xlabel("Fuel Formulation (Alkane)", fontsize=11, weight="bold")
    ax.set_ylabel("Burn Duration (seconds)", fontsize=11, weight="bold")
    ax.legend(title="Outcome", frameon=True)
    plt.tight_layout()
    fig2_path = fig_dir / "psi159_burn_time_by_fuel.png"
    fig.savefig(fig2_path)
    plt.close(fig)
    print(f"Saved figure 2: {fig2_path}")


if __name__ == "__main__":
    generate_cfig_figures()
