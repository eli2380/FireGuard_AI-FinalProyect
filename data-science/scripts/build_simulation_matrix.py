"""
Build Simulation Matrix for Frontend Flame Visualization
FireGuard AI - Data Science Pipeline

Generates `data-science/data/processed/flammability_simulation_matrix.json`
providing pre-computed risk classifications, flame propagation probabilities,
and flame geometry scaling parameters for Graciela's 3D Three.js/WebGL frontend.
"""

import os
import sys
import json
import itertools

# Ensure script directory is in sys.path for direct module import
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from predict_flammability import predict_flammability

def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_path = os.path.join(base_dir, "data", "processed", "flammability_simulation_matrix.json")
    
    fuels = [
        {"id": "pmma", "name": "PMMA (Acrylic Polymer)", "type": "Solid Polymer (PMMA)", "flame_color": "#4da6ff"},
        {"id": "sibal", "name": "SIBAL Spacecraft Fabric (Cotton/Fiberglass)", "type": "Spacecraft Fabric (Cotton-Fiberglass)", "flame_color": "#ffaa33"},
        {"id": "methane", "name": "Methane Gas (CH4)", "type": "Gaseous Hydrocarbon", "flame_color": "#3366ff"},
        {"id": "heptane", "name": "Heptane Droplet", "type": "Liquid Droplet Fuel", "flame_color": "#ffff44"},
        {"id": "nomex", "name": "Nomex III Fire-Resistant Fabric", "type": "Flame-Resistant Fabric (Nomex)", "flame_color": "#ff4444"},
        {"id": "kapton", "name": "Kapton Wire Insulation", "type": "Wire Insulation / Pyrolysis Material", "flame_color": "#ff8800"}
    ]
    
    o2_levels = [14.0, 18.0, 20.9, 24.0, 28.0, 32.0]
    flow_velocities = [0.0, 2.5, 5.0, 10.0, 20.0]
    pressures = [56.0, 70.3, 101.3]
    
    matrix = {
        "metadata": {
            "title": "FireGuard AI Microgravity Flame Simulation Matrix",
            "version": "1.0.0",
            "source": "NASA Physical Sciences Informatics Master Model",
            "description": "Precomputed microgravity combustion states for 3D physics engine visualization"
        },
        "materials": fuels,
        "grid_dimensions": {
            "oxygen_levels_pct": o2_levels,
            "flow_velocities_cms": flow_velocities,
            "pressures_kpa": pressures
        },
        "scenarios": []
    }
    
    total_combinations = len(fuels) * len(o2_levels) * len(flow_velocities) * len(pressures)
    print(f"Generating {total_combinations} precomputed simulation states...")
    
    for fuel in fuels:
        for o2, flow, press in itertools.product(o2_levels, flow_velocities, pressures):
            res = predict_flammability(
                fuel=fuel["type"],
                oxygen_percentage=o2,
                pressure_kpa=press,
                flow_velocity_cms=flow,
                gravity_level="Microgravity"
            )
            
            # Physics-based flame length / propagation speed scaling approximation
            # In microgravity, flame length scales with flow velocity and oxygen concentration
            flame_length_scale = round(float(0.5 + (flow * 0.08) * (o2 / 21.0)), 2)
            flame_spread_rate_mms = round(float(max(0.0, (o2 - 14.0) * 0.15 * (1.0 + flow * 0.05))), 2) if res["prediction"] == "sustained" else 0.0
            
            matrix["scenarios"].append({
                "material_id": fuel["id"],
                "oxygen_pct": o2,
                "flow_cms": flow,
                "pressure_kpa": press,
                "prediction": res["prediction"],
                "risk_score": res["risk_score_0_100"],
                "risk_level": res["risk_level"],
                "p_sustained": res["probabilities"].get("sustained", 0.0),
                "p_extinguished": res["probabilities"].get("extinguished", 0.0),
                "p_unstable": res["probabilities"].get("unstable", 0.0),
                "sim_params": {
                    "flame_length_scale": flame_length_scale,
                    "spread_rate_mms": flame_spread_rate_mms,
                    "flame_color_hex": fuel["flame_color"],
                    "soot_production_level": "HIGH" if o2 < 20.0 and flow < 2.0 else "NORMAL"
                }
            })
            
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(matrix, f, indent=2)
        
    print(f"Successfully generated {len(matrix['scenarios'])} scenarios into: {output_path}")

if __name__ == "__main__":
    main()
