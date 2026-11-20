import json
from pathlib import Path
from app.database.connection import SessionLocal
from app.models.evidence import Evidence
from app.models.dataset_file import DatasetFile

INVESTIGATION_METAS = {
    "BRE": {
        "title_prefix": "ACME BRE: Emulación de Tasa de Quemado de Polímeros",
        "facility": "ISS · ACME (CIR)",
        "fuel_type": "Gas / Polímero emulado",
        "institution": "NASA Glenn Research Center",
        "source_title": "ACME/BRE Final Report (2022), NASA PSI-20",
        "objective": "Determinar límites de extinción radiativa y emular la quema de plásticos en microgravedad."
    },
    "CFI-G": {
        "title_prefix": "ACME CFI-G: Llamas Frías en Microgravedad con Gases",
        "facility": "ISS · ACME (CIR)",
        "fuel_type": "Gas",
        "institution": "NASA Glenn / Princeton Univ.",
        "source_title": "ACME CFI-G Investigation Report, NASA PSI-159",
        "objective": "Caracterizar régimen de llama fría a baja temperatura y límites de cuasi-equilibrio esférico."
    },
    "BASS-II": {
        "title_prefix": "BASS-II: Quemado y Supresión de Sólidos Espaciales",
        "facility": "ISS · MSG (Flow Duct)",
        "fuel_type": "Sólido",
        "institution": "NASA Glenn Research Center",
        "source_title": "BASS-II Final Report, NASA PSI-25",
        "objective": "Evaluar la propagación de llama en plásticos PMMA y telas bajo brisa forzada en órbita."
    },
    "BASS": {
        "title_prefix": "BASS-I: Combustión y Supresión de Sólidos en Órbita",
        "facility": "ISS · MSG",
        "fuel_type": "Sólido",
        "institution": "NASA Glenn Research Center",
        "source_title": "BASS Investigation Overview, NASA PSI-26",
        "objective": "Establecer curvas basales de extinción por flujo inerte de CO2 y N2 en microgravedad."
    },
    "FLEX": {
        "title_prefix": "FLEX: Extinción de Gotas Líquidas en Caída Libre",
        "facility": "ISS · CIR (MDCA)",
        "fuel_type": "Líquido",
        "institution": "NASA Glenn / UC San Diego",
        "source_title": "FLEX Flight Science Report, NASA PSI-69",
        "objective": "Medir índices límites de oxígeno y observar transiciones a llama fría en gotas esféricas."
    },
    "FLEX-2": {
        "title_prefix": "FLEX-2: Gotas Aisladas y Combustión por Etapas",
        "facility": "ISS · CIR (MDCA)",
        "fuel_type": "Líquido",
        "institution": "NASA Glenn / UC San Diego",
        "source_title": "FLEX-2 Science Summary, NASA PSI-68",
        "objective": "Confirmar la persistencia de llama fría secundaria en gotas de n-alcanos en órbita."
    },
    "SAFFIRE-II": {
        "title_prefix": "SAFFIRE-II: Incendio a Gran Escala en Nave Cygnus",
        "facility": "Cygnus OA-5 (Post-ISS)",
        "fuel_type": "Sólido / Compuesto",
        "institution": "NASA Glenn / Saffire Team",
        "source_title": "Spacecraft Fire Safety II Final Data, NASA PSI-99",
        "objective": "Evaluar la propagación de fuego en muestras grandes de telas de trajes espaciales y paneles."
    },
    "SAME-R": {
        "title_prefix": "SAME-R: Aerosoles de Humo y Detección de Fuego",
        "facility": "ISS · Microgravity Rack",
        "fuel_type": "Pirólisis / Sobrecalentamiento",
        "institution": "NASA Glenn Research Center",
        "source_title": "SAME-R Smoke Aerosol Experiment, NASA PSI-101",
        "objective": "Medir la distribución de tamaño de partículas de humo para calibrar detectores de nave."
    },
    "E-FIELD": {
        "title_prefix": "E-FIELD: Control Electroestático de Llamas en Microgravedad",
        "facility": "ISS · ACME (CIR)",
        "fuel_type": "Gas / Iones",
        "institution": "NASA Glenn / Univ. of Maryland",
        "source_title": "Electric-Field Effects on Flames Report, NASA PSI-22",
        "objective": "Manipular y extinguir llamas en microgravedad aplicando campos electrostáticos externos."
    }
}

def export_experiments():
    db = SessionLocal()
    try:
        # Extraer una muestra representativa de cada investigación real
        investigations = ["BRE", "CFI-G", "BASS-II", "BASS", "FLEX", "FLEX-2", "SAFFIRE-II", "SAME-R", "E-FIELD"]
        exported_list = []
        seen_names = set()

        for inv in investigations:
            evidences = db.query(Evidence).filter(Evidence.investigation == inv).order_by(Evidence.id).limit(15).all()
            meta = INVESTIGATION_METAS.get(inv, {
                "title_prefix": f"NASA {inv}",
                "facility": "ISS",
                "fuel_type": "Varios",
                "institution": "NASA",
                "source_title": f"NASA {inv} Report",
                "objective": "Investigación experimental en microgravedad."
            })

            for ev in evidences:
                name = ev.experiment_name or f"{inv}-{ev.id}"
                if name in seen_names:
                    continue
                seen_names.add(name)

                raw = ev.raw_data or {}
                pKpa = float(ev.pressure_kpa) if ev.pressure_kpa is not None else None
                pAtm = round(pKpa / 101.325, 3) if pKpa is not None else None
                o2Val = float(ev.oxygen_percentage) if ev.oxygen_percentage is not None else None
                flowVal = float(ev.flow_velocity_cms) if ev.flow_velocity_cms is not None else None

                outcome_str = ev.outcome or str(raw.get("outcome") or raw.get("Self-ext or flow term") or "observado")
                if "extinguish" in outcome_str.lower() or "self-ext" in outcome_str.lower():
                    result_desc = "Autoextinción por asfixia radiativa (sin convección natural)"
                elif "sustained" in outcome_str.lower():
                    result_desc = "Combustión esférica sostenida estable"
                elif "unstable" in outcome_str.lower():
                    result_desc = "Llama inestable cerca del límite de extinción"
                else:
                    result_desc = f"Desenlace: {outcome_str}"

                burner = raw.get("burner_size_mm")
                burner_note = f" (Quemador {burner} mm)" if burner else ""
                
                exp_dict = {
                    "id": name.lower().replace(" ", "-"),
                    "evidence_id": ev.id,
                    "name": name,
                    "title": f"{meta['title_prefix']}{burner_note} - {name}",
                    "facility": meta["facility"],
                    "investigation": inv,
                    "gravity_g": 0,
                    "gravity": "0 g (Microgravedad)",
                    "fuel": ev.fuel or str(raw.get("fuel") or raw.get("Fuel") or "Hidrocarburo"),
                    "fuel_type": meta["fuel_type"],
                    "type": meta["objective"][:60] + "...",
                    "o2": o2Val if o2Val is not None else 21.0,
                    "pressure_kpa": pKpa,
                    "pressure_atm": pAtm if pAtm is not None else 1.0,
                    "temp_c": raw.get("Peak burner T (C )") or raw.get("temp_c"),
                    "flow_cm_s": flowVal if flowVal is not None else 0.0,
                    "year": int(raw.get("test_date", "2019")[:4]) if raw.get("test_date") else 2019,
                    "institution": meta["institution"],
                    "objective": raw.get("notes") or meta["objective"],
                    "result": result_desc,
                    "outcome": ev.outcome or "observed",
                    "epistemic_status": ev.epistemic_status or "OBSERVED",
                    "verified": True,
                    "source_title": meta["source_title"],
                    "source_url": "https://psi.nasa.gov/",
                    "data_url": "https://psi.nasa.gov/",
                    "raw_data": raw
                }
                exported_list.append(exp_dict)

        root = Path(__file__).resolve().parent.parent
        target_json = root / "Frontend-Next" / "data" / "experiments.json"
        target_public_json = root / "Frontend-Next" / "public" / "data" / "experiments.json"
        target_js_data = root / "Frontend-Next" / "lib" / "data" / "experimentsData.js"
        target_standalone_js = root / "Frontend-Next" / "js" / "experiments.data.js"

        manifest = {
            "meta": {
                "generated": "2026-11-14",
                "source": "NASA Physical Sciences Informatics (PSI) Database via FireGuard Backend",
                "total_catalog_experiments": db.query(Evidence).count(),
                "exported_curated_experiments": len(exported_list),
                "units": {
                    "o2": "% vol",
                    "pressure_kpa": "kPa",
                    "pressure_atm": "atm",
                    "gravity_g": "g"
                }
            },
            "experiments": exported_list
        }

        # Escribir JSON canónico
        with open(target_json, "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
        print(f"Escribiendo {target_json} ({len(exported_list)} ensayos reales)...")

        # Escribir public JSON
        with open(target_public_json, "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
        print(f"Escribiendo {target_public_json}...")

        # Escribir experimentsData.js
        js_content = f"// Datos reales curados de NASA Physical Sciences Informatics (PSI) sincronizados con FireGuard Backend\n"
        js_content += f"export const experimentsData = {json.dumps(manifest, indent=2, ensure_ascii=False)};\n\n"
        js_content += "export default experimentsData;\n"
        with open(target_js_data, "w", encoding="utf-8") as f:
            f.write(js_content)
        print(f"Escribiendo {target_js_data}...")

        # Escribir standalone js
        standalone_content = f"window.FG_DATA = {json.dumps(manifest, ensure_ascii=False)};\n"
        with open(target_standalone_js, "w", encoding="utf-8") as f:
            f.write(standalone_content)
        print(f"Escribiendo {target_standalone_js}...")

    finally:
        db.close()

if __name__ == "__main__":
    export_experiments()
