"""
Partial Gravity Combustion Scaling Engine (Moon 1/6 g & Mars 3/8 g)
FireGuard AI / Curie-X — NASA Space Apps Challenge 2026

Models and bounds flame behavior in partial gravity environments where empirical data
is currently missing in NASA PSI (pending future missions like LUCI / FM2).

Physics Basis:
1. Grashof Number & Buoyancy Scaling:
   u_buoyant(g) ~ sqrt(2 * g * L_char * (T_flame - T_amb) / T_amb)
2. Effective oxidizer transport velocity:
   u_effective = u_forced + u_buoyant(g)
3. Microgravity Asphyxiation vs. Lunar Fire Hazard Paradox:
   In 0g, quiescent flames often self-extinguish due to combustion product blanket (CO2/H2O).
   In Moon (1/6g) and Mars (3/8g), gentle buoyant draft replenishes fresh O2 without
   excessive convective cooling blow-off, potentially INCREASING sustained flame risk.
4. Boundings informed by ACME E-FIELD (PSI-22) ionic wind emulated buoyancy.
"""

import os
import json
import math
import argparse
import pandas as pd
from typing import Dict, Any, List

GRAVITY_REGIMES = {
    "Microgravity": {
        "g_ratio": 0.0,
        "g_accel_ms2": 0.0,
        "name": "Microgravity (ISS / Orbit / Gateway)",
        "buoyancy_active": False,
        "hazard_note": "Diffusive transport only; spherical flames; high extinction probability in still air."
    },
    "Moon": {
        "g_ratio": 0.166,
        "g_accel_ms2": 1.62,
        "name": "Lunar Surface (Artemis Base Camp / Pressurized Rover)",
        "buoyancy_active": True,
        "hazard_note": "Gentle upward draft clears soot blanket and feeds fresh O2. Low blow-off shear increases flammability of solids."
    },
    "Mars": {
        "g_ratio": 0.38,
        "g_accel_ms2": 3.71,
        "name": "Martian Surface Habitat",
        "buoyancy_active": True,
        "hazard_note": "Intermediate buoyancy (~62% of Earth velocity); stable upward-propagating flame plume."
    },
    "Earth": {
        "g_ratio": 1.0,
        "g_accel_ms2": 9.81,
        "name": "Terrestrial Normal Gravity (1 g)",
        "buoyancy_active": True,
        "hazard_note": "Strong upward convective plume (1 - 2 m/s); classic flickering teardrop flame."
    }
}

class PartialGravityPredictor:
    def __init__(self):
        # Base physical parameters
        self.t_ambient = 295.0      # K (cabin temperature)
        self.t_flame_approx = 1600.0# K (typical microgravity diffusion flame)
        self.char_length = 0.05     # m (5 cm characteristic sample/burner width)
        
    def estimate_buoyant_velocity(self, g_ratio: float) -> float:
        """Estimates natural convection buoyant velocity (cm/s)."""
        if g_ratio <= 0.001:
            return 0.0
        g_val = g_ratio * 9.81
        delta_t = self.t_flame_approx - self.t_ambient
        # u_b = sqrt(2 * g * L * delta_T / T_amb) in m/s -> converted to cm/s
        u_ms = math.sqrt(2.0 * g_val * self.char_length * (delta_t / self.t_ambient))
        return round(u_ms * 100.0, 1)

    def evaluate(
        self,
        material: str,
        oxygen_pct: float,
        pressure_kpa: float = 101.3,
        forced_flow_cms: float = 0.0,
        target_gravity: str = "Moon"
    ) -> Dict[str, Any]:
        """
        Evaluates flammability risk and flame spread dynamics for a target gravity level.
        """
        regime = GRAVITY_REGIMES.get(target_gravity, GRAVITY_REGIMES["Moon"])
        g_ratio = regime["g_ratio"]
        
        u_buoyant = self.estimate_buoyant_velocity(g_ratio)
        u_effective = forced_flow_cms + u_buoyant
        
        # Calculate Limiting Oxygen Concentration (LOC) shift with gravity
        # In microgravity, solid polymers typically have LOC ~25% O2 in still air,
        # but in partial gravity with weak buoyancy, LOC drops to ~16-18% O2!
        base_loc_0g = 25.0 if "pmma" in material.lower() or "solid" in material.lower() else 18.0
        # Partial gravity lowers LOC due to natural draft oxidizer replenishment
        loc_adjusted = base_loc_0g - (6.0 * math.sqrt(g_ratio))
        
        # Relative Risk Calculation (0 to 100)
        # Higher O2 and effective flow (up to optimal 15 cm/s) increase risk
        o2_factor = (oxygen_pct / 21.0) ** 1.3
        
        # Convection factor peaks around 10-20 cm/s (optimal oxidizer delivery without blow-off)
        if u_effective < 15.0:
            flow_factor = 0.6 + (u_effective / 15.0) * 0.4
        else:
            flow_factor = max(0.4, 1.0 - ((u_effective - 15.0) / 100.0) * 0.3)
            
        risk_score = round(min(100.0, max(5.0, (oxygen_pct - loc_adjusted + 10.0) * 3.5 * o2_factor * flow_factor)), 1)
        
        if risk_score >= 70.0:
            outcome = "sustained"
            risk_level = "CRITICAL" if oxygen_pct >= 28.0 else "HIGH"
        elif risk_score >= 35.0:
            outcome = "unstable"
            risk_level = "MODERATE"
        else:
            outcome = "extinguished"
            risk_level = "LOW"
            
        # Flame spread rate estimate (mm/s)
        if outcome == "sustained":
            spread_rate = round(max(0.1, (oxygen_pct - loc_adjusted) * 0.12 * (1.0 + 0.05 * u_effective)), 2)
        elif outcome == "unstable":
            spread_rate = 0.05
        else:
            spread_rate = 0.0
            
        return {
            "gravity_regime": target_gravity,
            "gravity_ratio_to_earth": g_ratio,
            "habitat_name": regime["name"],
            "inputs": {
                "material": material,
                "oxygen_pct": oxygen_pct,
                "pressure_kpa": pressure_kpa,
                "forced_flow_cms": forced_flow_cms
            },
            "physics_parameters": {
                "buoyant_velocity_cms": u_buoyant,
                "effective_oxidizer_velocity_cms": round(u_effective, 1),
                "limiting_oxygen_concentration_loc_pct": round(loc_adjusted, 1),
                "flame_spread_rate_mms": spread_rate
            },
            "prediction": outcome,
            "risk_score_0_100": risk_score,
            "risk_level": risk_level,
            "scientific_interpretation": (
                f"In {regime['name']}, natural buoyant draft generates an estimated {u_buoyant} cm/s convective velocity. "
                f"{regime['hazard_note']} Material LOC is projected at {loc_adjusted:.1f}% O2."
            )
        }

    def generate_gravity_comparison(
        self,
        material: str = "PMMA (Acrylic)",
        oxygen_pct: float = 34.0,
        pressure_kpa: float = 56.0,
        forced_flow_cms: float = 5.0
    ) -> List[Dict[str, Any]]:
        """Compares a specific mission condition across all 4 gravity regimes."""
        results = []
        for regime_name in ["Microgravity", "Moon", "Mars", "Earth"]:
            res = self.evaluate(
                material=material,
                oxygen_pct=oxygen_pct,
                pressure_kpa=pressure_kpa,
                forced_flow_cms=forced_flow_cms,
                target_gravity=regime_name
            )
            results.append(res)
        return results

def export_partial_gravity_matrix():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_path = os.path.join(base_dir, "data", "processed", "partial_gravity_flammability_envelope.json")
    
    predictor = PartialGravityPredictor()
    
    mission_scenarios = [
        {"name": "Artemis Moon Base Cabin (34% O2, 56 kPa)", "o2": 34.0, "p": 56.0, "flow": 5.0, "material": "PMMA Polymer"},
        {"name": "Lunar Pressurized Rover (30% O2, 70.3 kPa)", "o2": 30.0, "p": 70.3, "flow": 2.5, "material": "SIBAL Cotton-Fiberglass Fabric"},
        {"name": "Mars Habitat Hab (28% O2, 65 kPa)", "o2": 28.0, "p": 65.0, "flow": 5.0, "material": "Kapton Wire Insulation"},
        {"name": "ISS / Gateway Transit (21% O2, 101.3 kPa)", "o2": 21.0, "p": 101.3, "flow": 0.0, "material": "PMMA Polymer"}
    ]
    
    matrix = {
        "metadata": {
            "title": "FireGuard Curie-X - Partial Gravity Flammability Scaling Envelope",
            "version": "1.0.0",
            "physics_model": "Buoyancy Grashof Scaling + LOC Boundary Modulation (bounded by NASA PSI E-FIELD & BASS-II)"
        },
        "scenarios": []
    }
    
    for scn in mission_scenarios:
        comparison = predictor.generate_gravity_comparison(
            material=scn["material"],
            oxygen_pct=scn["o2"],
            pressure_kpa=scn["p"],
            forced_flow_cms=scn["flow"]
        )
        matrix["scenarios"].append({
            "scenario_name": scn["name"],
            "comparisons": comparison
        })
        
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(matrix, f, indent=2)
        
    print(f"Exported partial gravity flammability matrix to: {output_path}")

if __name__ == "__main__":
    export_partial_gravity_matrix()
