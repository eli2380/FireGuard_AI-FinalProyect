#!/usr/bin/env python3
"""
Exploratory Data Analysis (EDA) & Visualizations for NASA PSI-26 (BASS)
Foundational solid fuel flammability in microgravity aboard the ISS.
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


def generate_bass_figures():
    repo_root = Path(__file__).resolve().parents[2]
    clean_csv = repo_root / "data-science" / "data" / "processed" / "psi_26_bass_clean.csv"
    fig_dir = repo_root / "data-science" / "reports" / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(clean_csv)

    palette = {
        "sustained": "#2ecc71",   # Green
        "unstable": "#f39c12",    # Orange
        "extinguished": "#e74c3c" # Red
    }

    # -------------------------------------------------------------
    # Figure 1: Outcomes Across Solid Material Categories in BASS
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=300)
    
    count_df = df.groupby(["material_category", "outcome"]).size().reset_index(name="count")
    
    sns.barplot(
        data=count_df,
        x="material_category",
        y="count",
        hue="outcome",
        palette=palette,
        edgecolor="black",
        linewidth=0.6,
        ax=ax
    )

    ax.set_title("NASA PSI-26 (BASS) — Flame Outcomes Across Flight Material Types", fontsize=13, weight="bold", pad=15)
    ax.set_xlabel("Material Category", fontsize=11, weight="bold")
    ax.set_ylabel("Number of Flight Tests Conducted", fontsize=11, weight="bold")
    ax.legend(title="Outcome", frameon=True)
    plt.tight_layout()
    fig1_path = fig_dir / "psi26_material_flammability.png"
    fig.savefig(fig1_path)
    plt.close(fig)
    print(f"Saved figure 1: {fig1_path}")

    # -------------------------------------------------------------
    # Figure 2: Flow Velocity vs Pressure in MSG Chamber
    # -------------------------------------------------------------
    valid_pts = df.dropna(subset=["flow_velocity_cms", "pressure_kpa"])
    fig, ax = plt.subplots(figsize=(9, 5.5), dpi=300)
    
    sns.scatterplot(
        data=valid_pts,
        x="flow_velocity_cms",
        y="pressure_kpa",
        hue="outcome",
        style="material_category",
        palette=palette,
        s=130,
        alpha=0.9,
        edgecolor="black",
        linewidth=0.8,
        ax=ax
    )

    ax.set_title("BASS: Forced Flow Velocity vs Chamber Pressure (kPa) by Outcome", fontsize=12, weight="bold", pad=15)
    ax.set_xlabel("Forced Air Flow Velocity (cm/s)", fontsize=11, weight="bold")
    ax.set_ylabel("Chamber Pressure (kPa)", fontsize=11, weight="bold")
    ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left", frameon=True, fontsize=9)
    plt.tight_layout()
    fig2_path = fig_dir / "psi26_flow_vs_pressure.png"
    fig.savefig(fig2_path)
    plt.close(fig)
    print(f"Saved figure 2: {fig2_path}")


if __name__ == "__main__":
    generate_bass_figures()
