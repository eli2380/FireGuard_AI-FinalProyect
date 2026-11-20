#!/usr/bin/env python3
"""
Exploratory Data Analysis (EDA) for FireGuard Master Experiments Dataset
Generates global visualizations across all NASA microgravity combustion investigations.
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


def generate_master_figures():
    repo_root = Path(__file__).resolve().parents[2]
    master_csv = repo_root / "data-science" / "data" / "processed" / "fireguard_master_experiments.csv"
    fig_dir = repo_root / "data-science" / "reports" / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(master_csv)

    palette = {
        "sustained": "#2ecc71",   # Green
        "unstable": "#f39c12",    # Orange
        "extinguished": "#e74c3c" # Red
    }

    # -------------------------------------------------------------
    # Figure 1: Breakdown of Tests across NASA Investigations
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(11, 5.5), dpi=300)
    
    count_df = df.groupby(["investigation", "outcome"]).size().reset_index(name="count")
    
    sns.barplot(
        data=count_df,
        x="investigation",
        y="count",
        hue="outcome",
        palette=palette,
        edgecolor="black",
        linewidth=0.6,
        ax=ax
    )

    ax.set_title("FireGuard AI — NASA Microgravity Experiments by Investigation & Outcome", fontsize=13, weight="bold", pad=15)
    ax.set_xlabel("NASA Physical Sciences Informatics (PSI) Campaign", fontsize=11, weight="bold")
    ax.set_ylabel("Number of Flight Tests Conducted", fontsize=11, weight="bold")
    ax.legend(title="Outcome", frameon=True)
    plt.tight_layout()
    fig1_path = fig_dir / "fireguard_master_investigations_breakdown.png"
    fig.savefig(fig1_path)
    plt.close(fig)
    print(f"Saved figure 1: {fig1_path}")

    # -------------------------------------------------------------
    # Figure 2: Master Flammability Envelope: O2 vs Flow Velocity vs Outcome
    # -------------------------------------------------------------
    valid_pts = df.dropna(subset=["oxygen_percentage", "flow_velocity_cms", "outcome"])
    fig, ax = plt.subplots(figsize=(10, 6), dpi=300)
    
    sns.scatterplot(
        data=valid_pts,
        x="flow_velocity_cms",
        y="oxygen_percentage",
        hue="outcome",
        palette=palette,
        s=90,
        alpha=0.8,
        edgecolor="black",
        linewidth=0.5,
        ax=ax
    )

    ax.axhline(y=21.0, color="#7f8c8d", linestyle=":", linewidth=1.2, label="Normal Earth / ISS Air (21% O2)")
    ax.axhline(y=15.0, color="#c0392b", linestyle="--", linewidth=1.5, label="Solid Extinction Limit (~15% O2)")

    ax.set_title("Master Microgravity Flammability Envelope: Forced Airflow vs. Oxygen Enriched Atmospheres", fontsize=12, weight="bold", pad=15)
    ax.set_xlabel("Forced Air Flow Velocity (cm/s)", fontsize=11, weight="bold")
    ax.set_ylabel("Oxygen Concentration (% vol)", fontsize=11, weight="bold")
    ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left", frameon=True, fontsize=9)
    plt.tight_layout()
    fig2_path = fig_dir / "fireguard_master_flammability_envelope.png"
    fig.savefig(fig2_path)
    plt.close(fig)
    print(f"Saved figure 2: {fig2_path}")


if __name__ == "__main__":
    generate_master_figures()
