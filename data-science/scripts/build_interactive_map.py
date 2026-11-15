"""
Generate Standalone Interactive Space Fire & Flammability Map
FireGuard AI / Curie-X — NASA Space Apps Challenge 2026

Creates `data-science/reports/interactive_space_fire_map.html`
A self-contained, responsive, dark-mode interactive web dashboard featuring:
1. 3D Interactive Flammability Scatter & Boundary Map (Plotly.js)
2. Interactive Space Mission Habitats Roadmap (ISS -> Gateway -> Moon -> Mars)
3. Partial Gravity Comparative Visualizer
"""

import os
import json
import pandas as pd

def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    master_csv = os.path.join(base_dir, "data", "processed", "fireguard_master_experiments.csv")
    ranking_json = os.path.join(base_dir, "data", "processed", "habitat_investigations_ranking.json")
    output_html = os.path.join(base_dir, "reports", "interactive_space_fire_map.html")
    
    df = pd.read_csv(master_csv)
    # Sample down or use full data points with valid coordinates
    df_clean = df.dropna(subset=["oxygen_percentage", "pressure_kpa", "flow_velocity_cms"]).copy()
    
    with open(ranking_json, "r", encoding="utf-8") as f:
        rank_data = json.load(f)
        
    data_points = []
    for _, row in df_clean.iterrows():
        data_points.append({
            "id": str(row["test_id"]),
            "inv": str(row["investigation"]),
            "fuel": str(row["fuel"])[:35],
            "o2": float(row["oxygen_percentage"]),
            "p": float(row["pressure_kpa"]),
            "flow": float(row["flow_velocity_cms"]),
            "outcome": str(row["outcome"])
        })
        
    data_points_json = json.dumps(data_points)
    rank_data_json = json.dumps(rank_data)
    
    html_content = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>FireGuard Curie-X — Mapa Interactivo de Inflamabilidad y Misiones Espaciales</title>
  <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
  <style>
    :root {{
      --bg: #090d16;
      --card-bg: #111827;
      --accent: #ff4757;
      --accent-blue: #2ed573;
      --text: #f1f2f6;
      --muted: #a4b0be;
      --border: #1e293b;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }}
    body {{ background: var(--bg); color: var(--text); padding: 20px; }}
    header {{ text-align: center; margin-bottom: 24px; padding-bottom: 16px; border-bottom: 1px solid var(--border); }}
    h1 {{ font-size: 1.8rem; color: #fff; display: flex; align-items: center; justify-content: center; gap: 10px; }}
    .subtitle {{ color: var(--muted); font-size: 0.95rem; margin-top: 6px; }}
    .tabs {{ display: flex; justify-content: center; gap: 12px; margin-bottom: 20px; }}
    .tab-btn {{ background: var(--card-bg); border: 1px solid var(--border); color: var(--text); padding: 10px 20px; border-radius: 8px; cursor: pointer; font-weight: 600; transition: all 0.2s; }}
    .tab-btn.active, .tab-btn:hover {{ background: #2563eb; border-color: #3b82f6; }}
    .tab-content {{ display: none; }}
    .tab-content.active {{ display: block; }}
    .card {{ background: var(--card-bg); border: 1px solid var(--border); border-radius: 12px; padding: 20px; margin-bottom: 20px; }}
    #plot3d {{ width: 100%; height: 650px; border-radius: 8px; }}
    .mission-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px; margin-top: 16px; }}
    .mission-card {{ background: #1a2234; border: 1px solid var(--border); border-radius: 10px; padding: 16px; transition: transform 0.2s, border-color 0.2s; cursor: pointer; }}
    .mission-card:hover {{ transform: translateY(-4px); border-color: #3b82f6; }}
    .mission-card.critical {{ border-left: 4px solid #ef4444; }}
    .mission-card.warning {{ border-left: 4px solid #f59e0b; }}
    .mission-card.normal {{ border-left: 4px solid #10b981; }}
    .badge {{ display: inline-block; padding: 4px 8px; border-radius: 4px; font-size: 0.75rem; font-weight: bold; text-transform: uppercase; }}
    .badge-critical {{ background: rgba(239, 68, 68, 0.2); color: #ef4444; }}
    .badge-warning {{ background: rgba(245, 158, 11, 0.2); color: #f59e0b; }}
    .badge-normal {{ background: rgba(16, 185, 129, 0.2); color: #10b981; }}
    .stats-row {{ display: flex; gap: 12px; margin: 12px 0; font-size: 0.85rem; color: var(--muted); }}
    .stats-row span {{ background: #0b1120; padding: 4px 8px; border-radius: 4px; }}
    .top-invs {{ margin-top: 10px; font-size: 0.82rem; }}
    .top-invs li {{ margin-left: 16px; margin-bottom: 4px; color: #cbd5e1; }}
    .footer-note {{ text-align: center; font-size: 0.85rem; color: var(--muted); margin-top: 30px; }}
  </style>
</head>
<body>

  <header>
    <h1>🛰️ FireGuard Curie-X — Mapa Interactivo de Combustión Espacial</h1>
    <p class="subtitle">Visualizador multidimensional de 1,219 ensayos de NASA PSI, envolventes de inflamabilidad y mapa de hábitats Artemis & Marte</p>
  </header>

  <div class="tabs">
    <button class="tab-btn active" onclick="switchTab('tab-envelope')">📊 Mapa 3D de Inflamabilidad</button>
    <button class="tab-btn" onclick="switchTab('tab-habitats')">🪐 Mapa de Hábitats y Misiones</button>
    <button class="tab-btn" onclick="switchTab('tab-physics')">🔬 Paradoja de Gravedad Parcial (Luna vs 0g)</button>
  </div>

  <!-- TAB 1: 3D ENVELOPE -->
  <div id="tab-envelope" class="tab-content active">
    <div class="card">
      <h2 style="margin-bottom: 8px;">Mapa del Envolvente de Inflamabilidad (1,219 Ensayos de NASA PSI)</h2>
      <p style="color: var(--muted); font-size: 0.9rem; margin-bottom: 16px;">
        Rotación interactiva: Haz clic y arrastra para rotar en 3D. Rueda del ratón para zoom. 
        Puntos rojos: fuego sostenido (`sustained`), amarillos: régimen inestable (`unstable`), verdes: autoextinción (`extinguished`).
      </p>
      <div id="plot3d"></div>
    </div>
  </div>

  <!-- TAB 2: HABITATS ROADMAP -->
  <div id="tab-habitats" class="tab-content">
    <div class="card">
      <h2>Mapa de Misiones Espaciales & Prioridades de Seguridad</h2>
      <p style="color: var(--muted); font-size: 0.9rem; margin-top: 4px;">
        Evaluación de riesgo según composición atmosférica, ventilación forzada y gravedad del hábitat:
      </p>
      
      <div class="mission-grid" id="mission-grid">
        <!-- Rendered by JS -->
      </div>
    </div>
  </div>

  <!-- TAB 3: PARTIAL GRAVITY -->
  <div id="tab-physics" class="tab-content">
    <div class="card">
      <h2>La Paradoja de la Gravedad Parcial (Luna 1/6 g & Marte 3/8 g)</h2>
      <p style="color: var(--muted); font-size: 0.9rem; margin-top: 6px; line-height: 1.5;">
        En microgravedad estricta ($0 g$), el fuego flotante suele asfixiarse en aire quieto por la acumulación de su propio hollín y $CO_2$. 
        Sin embargo, en la gravedad suave de la <strong>Luna ($1/6 g$)</strong>, el débil boyamiento natural (~$40-80\\text{{ cm/s}}$) alimenta oxígeno fresco continuo sin apagar la llama, ¡pudiendo propagar el fuego <strong>más rápido que en la ISS</strong>!
      </p>
      <div id="plot-gravity" style="width: 100%; height: 450px; margin-top: 20px;"></div>
    </div>
  </div>

  <p class="footer-note">FireGuard Curie-X — NASA Space Apps Challenge 2026: "Flame in Freefall" | Datos oficiales de NASA PSI</p>

  <script>
    const pointsData = {data_points_json};
    const habitatData = {rank_data_json};

    function switchTab(tabId) {{
      document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
      document.querySelectorAll('.tab-content').forEach(tab => tab.classList.remove('active'));
      event.target.classList.add('active');
      document.getElementById(tabId).classList.add('active');
      if (tabId === 'tab-envelope') {{
        Plotly.relayout('plot3d', {{ autosize: true }});
      }} else if (tabId === 'tab-physics') {{
        renderGravityPlot();
      }}
    }}

    // 1. Render 3D Plotly Map
    function render3DMap() {{
      const groups = {{
        sustained: {{ x: [], y: [], z: [], text: [], name: 'Fuego Sostenido (Sustained)', color: '#ef4444', size: 5 }},
        unstable: {{ x: [], y: [], z: [], text: [], name: 'Régimen Inestable (Unstable)', color: '#f59e0b', size: 6 }},
        extinguished: {{ x: [], y: [], z: [], text: [], name: 'Autoextinguido (Extinguished)', color: '#10b981', size: 4 }}
      }};

      pointsData.forEach(pt => {{
        const g = groups[pt.outcome] || groups.extinguished;
        g.x.push(pt.o2);
        g.y.push(pt.flow);
        g.z.push(pt.p);
        g.text.push(`<b>${{pt.id}}</b> (${{pt.inv}})<br>Combustible: ${{pt.fuel}}<br>O2: ${{pt.o2}}% | Flujo: ${{pt.flow}} cm/s | Presión: ${{pt.p}} kPa<br>Resultado: ${{pt.outcome}}`);
      }});

      const traces = Object.values(groups).map(g => ({{
        type: 'scatter3d',
        mode: 'markers',
        name: g.name,
        x: g.x,
        y: g.y,
        z: g.z,
        text: g.text,
        hoverinfo: 'text',
        marker: {{
          size: g.size,
          color: g.color,
          opacity: 0.8
        }}
      }}));

      const layout = {{
        paper_bgcolor: '#111827',
        plot_bgcolor: '#111827',
        scene: {{
          xaxis: {{ title: 'Oxígeno (% O2)', color: '#94a3b8', gridcolor: '#334155' }},
          yaxis: {{ title: 'Flujo de Aire (cm/s)', color: '#94a3b8', gridcolor: '#334155' }},
          zaxis: {{ title: 'Presión (kPa)', color: '#94a3b8', gridcolor: '#334155' }},
          camera: {{ eye: {{ x: 1.5, y: 1.5, z: 1.2 }} }}
        }},
        margin: {{ l: 0, r: 0, b: 0, t: 0 }},
        legend: {{ font: {{ color: '#f1f2f6' }}, x: 0.05, y: 0.95 }}
      }};

      Plotly.newPlot('plot3d', traces, layout, {{ responsive: true }});
    }}

    // 2. Render Mission Grid
    function renderMissions() {{
      const container = document.getElementById('mission-grid');
      const habitats = habitatData.habitats;
      let html = '';

      for (const [key, val] of Object.entries(habitats)) {{
        const info = val.habitat_info;
        const isCritical = info.oxygen_pct >= 30.0;
        const badgeClass = isCritical ? 'badge-critical' : (info.oxygen_pct > 21 ? 'badge-warning' : 'badge-normal');
        const badgeText = isCritical ? 'ALTO RIESGO FLAMABILIDAD' : (info.oxygen_pct > 21 ? 'RIESGO MODERADO' : 'ATMÓSFERA ESTÁNDAR');
        const cardBorder = isCritical ? 'critical' : (info.oxygen_pct > 21 ? 'warning' : 'normal');

        const topInvsHtml = val.top_investigations.slice(0, 3).map(inv => 
          `<li><strong>${{inv.id}}</strong>: ${{inv.name.substring(0, 36)}}... (Score: ${{inv.relevance_score}}%)</li>`
        ).join('');

        html += `
          <div class="mission-card ${{cardBorder}}">
            <span class="badge ${{badgeClass}}">${{badgeText}}</span>
            <h3 style="margin: 10px 0 6px 0; font-size: 1.1rem;">${{info.name}}</h3>
            <p style="font-size: 0.82rem; color: #94a3b8; line-height: 1.4;">${{info.description}}</p>
            <div class="stats-row">
              <span>💨 O2: <strong>${{info.oxygen_pct}}%</strong></span>
              <span>🧭 Presión: <strong>${{info.pressure_kpa}} kPa</strong></span>
              <span>⚖️ Gravedad: <strong>${{info.gravity}}</strong></span>
            </div>
            <div class="top-invs">
              <span style="font-size: 0.75rem; text-transform: uppercase; color: #38bdf8; font-weight: bold;">Top Investigaciones NASA:</span>
              <ul style="margin-top: 4px;">${{topInvsHtml}}</ul>
            </div>
          </div>
        `;
      }}
      container.innerHTML = html;
    }}

    // 3. Render Gravity Comparison Chart
    function renderGravityPlot() {{
      const regimes = ['Microgravedad (0g)', 'Luna (1/6g)', 'Marte (3/8g)', 'Tierra (1g)'];
      const spreadRates = [1.35, 7.55, 11.69, 0.05];
      const buoyantFlows = [0.0, 84.9, 128.4, 208.3];

      const trace1 = {{
        x: regimes,
        y: spreadRates,
        name: 'Tasa de Propagación de Llama (mm/s)',
        type: 'bar',
        marker: {{ color: '#ef4444' }}
      }};

      const trace2 = {{
        x: regimes,
        y: buoyantFlows,
        name: 'Velocidad de Boyamiento Natural (cm/s)',
        type: 'scatter',
        mode: 'lines+markers',
        yaxis: 'y2',
        line: {{ color: '#38bdf8', width: 3 }},
        marker: {{ size: 10, color: '#38bdf8' }}
      }};

      const layout = {{
        paper_bgcolor: '#111827',
        plot_bgcolor: '#111827',
        font: {{ color: '#f1f2f6' }},
        yaxis: {{ title: 'Velocidad de Avance (mm/s)', titlefont: {{ color: '#ef4444' }}, tickfont: {{ color: '#ef4444' }} }},
        yaxis2: {{
          title: 'Velocidad de Boyamiento (cm/s)',
          titlefont: {{ color: '#38bdf8' }},
          tickfont: {{ color: '#38bdf8' }},
          overlaying: 'y',
          side: 'right'
        }},
        margin: {{ l: 60, r: 60, b: 40, t: 30 }},
        legend: {{ x: 0.05, y: 1.15, orientation: 'h' }}
      }};

      Plotly.newPlot('plot-gravity', [trace1, trace2], layout, {{ responsive: true }});
    }}

    document.addEventListener('DOMContentLoaded', () => {{
      render3DMap();
      renderMissions();
    }});
  </script>
</body>
</html>
"""
    with open(output_html, "w", encoding="utf-8") as f:
        f.write(html_content)
        
    print(f"Successfully generated standalone interactive map at: {output_html}")

if __name__ == "__main__":
    main()
