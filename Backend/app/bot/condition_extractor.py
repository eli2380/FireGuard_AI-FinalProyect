import re
from typing import Optional, Any
from app.schemas.assistant import DetectedConditions, ConditionItem


KNOWN_FUELS = {
    "methane": "Methane",
    "metano": "Methane",
    "ethylene": "Ethylene",
    "etileno": "Ethylene",
    "c2h4": "Ethylene",
    "ch4": "Methane",
    "ethane": "Ethane",
    "etano": "Ethane",
    "c2h6": "Ethane",
    "heptane": "Heptane",
    "heptano": "Heptane",
    "wax": "Wax",
    "cera": "Wax",
    "parafina": "Wax",
    "pmma": "PMMA",
    "acrilico": "PMMA",
    "acrílico": "PMMA",
    "acrylic": "PMMA",
    "plexiglas": "PMMA",
    "polyethylene": "Polyethylene",
    "polietileno": "Polyethylene",
    "pe": "Polyethylene",
    "polypropylene": "Polypropylene",
    "polipropileno": "Polypropylene",
    "pp": "Polypropylene",
    "nylon": "Nylon",
    "cotton": "Cotton",
    "algodon": "Cotton",
    "algodón": "Cotton",
    "sibal": "Cotton-Fiberglass (SIBAL)",
    "propane": "Propane",
    "propano": "Propane",
    "hydrogen": "Hydrogen",
    "hidrogeno": "Hydrogen",
    "hidrógeno": "Hydrogen",
    "ethanol": "Ethanol",
    "etanol": "Ethanol",
    "silicone": "Silicone",
    "silicona": "Silicone"
}

GRAVITY_MAP = {
    "lunar": "1/6 g",
    "luna": "1/6 g",
    "moon": "1/6 g",
    "1/6": "1/6 g",
    "marte": "0.38 g",
    "mars": "0.38 g",
    "microgravedad": "Microgravity",
    "microgravity": "Microgravity",
    "iss": "Microgravity",
    "cero g": "Microgravity",
    "zero g": "Microgravity",
    "freefall": "Microgravity",
    "caida libre": "Microgravity",
    "caída libre": "Microgravity",
    "tierra": "1 g",
    "earth": "1 g",
    "1 g": "1 g"
}

SAFETY_PILLAR_MAP = {
    "prevenir": "Prevention & Flammability",
    "prevencion": "Prevention & Flammability",
    "prevención": "Prevention & Flammability",
    "inflamabilidad": "Prevention & Flammability",
    "flammability": "Prevention & Flammability",
    "prevention": "Prevention & Flammability",
    "detectar": "Detection",
    "deteccion": "Detection",
    "detección": "Detection",
    "detection": "Detection",
    "sensor": "Detection",
    "sensores": "Detection",
    "humo": "Detection",
    "smoke": "Detection",
    "apagar": "Suppression",
    "supresion": "Suppression",
    "supresión": "Suppression",
    "suppression": "Suppression",
    "extinguir": "Suppression",
    "extincion": "Suppression",
    "extinción": "Suppression",
    "extinguisher": "Suppression"
}

DISCIPLINE_PATTERNS = {
    "Docencia y Educación": [
        "docencia", "docente", "profesor", "profesora", "maestro", "maestra",
        "educador", "educadora", "enseñanza", "didactica", "didáctica", "pedagogia",
        "pedagogía", "aula", "clases"
    ],
    "Investigación Científica": [
        "investigacion", "investigación", "investigador", "investigadora",
        "posgrado", "postgrado", "phd", "doctorado", "maestria", "maestría",
        "tesis", "paper", "papers", "cientifico", "científico"
    ],
    "Ingeniería en Computación / IA": [
        "computacion", "computación", "sistemas", "informatica", "informática",
        "computer science", "software", "inteligencia artificial", "ai", "machine learning",
        "redes", "programacion", "programación", "iot"
    ],
    "Química y Cinética": [
        "quimica", "química", "chemistry", "quimico", "químico", "reaccion", "reacción",
        "cinetica", "cinética", "termodinamica", "termodinámica"
    ],
    "Ciencia de Materiales e Ingeniería": [
        "materiales", "materials", "polimeros", "polímeros", "polymers", "pmma",
        "metalurgia", "nanotecnologia", "nanotecnología"
    ],
    "Carrera Profesional / Aeroespacial": [
        "carrera", "profesional", "aeroespacial", "aerospace", "mecanica", "mecánica",
        "aeronautica", "aeronáutica", "eclss", "astronautica", "astronáutica",
        "propulsion", "propulsión", "fluidos", "cfd", "ingeniero", "ingeniera", "ingenieria", "ingeniería"
    ],
    "Física y Astrofísica": [
        "fisica", "física", "physics", "astrofisica", "astrofísica"
    ],
    "Medicina Espacial y Toxicología": [
        "medicina", "medicine", "biologia", "biología", "salud", "toxicologia", "toxicología",
        "fisiologia", "fisiología", "inhalacion", "inhalación"
    ],
    "Área Estudiantil": [
        "estudiante", "estudiantil", "colegio", "secundaria", "bachillerato", "preparatoria",
        "school", "universitario", "grado"
    ]
}


def detect_user_discipline(text: str) -> Optional[str]:
    """Identifica el área o disciplina de trabajo/estudio del usuario."""
    text_lower = text.lower()
    for area_name, keywords in DISCIPLINE_PATTERNS.items():
        for kw in keywords:
            if re.search(r"\b" + re.escape(kw) + r"\b", text_lower):
                return area_name
    return None


def extract_user_intents(question: str) -> dict[str, bool]:
    """Extrae las intenciones interactivas del usuario."""
    q_lower = question.lower()
    return {
        "is_chart_request": bool(re.search(r"\b(grafica|gráfica|grafico|gráfico|chart|plot|diagrama|visualiza|curva)\b", q_lower)),
        "is_career_link": bool(re.search(r"\b(aplicar|aplicacion|aplicación|carrera|estudio|estudiando|area|área|idea|ideas|investigacion|investigación|investigaciones)\b", q_lower)),
        "is_comparison": bool(re.search(r"\b(compara|comparar|comparacion|comparación|diferencia|diferencias|versus|vs|frente a)\b", q_lower)),
        "is_weakness_query": bool(re.search(r"\b(debilidad|debilidades|limitacion|limitaciones|fortalecer|mejorar|carencia|fallas)\b", q_lower)),
        "is_finalize_request": bool(re.search(r"\b(finalizar|terminar|cerrar|acabar|adios|adiós|bye)\s*(?:el\s*)?(?:chat|sesion|sesión)?\b", q_lower)),
        "is_report_affirmation": bool(re.search(r"\b(si|sí|claro|por favor|genera|generar|descargar|quiero|confirmo|crea el pdf|dame el pdf)\b", q_lower)) and bool(re.search(r"\b(reporte|informe|pdf|documento)\b", q_lower))
    }


def extract_conditions_from_text(
    question: str,
    overrides: Optional[dict[str, Any]] = None
) -> DetectedConditions:
    """
    Analiza la consulta en lenguaje natural, tolerando expresiones coloquiales,
    preguntas vagas y términos cualitativos (ej: "oxigeno d bajo porcentaje al igual que el flujo").
    Extrae variables de combustión distinguiendo explícitas de inferidas.
    """
    text_lower = question.lower()
    # Normalizar contracciones coloquiales comunes ("d bajo" -> "de bajo")
    normalized_text = re.sub(r"\bd\s+", "de ", text_lower)
    items: list[ConditionItem] = []

    detected_fuel: Optional[str] = None
    detected_o2: Optional[float] = None
    detected_o2_level: Optional[str] = None
    detected_gravity: Optional[str] = None
    detected_flow: Optional[str] = None
    detected_flow_level: Optional[str] = None
    detected_pressure: Optional[float] = None
    detected_pillar: Optional[str] = None

    # 1. Detección de Combustible / Material
    for pattern, normalized_fuel in KNOWN_FUELS.items():
        if re.search(r"\b" + re.escape(pattern) + r"\b", normalized_text):
            detected_fuel = normalized_fuel
            items.append(ConditionItem(variable="fuel", value=normalized_fuel, source="user"))
            break

    # 2. Detección de Concentración de Oxígeno (% O2) - Numérico o Cualitativo
    o2_match = re.search(r"(\d+(?:\.\d+)?)\s*(?:%|por ciento)\s*(?:de\s*)?(?:o2|ox[ií]geno|oxygen)?", normalized_text)
    if not o2_match:
        o2_match = re.search(r"(?:o2|ox[ií]geno|oxygen)\s*(?:al|de|:)?\s*(\d+(?:\.\d+)?)\s*%?", normalized_text)

    if o2_match:
        try:
            val = float(o2_match.group(1))
            if 0.0 <= val <= 100.0:
                detected_o2 = val
                detected_o2_level = "numeric"
                items.append(ConditionItem(variable="oxygen_percentage", value=val, source="user"))
        except (ValueError, TypeError):
            pass
    else:
        # Detección cualitativa / vaga de oxígeno
        if re.search(r"(?:ox[ií]geno|o2).*?\b(bajo|poco|m[ií]nimo|reducido|escaso|menor|hipoxico|hipóxico)\b", normalized_text) or \
           re.search(r"\b(bajo|poco|m[ií]nimo|reducido|escaso)\b.*?(?:ox[ií]geno|o2|porcentaje)", normalized_text):
            detected_o2_level = "low"
            detected_o2 = 18.0
            items.append(ConditionItem(variable="oxygen_level", value="Bajo / Reducido (<= 21%)", source="inferred"))

        elif re.search(r"(?:ox[ií]geno|o2).*?\b(alto|elevado|enriquecido|m[aá]ximo|mayor)\b", normalized_text) or \
             re.search(r"\b(alto|elevado|enriquecido|m[aá]ximo)\b.*?(?:ox[ií]geno|o2)", normalized_text):
            detected_o2_level = "high"
            detected_o2 = 30.0
            items.append(ConditionItem(variable="oxygen_level", value="Alto / Enriquecido (>= 30%)", source="inferred"))

        elif re.search(r"(?:ox[ií]geno|o2).*?\b(normal|ambiente|est[aá]ndar|aire)\b", normalized_text):
            detected_o2_level = "normal"
            detected_o2 = 21.0
            items.append(ConditionItem(variable="oxygen_level", value="Normal / Ambiental (~21%)", source="inferred"))

    # 3. Detección de Gravedad
    for pattern, norm_grav in GRAVITY_MAP.items():
        if re.search(r"\b" + re.escape(pattern) + r"\b", normalized_text):
            detected_gravity = norm_grav
            source = "inferred" if pattern in ("lunar", "luna", "moon", "marte", "mars", "iss") else "user"
            items.append(ConditionItem(variable="gravity_level", value=norm_grav, source=source))
            break

    # 4. Detección de Flujo de Aire (Airflow)
    if re.search(r"\b(al igual que|igual que|as[ií] como|tambi[eé]n)\s+(?:el\s+)?flujo\b", normalized_text):
        if detected_o2_level == "low":
            detected_flow = "Low (< 5 cm/s)"
            detected_flow_level = "low"
            items.append(ConditionItem(variable="flow_velocity", value="Bajo (coherente con bajo O2)", source="inferred"))
        elif detected_o2_level == "high":
            detected_flow = "High (> 15 cm/s)"
            detected_flow_level = "high"
            items.append(ConditionItem(variable="flow_velocity", value="Alto", source="inferred"))

    if not detected_flow:
        if re.search(r"\b(sin flujo|no flow|quiescent|quieto|estancado|cero flujo)\b", normalized_text):
            detected_flow = "0 cm/s (Quiescent)"
            detected_flow_level = "zero"
            items.append(ConditionItem(variable="flow_velocity", value=detected_flow, source="user"))
        elif re.search(r"\b(flujo bajo|low flow|flujo lento|poco flujo|flujo de bajo|bajo flujo|flujo d bajo)\b", normalized_text) or \
             re.search(r"\bflujo\b.*?\b(bajo|lento|poco|escaso|m[ií]nimo)\b", normalized_text):
            detected_flow = "Low (< 5 cm/s)"
            detected_flow_level = "low"
            items.append(ConditionItem(variable="flow_velocity", value=detected_flow, source="user"))
        elif re.search(r"\b(flujo alto|high flow|ventilaci[oó]n forzada|mucho flujo|fuerte flujo)\b", normalized_text):
            detected_flow = "High (> 15 cm/s)"
            detected_flow_level = "high"
            items.append(ConditionItem(variable="flow_velocity", value=detected_flow, source="user"))
        else:
            flow_num = re.search(r"(\d+(?:\.\d+)?)\s*(?:cm/s|cms|cm\/s)", normalized_text)
            if flow_num:
                detected_flow = f"{flow_num.group(1)} cm/s"
                items.append(ConditionItem(variable="flow_velocity", value=detected_flow, source="user"))

    # 5. Detección de Presión (kPa / atm / psia)
    pres_kpa_match = re.search(r"(\d+(?:\.\d+)?)\s*(?:kpa|kilopascales)", normalized_text)
    if pres_kpa_match:
        detected_pressure = float(pres_kpa_match.group(1))
        items.append(ConditionItem(variable="pressure_kpa", value=detected_pressure, source="user"))
    else:
        pres_atm_match = re.search(r"(\d+(?:\.\d+)?)\s*(?:atm|atmosferas|atmósferas)", normalized_text)
        if pres_atm_match:
            detected_pressure = round(float(pres_atm_match.group(1)) * 101.325, 2)
            items.append(ConditionItem(variable="pressure_kpa", value=detected_pressure, source="inferred"))
        else:
            pres_psi_match = re.search(r"(\d+(?:\.\d+)?)\s*(?:psi|psia)", normalized_text)
            if pres_psi_match:
                detected_pressure = round(float(pres_psi_match.group(1)) * 6.89476, 2)
                items.append(ConditionItem(variable="pressure_kpa", value=detected_pressure, source="inferred"))

    # 6. Detección de Pilar de Seguridad
    for term, pillar in SAFETY_PILLAR_MAP.items():
        if re.search(r"\b" + re.escape(term) + r"\b", normalized_text):
            detected_pillar = pillar
            items.append(ConditionItem(variable="safety_pillar", value=pillar, source="user"))
            break

    # 7. Aplicar Overrides del usuario si existen
    if overrides:
        if "fuel" in overrides and overrides["fuel"]:
            detected_fuel = str(overrides["fuel"])
            items = [i for i in items if i.variable != "fuel"]
            items.append(ConditionItem(variable="fuel", value=detected_fuel, source="user"))
        if "oxygen_percentage" in overrides and overrides["oxygen_percentage"] is not None:
            detected_o2 = float(overrides["oxygen_percentage"])
            detected_o2_level = "numeric"
            items = [i for i in items if i.variable not in ("oxygen_percentage", "oxygen_level")]
            items.append(ConditionItem(variable="oxygen_percentage", value=detected_o2, source="user"))
        if "gravity_level" in overrides and overrides["gravity_level"]:
            detected_gravity = str(overrides["gravity_level"])
            items = [i for i in items if i.variable != "gravity_level"]
            items.append(ConditionItem(variable="gravity_level", value=detected_gravity, source="user"))
        if "flow_velocity" in overrides and overrides["flow_velocity"]:
            detected_flow = str(overrides["flow_velocity"])
            items = [i for i in items if i.variable != "flow_velocity"]
            items.append(ConditionItem(variable="flow_velocity", value=detected_flow, source="user"))
        if "pressure_kpa" in overrides and overrides["pressure_kpa"] is not None:
            detected_pressure = float(overrides["pressure_kpa"])
            items = [i for i in items if i.variable != "pressure_kpa"]
            items.append(ConditionItem(variable="pressure_kpa", value=detected_pressure, source="user"))
        if "safety_pillar" in overrides and overrides["safety_pillar"]:
            detected_pillar = str(overrides["safety_pillar"])
            items = [i for i in items if i.variable != "safety_pillar"]
            items.append(ConditionItem(variable="safety_pillar", value=detected_pillar, source="user"))

    return DetectedConditions(
        fuel=detected_fuel,
        oxygen_percentage=detected_o2,
        oxygen_level=detected_o2_level,
        pressure_kpa=detected_pressure,
        flow_velocity=detected_flow,
        flow_level=detected_flow_level,
        gravity_level=detected_gravity,
        safety_pillar=detected_pillar,
        items=items
    )
