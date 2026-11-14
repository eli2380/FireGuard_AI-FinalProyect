#!/usr/bin/env python3
"""
Exploratory Data Analysis (EDA) & Visualizations for NASA PSI-25 (BASS-II)
Solid fuel combustion in microgravity forced flows aboard the ISS.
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


def generate_bass2_figures():
    repo_root = Path(__file__).resolve().parents[2]
    clean_csv = repo_root / "data-science" / "data" / "processed" / "psi_25_bass2_clean.csv"
    fig_dir = repo_root / "data-science" / "reports" / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(clean_csv)

    palette = {
        "sustained": "#2ecc71",   # Green
        "unstable": "#f39c12",    # Orange
        "extinguished": "#e74c3c" # Red
    }

    # -------------------------------------------------------------
    # Figure 1: Flow Velocity vs Oxygen Percentage Flammability Boundary
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(10, 6), dpi=300)
    
    valid_pts = df.dropna(subset=["flow_velocity_cms", "oxygen_percentage"])
    
    sns.scatterplot(
        data=valid_pts,
        x="flow_velocity_cms",
        y="oxygen_percentage",
        hue="outcome",
        style="material_category",
        palette=palette,
        s=120,
        alpha=0.9,
        edgecolor="black",
        linewidth=0.8,
        ax=ax
    )

    ax.axhline(y=21.0, color="#7f8c8d", linestyle=":", linewidth=1.2, label="Normal Earth Air (21% O2)")
    ax.axhline(y=15.0, color="#c0392b", linestyle="--", linewidth=1.5, label="BASS-II Extinction Boundary (~15% O2)")

    ax.set_title("NASA PSI-25 (BASS-II) — Solid Fuel Microgravity Flammability Boundary", fontsize=13, weight="bold", pad=15)
    ax.set_xlabel("Forced Airflow Velocity (cm/s in wind tunnel)", fontsize=11, weight="bold")
    ax.set_ylabel("Ambient Oxygen Concentration (% vol in N₂)", fontsize=11, weight="bold")
    ax.set_xlim(-1, 22)
    ax.set_ylim(12, 24)

    ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left", frameon=True, fontsize=9)
    plt.tight_layout()
    fig1_path = fig_dir / "psi25_flow_vs_oxygen.png"
    fig.savefig(fig1_path)
    plt.close(fig)
    print(f"Saved figure 1: {fig1_path}")

    # -------------------------------------------------------------
    # Figure 2: Outcomes Across Solid Material Categories
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(10, 5), dpi=300)
    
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

    ax.set_title("BASS-II: Burning Behavior Across Solid Spacecraft Materials", fontsize=13, weight="bold", pad=15)
    ax.set_xlabel("Material Category (NASA ISS Flight Samples)", fontsize=11, weight="bold")
    ax.set_ylabel("Number of Flight Tests Conducted", fontsize=11, weight="bold")
    ax.legend(title="Outcome", frameon=True)
    plt.tight_layout()
    fig2_path = fig_dir / "psi25_material_outcomes.png"
    fig.savefig(fig2_path)
    plt.close(fig)
    print(f"Saved figure 2: {fig2_path}")


if __name__ == "__main__":
    generate_bass2_figures()
