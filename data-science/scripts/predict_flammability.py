"""
Flammability Prediction Inference Module
FireGuard AI - Backend Integration

This module provides a production-ready interface for the FastAPI backend (Elizabeth)
and CLI tools to predict microgravity flame behavior and risk levels in real time.

Usage as a Python module:
    from predict_flammability import predict_flammability
    
    result = predict_flammability(
        fuel="PMMA",
        oxygen_percentage=26.5,
        pressure_kpa=70.3,
        flow_velocity_cms=10.0
    )
    print(result)

Usage from CLI:
    python data-science/scripts/predict_flammability.py --fuel PMMA --oxygen 26.5 --flow 10.0
"""

import os
import sys
import json
import argparse
import pandas as pd
import joblib

def categorize_fuel(fuel_str: str) -> str:
    """Categorizes raw fuel descriptions into standard material families."""
    f = str(fuel_str).lower()
    if "pmma" in f or "rod" in f or "slab" in f or "film" in f or "sphere" in f:
        return "Solid Polymer (PMMA)"
    elif any(gas in f for gas in ["methane", "ch4", "ethane", "c2h6", "ethylene", "c2h4", "propane", "c3h8", "butane", "c4h10"]):
        return "Gaseous Hydrocarbon"
    elif "droplet" in f or any(liq in f for liq in ["methanol", "heptane", "ethanol", "decane", "isooctane", "propanol", "glycerol", "octane"]):
        return "Liquid Droplet Fuel"
    elif "sibal" in f or "cotton" in f:
        return "Spacecraft Fabric (Cotton-Fiberglass)"
    elif "nomex" in f:
        return "Flame-Resistant Fabric (Nomex)"
    elif any(wire in f for wire in ["kapton", "silicone", "teflon", "pyrell", "lampwick"]):
        return "Wire Insulation / Pyrolysis Material"
    elif "wax" in f or "candle" in f:
        return "Wax / Candle"
    else:
        return "Other Spacecraft Material"

class FlammabilityPredictor:
    def __init__(self, model_path: str = None):
        if model_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            model_path = os.path.join(base_dir, "models", "flammability_model.joblib")
        
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found at: {model_path}. Run train_flammability_model.py first.")
        
        self.model = joblib.load(model_path)
        self.classes = list(self.model.classes_)
    
    def predict(
        self,
        fuel: str,
        oxygen_percentage: float,
        pressure_kpa: float = 101.3,
        flow_velocity_cms: float = 0.0,
        gravity_level: str = "Microgravity"
    ) -> dict:
        """
        Runs model inference on microgravity environmental conditions.
        """
        fuel_cat = categorize_fuel(fuel)
        input_df = pd.DataFrame([{
            "oxygen_percentage": float(oxygen_percentage),
            "pressure_kpa": float(pressure_kpa),
            "flow_velocity_cms": float(flow_velocity_cms),
            "fuel_category": fuel_cat,
            "gravity_level": gravity_level
        }])
        
        prediction = self.model.predict(input_df)[0]
        probabilities = self.model.predict_proba(input_df)[0]
        prob_dict = {cls: round(float(prob), 4) for cls, prob in zip(self.classes, probabilities)}
        
        prob_sustained = prob_dict.get("sustained", 0.0)
        prob_unstable = prob_dict.get("unstable", 0.0)
        prob_extinguished = prob_dict.get("extinguished", 0.0)
        
        # Risk score calculation (0 to 100)
        risk_score = round((prob_sustained * 100.0) + (prob_unstable * 40.0), 1)
        risk_score = min(100.0, max(0.0, risk_score))
        
        if risk_score >= 75.0:
            risk_level = "CRITICAL"
            recommendation = (
                "EMERGENCY: Immediate fire hazard detected. Atmospheric conditions support sustained flame spread. "
                "Initiate automated cabin airflow isolation (zero ventilation) and prepare gaseous suppression."
            )
        elif risk_score >= 45.0:
            risk_level = "HIGH"
            recommendation = (
                "HIGH RISK: Flammability boundary exceeded under forced convective airflow. "
                "Reduce localized forced air velocity and monitor thermal imaging sensors."
            )
        elif risk_score >= 20.0:
            risk_level = "MODERATE"
            recommendation = (
                "MODERATE RISK: Unstable combustion regime. Flame may oscillate or exhibit soot radiation extinction. "
                "Maintain continuous monitoring."
            )
        else:
            risk_level = "LOW"
            recommendation = (
                "LOW RISK: Environmental conditions lie outside the flammability envelope. "
                "Natural extinction or inability to sustain combustion predicted."
            )
        
        return {
            "prediction": prediction,
            "risk_score_0_100": risk_score,
            "risk_level": risk_level,
            "probabilities": prob_dict,
            "inputs": {
                "fuel_raw": fuel,
                "fuel_category": fuel_cat,
                "oxygen_percentage": float(oxygen_percentage),
                "pressure_kpa": float(pressure_kpa),
                "flow_velocity_cms": float(flow_velocity_cms),
                "gravity_level": gravity_level
            },
            "recommendation": recommendation,
            "model_evidence": "NASA PSI Empirical Master Model (1,219 Microgravity Experiments)"
        }

# Global singleton instance for high-performance FastAPI backend reuse
_PREDICTOR_INSTANCE = None

def predict_flammability(
    fuel: str,
    oxygen_percentage: float,
    pressure_kpa: float = 101.3,
    flow_velocity_cms: float = 0.0,
    gravity_level: str = "Microgravity"
) -> dict:
    global _PREDICTOR_INSTANCE
    if _PREDICTOR_INSTANCE is None:
        _PREDICTOR_INSTANCE = FlammabilityPredictor()
    return _PREDICTOR_INSTANCE.predict(
        fuel=fuel,
        oxygen_percentage=oxygen_percentage,
        pressure_kpa=pressure_kpa,
        flow_velocity_cms=flow_velocity_cms,
        gravity_level=gravity_level
    )

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Predict microgravity flammability outcome and risk score.")
    parser.add_argument("--fuel", type=str, default="PMMA", help="Combustible material name")
    parser.add_argument("--oxygen", type=float, required=True, help="Oxygen concentration (%%)")
    parser.add_argument("--pressure", type=float, default=101.3, help="Atmospheric pressure (kPa)")
    parser.add_argument("--flow", type=float, default=0.0, help="Forced airflow velocity (cm/s)")
    parser.add_argument("--gravity", type=str, default="Microgravity", help="Gravity level ('Microgravity', '1 g')")
    
    args = parser.parse_args()
    res = predict_flammability(
        fuel=args.fuel,
        oxygen_percentage=args.oxygen,
        pressure_kpa=args.pressure,
        flow_velocity_cms=args.flow,
        gravity_level=args.gravity
    )
    print(json.dumps(res, indent=2))
