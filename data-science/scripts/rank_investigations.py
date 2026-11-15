"""
Space Habitat Investigation Ranking Engine
FireGuard AI / Curie-X — NASA Space Apps Challenge 2026

Ranks NASA PSI combustion science investigations based on their technical relevance
to specific human space exploration mission architectures and habitat scenarios:
- Lunar Base (Artemis Surface Habitat - 34% O2, 56 kPa)
- Pressurized Lunar / Martian Rover (30% O2, 70.3 kPa)
- Space Station / Transit Habitat (ISS / Lunar Gateway - 21% O2, 101.3 kPa, 0g)
- Mars Surface Habitat (40% O2 hypobaric or Earth-normal, 0.38g)
- Spacesuit Pre-Breathe / EVA Air Ambulance Protocol

Author: FireGuard Data Science Team
"""

import os
import json
import pandas as pd
from typing import List, Dict, Any, Optional

HABITAT_PRESETS = {
    "moon_base_artemis": {
        "name": "Lunar Surface Base (Artemis Base Camp)",
        "oxygen_pct": 34.0,
        "pressure_kpa": 56.0,
        "gravity": "1/6 g",
        "primary_pillar": "Prevention & Flammability",
        "critical_materials": ["Solid", "Gas", "Solid, Liquid"],
        "description": "High oxygen concentration (34%) to minimize EVA pre-breathe times. Elevated flammability hazard for plastics and clothing."
    },
    "pressurized_rover": {
        "name": "Pressurized Exploration Rover",
        "oxygen_pct": 30.0,
        "pressure_kpa": 70.3,
        "gravity": "1/6 g",
        "primary_pillar": "Prevention & Flammability",
        "critical_materials": ["Solid", "Solid, Liquid"],
        "description": "Confined habitable volume with active environmental life support (ECLSS) and forced ventilation ducts."
    },
    "space_station_gateway": {
        "name": "Space Station / Transit Habitat (ISS / Lunar Gateway)",
        "oxygen_pct": 21.0,
        "pressure_kpa": 101.3,
        "gravity": "Microgravity",
        "primary_pillar": "All Pillars",
        "critical_materials": ["Solid", "Liquid", "Gas"],
        "description": "Standard sea-level atmospheric composition in permanent free-fall (microgravity). Absence of buoyant convection."
    },
    "mars_surface_habitat": {
        "name": "Mars Surface Habitat",
        "oxygen_pct": 28.0,
        "pressure_kpa": 65.0,
        "gravity": "3/8 g",
        "primary_pillar": "Suppression",
        "critical_materials": ["Solid", "Liquid"],
        "description": "Intermediate gravity regime (0.38 g) with weak natural convection and restricted CO2/N2 fire suppression resupply."
    },
    "early_detection_sensor_design": {
        "name": "Early Warning Smoke & Aerosol Detection",
        "oxygen_pct": 21.0,
        "pressure_kpa": 101.3,
        "gravity": "Microgravity",
        "primary_pillar": "Detection",
        "critical_materials": ["Solid, Liquid", "Liquid"],
        "description": "Focus on particulate growth, wire overheating pyrolysis, and ionization chamber false alarm mitigation."
    }
}

class InvestigationRanker:
    def __init__(self, catalog_path: Optional[str] = None):
        if catalog_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            catalog_path = os.path.join(base_dir, "data", "processed", "psi_24_catalog.json")
        
        with open(catalog_path, "r", encoding="utf-8") as f:
            self.catalog = json.load(f)
            
    def calculate_relevance(self, inv: Dict[str, Any], habitat_config: Dict[str, Any], safety_filter: Optional[str] = None) -> float:
        """
        Calculates a multi-criteria relevance score (0 - 100) based on:
        1. Safety Pillar Match (Weight: 35%)
        2. Material / Fuel Family Match (Weight: 25%)
        3. Priority Tier & Core Data Depth (Weight: 20%)
        4. Mission Synergy & Related Investigations (Weight: 20%)
        """
        score = 0.0
        
        # 1. Safety Pillar Match
        target_pillar = safety_filter if safety_filter and safety_filter != "All Pillars" else habitat_config["primary_pillar"]
        if target_pillar == "All Pillars":
            score += 35.0
        elif inv.get("safety_pillar") == target_pillar:
            score += 35.0
        elif target_pillar == "Prevention & Flammability" and inv.get("safety_pillar") == "Suppression":
            score += 20.0
        else:
            score += 10.0
            
        # 2. Material / Fuel Match
        inv_fuel = inv.get("fuel_category", "Not reported")
        crit_materials = habitat_config.get("critical_materials", [])
        if any(cm in inv_fuel for cm in crit_materials):
            score += 25.0
        elif inv_fuel == "Not reported":
            score += 15.0
        else:
            score += 10.0
            
        # 3. Core Data vs Secondary Modeling
        if inv.get("priority_tier") == "Core (Deep Data)":
            score += 20.0
        else:
            score += 12.0
            
        # 4. Contextual investigation-specific bonuses based on NASA mission notes
        inv_id = inv.get("id", "")
        # High O2 Artemis Habitat bonuses
        if habitat_config["oxygen_pct"] >= 28.0:
            if inv_id in ["PSI-20", "PSI-159"]: # BRE & CFI-G directly tested up to 34% - 85% O2
                score += 20.0
            elif inv_id in ["PSI-25", "PSI-26", "PSI-98"]: # Solid plastics & textiles
                score += 18.0
            else:
                score += 8.0
        # Early detection scenario
        elif target_pillar == "Detection":
            if inv_id in ["PSI-101", "PSI-102", "PSI-47", "PSI-107", "PSI-115"]:
                score += 20.0
            else:
                score += 5.0
        # Transit / Space Station
        else:
            if inv_id in ["PSI-25", "PSI-26", "PSI-68", "PSI-69", "PSI-98", "PSI-20"]:
                score += 20.0
            else:
                score += 10.0
                
        return min(100.0, round(score, 1))

    def rank(self, habitat_preset_key: str = "moon_base_artemis", safety_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        preset = HABITAT_PRESETS.get(habitat_preset_key, HABITAT_PRESETS["moon_base_artemis"])
        
        ranked_list = []
        for inv in self.catalog:
            rel_score = self.calculate_relevance(inv, preset, safety_filter)
            
            # Formulate technical justification
            justification = self._generate_justification(inv, preset, rel_score)
            
            ranked_list.append({
                "rank": 0, # filled after sort
                "id": inv["id"],
                "name": inv["name"],
                "relevance_score": rel_score,
                "safety_pillar": inv["safety_pillar"],
                "fuel_category": inv["fuel_category"],
                "priority_tier": inv["priority_tier"],
                "justification": justification,
                "source_url": inv["source_url"]
            })
            
        ranked_list.sort(key=lambda x: x["relevance_score"], reverse=True)
        for i, item in enumerate(ranked_list, 1):
            item["rank"] = i
            
        return ranked_list

    def _generate_justification(self, inv: Dict[str, Any], preset: Dict[str, Any], score: float) -> str:
        inv_id = inv["id"]
        if inv_id == "PSI-20":
            return f"Essential for {preset['name']}: ACME BRE tested porous burners emulating solid plastics in 26.5% and 34% O2 Artemis exploration atmospheres."
        elif inv_id == "PSI-159":
            return f"Critical high-oxygen data: ACME CFI-G investigated gas diffusion flames with spherical burners in elevated oxygen environments up to 85% O2."
        elif inv_id in ["PSI-25", "PSI-26"]:
            return f"Foundational solids flammability: BASS / BASS-II evaluated thick acrylic (PMMA) slabs, fabrics, and suppression under forced ventilation."
        elif inv_id in ["PSI-98", "PSI-99", "PSI-100"]:
            return f"Realistic large-scale fire safety: SAFFIRE proved vehicle-scale fabric and polymer burn dynamics (0.4m x 1m) in Cygnus cargo spacecraft."
        elif inv_id in ["PSI-101", "PSI-102"]:
            return f"Crucial for early warning: SAME / SAME-R measured particle size distributions from overheated Kapton/Teflon wires before open flames appear."
        elif inv_id in ["PSI-68", "PSI-69"]:
            return f"Atmospheric suppression limits: FLEX / FLEX-2 identified extinction diameters and cooling flame behavior under CO2 / N2 dilution."
        elif inv_id == "PSI-22":
            return "Electrostatic control: E-FIELD demonstrated ionic wind flame deflection and partial-gravity buoyancy emulation."
        elif inv_id == "PSI-47":
            return "Sensor reliability: DAFT / DAFT-2 evaluated dust interference to prevent false fire alarms in planetary habitat air filters."
        else:
            return f"Provides complementary {inv.get('safety_pillar', 'fire science')} modeling and empirical data for {preset['name']}."

def export_all_habitat_rankings():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_path = os.path.join(base_dir, "data", "processed", "habitat_investigations_ranking.json")
    
    ranker = InvestigationRanker()
    
    all_rankings = {
        "metadata": {
            "title": "FireGuard Curie-X - Space Exploration Habitat Investigation Rankings",
            "version": "1.0.0",
            "scoring_method": "Multi-Criteria Decision Analysis (Pillar + Material + Pressure/O2 + Flight Evidence)"
        },
        "habitats": {}
    }
    
    for h_key, h_data in HABITAT_PRESETS.items():
        ranked = ranker.rank(h_key)
        all_rankings["habitats"][h_key] = {
            "habitat_info": h_data,
            "top_investigations": ranked[:5],
            "full_ranking": ranked
        }
        
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_rankings, f, indent=2)
        
    print(f"Exported all habitat rankings into: {output_path}")

if __name__ == "__main__":
    export_all_habitat_rankings()
