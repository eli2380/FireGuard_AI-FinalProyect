#!/usr/bin/env python3
"""
Exploratory Data Analysis (EDA) & Visualizations for NASA PSI-20 (ACME BRE)
Generates publication-quality charts for the FireGuard AI platform.
"""

from pathlib import Path
import os
import matplotlib
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np

# Set headless backend and safe cache
os.environ["MPLCONFIGDIR"] = "/tmp/matplotlib-fireguard"
matplotlib.use("Agg")

# Set theme styling
plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
plt.rcParams["font.sans-serif"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#cccccc"
plt.rcParams["axes.linewidth"] = 0.8


def generate_eda_figures():
    repo_root = Path(__file__).resolve().parents[2]
    clean_csv = repo_root / "data-science" / "data" / "processed" / "psi_20_bre_clean.csv"
    fig_dir = repo_root / "data-science" / "reports" / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(clean_csv)

    palette = {
        "sustained": "#2ecc71",   # Green
        "unstable": "#f39c12",    # Orange
        "extinguished": "#e74c3c" # Red
    }

    # -------------------------------------------------------------
    # Figure 1: Microgravity Flammability Map (O2% vs Burner Size)
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(10, 6), dpi=300)
    
    # Jitter slightly for visual clarity of overlapping points
    jitter_y = np.random.normal(0, 0.4, size=len(df))
    
    sns.scatterplot(
        data=df,
        x="oxygen_percentage",
        y=df["burner_size_mm"] + jitter_y,
        hue="outcome",
        style="fuel",
        palette=palette,
        s=140,
        alpha=0.9,
        edgecolor="black",
        linewidth=0.8,
        ax=ax
    )

    # NASA safety threshold lines
    ax.axvline(x=25.0, color="#c0392b", linestyle="--", linewidth=1.5, label="Extinction Threshold (25% O2)")
    ax.axvline(x=21.0, color="#7f8c8d", linestyle=":", linewidth=1.2, label="Standard Air (21% O2 - Quenched)")

    ax.set_title("NASA PSI-20 (ACME BRE) — Microgravity Flammability Map", fontsize=14, weight="bold", pad=15)
    ax.set_xlabel("Ambient Oxygen Concentration (% vol in N₂)", fontsize=11, weight="bold")
    ax.set_ylabel("Burner Size (mm)", fontsize=11, weight="bold")
    ax.set_yticks([25, 50])
    ax.set_yticklabels(["25 mm (Small material sample)", "50 mm (Large material sample)"])
    ax.set_xlim(18, 45)

    # Shaded safety zones
    ax.axvspan(18, 25, alpha=0.12, color="#e74c3c", label="Zone 1: Extinction / Quenching (<25% O2)")
    ax.axvspan(25, 45, alpha=0.10, color="#2ecc71", label="Zone 2: Flammability Regime (≥25% O2)")

    ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left", frameon=True, fontsize=9)
    plt.tight_layout()
    fig1_path = fig_dir / "psi20_flammability_map.png"
    fig.savefig(fig1_path)
    plt.close(fig)
    print(f"Saved figure 1: {fig1_path}")

    # -------------------------------------------------------------
    # Figure 2: Flame Outcomes by Fuel & Emulated Polymer Material
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=300)
    
    # Count outcomes per fuel
    count_df = df.groupby(["fuel", "outcome"]).size().reset_index(name="count")
    
    sns.barplot(
        data=count_df,
        x="fuel",
        y="count",
        hue="outcome",
        palette=palette,
        edgecolor="black",
        linewidth=0.6,
        ax=ax
    )

    ax.set_title("Distribution of Flame Outcomes by Fuel (Emulated Solid Materials)", fontsize=13, weight="bold", pad=15)
    ax.set_xlabel("Fuel Formulation (Surrogate for Real Spacecraft Materials)", fontsize=11, weight="bold")
    ax.set_ylabel("Number of Experimental Conditions Tested", fontsize=11, weight="bold")
    
    # Annotate material surrogates
    labels = [
        "Ethylene 100%\n(Emulates Polyethylene / PP)",
        "Ethylene 50% in N₂\n(Emulates PMMA / Nylon)",
        "Methane 100%\n(Baseline Alkane)"
    ]
    ax.set_xticklabels(labels, fontsize=10)
    ax.legend(title="Outcome", frameon=True, fontsize=10)
    plt.tight_layout()
    fig2_path = fig_dir / "psi20_fuel_outcomes.png"
    fig.savefig(fig2_path)
    plt.close(fig)
    print(f"Saved figure 2: {fig2_path}")

    # -------------------------------------------------------------
    # Figure 3: Pressure vs Oxygen Concentration in NASA Exploration Atmospheres
    # -------------------------------------------------------------
    valid_p = df.dropna(subset=["pressure_kpa"])
    fig, ax = plt.subplots(figsize=(8, 5), dpi=300)
    
    sns.scatterplot(
        data=valid_p,
        x="oxygen_percentage",
        y="pressure_kpa",
        hue="outcome",
        palette=palette,
        s=160,
        edgecolor="black",
        linewidth=0.8,
        ax=ax
    )

    # Annotate Exploration Atmospheres
    ax.annotate("Earth Sea Level / ISS Standard\n(14.7 psia = 101.3 kPa, 21% O2)",
                xy=(21.0, 101.35), xytext=(22.5, 95),
                arrowprops=dict(facecolor="#333333", shrink=0.08, width=1, headwidth=6),
                fontsize=9, weight="bold")

    ax.annotate("NASA Exploration Atmosphere (Exploration 1)\n(10.2 psia = 70.3 kPa, 26.5% O2)",
                xy=(26.5, 70.33), xytext=(27.5, 78),
                arrowprops=dict(facecolor="#333333", shrink=0.08, width=1, headwidth=6),
                fontsize=9, weight="bold")

    ax.annotate("NASA EVA Prep Atmosphere (Exploration 2)\n(8.2 psia = 56.5 kPa, 34% O2)",
                xy=(34.0, 56.54), xytext=(30.0, 48),
                arrowprops=dict(facecolor="#333333", shrink=0.08, width=1, headwidth=6),
                fontsize=9, weight="bold")

    ax.set_title("NASA Atmospheric Test Matrix: Pressure vs. Oxygen Enriched Microgravity", fontsize=12, weight="bold", pad=15)
    ax.set_xlabel("Oxygen Concentration (% vol)", fontsize=11, weight="bold")
    ax.set_ylabel("Chamber Pressure (kPa)", fontsize=11, weight="bold")
    ax.set_ylim(40, 115)
    ax.set_xlim(18, 42)
    ax.legend(title="Observed Outcome", frameon=True)
    plt.tight_layout()
    fig3_path = fig_dir / "psi20_atmosphere_matrix.png"
    fig.savefig(fig3_path)
    plt.close(fig)
    print(f"Saved figure 3: {fig3_path}")


if __name__ == "__main__":
    generate_eda_figures()
