"""
Generate Notebook 10 and figures for Space Habitat Rankings and Partial Gravity
"""

import os
os.environ["MPLCONFIGDIR"] = "/tmp/matplotlib"
import json
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

def generate_figures():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    fig_dir = os.path.join(base_dir, "reports", "figures")
    os.makedirs(fig_dir, exist_ok=True)
    
    # Figure 1: Artemis Moon Base Rankings
    with open(os.path.join(base_dir, "data", "processed", "habitat_investigations_ranking.json")) as f:
        rank_data = json.load(f)
        
    moon_top = rank_data["habitats"]["moon_base_artemis"]["top_investigations"]
    df_moon = pd.DataFrame(moon_top)
    
    plt.figure(figsize=(9, 4.5))
    sns.barplot(data=df_moon, x="relevance_score", y="id", hue="id", palette="mako", legend=False)
    for i, row in df_moon.iterrows():
        plt.text(row["relevance_score"] - 12, i, f"{row['relevance_score']:.0f}%", color="white", fontweight="bold", va="center")
    plt.title("FireGuard AI - Top NASA Investigations for Lunar Base Camp (Artemis 34% O2)")
    plt.xlabel("Multi-Criteria Relevance Score (0 - 100)")
    plt.ylabel("NASA PSI Investigation ID")
    plt.tight_layout()
    p1 = os.path.join(fig_dir, "habitat_ranking_artemis.png")
    plt.savefig(p1, dpi=300)
    plt.close()
    print("Saved:", p1)
    
    # Figure 2: Partial Gravity Flame Spread Rate Comparison
    with open(os.path.join(base_dir, "data", "processed", "partial_gravity_flammability_envelope.json")) as f:
        pg_data = json.load(f)
        
    artemis_comps = pg_data["scenarios"][0]["comparisons"]
    gravities = [c["gravity_regime"] for c in artemis_comps]
    spreads = [c["physics_parameters"]["flame_spread_rate_mms"] for c in artemis_comps]
    buoyant = [c["physics_parameters"]["buoyant_velocity_cms"] for c in artemis_comps]
    
    fig, ax1 = plt.subplots(figsize=(9, 4.5))
    
    color = "tab:red"
    ax1.set_xlabel("Gravity Regime")
    ax1.set_ylabel("Flame Spread Rate (mm/s)", color=color, fontweight="bold")
    bars = ax1.bar(gravities, spreads, color=color, alpha=0.7, width=0.4, label="Spread Rate (mm/s)")
    ax1.tick_params(axis="y", labelcolor=color)
    
    ax2 = ax1.twinx()
    color = "tab:blue"
    ax2.set_ylabel("Buoyant Convection Velocity (cm/s)", color=color, fontweight="bold")
    ax2.plot(gravities, buoyant, color=color, marker="o", linewidth=2.5, markersize=8, label="Buoyant Velocity (cm/s)")
    ax2.tick_params(axis="y", labelcolor=color)
    
    plt.title("Partial Gravity Paradox: Flame Spread & Buoyancy from 0g to 1g (Artemis 34% O2)")
    fig.tight_layout()
    p2 = os.path.join(fig_dir, "partial_gravity_flame_spread.png")
    plt.savefig(p2, dpi=300)
    plt.close()
    print("Saved:", p2)

def generate_notebook():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    nb_path = os.path.join(base_dir, "notebooks", "10_space_habitats_ranking_and_partial_gravity.ipynb")
    
    nb = {
        "cells": [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "# NASA Space Apps 2026: Space Habitat Rankings, Partial Gravity & Earth Benefits\n",
                    "**FireGuard Curie-X — Super Intelligence (SI) Combustion Science Engine**\n",
                    "\n",
                    "Este notebook implementa los requisitos avanzados del reto oficial:\n",
                    "1. **Ranking inteligente de investigaciones** para hábitats tripulados (Base Lunar Artemis, Rovers, Estación Espacial Gateway, Marte).\n",
                    "2. **Estimador de Gravedad Parcial** (Luna $1/6 g$, Marte $3/8 g$) resolviendo el vacío de datos empíricos de PSI mediante leyes de escala de boyamiento ($Grashof/Froude$) y extrapolación de ACME E-FIELD.\n",
                    "3. **Mapeo de Transferencia Tecnológica a la Tierra (Earth Benefits)**: Extintores de niebla de agua, trajes de bomberos y detección en minas."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "import os\n",
                    "import json\n",
                    "import pandas as pd\n",
                    "import matplotlib.pyplot as plt\n",
                    "import seaborn as sns\n",
                    "from pathlib import Path\n",
                    "\n",
                    "# Cargar rankings precomputados\n",
                    "rank_path = Path('../data/processed/habitat_investigations_ranking.json')\n",
                    "with open(rank_path, 'r', encoding='utf-8') as f:\n",
                    "    rank_data = json.load(f)\n",
                    "\n",
                    "print(\"Hábitats modelados:\", list(rank_data['habitats'].keys()))"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 1. Ranking Inteligente para la Base Lunar Artemis (34% O2, 56 kPa)"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "moon_top = rank_data['habitats']['moon_base_artemis']['top_investigations']\n",
                    "df_moon = pd.DataFrame(moon_top)\n",
                    "df_moon[['rank', 'id', 'name', 'relevance_score', 'safety_pillar']]"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "plt.figure(figsize=(9, 4))\n",
                    "sns.barplot(data=df_moon, x='relevance_score', y='id', palette='mako')\n",
                    "plt.title('Top Investigaciones Relevantes para la Base Lunar Artemis')\n",
                    "plt.xlabel('Puntaje de Relevancia (0 - 100)')\n",
                    "plt.ylabel('NASA PSI ID')\n",
                    "plt.show()"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 2. Estimador de Gravedad Parcial (Luna 1/6 g vs Marte 3/8 g vs Microgravedad vs Tierra)\n",
                    "**La paradoja de la combustión lunar:** En microgravedad ($0 g$), muchas llamas se autoextinguen por asfixia ya que no hay convección. En gravedad lunar ($1/6 g$), una débil corriente boyante ($~40-80\\text{ cm/s}$) suministra oxígeno fresco sin la fuerza de corte suficiente para apagar la llama, ¡pudiendo acelerar la propagación de fuego en sólidos!"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "pg_path = Path('../data/processed/partial_gravity_flammability_envelope.json')\n",
                    "with open(pg_path, 'r', encoding='utf-8') as f:\n",
                    "    pg_data = json.load(f)\n",
                    "\n",
                    "comps = pg_data['scenarios'][0]['comparisons']\n",
                    "df_pg = pd.DataFrame([\n",
                    "    {\n",
                    "        'Regime': c['gravity_regime'],\n",
                    "        'g_ratio': c['gravity_ratio_to_earth'],\n",
                    "        'Buoyant Flow (cm/s)': c['physics_parameters']['buoyant_velocity_cms'],\n",
                    "        'Spread Rate (mm/s)': c['physics_parameters']['flame_spread_rate_mms'],\n",
                    "        'LOC (% O2)': c['physics_parameters']['limiting_oxygen_concentration_loc_pct'],\n",
                    "        'Risk Score': c['risk_score_0_100'],\n",
                    "        'Risk Level': c['risk_level']\n",
                    "    }\n",
                    "    for c in comps\n",
                    "])\n",
                    "df_pg"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 3. Transferencia Tecnológica a la Tierra (Earth Benefits)"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "earth_path = Path('../data/processed/earth_benefits_transfer.json')\n",
                    "with open(earth_path, 'r', encoding='utf-8') as f:\n",
                    "    earth_data = json.load(f)\n",
                    "\n",
                    "for app in earth_data['earth_applications']:\n",
                    "    print(f\"\\n🔥 {app['domain']}:\")\n",
                    "    print(f\"   NASA PSI: {app['investigation_names']} ({', '.join(app['nasa_investigations'])})\")\n",
                    "    print(f\"   Tecnología Terrestre: {app['terrestrial_technology']}\")\n",
                    "    print(f\"   Impacto: {app['impact_description']}\")"
                ]
            }
        ],
        "metadata": {
            "language_info": {
                "name": "python",
                "version": "3.12"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 5
    }
    
    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=2)
    print("Saved notebook:", nb_path)

if __name__ == "__main__":
    generate_figures()
    generate_notebook()
