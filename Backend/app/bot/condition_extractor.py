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
    "plastico": "PMMA",
    "plástico": "PMMA",
    "plastic": "PMMA",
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
    "tela": "Cotton",
    "ropa": "Cotton",
    "traje": "Cotton",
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
    "fuera de la tierra": "Microgravity",
    "fuera del planeta": "Microgravity",
    "fuera de tierra": "Microgravity",
    "lejos de la tierra": "Microgravity",
    "no en la tierra": "Microgravity",
    "espacio exterior": "Microgravity",
    "microgravedad": "Microgravity",
    "microgravity": "Microgravity",
    "iss": "Microgravity",
    "espacio": "Microgravity",
    "en el espacio": "Microgravity",
    "orbita": "Microgravity",
    "órbita": "Microgravity",
    "estacion espacial": "Microgravity",
    "estación espacial": "Microgravity",
    "flotando": "Microgravity",
    "sin gravedad": "Microgravity",
    "alla arriba": "Microgravity",
    "allá arriba": "Microgravity",
    "cero g": "Microgravity",
    "zero g": "Microgravity",
    "freefall": "Microgravity",
    "caida libre": "Microgravity",
    "caída libre": "Microgravity",
    "tierra": "1 g",
    "en tierra": "1 g",
    "earth": "1 g",
    "1 g": "1 g"
}

# Mapeo oficial de proyectos e identificadores NASA Physical Science Informatics (PSI)
NASA_PSI_PROJECTS = {
    "159": ("CFI-G", "PSI-159", "ACME Cool Flames Investigation with Gases (CFI-G)"),
    "psi-159": ("CFI-G", "PSI-159", "ACME Cool Flames Investigation with Gases (CFI-G)"),
    "psi 159": ("CFI-G", "PSI-159", "ACME Cool Flames Investigation with Gases (CFI-G)"),
    "cfi-g": ("CFI-G", "PSI-159", "ACME Cool Flames Investigation with Gases (CFI-G)"),
    "cfig": ("CFI-G", "PSI-159", "ACME Cool Flames Investigation with Gases (CFI-G)"),
    "cool flames": ("CFI-G", "PSI-159", "ACME Cool Flames Investigation with Gases (CFI-G)"),
    "cool flame": ("CFI-G", "PSI-159", "ACME Cool Flames Investigation with Gases (CFI-G)"),
    "llamas frias": ("CFI-G", "PSI-159", "ACME Cool Flames Investigation with Gases (CFI-G)"),
    "llamas frías": ("CFI-G", "PSI-159", "ACME Cool Flames Investigation with Gases (CFI-G)"),

    "20": ("BRE", "PSI-20", "ACME Burning Rate Emulator (BRE)"),
    "psi-20": ("BRE", "PSI-20", "ACME Burning Rate Emulator (BRE)"),
    "psi 20": ("BRE", "PSI-20", "ACME Burning Rate Emulator (BRE)"),
    "bre": ("BRE", "PSI-20", "ACME Burning Rate Emulator (BRE)"),
    "burning rate emulator": ("BRE", "PSI-20", "ACME Burning Rate Emulator (BRE)"),

    "22": ("E-FIELD", "PSI-22", "Electric-Field Effects on Flames (E-FIELD)"),
    "psi-22": ("E-FIELD", "PSI-22", "Electric-Field Effects on Flames (E-FIELD)"),
    "psi 22": ("E-FIELD", "PSI-22", "Electric-Field Effects on Flames (E-FIELD)"),
    "e-field": ("E-FIELD", "PSI-22", "Electric-Field Effects on Flames (E-FIELD)"),
    "efield": ("E-FIELD", "PSI-22", "Electric-Field Effects on Flames (E-FIELD)"),

    "25": ("BASS-II", "PSI-25", "Burning and Suppression of Solids - II (BASS-II)"),
    "psi-25": ("BASS-II", "PSI-25", "Burning and Suppression of Solids - II (BASS-II)"),
    "psi 25": ("BASS-II", "PSI-25", "Burning and Suppression of Solids - II (BASS-II)"),
    "bass-ii": ("BASS-II", "PSI-25", "Burning and Suppression of Solids - II (BASS-II)"),
    "bass ii": ("BASS-II", "PSI-25", "Burning and Suppression of Solids - II (BASS-II)"),
    "bass-2": ("BASS-II", "PSI-25", "Burning and Suppression of Solids - II (BASS-II)"),
    "bass 2": ("BASS-II", "PSI-25", "Burning and Suppression of Solids - II (BASS-II)"),

    "26": ("BASS", "PSI-26", "Burning and Suppression of Solids (BASS-I)"),
    "psi-26": ("BASS", "PSI-26", "Burning and Suppression of Solids (BASS-I)"),
    "psi 26": ("BASS", "PSI-26", "Burning and Suppression of Solids (BASS-I)"),
    "bass": ("BASS", "PSI-26", "Burning and Suppression of Solids (BASS-I)"),
    "bass-i": ("BASS", "PSI-26", "Burning and Suppression of Solids (BASS-I)"),
    "bass 1": ("BASS", "PSI-26", "Burning and Suppression of Solids (BASS-I)"),

    "68": ("FLEX-2", "PSI-68", "Flame Extinguishment Experiment - 2 (FLEX-2)"),
    "psi-68": ("FLEX-2", "PSI-68", "Flame Extinguishment Experiment - 2 (FLEX-2)"),
    "psi 68": ("FLEX-2", "PSI-68", "Flame Extinguishment Experiment - 2 (FLEX-2)"),
    "flex-2": ("FLEX-2", "PSI-68", "Flame Extinguishment Experiment - 2 (FLEX-2)"),
    "flex 2": ("FLEX-2", "PSI-68", "Flame Extinguishment Experiment - 2 (FLEX-2)"),

    "69": ("FLEX", "PSI-69", "Flame Extinguishment Experiment (FLEX-I)"),
    "psi-69": ("FLEX", "PSI-69", "Flame Extinguishment Experiment (FLEX-I)"),
    "psi 69": ("FLEX", "PSI-69", "Flame Extinguishment Experiment (FLEX-I)"),
    "flex": ("FLEX", "PSI-69", "Flame Extinguishment Experiment (FLEX-I)"),

    "98": ("SAFFIRE-I", "PSI-98", "Spacecraft Fire Safety Experiment-I (SAFFIRE-I)"),
    "psi-98": ("SAFFIRE-I", "PSI-98", "Spacecraft Fire Safety Experiment-I (SAFFIRE-I)"),
    "psi 98": ("SAFFIRE-I", "PSI-98", "Spacecraft Fire Safety Experiment-I (SAFFIRE-I)"),
    "saffire-i": ("SAFFIRE-I", "PSI-98", "Spacecraft Fire Safety Experiment-I (SAFFIRE-I)"),
    "saffire i": ("SAFFIRE-I", "PSI-98", "Spacecraft Fire Safety Experiment-I (SAFFIRE-I)"),
    "saffire-1": ("SAFFIRE-I", "PSI-98", "Spacecraft Fire Safety Experiment-I (SAFFIRE-I)"),
    "saffire 1": ("SAFFIRE-I", "PSI-98", "Spacecraft Fire Safety Experiment-I (SAFFIRE-I)"),
    "saffire1": ("SAFFIRE-I", "PSI-98", "Spacecraft Fire Safety Experiment-I (SAFFIRE-I)"),

    "99": ("SAFFIRE-II", "PSI-99", "Spacecraft Fire Safety - II (SAFFIRE-II)"),
    "psi-99": ("SAFFIRE-II", "PSI-99", "Spacecraft Fire Safety - II (SAFFIRE-II)"),
    "psi 99": ("SAFFIRE-II", "PSI-99", "Spacecraft Fire Safety - II (SAFFIRE-II)"),
    "saffire-ii": ("SAFFIRE-II", "PSI-99", "Spacecraft Fire Safety - II (SAFFIRE-II)"),
    "saffire ii": ("SAFFIRE-II", "PSI-99", "Spacecraft Fire Safety - II (SAFFIRE-II)"),
    "saffire-2": ("SAFFIRE-II", "PSI-99", "Spacecraft Fire Safety - II (SAFFIRE-II)"),
    "saffire 2": ("SAFFIRE-II", "PSI-99", "Spacecraft Fire Safety - II (SAFFIRE-II)"),
    "saffire2": ("SAFFIRE-II", "PSI-99", "Spacecraft Fire Safety - II (SAFFIRE-II)"),

    "100": ("SAFFIRE-III", "PSI-100", "Spacecraft Fire Safety Experiment-III (SAFFIRE-III)"),
    "psi-100": ("SAFFIRE-III", "PSI-100", "Spacecraft Fire Safety Experiment-III (SAFFIRE-III)"),
    "psi 100": ("SAFFIRE-III", "PSI-100", "Spacecraft Fire Safety Experiment-III (SAFFIRE-III)"),
    "saffire-iii": ("SAFFIRE-III", "PSI-100", "Spacecraft Fire Safety Experiment-III (SAFFIRE-III)"),
    "saffire iii": ("SAFFIRE-III", "PSI-100", "Spacecraft Fire Safety Experiment-III (SAFFIRE-III)"),
    "saffire-3": ("SAFFIRE-III", "PSI-100", "Spacecraft Fire Safety Experiment-III (SAFFIRE-III)"),
    "saffire 3": ("SAFFIRE-III", "PSI-100", "Spacecraft Fire Safety Experiment-III (SAFFIRE-III)"),
    "saffire3": ("SAFFIRE-III", "PSI-100", "Spacecraft Fire Safety Experiment-III (SAFFIRE-III)"),
    "saffire": ("SAFFIRE-I", "PSI-98", "Spacecraft Fire Safety (SAFFIRE)"),

    "101": ("SAME-R", "PSI-101", "Smoke Aerosol Measurement Experiment - Reflight (SAME-R)"),
    "psi-101": ("SAME-R", "PSI-101", "Smoke Aerosol Measurement Experiment - Reflight (SAME-R)"),
    "psi 101": ("SAME-R", "PSI-101", "Smoke Aerosol Measurement Experiment - Reflight (SAME-R)"),
    "same-r": ("SAME-R", "PSI-101", "Smoke Aerosol Measurement Experiment - Reflight (SAME-R)"),
    "samer": ("SAME-R", "PSI-101", "Smoke Aerosol Measurement Experiment - Reflight (SAME-R)"),

    "102": ("SAME", "PSI-102", "Smoke Aerosol Measurement Experiment (SAME)"),
    "psi-102": ("SAME", "PSI-102", "Smoke Aerosol Measurement Experiment (SAME)"),
    "psi 102": ("SAME", "PSI-102", "Smoke Aerosol Measurement Experiment (SAME)"),
    "same": ("SAME", "PSI-102", "Smoke Aerosol Measurement Experiment (SAME)"),

    "39": ("CFI", "PSI-39", "Cool Flames Investigation (CFI)"),
    "psi-39": ("CFI", "PSI-39", "Cool Flames Investigation (CFI)"),
    "psi 39": ("CFI", "PSI-39", "Cool Flames Investigation (CFI)"),
    "cfi": ("CFI", "PSI-39", "Cool Flames Investigation (CFI)"),

    "117": ("CFD-CF", "PSI-117", "Effect of External Thermo-Convective Perturbation on Cool Flame Dynamics"),
    "psi-117": ("CFD-CF", "PSI-117", "Effect of External Thermo-Convective Perturbation on Cool Flame Dynamics"),
    "psi 117": ("CFD-CF", "PSI-117", "Effect of External Thermo-Convective Perturbation on Cool Flame Dynamics"),

    "106": ("SLICE", "PSI-106", "Structure and Liftoff In Combustion Experiment (SLICE)"),
    "psi-106": ("SLICE", "PSI-106", "Structure and Liftoff In Combustion Experiment (SLICE)"),
    "psi 106": ("SLICE", "PSI-106", "Structure and Liftoff In Combustion Experiment (SLICE)"),
    "slice": ("SLICE", "PSI-106", "Structure and Liftoff In Combustion Experiment (SLICE)"),

    "23": ("s-Flame", "PSI-23", "ACME Structure and Response of Spherical Diffusion Flames (s-Flame)"),
    "psi-23": ("s-Flame", "PSI-23", "ACME Structure and Response of Spherical Diffusion Flames (s-Flame)"),
    "psi 23": ("s-Flame", "PSI-23", "ACME Structure and Response of Spherical Diffusion Flames (s-Flame)"),
    "s-flame": ("s-Flame", "PSI-23", "ACME Structure and Response of Spherical Diffusion Flames (s-Flame)"),
    "sflame": ("s-Flame", "PSI-23", "ACME Structure and Response of Spherical Diffusion Flames (s-Flame)"),

    "10": ("Flame Design", "PSI-10", "ACME Flame Design"),
    "psi-10": ("Flame Design", "PSI-10", "ACME Flame Design"),
    "psi 10": ("Flame Design", "PSI-10", "ACME Flame Design"),
    "flame design": ("Flame Design", "PSI-10", "ACME Flame Design"),

    "21": ("CLD Flame", "PSI-21", "ACME Coflow Laminar Diffusion Flame (CLD Flame)"),
    "psi-21": ("CLD Flame", "PSI-21", "ACME Coflow Laminar Diffusion Flame (CLD Flame)"),
    "psi 21": ("CLD Flame", "PSI-21", "ACME Coflow Laminar Diffusion Flame (CLD Flame)"),
    "cld flame": ("CLD Flame", "PSI-21", "ACME Coflow Laminar Diffusion Flame (CLD Flame)"),
    "cld": ("CLD Flame", "PSI-21", "ACME Coflow Laminar Diffusion Flame (CLD Flame)"),

    "62": ("BASS-FGM", "PSI-62", "Concurrent Flame Spread Modeling using FGM with BASS"),
    "psi-62": ("BASS-FGM", "PSI-62", "Concurrent Flame Spread Modeling using FGM with BASS"),
    "psi 62": ("BASS-FGM", "PSI-62", "Concurrent Flame Spread Modeling using FGM with BASS"),

    "60": ("SPICE-Analysis", "PSI-60", "Computational and Experimental Analysis of SPICE Data Sets"),
    "psi-60": ("SPICE-Analysis", "PSI-60", "Computational and Experimental Analysis of SPICE Data Sets"),
    "psi 60": ("SPICE-Analysis", "PSI-60", "Computational and Experimental Analysis of SPICE Data Sets"),

    "107": ("SPICE", "PSI-107", "Smoke Point In Co-flow Experiment (SPICE)"),
    "psi-107": ("SPICE", "PSI-107", "Smoke Point In Co-flow Experiment (SPICE)"),
    "psi 107": ("SPICE", "PSI-107", "Smoke Point In Co-flow Experiment (SPICE)"),
    "spice": ("SPICE", "PSI-107", "Smoke Point In Co-flow Experiment (SPICE)"),

    "142": ("FLEX-Extinction", "PSI-142", "Quantitative Studies of Cool Flame Transitions at Radiation / Stretch Extinction"),
    "psi-142": ("FLEX-Extinction", "PSI-142", "Quantitative Studies of Cool Flame Transitions at Radiation / Stretch Extinction"),
    "psi 142": ("FLEX-Extinction", "PSI-142", "Quantitative Studies of Cool Flame Transitions at Radiation / Stretch Extinction"),

    "47": ("DAFT", "PSI-47", "Dust and Aerosol Measurement Feasibility Test (DAFT / DAFT-2)"),
    "psi-47": ("DAFT", "PSI-47", "Dust and Aerosol Measurement Feasibility Test (DAFT / DAFT-2)"),
    "psi 47": ("DAFT", "PSI-47", "Dust and Aerosol Measurement Feasibility Test (DAFT / DAFT-2)"),
    "daft": ("DAFT", "PSI-47", "Dust and Aerosol Measurement Feasibility Test (DAFT / DAFT-2)"),
    "daft-2": ("DAFT", "PSI-47", "Dust and Aerosol Measurement Feasibility Test (DAFT / DAFT-2)"),
    "daft 2": ("DAFT", "PSI-47", "Dust and Aerosol Measurement Feasibility Test (DAFT / DAFT-2)"),

    "115": ("SAME-Sim", "PSI-115", "Simulation of Smoke Generation in Micro-Gravity using SAME Data"),
    "psi-115": ("SAME-Sim", "PSI-115", "Simulation of Smoke Generation in Micro-Gravity using SAME Data"),
    "psi 115": ("SAME-Sim", "PSI-115", "Simulation of Smoke Generation in Micro-Gravity using SAME Data")
}

SPANISH_SPOKEN_NUMBERS = {
    "ciento cincuenta y nueve": "159",
    "ciento cincuenta y ocho": "158",
    "ciento cuarenta y dos": "142",
    "ciento diecisiete": "117",
    "ciento quince": "115",
    "ciento siete": "107",
    "ciento seis": "106",
    "ciento dos": "102",
    "ciento uno": "101",
    "ciento": "100",
    "cien": "100",
    "noventa y nueve": "99",
    "noventa y ocho": "98",
    "sesenta y nueve": "69",
    "sesenta y ocho": "68",
    "sesenta y dos": "62",
    "sesenta": "60",
    "cuarenta y siete": "47",
    "treinta y nueve": "39",
    "veintiséis": "26",
    "veintiseis": "26",
    "veinticinco": "25",
    "veinticuatro": "24",
    "veintitrés": "23",
    "veintitres": "23",
    "veintidós": "22",
    "veintidos": "22",
    "veintiuno": "21",
    "veinte": "20",
    "diez": "10",
    "nueve": "9",
    "ocho": "8",
    "siete": "7",
    "seis": "6",
    "cinco": "5",
    "cuatro": "4",
    "tres": "3",
    "dos": "2",
    "uno": "1"
}


def normalize_speech_query(text: str) -> str:
    """
    Normaliza errores comunes de transcripción fonética del reconocimiento de voz (STT) en español
    para términos de la NASA y números hablados (ej. 'psy', 'p si', 'p s i', 'ciento cincuenta y nueve').
    """
    if not text:
        return ""
    t = text.lower()

    # 1. Normalizar variaciones fonéticas de 'PSI' producidas por navegadores
    # 'psy 159', 'ps y 159', 'p si 159', 'p s i 159', 'pci 159', 'p.s.i.', 'pesey', 'pesei'
    t = re.sub(r"\b(p\.s\.i\.|psy|ps\s*y|p\s*si|p\s*s\s*i|pci|pesei|pesey)\b", "psi", t)

    # 2. Reemplazar números hablados en español por dígitos
    for spoken, digit in SPANISH_SPOKEN_NUMBERS.items():
        t = re.sub(r"\b" + re.escape(spoken) + r"\b", digit, t)

    # 3. Normalizar proyectos comunes de la NASA pronunciados en español
    t = re.sub(r"\b(cf\s*y\s*g|c\s*fi\s*g|cfig|sefeigi|sefi\s*g)\b", "cfi-g", t)
    t = re.sub(r"\b(bass\s*dos|bass\s*2|bas\s*2|vas\s*2)\b", "bass-ii", t)
    t = re.sub(r"\b(flex\s*dos|flex\s*2|flec\s*2)\b", "flex-2", t)
    t = re.sub(r"\b(safir|safire|safire\s*dos|safire\s*2)\b", "saffire-ii", t)
    t = re.sub(r"\b(same\s*r|samer|seim\s*r)\b", "same-r", t)

    # 4. Normalizar errores de transcripción fonética en comandos del usuario
    t = re.sub(r"\bvoy\s+a\s+explicarme\b", "puedes explicarme", t)
    t = re.sub(r"\b(que\s+marca|marca|pilar\s+de|pilar|de\s+los\s+\d+\s+que\s+marca|sobre|en)\s+su\s+presi[oó]n\b", r"\1 supresión", t)
    t = re.sub(r"\b(\d+)\s+de\s+(?:los\s+)?(\d+)\s+(?:que\s+marca\s+)?su\s+presi[oó]n\b", r"\1 de los \2 que marca supresión", t)
    t = re.sub(r"\bsu\s+presi[oó]n\s+(?:y\s+extinci[oó]n|en\s+microgravedad|espacial|de\s+fuego|de\s+incendio)\b", "supresión", t)
    if any(k in t for k in ["pilar", "marca", "investiga", "experimento", "ensayo", "seguridad", "marcad"]) or re.search(r"\b\d+\s+de\s+(?:los\s+)?\d+\b", t):
        t = re.sub(r"\bsu\s+presi[oó]n\b", "supresión", t)

    # Normalizar "3 días" / "días" cuando se refiere fonéticamente a "de ellas" / "de ellos"
    t = re.sub(r"\b(\d+|tres|dos|cuatro|cinco|seis)\s+d[ií]as\b", r"\1 de ellas", t)
    t = re.sub(r"\bmu[eé]strame\s+(\d+|tres|dos|cuatro|cinco|seis)?\s*d[ií]as\b", r"muéstrame \1 de ellas", t)
    t = re.sub(r"\bexpl[ií]came\s+(\d+|tres|dos|cuatro|cinco|seis)?\s*d[ií]as\b", r"explícame \1 de ellas", t)

    # Normalizar "ds" / "d s" (typo o error de transcripción de "de los" o "de estos")
    t = re.sub(r"\b(\d+|tres|dos|cuatro|cinco|seis)\s+d\s*s\s+(?:experimento\w*|ensayo\w*|prueba\w*)\b", r"\1 de los experimentos", t, flags=re.I)
    t = re.sub(r"\bd\s*s\s+(?:experimento\w*|ensayo\w*|prueba\w*)\b", "de los experimentos", t, flags=re.I)
    t = re.sub(r"\b(\d+|tres|dos|cuatro|cinco|seis)\s+d\s*s\b", r"\1 de los", t, flags=re.I)

    return t

SAFETY_PILLAR_MAP = {
    "prevenir": "Prevention & Flammability",
    "prevencion": "Prevention & Flammability",
    "prevención": "Prevention & Flammability",
    "inflamabilidad": "Prevention & Flammability",
    "flammability": "Prevention & Flammability",
    "prevention": "Prevention & Flammability",
    "candela": "Prevention & Flammability",
    "chispa": "Prevention & Flammability",
    "arder": "Prevention & Flammability",
    "prender": "Prevention & Flammability",
    "prende": "Prevention & Flammability",
    "fuego": "Prevention & Flammability",
    "flama": "Prevention & Flammability",
    "llama": "Prevention & Flammability",
    "incendio": "Prevention & Flammability",
    "detectar": "Detection",
    "deteccion": "Detection",
    "detección": "Detection",
    "detection": "Detection",
    "sensor": "Detection",
    "sensores": "Detection",
    "humo": "Detection",
    "smoke": "Detection",
    "olor": "Detection",
    "oler": "Detection",
    "apagar": "Suppression",
    "supresion": "Suppression",
    "supresión": "Suppression",
    "suppression": "Suppression",
    "extinguir": "Suppression",
    "extincion": "Suppression",
    "extinción": "Suppression",
    "extinguisher": "Suppression",
    "extintor": "Suppression",
    "sofocar": "Suppression"
}

DISCIPLINE_PATTERNS = {
    "Química y Cinética": [
        "quimica", "química", "chemistry", "quimico", "química", "químicos", "quimicos",
        "reaccion", "reacción", "cinetica", "cinética", "termodinamica", "termodinámica"
    ],
    "Ingeniería en Computación / IA": [
        "computacion", "computación", "sistemas", "informatica", "informática",
        "computer science", "software", "inteligencia artificial", "ai", "machine learning",
        "redes", "programacion", "programación", "iot"
    ],
    "Ciencia de Materiales e Ingeniería": [
        "materiales", "materials", "polimeros", "polímeros", "polymers", "pmma",
        "metalurgia", "nanotecnologia", "nanotecnología"
    ],
    "Física y Astrofísica": [
        "fisica", "física", "physics", "astrofisica", "astrofísica"
    ],
    "Medicina Espacial y Toxicología": [
        "medicina", "medicine", "biologia", "biología", "salud", "toxicologia", "toxicología",
        "fisiologia", "fisiología", "inhalacion", "inhalación"
    ],
    "Docencia y Educación": [
        "docencia", "docente", "profesor", "profesora", "maestro", "maestra",
        "educador", "educadora", "enseñanza", "didactica", "didáctica", "pedagogia",
        "pedagogía", "aula", "clases"
    ],
    "Carrera Profesional / Aeroespacial": [
        "carrera", "profesional", "aeroespacial", "aerospace", "mecanica", "mecánica",
        "aeronautica", "aeronáutica", "eclss", "astronautica", "astronáutica",
        "propulsion", "propulsión", "fluidos", "cfd", "ingeniero", "ingeniera", "ingenieria", "ingeniería"
    ],
    "Investigación Científica": [
        "investigador", "investigadora", "posgrado", "postgrado", "phd", "doctorado",
        "maestria", "maestría", "tesis", "paper", "papers", "cientifico", "científico"
    ],
    "Área Estudiantil": [
        "estudiante", "estudiantil", "colegio", "secundaria", "bachillerato", "preparatoria",
        "school", "universitario", "grado"
    ]
}


def detect_user_discipline(text: str) -> Optional[str]:
    """Identifica el área o disciplina de trabajo/estudio del usuario SOLO si se declara explícitamente."""
    if not text:
        return None
    text_lower = text.lower().strip()

    # Si es una consulta científica, sobre investigaciones o términos como 'seguridad aeroespacial', NO es autodeclaración
    text_for_discipline = re.sub(
        r"\b(?:para\s+la\s+|sobre\s+la\s+|en\s+la\s+|de\s+la\s+)?(?:seguridad|misi[oó]n(?:es)?|sector|industria|ciencia|f[ií]sica|qu[ií]mica)\s+aeroespacial(?:es)?\b",
        "",
        text_lower
    )

    # 1. Detección por declaraciones explícitas ("soy de química", "soy estudiante de computación", "estudio...", etc.)
    if re.search(r"\b(?:soy\s+(?:de\s+|un[a]?\s+)?|estudio\s+|mi\s+campo\s+es\s+|mi\s+carrera\s+es\s+|mi\s+especialidad\s+es\s+|trabajo\s+(?:como|en)\s+)(?:la\s+)?qu[ií]mic[ao]s?\b", text_for_discipline):
        return "Química y Cinética"
    if re.search(r"\b(?:soy\s+(?:de\s+|un[a]?\s+)?|estudio\s+|mi\s+campo\s+es\s+|mi\s+carrera\s+es\s+|mi\s+especialidad\s+es\s+|trabajo\s+(?:como|en)\s+)(?:ingenier[ií]a\s+en\s+)?(?:computaci[oó]n|sistemas|inform[aá]tica|software|ia|inteligencia\s+artificial)\b", text_for_discipline):
        return "Ingeniería en Computación / IA"
    if re.search(r"\b(?:soy\s+(?:de\s+|un[a]?\s+)?|estudio\s+|mi\s+campo\s+es\s+|mi\s+carrera\s+es\s+|mi\s+especialidad\s+es\s+|trabajo\s+(?:como|en)\s+)(?:ciencia\s+de\s+)?materiales?\b", text_for_discipline):
        return "Ciencia de Materiales e Ingeniería"
    if re.search(r"\b(?:soy\s+(?:de\s+|un[a]?\s+)?|estudio\s+|mi\s+campo\s+es\s+|mi\s+carrera\s+es\s+|mi\s+especialidad\s+es\s+|trabajo\s+(?:como|en)\s+)f[ií]sic[ao]s?\b", text_for_discipline):
        return "Física y Astrofísica"
    if re.search(r"\b(?:soy\s+(?:de\s+|un[a]?\s+)?|estudio\s+|mi\s+campo\s+es\s+|mi\s+carrera\s+es\s+|mi\s+especialidad\s+es\s+|trabajo\s+(?:como|en)\s+)(?:docente|profesor[a]?|maestr[ao]|educador[a]?|educaci[oó]n)\b", text_for_discipline):
        return "Docencia y Educación"
    if re.search(r"\b(?:soy\s+(?:de\s+|un[a]?\s+)?|estudio\s+|mi\s+campo\s+es\s+|mi\s+carrera\s+es\s+|mi\s+especialidad\s+es\s+|trabajo\s+(?:como|en)\s+)(?:ingenier[ií]a\s+)?(?:aeroespacial|aeron[aá]utica|astronautica|astronáutica)\b", text_for_discipline):
        return "Carrera Profesional / Aeroespacial"
    if re.search(r"\b(?:soy\s+(?:un[a]?\s+)?|trabajo\s+como\s+)(?:ingenier[ao]|profesional)\b", text_for_discipline):
        return "Carrera Profesional / Aeroespacial"
    if re.search(r"\b(?:soy\s+(?:un[a]?\s+)?|estudio\s+en\s+el\s+)(?:estudiante|alumno|alumna|colegio|secundaria|bachillerato|universidad)\b", text_for_discipline):
        return "Área Estudiantil"
    if re.search(r"\b(?:soy\s+(?:un[a]?\s+)?|trabajo\s+en\s+)(?:investigador[a]?|posgrado|postgrado|phd|doctorado|maestr[ií]a|tesis)\b", text_for_discipline):
        return "Investigación Científica"

    # Declaraciones aisladas exactas (ej. selecciones directas de onboarding o botones de perfil)
    EXACT_AREA_NAMES = {
        "química y cinética": "Química y Cinética",
        "quimica y cinetica": "Química y Cinética",
        "química": "Química y Cinética",
        "quimica": "Química y Cinética",
        "ingeniería en computación / ia": "Ingeniería en Computación / IA",
        "computación": "Ingeniería en Computación / IA",
        "computacion": "Ingeniería en Computación / IA",
        "ciencia de materiales e ingeniería": "Ciencia de Materiales e Ingeniería",
        "ciencia de materiales": "Ciencia de Materiales e Ingeniería",
        "materiales": "Ciencia de Materiales e Ingeniería",
        "física y astrofísica": "Física y Astrofísica",
        "fisica y astrofisica": "Física y Astrofísica",
        "física": "Física y Astrofísica",
        "fisica": "Física y Astrofísica",
        "docencia y educación": "Docencia y Educación",
        "docencia": "Docencia y Educación",
        "educación": "Docencia y Educación",
        "carrera profesional / aeroespacial": "Carrera Profesional / Aeroespacial",
        "aeroespacial": "Carrera Profesional / Aeroespacial",
        "ingeniería aeroespacial": "Carrera Profesional / Aeroespacial",
        "investigación científica": "Investigación Científica",
        "investigación": "Investigación Científica",
        "área estudiantil": "Área Estudiantil",
        "estudiante": "Área Estudiantil",
    }
    if text_lower in EXACT_AREA_NAMES:
        return EXACT_AREA_NAMES[text_lower]

    return None


def is_career_or_discipline_connection_requested(question: str) -> bool:
    """Detecta si el usuario pide vincular los experimentos/física con su carrera, área o docencia."""
    q_lower = question.lower()
    # Si pregunta específicamente para qué sirve la app/plataforma/sistema, es guía de la app
    if re.search(r"\b(?:para\s+qu[eé]\s+sirve|de\s+qu[eé]\s+sirve|c[oó]mo\s+funciona)\s+(?:esta\s+|la\s+)?(?:plataforma|aplicaci[oó]n|app|sistema|web)\b", q_lower):
        return False
    patterns = [
        r"\b(conectar|conecta|conexion|conexión|relacionar|relaciona|relacion|relación)\b.*?\b(carrera|quimica|química|fisica|física|computacion|computación|docencia|ensenanza|enseñanza|aula|clases|alumnos|tesis|campo|area|área|disciplina)\b",
        r"\b(como|cómo|de que manera|de qué manera)\b.*?\b(conectar|conecto|aplicar|aplico|relacionar|relaciono|usar|explicar|aportar|aporta|aporte|servir|sirve|util|útil|ayudar|ayuda|beneficiar)\b",
        r"\b(aplicar|aplicacion|aplicación|aportar|aporte|aportes|aporta|utilidad|relevancia)\b.*?\b(carrera|profesion|profesión|trabajo|estudios|campo|area|área|quimica|química|docencia|ensenanza|enseñanza|computacion|computación|fisica|física|mí|mi campo)\b",
        r"\b(ser\s+)?[uú]til\s+para\s+m[ií]\b",
        r"\b(c[oó]mo\s+esto\s+(?:podr[ií]a|puede)\s+(?:ser\s+)?[uú]til)\b",
        r"\b(c[oó]mo\s+(?:puede|podr[ií]a)\s+aportar\s+a\s+mi\s+(?:campo|carrera|especialidad|disciplina))\b",
        r"\b(de\s+qu[eé]\s+(?:me\s+)?sirve|para\s+qu[eé]\s+(?:me\s+)?sirve|c[oó]mo\s+me\s+ayuda|c[oó]mo\s+me\s+beneficia)\b",
        r"\b(ideas?|lineas?|líneas?|propuestas?)\s+de\s+investigaci[oó]n\b",
        r"\b(para mis clases|en mis clases|para el aula|en el aula|para mis alumnos|para ensenar|para enseñar|en docencia|como docente|como profesor|como profesora)\b",
        r"\b(en mi carrera|con mi carrera|para mi carrera|mi especialidad|mi profesion|mi profesión|en mi campo|a mi campo)\b",
        r"\b(desde la perspectiva|desde el punto de vista)\s+de\s+(?:la\s+)?(?:quimica|química|fisica|física|docencia|ingenieria|ingeniería|computacion|computación|investigacion|investigación)\b",
        r"\b(y que tiene que ver|y de que me sirve|y que relacion tiene)\b",
        r"\bsoy\s+de\s+(?:qu[ií]mica|computaci[oó]n|f[ií]sica|materiales|ingenier[ií]a).+?(?:aportar|servir|[uú]til|aplicar|relacion)\b",
        r"\bsoy\s+estudiante\s+de\s+.+?(?:[uú]til|aportar|servir|aplicar|relacion)\b"
    ]
    for p in patterns:
        if re.search(p, q_lower):
            return True
    return False


def is_investigation_classification_inquiry(text: str) -> Optional[dict[str, Any]]:
    """
    Detecta si el usuario pregunta en qué prioridad, tier o pilar de seguridad se clasifica
    una investigación específica o un conjunto de investigaciones consultadas/activas.
    Soporta formas singulares y plurales (ej. "se clasifica" / "se clasifican", "esta investigación" / "estas investigaciones").
    Ejemplos:
      - "¿En qué prioridad y Pilar se clasifica a esta investigación?"
      - "¿En qué nivel de prioridad y Pilar se clasifican estas investigaciones?"
      - "¿A qué pilar pertenecen estas investigaciones?"
      - "¿Cuáles son las prioridades y pilares de estas investigaciones?"
      - "¿Cuál es la prioridad de esta investigación?"
      - "¿En qué pilar está SAME-R?"
      - "What priority and pillar are these investigations classified under?"
    """
    if not text:
        return None

    t = normalize_speech_query(text).lower()

    pats = [
        # Español
        r"\b(?:en\s+qu[eé]|a\s+qu[eé]|cu[aá]l(?:es)?\s+(?:es|son)\s+(?:el|la|los|las|su|sus)?|qu[eé])\s+(?:nivel(?:es)?\s+de\s+)?(?:prioridad(?:es)?|pilar(?:es)?|clasificaci[oó]n(?:es)?|categor[ií]a(?:s)?|ranking(?:s)?|score(?:s)?|puntuaci[oó]n(?:es)?)\b.*?\b(?:se\s+clasifica[n]?|pertenece[n]?|est[aá][n]?|corresponde[n]?|tiene[n]?|ubica[n]?|encuentra[n]?|asigna[n]?)\b",
        r"\ben\s+qu[eé]\s+(?:nivel(?:es)?\s+de\s+)?(?:prioridad\s+(?:y\s+)?pilar|pilar\s+(?:y\s+)?prioridad)\b.*?\b(?:se\s+clasifica[n]?|pertenece[n]?|est[aá][n]?|corresponde[n]?|tiene[n]?|ubica[n]?|encuentra[n]?)\b",
        r"\ben\s+qu[eé]\s+(?:prioridad\s+(?:y\s+)?pilar|pilar\s+(?:y\s+)?prioridad)\b",
        r"\b(?:a\s+qu[eé]|en\s+qu[eé])\s+(?:pilar(?:es)?|prioridad(?:es)?|categor[ií]a(?:s)?)\s+(?:pertenece[n]?|corresponde[n]?|se\s+asigna[n]?|se\s+clasifica[n]?|se\s+ubica[n]?|est[aá][n]?)\b",
        r"\bqu[eé]\s+(?:prioridad|pilar)\s+tiene[n]?\s+(?:esta|esa|estas|esas|dicha|dichas|la|las)?\s*(?:investigaci[oó]n|investigaciones)?\b",
        r"\bc[oó]mo\s+est[aá][n]?\s+clasificada?s?\s+(?:esta|esa|estas|esas|dicha|dichas|la|las)?\s*(?:investigaci[oó]n|investigaciones)?\b",
        r"\bcu[aá]l(?:es)?\s+es\s+(?:su\s+pilar|su\s+prioridad|su\s+nivel\s+de\s+prioridad|su\s+clasificaci[oó]n)\b",
        r"\bcu[aá]les\s+son\s+(?:sus\s+pilares|sus\s+prioridades|los\s+pilares|las\s+prioridades|sus\s+niveles|sus\s+clasificaciones)\b",
        r"\bcu[aá]l(?:es)?\s+(?:es|son)\s+(?:el\s+pilar|la\s+prioridad|el\s+nivel\s+de\s+prioridad|el\s+ranking|los\s+pilares|las\s+prioridades)\s+(?:de\s+)?(?:esta|esa|estas|esas|dicha|dichas|las)?\s*(?:investigaci[oó]n|investigaciones|[a-z0-9_-]+)\b",
        # Inglés
        r"\b(?:what|which)\s+(?:priority|pillar|tier|rank|classification)s?\b.*?\b(?:classified|belong|under|is\s+this|are\s+these|assigned)\b",
        r"\b(?:what|which)\s+(?:is|are)\s+(?:the|its|their)\s+(?:priority|pillar|ranking|tier|classification)s?\b",
        r"\bwhat\s+(?:is|are)\s+the\s+(?:priority|pillar|tier|rank)s?\s+of\s+[a-z0-9_-]+\b",
        r"\b(?:what|which)\s+pillar(?:s)?\s+(?:and|&)\s+priority\b",
        r"\b(?:what|which)\s+priority\s+(?:and|&)\s+pillar(?:s)?\b",
        r"\b(?:which\s+pillar|what\s+priority)\s+do(?:es)?\s+(?:this|that|these|those)\s+investigations?\s+belong\s+to\b"
    ]

    matched = any(bool(re.search(p, t)) for p in pats)
    if not matched:
        return None

    # Excluir preguntas generales sobre el funcionamiento de la plataforma si no mencionan investigaciones
    is_general_platform = bool(
        re.search(r"\b(?:c[oó]mo\s+funciona\s+(?:el\s+nivel\s+de\s+)?prioridad|qu[eé]\s+es\s+(?:el\s+)?pilar|qu[eé]\s+significan?\s+los\s+(?:3\s+)?pilares|qu[eé]\s+son\s+los\s+pilares)\b", t)
    ) and not bool(re.search(r"\b(?:esta|esa|estas|esas|dicha|dichas|misma|mismas|this|that|these|those)\s+(?:investigaci[oó]n|investigaciones|investigation|investigations|misi[oó]n|misiones|project|projects)\b", t))

    if is_general_platform:
        return None

    wants_pillar = bool(re.search(r"\bpilar\w*|pillar\w*\b", t))
    wants_priority = bool(re.search(r"\b(?:prioridad\w*|priority|ranking|tier|score|puntuaci[oó]n|nivel|level)\b", t))
    if not wants_pillar and not wants_priority:
        wants_pillar = True
        wants_priority = True

    is_anaphoric = bool(
        re.search(r"\b(?:esta|esa|estas|esas|dicha|dichas|misma|mismas|ella|ellas|ambas|this|that|these|those|it|them)\b", t) or
        re.search(r"\b(?:su|sus|its|their)\s+(?:pilar|pillar|prioridad|priority|clasificaci[oó]n|classification)s?\b", t)
    )

    is_plural = bool(
        re.search(r"\b(?:estas|esas|dichas|ambas|las|todas|these|those|both|all)\s+(?:investigaciones|pruebas|misiones|investigations|projects)?\b", t) or
        re.search(r"\b(?:sus|their)\s+(?:pilares|prioridades|niveles|clasificaciones|pillars|priorities)\b", t) or
        re.search(r"\b(?:se\s+clasifican|pertenecen|est[aá]n|corresponden|tienen|are\s+classified)\b", t)
    )

    explicit_inv = None
    for kw, (inv_name, psi_code, _) in sorted(
        [(k, v) for k, v in NASA_PSI_PROJECTS.items() if not k.isdigit()],
        key=lambda x: len(x[0]),
        reverse=True
    ):
        if re.search(r"\b" + re.escape(kw) + r"\b", t):
            explicit_inv = (inv_name, psi_code)
            break

    return {
        "wants_pillar": wants_pillar,
        "wants_priority": wants_priority,
        "is_anaphoric": is_anaphoric,
        "is_plural": is_plural,
        "explicit_inv_name": explicit_inv[0] if explicit_inv else None,
        "explicit_psi_id": explicit_inv[1] if explicit_inv else None
    }


def is_pillars_explanation_request(text: str) -> bool:
    """Detecta si el usuario pregunta qué es o qué significa un Pilar de Seguridad (Prevención, Detección, Supresión)."""
    # Si la consulta solicita listar, ver o detallar investigaciones del pilar, o la clasificación de una investigación, NO es una definición genérica de pilares
    if is_pillar_investigations_request(text) or is_investigation_classification_inquiry(text):
        return False

    t = normalize_speech_query(text).lower()

    # Si se refiere a investigaciones (esta, estas, su, etc.), NO es la explicación genérica de la plataforma
    if re.search(r"\b(?:esta|esa|estas|esas|dicha|dichas|ambas|las|su|sus|cada)\s+(?:investigaci[oó]n|investigaciones|proyecto|proyectos|misi[oó]n|misiones)\b", t):
        return False

    # Casos explícitos: "qué es pilar", "qué significa pilar", "eso de pilar", "supresión detección y lo otro", "pilares de seguridad"
    if re.search(r"\b(?:qu[eé]\s+es|qu[eé]\s+significa|c[oó]mo\s+es|expl[ií]came|cu[eé]ntame|eso\s+de|qu[eé]\s+quiere\s+decir)\s+(?:eso\s+del?\s+)?pilare?s?\b", t):
        return True
    if re.search(r"\b(?:qu[eé]\s+es|qu[eé]\s+significa|para\s+qu[eé]\s+sirve)\s+(?:el\s+)?pilar\b", t):
        return True
    if re.search(r"\b(?:eso\s+de\s+)?pilar,?\s+(?:que\s+sale|qu[eé]\s+es|qu[eé]\s+significa|que\s+contiene)\b", t):
        return True
    if re.search(r"\b(?:eso\s+que\s+dice|eso\s+de)\s+(?:supresi[oó]n|detecci[oó]n|prevenci[oó]n)\b", t):
        return True
    if re.search(r"\bsupresi[oó]n,?\s+detecci[oó]n\b", t):
        return True
    if re.search(r"\b(?:tres|3)\s+pilares\b", t):
        return True
    if re.search(r"\bpilares?\s+de\s+seguridad\b", t):
        return True
    if "pilar" in t and any(w in t for w in ["significa", "qué es", "que es", "lado", "supresión", "supresion", "detección", "deteccion", "prevención", "prevencion", "lo otro", "otro", "contiene"]):
        return True
    return False
    return False


def is_filters_explanation_request(text: str) -> bool:
    """Detecta si el usuario pregunta sobre el funcionamiento de los filtros del catálogo o cómo filtrar."""
    t = normalize_speech_query(text).lower()
    if re.search(r"\b(?:c[oó]mo\s+funcionan?|para\s+qu[eé]\s+sirven?|qu[eé]\s+son|expl[ií]came|cu[eé]ntame|c[oó]mo\s+uso|c[oó]mo\s+se\s+usan?)\s+(?:eso\s+de\s+)?(?:los\s+)?filtros?\b", t):
        return True
    if re.search(r"\b(?:y\s+)?(?:los\s+)?filtros\s+c[oó]mo\s+funcionan\b", t):
        return True
    if re.search(r"\bc[oó]mo\s+filtro\b", t):
        return True
    if re.search(r"\bqu[eé]\s+filtros\s+(?:hay|existen|tiene|puedo\s+usar)\b", t):
        return True
    if re.search(r"\b(?:los\s+)?filtros?\s+del?\s+cat[aá]logo\b", t):
        return True
    if "filtro" in t and any(w in t for w in ["cómo", "como", "qué", "que", "sirve", "sirven", "usar", "buscar", "explica", "explícame", "explicame", "catálogo", "catalogo", "relacion"]):
        return True
    return False


def is_each_investigation_experiment_request(text: str) -> bool:
    """
    Detecta si el usuario solicita uno o varios experimentos de cada una de las investigaciones
    previamente listadas, discutidas o pertenecientes al pilar activo
    (ej. "Muéstrame un experimento de cada una", "un ensayo de cada una", "1 de cada una",
         "muéstrame un experimento de cada investigación", "show me one experiment from each").
    """
    if not text:
        return False
    t = normalize_speech_query(text).lower()
    return bool(
        re.search(r"\b(?:mu[eé]str\w*|mostr\w*|dame|ver|listar?|ensé[ñn]ame|ponme|quiero)\b.*?\b(?:(?:un|1|dos|2|tres|3)?\s*(?:experimento\w*|ensayo\w*|prueba\w*))\b.*?\bde\s+cada\s+(?:una|uno|investigaci[oó]n|ellas|esas|dos|ambas)\b", t) or
        re.search(r"\b(?:un|1|dos|2|tres|3)?\s*(?:experimento\w*|ensayo\w*|prueba\w*)\s+de\s+cada\s+(?:una|uno|investigaci[oó]n|ellas|esas|dos|ambas)\b", t) or
        re.search(r"\b(?:un[oa]?|1)\s+de\s+cada\s+(?:una|uno|investigaci[oó]n|ellas|esas|dos|ambas)\b", t) or
        re.search(r"\bde\s+cada\s+(?:una|uno|investigaci[oó]n|ellas|esas|dos|ambas)\s+(?:mu[eé]str\w*|dame|ensé[ñn]ame|ponme)\b", t) or
        re.search(r"\b(?:un|1|dos|2)?\s*(?:experimento\w*|ensayo\w*|prueba\w*)\s+de\s+(?:ambas|las\s+dos)\b", t) or
        re.search(r"\b(?:one|1|two|2)\s+(?:experiment|trial)\s+(?:from|of)\s+each\b", t) or
        re.search(r"\bshow\s+(?:me\s+)?(?:one|1)\s+(?:from|of)\s+each\b", t)
    )


def is_which_investigations_belong_inquiry(text: str) -> bool:
    """
    Detecta si el usuario pregunta a qué investigación o investigaciones pertenecen
    los experimentos previamente mostrados, filtrados o activos en pantalla
    (ej. "¿A qué investigación pertenecen?", "¿De qué investigación son?",
         "¿A qué investigaciones corresponden?", "¿A qué proyectos pertenecen?",
         "Which investigations do these belong to?").
    """
    if not text:
        return False
    t = normalize_speech_query(text).lower()

    # Si pregunta específicamente por pilares o prioridades, excluir (lo maneja is_investigation_classification_inquiry)
    if any(w in t for w in ["pilar", "pilares", "prioridad", "prioridades", "ranking", "tier"]):
        return False

    patterns = [
        r"\b(?:a|de|en)\s+qu[eé]\s+(?:investigaci[oó]n|investigaciones|proyectos?|misi[oó]n|misiones)\b.*?\b(?:pertenece[n]?|corresponde[n]?|son|provienen?|est[aá][n]?|vienen?)\b",
        r"\b(?:a|de|en)\s+qu[eé]\s+(?:investigaci[oó]n|investigaciones|proyectos?)\b",
        r"\b(?:cu[aá]l(?:es)?)\s+(?:es|son)\s+(?:la|las)?\s*(?:investigaci[oó]n|investigaciones|proyectos?)\b.*?\b(?:de\s+(?:estos?|estas?|dichos?|los\s+experimentos|los\s+ensayos)|a\s+las?\s+que\s+pertenecen?|que\s+los\s+contienen?)\b",
        r"\bde\s+qu[eé]\s+(?:investigaci[oó]n|investigaciones|proyectos?)\s+son\b",
        r"\ba\s+qu[eé]\s+(?:investigaci[oó]n|investigaciones|proyectos?)\s+pertenece[n]?\b",
        r"\ba\s+qu[eé]\s+(?:investigaci[oó]n|investigaciones|proyectos?)\s+corresponde[n]?\b",
        r"\bqu[eé]\s+investigaci[oó]n\s+(?:es|son|pertenecen?)\b",
        r"\b(?:which|what)\s+investigations?\s+do\s+(?:these|they|the\s+experiments)\s+belong\s+to\b",
        r"\b(?:which|what)\s+investigations?\s+are\s+(?:these|they)\b"
    ]
    return any(bool(re.search(p, t)) for p in patterns)


def detect_pillar_experiments_request(text: str) -> Optional[dict[str, Any]]:
    """
    Detecta si el usuario solicita experimentos o ensayos de un pilar de seguridad de la NASA
    (ej. "Mostrarme 3 experimentos de cualquier investigación de supresión",
         "dame 2 ensayos de supresión", "enséñame 3 pruebas de prevención").
    """
    if not text:
        return None
    t = normalize_speech_query(text).lower()

    # Si el usuario solicita analizar, explicar o consultar un experimento o ensayo específico,
    # O si el texto contiene el código de un ensayo específico (ej: SAFFIRE1-S1, BRE-19039-01, BASS-T037),
    # NO es una solicitud genérica de listar ensayos de un pilar.
    if re.search(r"\b(?:analicemos|analizar?|expl[ií]came|explica|cu[eé]ntame|h[aá]blame|qu[eé]\s+ocurri[oó]|de\s+qu[eé]\s+trata)\b", t):
        return None

    if re.search(r"\b[A-Za-z0-9]+-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)?\b", t):
        return None

    # Detectar cantidad explícita de ensayos (ej. "4 experimentos", "2 ensayos")
    has_explicit_count = bool(
        re.search(r"\b(\d+|una?|uno?|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez)\s+(?:de\s+(?:los\s+|estos\s+|sus\s+|ellas\s+|ellos\s+)?)?(?:experimento\w*|ensayo\w*|prueba\w*|corrida\w*)\b", t)
    )

    # Requiere intención explícita de listado, búsqueda, despliegue de múltiples ensayos o mención directa de cantidad + experimentos
    has_list_intent = has_explicit_count or bool(
        re.search(r"\b(?:mu[eé]str\w*|mostr\w*|dame|ver|ense[ñn]\w*|listar?|busc\w*|cu[aá]les|cu[aá]ntos|filtr\w*|quiero|necesito|ponme|dime)\b", t)
    )
    if not has_list_intent:
        return None

    has_exp_keyword = bool(re.search(r"\b(experimento\w*|ensayo\w*|prueba\w*|corrida\w*)\b", t))
    if not has_exp_keyword:
        return None

    # Identificar pilar solicitado con precisión: no confundir "mecanismo de extinción" con el pilar de supresión
    target_pillar = None
    if re.search(r"\b(?:pilar\s+(?:de\s+)?|investigaci[oó]n(?:es)?\s+de\s+|ensayos?\s+de\s+|experimentos?\s+de\s+|pruebas?\s+de\s+)?(?:supresi[oó]n)\b|\b(?:pilar\s+(?:de\s+)?extinci[oó]n)\b", t):
        target_pillar = "Suppression"
    elif re.search(r"\b(?:pilar\s+(?:de\s+)?|investigaci[oó]n(?:es)?\s+de\s+|ensayos?\s+de\s+|experimentos?\s+de\s+|pruebas?\s+de\s+)?(?:prevenci[oó]n|inflamab\w*)\b", t):
        target_pillar = "Prevention & Flammability"
    elif re.search(r"\b(?:pilar\s+(?:de\s+)?|investigaci[oó]n(?:es)?\s+de\s+|ensayos?\s+de\s+|experimentos?\s+de\s+|pruebas?\s+de\s+)?(?:detecci[oó]n|humo|aerosol\w*)\b", t):
        target_pillar = "Detection"

    if not target_pillar:
        return None

    words_to_num = {
        "un": 1, "una": 1, "uno": 1, "dos": 2, "tres": 3,
        "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7, "ocho": 8, "nueve": 9, "diez": 10
    }

    count = 3
    count_match = (
        re.search(r"\b(\d+|una?|uno?|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez)\s+(?:experimento\w*|ensayo\w*|prueba\w*|corrida\w*)\b", t) or
        re.search(r"\b(?:mu[eé]str\w*|mostr\w*|dame|ver|ense[ñn]\w*)\s+(\d+|una?|uno?|dos|tres|cuatro|cinco|seis)\b", t)
    )
    if count_match:
        val = count_match.group(1).lower().strip()
        count = words_to_num.get(val, int(val) if val.isdigit() else 3)

    return {
        "pillar": target_pillar,
        "count": count,
        "target_type": "experiments"
    }


def is_pillar_investigations_request(text: str) -> Optional[dict[str, Any]]:
    """
    Detecta si el usuario solicita detallar, mostrar o explicar investigaciones específicas de un pilar
    (ej. "en eso de pilares sale supresión y está marcado 6, muéstrame 3 de ellas",
         "explícame 3 de los 6 que marca supresión", "dime 3 investigaciones de supresión",
         "cuáles son las de prevención", "muéstrame las de detección").
    """
    if not text:
        return None
    # Si la consulta solicita ensayos/experimentos individuales, delegar al handler de experimentos
    if detect_pillar_experiments_request(text):
        return None
    t = normalize_speech_query(text).lower()

    # Si el usuario solicita analizar o explicar un ensayo o experimento específico,
    # O si el texto contiene el código de un ensayo específico (ej: SAFFIRE1-S1, BRE-19039-01),
    # NO es una solicitud de investigaciones de un pilar.
    if re.search(r"\b(?:analicemos|analizar?)\s+(?:el\s+)?(?:experimento|ensayo|caso|prueba)\b", t):
        return None

    if re.search(r"\b[A-Za-z0-9]+-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)?\b", t):
        return None

    # Identificar pilar solicitado con precisión
    target_pillar = None
    if re.search(r"\b(?:pilar\s+(?:de\s+)?|investigaci[oó]n(?:es)?\s+de\s+|ensayos?\s+de\s+|experimentos?\s+de\s+|pruebas?\s+de\s+)?(?:supresi[oó]n)\b|\b(?:pilar\s+(?:de\s+)?extinci[oó]n)\b", t):
        target_pillar = "Suppression"
    elif re.search(r"\b(?:pilar\s+(?:de\s+)?|investigaci[oó]n(?:es)?\s+de\s+|ensayos?\s+de\s+|experimentos?\s+de\s+|pruebas?\s+de\s+)?(?:prevenci[oó]n|inflamab\w*)\b", t):
        target_pillar = "Prevention & Flammability"
    elif re.search(r"\b(?:pilar\s+(?:de\s+)?|investigaci[oó]n(?:es)?\s+de\s+|ensayos?\s+de\s+|experimentos?\s+de\s+|pruebas?\s+de\s+)?(?:detecci[oó]n|humo|aerosol\w*)\b", t):
        target_pillar = "Detection"

    # Detectar si es una corrección conversacional o seguimiento de cantidad (ej: "sólo te pedí que me mostraras dos", "eran dos", "te dije dos", "solo 2")
    is_count_correction = bool(
        re.search(r"\b(?:s[oó]lo|solo|te\s+ped[ií]|dije|te\s+dije|eran|quer[ií]a|ped[ií])\b.*?\b(\d+|una?|uno?|dos|tres|cuatro|cinco|seis)\b", t) or
        re.search(r"\b(?:s[oó]lo|solo)\s+(\d+|una?|uno?|dos|tres|cuatro|cinco|seis)\b", t) or
        re.search(r"\b(?:eran|dije|te\s+dije)\s+(\d+|una?|uno?|dos|tres|cuatro|cinco|seis)\b", t) or
        re.search(r"^(?:s[oó]lo|solo|eran|dije)?\s*(\d+|una?|uno?|dos|tres)\s*(?:nada\s+m[aá]s|por\s+favor)?\s*$", t)
    )

    # Si no hay pilar explícito en el texto, ÚNICAMENTE clasificar como solicitud de investigaciones de pilar
    # si el texto menciona explícitamente "pilar", "investigación" o "investigaciones".
    # Las consultas como "muéstrame sólo los 3 principales" o que mencionan "experimentos" NO son de pilar.
    has_pillar_or_inv_mention = bool(re.search(r"\b(?:pilar\w*|investigaci[oó]n|investigaciones|estudios?|proyectos?)\b", t))
    if not target_pillar and not has_pillar_or_inv_mention:
        return None

    if re.search(r"\b(?:experimento\w*|ensayo\w*|prueba\w*|corrida\w*)\b", t) and not has_pillar_or_inv_mention:
        return None

    # Verbos de acción o solicitud de despliegue (o mención explícita de cantidad de investigaciones)
    has_explicit_inv_count = bool(
        re.search(r"\b(\d+|una?|uno?|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez)\s+(?:investigaci\w+|estudio\w*|proyecto\w*)\b", t)
    )
    has_action_verb = has_explicit_inv_count or bool(re.search(r"\b(mu[eé]str\w*|mostr\w*|muestra|ense[ñn]\w*|dame|quiero\s+ver|puedo\s+ver|ver|expl[ií]c\w*|cu[eé]nt\w*|h[aá]bl\w*|detall\w*|dime|cu[aá]les\s+son|cu[aá]les\s+hay|cu[aá]les\s+tiene|ped[ií]|dije|eran|quiero|necesito)\b", t))
    has_count_or_ref = bool(re.search(r"\b(\d+|una?|uno?|tres|dos|cuatro|cinco|seis|algunas?|varias?|de\s+ellas?|de\s+ellos?|de\s+esas?|de\s+esos?|las\s+de|los\s+de)\b", t))
    has_item_noun = bool(re.search(r"\b(investigaci\w+|experimento\w*|ensayo\w*|proyecto\w*)\b", t))

    # Descartar si es únicamente una pregunta conceptual ("¿qué es el pilar?") sin verbos de solicitud
    is_pure_concept = bool(
        re.search(r"\b(?:qu[eé]\s+es|qu[eé]\s+significa|c[oó]mo\s+es|qu[eé]\s+quiere\s+decir)\s+(?:el\s+)?pilar\b", t) and
        not has_action_verb
    )
    if is_pure_concept:
        return None

    is_list_req = bool(
        is_count_correction or
        (has_action_verb and (has_count_or_ref or has_item_noun or "marcad" in t or "sale" in t or "salen" in t or "dice" in t or "de" in t)) or
        re.search(r"\b(?:\d+|una?|uno?|dos|tres|cuatro|cinco|seis)\s+de\s+(?:las|los|ellas|ellos|esas|esos|supresi[oó]n|prevenci[oó]n|detecci[oó]n)?\b", t) or
        re.search(r"\b(?:las|los)\s+de\s+(?:supresi[oó]n|prevenci[oó]n|detecci[oó]n)\b", t) or
        re.search(r"\bcu[aá]les\s+(?:son|hay)\b", t) or
        ("supongo que son" in t and has_action_verb)
    )

    if not is_list_req:
        return None

    # Extraer la cantidad deseada (por defecto 3)
    def parse_count_token(val: Optional[str]) -> int:
        if not val:
            return 3
        v = val.strip().lower()
        words_to_num = {
            "un": 1, "una": 1, "uno": 1,
            "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6
        }
        if v in words_to_num:
            return words_to_num[v]
        return int(v) if v.isdigit() else 3

    count = 3
    action_count = re.search(r"\b(?:mu[eé]strame|mostrame|mostr[aá]|muestra|expl[ií]came|dame|ver|detalla|enseña|ens[eé]ñame|ped[ií]|dije|eran)\s+(\d+|una?|uno?|dos|tres|cuatro|cinco|seis)\b", t)
    of_them_count = re.search(r"\b(\d+|una?|uno?|dos|tres|cuatro|cinco|seis)\s+de\s+(?:ellas?|ellos?|esas?|esos?|los\s+\d+|las\s+\d+|supresi[oó]n|prevenci[oó]n|detecci[oó]n)\b", t)
    any_num = re.search(r"\b(\d+|una?|uno?|dos|tres|cuatro|cinco|seis)\s+de\s+(?:los|las)?\s*(\d+)?\b", t)
    isolated_count = re.search(r"\b(?:s[oó]lo|solo|te\s+ped[ií]|dije|te\s+dije|eran)?\s*(\d+|una?|uno?|dos|tres|cuatro|cinco|seis)\b", t)

    if of_them_count:
        count = parse_count_token(of_them_count.group(1))
    elif action_count:
        count = parse_count_token(action_count.group(1))
    elif any_num:
        count = parse_count_token(any_num.group(1))
    elif is_count_correction and isolated_count:
        count = parse_count_token(isolated_count.group(1))

    return {
        "pillar": target_pillar or "INHERIT",
        "count": count,
        "is_correction": is_count_correction and (not target_pillar or target_pillar == "INHERIT")
    }


def is_app_guide_request(text: str) -> bool:
    """Detecta si el usuario pregunta cómo funciona FIREGUARD AI, la app, la plataforma o de dónde salen los datos."""
    t = normalize_speech_query(text).lower()
    if re.search(r"\b(?:c[oó]mo\s+(?:funciona|se\s+usa|utilizo|usar)|de\s+qu[eé]\s+trata|qu[eé]\s+hace|para\s+qu[eé]\s+sirve|expl[ií]came|cu[eé]ntame|me\s+gustar[ií]a\s+que\s+me\s+explique(?:s)?)\b.*?\b(?:este|el|esta|la)?\s*(?:sistema|aplicaci[oó]n|app|plataforma|p[aá]gina|web|fireguard)\b", t):
        return True
    if re.search(r"\bqu[eé]\s+es\s+(?:este\s+sistema|esta\s+aplicaci[oó]n|esta\s+app|fireguard|la\s+plataforma)\b", t):
        return True
    if re.search(r"\b(c[oó]mo\s+eligieron\s+los\s+datos|de\s+d[oó]nde\s+salen\s+los\s+datos|c[oó]mo\s+elegimos\s+los\s+datos|qu[eé]\s+datos\s+se\s+muestran|criterio\s+de\s+selecci[oó]n|m[oó]dulos\s+de\s+la\s+app|m[oó]dulos\s+del\s+sistema)\b", t):
        return True
    if re.search(r"\b(c[oó]mo\s+funciona\s+(?:todo\s+)?(?:este\s+)?sistema)\b", t):
        return True
    return False


def detect_tier_investigations_request(text: str) -> Optional[dict[str, Any]]:
    """Detecta si el usuario solicita investigaciones de un nivel de prioridad o tier específico

    (ej. "Ahora muéstrame dos investigaciones de prioridad dos",
         "muéstrame 3 investigaciones de prioridad 1",
         "dame dos de prioridad 2",
         "muéstrame 2 investigaciones de core flight",
         "ver 3 de prioridad dos").
    """
    if not text:
        return None
    t = normalize_speech_query(text).lower()

    # Si la consulta solicita ensayos o experimentos individuales exclusivamente, no es de investigaciones
    if re.search(r"\b(?:experimento|ensayo|prueba|corrida)s?\b", t) and not re.search(r"\binvestigaci\w*\b", t):
        return None

    # Detectar el nivel de prioridad o tier solicitado
    target_tier = None
    if re.search(r"\b(?:prioridad\s+(?:1|uno|alta|primera|1:?\s*core)|tier\s*(?:1|uno)|core\s*flight|vuelos?\s+reales?|orbital(?:es)?)\b", t):
        target_tier = "CORE"
    elif re.search(r"\b(?:prioridad\s+(?:2|dos|segunda|2:?\s*modelado)|tier\s*(?:2|dos)|modelado(?:\s+y\s+cat[aá]logo)?|cat[aá]logo|secundaria\w*)\b", t):
        target_tier = "SECONDARY"

    if not target_tier:
        return None

    # Requiere verbos de acción / solicitud / despliegue O presencia de cantidad / sustantivo de investigación
    has_action_verb = bool(
        re.search(r"\b(mu[eé]str\w*|mostr\w*|muestra|ense[ñn]\w*|dame|quiero\s+ver|puedo\s+ver|ver|expl[ií]c\w*|cu[eé]nt\w*|h[aá]bl\w*|detall\w*|dime|cu[aá]les\s+son|cu[aá]les\s+hay|cu[aá]les\s+tiene|ped[ií]|dije|eran|listar?|buscar?)\b", t)
    )
    has_count_or_inv = bool(
        re.search(r"\b(\d+|una?|uno?|dos|tres|cuatro|cinco|seis|algunas?|varias?|investigaci\w+|estudio\w*|proyecto\w*)\b", t)
    )

    # Descartar si es una pregunta puramente conceptual de qué es la prioridad
    is_pure_explanation = bool(
        re.search(r"\b(?:c[oó]mo\s+funciona|qu[eé]\s+es|qu[eé]\s+significa|c[oó]mo\s+se\s+calcula)\s+(?:el\s+)?(?:nivel\s+de\s+)?prioridad\b", t) and
        not has_action_verb
    )
    if is_pure_explanation:
        return None

    if not has_action_verb and not has_count_or_inv:
        return None

    words_to_num = {
        "un": 1, "una": 1, "uno": 1,
        "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7, "ocho": 8
    }

    count = 2
    count_match = (
        re.search(r"\b(\d+|una?|uno?|dos|tres|cuatro|cinco|seis|siete|ocho)\s+(?:de\s+)?investigaci\w*\b", t) or
        re.search(r"\b(?:mu[eé]str\w*|mostr\w*|dame|ver|ense[ñn]\w*|ped[ií]|dije|eran)\s+(\d+|una?|uno?|dos|tres|cuatro|cinco|seis)\b", t) or
        re.search(r"\b(\d+|una?|uno?|dos|tres|cuatro|cinco|seis)\s+de\s+prioridad\b", t)
    )
    if count_match:
        val = count_match.group(1).lower().strip()
        count = words_to_num.get(val, int(val) if val.isdigit() else 2)

    return {
        "tier": target_tier,
        "count": count,
        "target_type": "investigations"
    }


def detect_data_intelligence_inquiry(text: str) -> Optional[dict[str, Any]]:
    """Detecta si el usuario pregunta sobre algún componente del módulo de Inteligencia de Datos:
    1. Figuras científicas reales (Artemis ranking, flammability envelope, ML feature importance, partial gravity, etc.)
    2. Métricas maestras (1,219 ensayos, 12 proyectos, 57.4% sostenidas, 42.6% autoextinción)
    3. Mapa de cobertura y vacíos (celdas rayadas, zona Artemis, 0 vuelos, sesgo ISS)
    4. Matriz de correlaciones físicas (por qué la gravedad tiene guión/no tiene correlación, r=0.60 oxígeno vs año, etc.)
    5. Relaciones cruzadas y comparaciones entre estos elementos.
    """
    if not text:
        return None
    t = normalize_speech_query(text).lower()

    # 1. Relación cruzada / Comparación entre elementos del módulo
    if re.search(r"\b(?:relaciona|relacionar|conecta|conectar|cruza|cruzar|v[ií]nculo|comparar?)\b", t) and (
        (re.search(r"\b(?:mapa\s+de\s+vac[ií]os|vac[ií]os?|celdas?\s+rayadas?)\b", t) and re.search(r"\b(?:ranking|artemis|h[aá]bitats?|m[eé]tricas?|correlaci\w*)\b", t)) or
        (re.search(r"\b(?:m[eé]tricas?\s+maestras?|1[,.]?219)\b", t) and re.search(r"\b(?:correlaci\w*|mapa|vac[ií]os?)\b", t)) or
        (re.search(r"\b(?:cuadros?|gr[aá]ficos?)\b", t) and re.search(r"\b(?:unos?\s+con\s+otros?|entre\s+s[ií]|relacionar\w*)\b", t))
    ):
        return {
            "topic": "cross_relation",
            "detail": {"raw": text}
        }

    # 2. Figuras Científicas Específicas (21 Figuras)
    # A. Ranking Artemis
    if re.search(r"\b(?:ranking\s+de\s+investigaciones\s+para\s+h[aá]bitats?\s+artemis|ranking\s+artemis|h[aá]bitats?\s+artemis|artemis\s+34%?\s*o2|criticidad\s+artemis)\b", t):
        return {
            "topic": "figure",
            "detail": {"figure_id": "habitat_artemis", "title": "Ranking de Investigaciones para Hábitats Artemis"}
        }

    # B. Envolvente Maestra de Inflamabilidad
    if re.search(r"\b(?:envolvente\s+maestra(?:\s+de\s+inflamabilidad)?|l[ií]mite\s+de\s+inflamabilidad\s+general|flammability\s+envelope)\b", t):
        return {
            "topic": "figure",
            "detail": {"figure_id": "master_flammability", "title": "Envolvente Maestra de Inflamabilidad (1,219 Ensayos)"}
        }

    # C. Distribución de Corridas de Vuelo
    if re.search(r"\b(?:distribuci[oó]n\s+de\s+corridas\s+de\s+vuelo|volumen\s+de\s+vuelo\s+por\s+investigaci[oó]n|corridas\s+por\s+investigaci[oó]n)\b", t):
        return {
            "topic": "figure",
            "detail": {"figure_id": "master_breakdown", "title": "Distribución de Corridas de Vuelo por Investigación"}
        }

    # D. Importancia de Variables Físicas (Modelo ML)
    if re.search(r"\b(?:importancia\s+de\s+variables(?:\s+f[ií]sicas)?|feature\s+importance|variables?\s+m[aá]s\s+importantes?\s+del\s+modelo)\b", t):
        return {
            "topic": "figure",
            "detail": {"figure_id": "ml_importance", "title": "Importancia de Variables Físicas (Modelo ML)"}
        }

    # E. Matriz de Confusión y Validación Cruzada
    if re.search(r"\b(?:matriz\s+de\s+confusi[oó]n|validaci[oó]n\s+cruzada|confusion\s+matrix|exactitud\s+del\s+modelo\s+ml)\b", t):
        return {
            "topic": "figure",
            "detail": {"figure_id": "ml_confusion", "title": "Matriz de Confusión y Validación Cruzada"}
        }

    # F. Gravedad Parcial (Luna y Marte)
    if re.search(r"\b(?:gravedad\s+parcial|luna\s+y\s+marte|0\.166\s*g|1/6\s*g|3/8\s*g|propagaci[oó]n\s+en\s+la\s+luna)\b", t):
        return {
            "topic": "figure",
            "detail": {"figure_id": "partial_gravity", "title": "Propagación de Llama en Gravedad Parcial (Luna y Marte)"}
        }

    # G. CFI-G Llama Fría
    if re.search(r"\b(?:cfi-?g.*?(?:llama\s+fr[ií]a|presi[oó]n\s+vs\s+ox[ií]geno|tiempo\s+de\s+combusti[oó]n)|llama\s+fr[ií]a\s+en\s+cfi-?g|psi-?159.*?(?:gr[aá]fico|figura))\b", t):
        return {
            "topic": "figure",
            "detail": {"figure_id": "psi159_pressure", "title": "CFI-G: Presión vs Oxígeno y Llama Fría"}
        }

    # H. SAFFIRE Incendios a Gran Escala
    if re.search(r"\b(?:saffire.*?(?:gran\s+escala|naves?\s+cygnus|flujo\s+vs\s+ox[ií]geno|tela\s+sibal)|psi-?98.*?(?:gr[aá]fico|figura)|psi-?99|psi-?100)\b", t) and re.search(r"\b(?:gr[aá]fico|figura|curva|plot)\b", t):
        return {
            "topic": "figure",
            "detail": {"figure_id": "saffire_flow", "title": "SAFFIRE: Incendios a Gran Escala en Naves Cygnus"}
        }

    # I. Genérica de Gráficos del Módulo (ej. 'explícame el gráfico X')
    m_fig = re.search(r"\b(?:gr[aá]fico|figura|diagrama)\s+['\"]?([^'\"\n\r]+)['\"]?\b", t)
    if m_fig and re.search(r"\b(?:expl[ií]came|qu[eé]\s+(?:es|significa)|cu[eé]ntame|analiza|qu[eé]\s+muestra)\b", t):
        candidate_title = m_fig.group(1).strip()
        if not re.search(r"\b(?:de\s+barras|de\s+lineas|circular|pastel)\b", candidate_title):
            return {
                "topic": "figure",
                "detail": {
                    "figure_id": "habitat_artemis" if "artemis" in candidate_title else "master_flammability",
                    "title": candidate_title
                }
            }

    # 3. Métricas Maestras (1,219 Ensayos, 12 Proyectos, 57.4% Sostenidas, 42.6% Autoextinción)
    if (
        re.search(r"\b(?:m[eé]tricas?\s+maestras?|m[eé]tricas?\s+de\s+inteligencia)\b", t) or
        (re.search(r"\b1[,.]?219\s+(?:ensayos?|corridas?|experimentos?|vuelos?)\b", t) and re.search(r"\b(?:qu[eé]\s+(?:es|significan?)|por\s+qu[eé]|expl[ií]came|cu[eé]ntame|analiza)\b", t)) or
        re.search(r"\b(?:por\s+qu[eé]\s+(?:se\s+)?autoextingu\w*|autoextinci[oó]n\s+por\s+radiaci[oó]n\s+\(?42\.6%?\)?|llamas?\s+sostenidas?\s+\(?57\.4%?\)?)\b", t) or
        re.search(r"\b(?:12\s+proyectos\s+de\s+vuelo|proyectos\s+de\s+vuelo\s+curados)\b", t)
    ):
        return {
            "topic": "master_metrics",
            "detail": {"raw": text}
        }

    # 4. Mapa de Cobertura y Vacíos (Celdas Rayadas, Zona Artemis, 0 Vuelos)
    if (
        re.search(r"\b(?:mapa\s+de\s+vac[ií]os|mapa\s+de\s+cobertura|mapa\s+de\s+investigaci[oó]n\s+de\s+datos)\b", t) or
        re.search(r"\b(?:celdas?\s+rayadas?|por\s+qu[eé]\s+hay\s+(?:celdas\s+)?rayadas?|vac[ií]os?\s+de\s+datos|vac[ií]o\s+cr[ií]tico)\b", t) or
        (re.search(r"\b(?:zona\s+artemis|h[aá]bitats?\s+artemis)\b", t) and re.search(r"\b(?:mapa|celda|vac[ií]o)\b", t)) or
        re.search(r"\b(?:celda\s+de\s+presi[oó]n|0\s+vuelos?\s+orbitales?|sesgo\s+de\s+la\s+iss\s+en\s+el\s+mapa)\b", t)
    ):
        return {
            "topic": "gap_map",
            "detail": {"raw": text}
        }

    # 5. Matriz de Correlaciones Físicas (Pearson, Gravedad Invariante '-')
    if (
        re.search(r"\b(?:matriz\s+de\s+correlaciones?|correlaciones?\s+f[ií]sicas?)\b", t) or
        re.search(r"\b(?:por\s+qu[eé]\s+la\s+gravedad\s+(?:tiene|muestra)\s+(?:un\s+)?gui[oó]n|por\s+qu[eé]\s+la\s+gravedad\s+no\s+tiene\s+correlaci[oó]n|gravedad\s+dice\s*--|gravedad\s+muestra\s*--)\b", t) or
        re.search(r"\b(?:coeficientes?\s+de\s+pearson|correlaci[oó]n\s+de\s+pearson)\b", t) or
        (re.search(r"\box[ií]geno\s+vs\s+a[ñn]o\b", t) and re.search(r"\b(?:correlaci[oó]n|0\.60|qu[eé]\s+significa)\b", t)) or
        (re.search(r"\bflujo\s+vs\s+a[ñn]o\b", t) and re.search(r"\b(?:correlaci[oó]n|0\.37|qu[eé]\s+significa)\b", t))
    ):
        return {
            "topic": "correlation",
            "detail": {"raw": text}
        }

    return None


def is_priority_explanation_request(text: str) -> bool:
    """Detecta si el usuario pregunta conceptualmente sobre el Nivel de Prioridad (#1 al #24), Core Flight, o cálculo de ranking."""
    if not text:
        return False
    # Si es una consulta de inteligencia de datos (figuras, vacíos, correlaciones, métricas maestras), NO es explicación de nivel de prioridad
    if detect_data_intelligence_inquiry(text):
        return False
    # Si la consulta solicita investigaciones de un nivel de prioridad o la clasificación de una investigación, NO es una explicación
    if detect_tier_investigations_request(text) or is_investigation_classification_inquiry(text):
        return False

    t = normalize_speech_query(text).lower()

    # Si hay verbos de solicitud con sustantivo de investigaciones/ensayos, no es explicación
    if re.search(r"\b(?:mu[eé]str\w*|mostr\w*|dame|ver|listar?|ense[ñn]\w*)\b", t) and re.search(r"\b(?:investigaci\w*|ensayo\w*|experimento\w*)\b", t):
        return False

    # Si la mención de prioridad es meramente una referencia espacial para ubicar el pilar
    # (ej. "¿y eso de pilar, que sale al lado del nivel de prioridad, qué significa?")
    # y NO se pregunta activamente cómo funciona la prioridad ni se usa una conjunción copulativa ("y"):
    is_spatial_landmark = bool(
        re.search(r"\b(?:al\s+lado|junto|cerca)\s+(?:a|del?)\s+(?:nivel\s+de\s+)?prioridad\b", t)
    )
    is_asking_priority = bool(
        re.search(r"\b(?:c[oó]mo\s+funciona|qu[eé]\s+es|qu[eé]\s+significa|c[oó]mo\s+se\s+calcula|expl[ií]came|cu[eé]ntame)\s+(?:eso\s+)?(?:a|del?|el)?\s*(?:nivel\s+de\s+)?prioridad\b", t)
    )

    if is_spatial_landmark and not is_asking_priority and not re.search(r"\b(y|adem[aá]s|tambi[eé]n)\s+(?:el\s+)?(?:nivel\s+de\s+)?prioridad\b", t):
        return False

    return bool(
        re.search(r"\b(c[oó]mo\s+(?:se\s+calcula|funciona)\s+(?:eso\s+de\s+)?(?:el|la)?\s*(?:nivel\s+de\s+)?prioridad\w*|qu[eé]\s+(?:es|significa)\s+(?:eso\s+de\s+)?(?:el|la)?\s*(?:nivel\s+de\s+)?prioridad\w*|criterios?\s+de\s+prioridad|por\s+qu[eé]\s+(?:es\s+)?#?\d+|qu[eé]\s+es\s+core\s+flight|ranking\s+de\s+investigaciones|orden\s+de\s+las\s+investigaciones|escala\s+de\s+prioridad|en\s+qu[eé]\s+se\s+basa\s+la\s+prioridad)\b", t)
    )


def is_simplification_or_clarification_request(text: str) -> bool:
    """Detecta si el usuario solicita simplificar una explicación previa, usar palabras cotidianas o indica que no entendió
    (ej. "Explícale de una manera más sencilla que no te entiendo", "explícalo más fácil", "no entiendo", "en palabras sencillas").
    """
    if not text:
        return False
    t = normalize_speech_query(text).lower()
    has_not_understood = bool(re.search(r"\bno\s+(?:te\s+)?(?:entend[ií]|entien?d[oó]|me\s+qued[oó]\s+clar[oa]|comprend[oóeií]|capto)\b", t))
    has_simpler = bool(re.search(r"\b(?:de\s+(?:una\s+)?manera\s+|con\s+palabras\s+|en\s+lenguaje\s+)?m[aá]s\s+(?:sencill[oa]s?|simples?|f[aá]cil(?:es)?|clar[oa]s?)\b", t))
    has_dummies_or_child = bool(re.search(r"\b(?:para\s+dummies|como\s+para\s+un\s+ni[ñn]o|en\s+cristiano|en\s+palabras\s+simples|en\s+palabras\s+sencillas|h[aá]zlo\s+m[aá]s\s+simple|h[aá]zlo\s+m[aá]s\s+f[aá]cil|ponlo\s+m[aá]s\s+f[aá]cil|demasiado\s+t[eé]cnico|muy\s+t[eé]cnico|no\s+entend[ií]\s+nada)\b", t))
    has_explain_simple = bool(re.search(r"\b(?:expl[ií]cal[eo]|expl[ií]came|expl[ií]camelo|expl[ií]calo|aclara)\b", t) and re.search(r"\b(?:sencill[oa]|simple|f[aá]cil|clar[oa]|f[aá]cilm?ente|cotidian[oa])\b", t))
    return has_not_understood or has_simpler or has_dummies_or_child or has_explain_simple


def detect_pedagogical_or_ordinal_clarification(text: str) -> Optional[dict[str, Any]]:
    """Detecta si el usuario solicita una aclaración pedagógica, analogía, ejemplo sencillo
    o explicación intuitiva de un elemento ordinal (ej: 'el segundo', 'la primera').
    """
    if not text:
        return None
    # Si es una consulta conceptual de prioridad, pilares, filtros o inteligencia de datos, NO es una analogía pedagógica de un ensayo
    if is_priority_explanation_request(text) or is_pillars_explanation_request(text) or is_filters_explanation_request(text) or detect_data_intelligence_inquiry(text):
        return None
    t = normalize_speech_query(text).lower()

    # 1. Detectar marcadores ordinales precisos
    ordinal_index = None
    if re.search(r"\b(?:el|la|al|del)?\s*(?:segund[oa]|2d[oa]|segund|n[uú]mero\s+dos|n[uú]mero\s+2)\b", t):
        ordinal_index = 1
    elif re.search(r"\b(?:el|la|al|del)?\s*(?:primer[oa]?|1r[oa]|n[uú]mero\s+uno|n[uú]mero\s+1)\b", t):
        ordinal_index = 0
    elif re.search(r"\b(?:el|la|al|del)?\s*(?:tercer[oa]?|3r[oa]|n[uú]mero\s+tres|n[uú]mero\s+3)\b", t):
        ordinal_index = 2
    elif re.search(r"\b(?:el|la|al|del)?\s*(?:cuart[oa]|4t[oa])\b", t):
        ordinal_index = 3
    elif re.search(r"\b(?:el|la|al|del)?\s*(?:quint[oa]|5t[oa])\b", t):
        ordinal_index = 4
    elif re.search(r"\b(?:el|la|al|del)?\s*(?:sext[oa]|6t[oa])\b", t):
        ordinal_index = 5
    elif re.search(r"\b(?:el|la|al|del)?\s*(?:[uú]ltim[oa])\b", t):
        ordinal_index = -1

    # 2. Detectar si menciona explícitamente alguna investigación
    explicit_inv = None
    for code in ["BRE", "ACME BRE", "SAFFIRE", "SAFFIRE-I", "SAFFIRE-II", "CFI-G", "CFI", "BASS-II", "BASS", "FLEX-2", "FLEX", "SAME-R", "SAME", "E-FIELD"]:
        if re.search(rf"\b{re.escape(code.lower())}\b", t):
            explicit_inv = code
            break

    # 3. Detectar marcadores pedagógicos, de simplificación o solicitud de analogía
    has_pedagogical_marker = bool(
        is_simplification_or_clarification_request(text) or
        re.search(r"\b(?:no\s+(?:te\s+)?(?:entend[ií]|entien?d[oó]|me\s+qued[oó]\s+clar[oa]|comprend[oóeií]|capto))\b", t) or
        re.search(r"\b(?:ejemplo\s+(?:sencillo|simple|pr[aá]ctico|cotidiano|real|de\s+la\s+vida\s+real|f[aá]cil))\b", t) or
        re.search(r"\b(?:analog[ií]a|met[aá]fora)\b", t) or
        re.search(r"\b(?:en\s+palabras\s+(?:m[aá]s\s+)?(?:sencill[oa]s|simples|f[aá]ciles|clar[oa]s))\b", t) or
        re.search(r"\b(?:m[aá]s\s+(?:sencill[oa]|simple|f[aá]cil|clar[oa]))\b", t) or
        re.search(r"\b(?:para\s+(?:un\s+)?(?:ni[ñn]o|principiante|estudiante|colegio|dummies))\b", t) or
        re.search(r"\b(?:c[oó]mo\s+funciona|qu[eé]\s+hace|de\s+qu[eé]\s+trata|expl[ií]cal[eo]|expl[ií]came\s+m[aá]s|expl[ií]camelo|expl[ií]calo|podr[ií]as?\s+explicar)\b", t) or
        re.search(r"\b(?:un\s+ejemplo|darme\s+un\s+ejemplo|dame\s+un\s+ejemplo)\b", t)
    )

    if ordinal_index is not None or has_pedagogical_marker or explicit_inv:
        return {
            "ordinal_index": ordinal_index,
            "explicit_inv": explicit_inv,
            "has_pedagogical_marker": has_pedagogical_marker,
            "wants_example": bool(re.search(r"\bejemplo\b", t)),
            "wants_analogy": bool(re.search(r"\b(?:analog[ií]a|met[aá]fora)\b", t)),
            "is_simplification": is_simplification_or_clarification_request(text)
        }
    return None


def extract_all_investigations_from_text(text: str) -> list[tuple[str, str]]:
    """
    Extrae todas las investigaciones de la NASA mencionadas en el texto de forma desambiguada.
    Retorna una lista de tuplas (investigation_name, psi_code).
    """
    if not text:
        return []
    normalized_text = normalize_speech_query(text).lower()
    sorted_projects = sorted(
        [(k, v) for k, v in NASA_PSI_PROJECTS.items() if not k.isdigit()],
        key=lambda x: len(x[0]),
        reverse=True
    )
    detected: list[tuple[str, str]] = []
    seen_names = set()
    for kw, (inv_name, psi_code, inv_desc) in sorted_projects:
        if re.search(r"\b" + re.escape(kw) + r"\b", normalized_text):
            if inv_name not in seen_names:
                seen_names.add(inv_name)
                detected.append((inv_name, psi_code))

    # Filtrar sub-alias (ej. BASS si BASS-II está presente; CFI si CFI-G está presente; etc.)
    final_detected = []
    for inv_name, psi_code in detected:
        if inv_name == "BASS" and "BASS-II" in seen_names:
            continue
        if inv_name == "CFI" and "CFI-G" in seen_names:
            continue
        if inv_name == "FLEX" and "FLEX-2" in seen_names:
            continue
        if inv_name == "SAFFIRE" and any(s.startswith("SAFFIRE-") for s in seen_names):
            continue
        if inv_name == "SAME" and "SAME-R" in seen_names:
            continue
        final_detected.append((inv_name, psi_code))

    return final_detected


def detect_inter_investigation_comparison(text: str) -> tuple[bool, list[str], str]:
    """
    Determina si la consulta pide una comparación entre diferentes investigaciones.
    Retorna (is_inter_comparison, detected_inv_names, comparison_mode)
    donde comparison_mode puede ser:
    - 'EXPLICIT_MULTIPLE': Cuando se nombran 2 o más investigaciones explícitamente (ej. BASS-II vs BRE).
    - 'CONTRAST_ALL': Cuando se pide comparar la investigación actual con otra/otras/las demás/el resto/una diferente
                      (comparativa general frente al catálogo de NASA PSI).
    - 'NONE': No es comparativa entre diferentes investigaciones.
    """
    if not text:
        return False, [], "NONE"

    q_lower = normalize_speech_query(text).lower()

    # 1. ¿Menciona explícitamente dos o más investigaciones distintas?
    all_invs = extract_all_investigations_from_text(q_lower)
    inv_names = [name for name, _ in all_invs]
    has_comparison_keywords = bool(re.search(
        r"\b(compara|comparar|comparacion|comparación|comparativa|diferencia|diferencias|versus|vs|frente\s+a|contraste|contrastar)\b",
        q_lower
    ))
    has_join_keywords = bool(re.search(r"\b(?:y|e|con|contra)\b", q_lower))

    if len(inv_names) >= 2 and (has_comparison_keywords or has_join_keywords):
        return True, inv_names, "EXPLICIT_MULTIPLE"

    # 2. ¿Pide comparar / contrastar la investigación actual con otra / otras / las demás / el resto / una diferente?
    is_anaphoric_other = bool(
        re.search(r"^(?:y\s+)?(?:otra|otro|otras|otros|dame\s+otra|dime\s+otra|muestra\s+otra|mu[eé]strame\s+otra|ver\s+otra|otra\s+m[aá]s|otra\s+investigaci[oó]n|otro\s+experimento|otro\s+ensayo)\??$", q_lower) or
        re.search(r"\b(?:y\s+de\s+otra|y\s+con\s+otra|cu[aá]l\s+otra|qu[eé]\s+otra)\??\b", q_lower)
    )
    is_contrast_others = bool(
        is_anaphoric_other or
        re.search(r"\b(?:entre\s+esta(?:\s+investigaci[oó]n)?\s+y\s+(?:otra[s]?|las\s+otra[s]?|las\s+dem[aá]s|el\s+resto|una\s+diferente|una\s+distinta))\b", q_lower) or
        re.search(r"\b(?:con|de|frente\s+a|vs)\s+(?:otra[s]?|las\s+otra[s]?|las\s+dem[aá]s|el\s+resto|una\s+diferente|una\s+distinta)(?:\s+investigaci[oó]n|\s+investigaciones)?\b", q_lower) or
        re.search(r"\b(?:esta(?:\s+investigaci[oó]n)?\s+(?:y|con|frente\s+a|vs)\s+(?:otra[s]?|las\s+otra[s]?|las\s+dem[aá]s|el\s+resto|una\s+diferente|una\s+distinta))\b", q_lower) or
        re.search(r"\b(?:diferencia[s]?|compar\w*)\s+(?:entre\s+)?esta(?:\s+investigaci[oó]n)?\s+(?:y\s+)?(?:otra[s]?|las\s+dem[aá]s|las\s+otras)(?:\s+investigaci[oó]n|\s+investigaciones)?\b", q_lower) or
        re.search(r"\bcu[aá]l\s+es\s+la\s+diferencia\s+(?:de\s+esta\s+investigaci[oó]n\s+con\s+otras?|entre\s+esta(?:\s+investigaci[oó]n)?\s+y\s+(?:las\s+otras|las\s+dem[aá]s|otra[s]?|el\s+resto))\b", q_lower) or
        re.search(r"\bcomparar?\s+(?:esta\s+investigaci[oó]n\s+)?con\s+(?:las\s+dem[aá]s|las\s+otras|otra[s]?|el\s+resto|una\s+diferente)\b", q_lower) or
        re.search(r"\b(?:gr[aá]fica\s+comparativa|comparativa|compara|comparar)\s+(?:entre\s+esta\s+investigaci[oó]n\s+y\s+una\s+diferente|con\s+otra\s+investigaci[oó]n|con\s+una\s+diferente|con\s+otra\s+distinta|con\s+otra)\b", q_lower) or
        re.search(r"\b(?:diferencia|diferencias)\s+con\s+otra(?:\s+investigaci[oó]n)?\b", q_lower)
    )

    if (has_comparison_keywords and is_contrast_others) or is_anaphoric_other:
        return True, inv_names, "CONTRAST_ALL"

    return False, inv_names, "NONE"


def is_anaphoric_experiment_chart_request(text: str) -> bool:
    """
    Detecta si el usuario pide una comparativa, gráfica comparativa o visualización
    específicamente de los experimentos o ensayos actualmente mostrados en pantalla / contexto previo.
    Ejemplos:
      - "Compara los experimentos."
      - "Compara los experimentos"
      - "Compara los ensayos"
      - "Compara los 3 experimentos"
      - "Compáralos"
      - "Compara estos"
      - "Una gráfica comparativa de los experimentos."
      - "Haz una gráfica comparativa de los experimentos"
      - "Gráfica comparativa de los ensayos."
      - "Gráfica de estos experimentos."
      - "Compara estos experimentos en una gráfica."
      - "Muéstrame una gráfica de ellos."
      - "Diferencias entre los experimentos"
    """
    if not text:
        return False
    t = normalize_speech_query(text).lower()

    # Excluir si pide comparar entre investigaciones completas (ej. 'entre esta investigación y otra')
    if re.search(r"\b(?:entre\s+(?:esta|dos)\s+investigaci|con\s+otra\s+investigaci|frente\s+a\s+otra\s+investigaci|otra\s+investigaci[oó]n|investigaciones\b.*?\b(?:otra|distinta|diferente))\b", t):
        return False

    has_chart_or_comp = bool(re.search(
        r"\b(grafica|gráfica|grafico|gráfico|chart|plot|diagrama|visualiza|visualizar|curva|comparativa|comparaci[oó]n|comparar?|compara|comp[aá]ralos?|contrasta|contrastar|diferencia[s]?)\b",
        t
    ))
    if not has_chart_or_comp:
        return False

    return bool(
        # "compara los experimentos", "comparar ensayos", "compara estas pruebas", "compara los 3 experimentos", "compara los resultados"
        re.search(r"\b(?:compara[r]?|comp[aá]ralos?|contrasta[r]?|diferencia[s]?|grafica|gr[aá]fica)\b.*?\b(?:los|las|estos|estas|dichos|dichas|esos|esas|\d+)?\s*(?:experimentos?|ensayos?|pruebas?|corridas?|casos?|resultados?)\b", t) or
        # "compara estos", "compáralos", "contrasta estos"
        re.search(r"\b(?:compara[r]?|comp[aá]ralos?|contrasta[r]?)\s+(?:estos|estas|aquellos|aquellas|ambos|los\s+dos|los\s+tres)\b", t) or
        # "de los experimentos", "entre los ensayos", "de ellos", "entre ellos", "entre estos"
        re.search(r"\b(?:de|entre)\s+(?:los|las|estos|estas|dichos|dichas|esos|esas)?\s*(?:experimentos?|ensayos?|pruebas?|corridas?|datos|resultados?)\b", t) or
        re.search(r"\b(?:de|entre)\s+(?:ellos|ellas|estos|estas|los\s+mismos|las\s+mismas|los\s+anteriores)\b", t) or
        re.search(r"\b(?:gr[aá]fica\s+comparativa|comparativa\s+en\s+gr[aá]fica|comparativa\s+interactiva)\b", t) or
        re.search(r"^(?:compara|comparar|comp[aá]ralos|contrasta|contrastar|comparativa)(?:\s+(?:por\s+favor|ahora))?[\.\?!]?$", t)
    )


def detect_contrast_current_vs_previous_experiments(text: str) -> bool:
    """
    Detecta si el usuario pide contrastar o diferenciar el experimento o llama actual
    con los experimentos previamente mencionados en la conversación.
    Ejemplos:
      - "¿Cuál es la diferencia de la llama de este experimento con la de los que me mencionaste anteriormente?"
      - "¿Qué diferencia tiene este experimento con los anteriores?"
      - "Compara esta llama con las que me mostraste antes"
      - "¿En qué se diferencia este ensayo con los que vimos?"
      - "¿Cómo se compara este experimento con los demás que me mencionaste?"
    """
    if not text:
        return False
    t = normalize_speech_query(text).lower()
    has_current_ref = bool(
        re.search(r"\b(?:de\s+)?(?:este|esta|dicho|dicha)\s+(?:experimento|ensayo|prueba|llama|caso)\b", t) or
        re.search(r"\b(?:la\s+llama\s+de\s+este\s+experimento|el\s+experimento\s+actual|este\s+[uú]ltimo|esta\s+[uú]ltima)\b", t)
    )
    has_contrast = bool(
        re.search(r"\b(diferencia|diferencias|distin\w*|compar\w*|frente\s+a|versus|vs|en\s+comparaci[oó]n|contraste|contrastar)\b", t)
    )
    has_previous_ref = bool(
        re.search(r"\b(?:con\s+(?:la\s+de\s+|el\s+de\s+)?(?:los|las)\s+)?(?:que\s+(?:me\s+)?(?:mencionaste|mostraste|dijiste|hablaste|presentaste|vimos|explicaste))\b", t) or
        re.search(r"\b(?:con\s+)?(?:los|las|de\s+los|de\s+las)\s+(?:anteriores|previos?|otros?|dem[aá]s)\b", t) or
        re.search(r"\b(?:anteriormente|antes)\b", t)
    )
    return has_contrast and (has_current_ref and has_previous_ref)


def detect_anaphoric_count_refinement(text: str) -> Optional[dict[str, Any]]:
    """
    Detecta si el usuario está realizando un refinamiento de cantidad o solicitud anafórica de los N principales
    sobre los resultados mostrados previamente (experimentos o investigaciones).
    Ejemplos:
      - "Muéstrame sólo los 3 principales."
      - "Muéstrame los 3 principales"
      - "Solo los 3 principales"
      - "Sólo los 3 principales"
      - "Los 3 principales"
      - "Solo los 3 mejores"
      - "Dame solo 3"
      - "Solo 3"
      - "Sólo 3"
      - "Muestra 3"
      - "Muéstrame 3"
      - "Solo quiero ver 3"
      - "Eran 3"
      - "Te pedí 3"
      - "Sólo te pedí dos"
      - "Solo 3 experimentos"
      - "Muéstrame 3 de ellos"
    """
    if not text:
        return None
    t = normalize_speech_query(text).lower()

    # Si menciona explícitamente un pilar (prevención, supresión, detección), delegar al extractor de pilares
    if re.search(r"\b(?:prevenci[oó]n|supresi[oó]n|detecci[oó]n|inflamab\w*)\b", t):
        return None

    # Si la consulta contiene condiciones físicas numéricas (ej. "10% de oxígeno", "101 kPa"),
    # se trata de una búsqueda de parámetros, NO de un refinamiento anafórico de cantidad.
    if re.search(r"\b\d+(?:\.\d+)?\s*%\s*(?:o2|ox[ií]geno|de\s+ox[ií]geno)?\b", t):
        return None
    if re.search(r"\b\d+(?:\.\d+)?\s*(?:kpa|atm|bar|psia|cm/s)\b", t):
        return None

    # Detectar cantidad
    match = (
        re.search(r"\b(?:s[oó]lo|solo|mu[eé]strame|muestra|dame|ver|enseña|ens[eé]ñame)?\s*(?:s[oó]lo|solo)?\s*(?:los|las)?\s*(\d+|una?|uno?|dos|tres|cuatro|cinco|seis)\s*(?:principales|mejores|m[aá]s\s+relevantes|primeros?|clave)?\b", t) or
        re.search(r"\b(?:te\s+ped[ií]|dije|te\s+dije|eran|quer[ií]a|ped[ií])\b.*?\b(\d+|una?|uno?|dos|tres|cuatro|cinco|seis)\b", t) or
        re.search(r"^(?:s[oó]lo|solo|eran|dije)?\s*(\d+|una?|uno?|dos|tres|cuatro|cinco|seis)\s*(?:nada\s+m[aá]s|por\s+favor)?\s*$", t)
    )
    if not match:
        return None

    words_to_num = {
        "un": 1, "una": 1, "uno": 1,
        "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6
    }
    raw_num = match.group(1).strip().lower()
    count = words_to_num.get(raw_num, int(raw_num) if raw_num.isdigit() else 3)

    target_type = None
    if re.search(r"\b(?:experimento\w*|ensayo\w*|prueba\w*|corrida\w*)\b", t):
        target_type = "experiments"
    elif re.search(r"\b(?:investigaci\w+|estudio\w*|proyecto\w*)\b", t):
        target_type = "investigations"

    # Verificar que haya una señal clara de refinamiento/selección anafórica
    is_refinement = bool(
        re.search(r"\b(s[oó]lo|solo|principal\w*|mejor\w*|relevante\w*|primero\w*|clave|de\s+ellos|de\s+ellas|de\s+esos|de\s+esas|ped[ií]|dije|eran)\b", t) or
        re.search(r"^(?:mu[eé]strame|muestra|dame|ver)\s+(?:s[oó]lo|solo|los|las)?\s*\d+\b", t) or
        re.search(r"^(?:los|las)\s+\d+\s+(?:principales|mejores)\b", t)
    )

    if not is_refinement and not target_type:
        return None

    return {
        "count": count,
        "is_refinement": True,
        "target_type": target_type
    }


def extract_user_intents(question: str) -> dict[str, Any]:
    """Extrae las intenciones interactivas del usuario."""
    q_norm = normalize_speech_query(question)
    q_lower = q_norm.lower()
    is_inter_comp, comp_invs, comp_mode = detect_inter_investigation_comparison(question)
    return {
        "is_inter_investigation_comparison": is_inter_comp,
        "inter_comparison_invs": comp_invs,
        "inter_comparison_mode": comp_mode,
        "is_anaphoric_experiment_chart_request": is_anaphoric_experiment_chart_request(question),
        "is_contrast_current_vs_previous_experiments": detect_contrast_current_vs_previous_experiments(question),
        "anaphoric_count_refinement": detect_anaphoric_count_refinement(question),
        "investigation_classification_inquiry": is_investigation_classification_inquiry(question),
        "is_each_investigation_experiment_request": is_each_investigation_experiment_request(question),
        "pillar_experiments_request": detect_pillar_experiments_request(question),
        "pillar_investigations_request": is_pillar_investigations_request(question),
        "tier_investigations_request": detect_tier_investigations_request(question),
        "pedagogical_clarification": detect_pedagogical_or_ordinal_clarification(question),
        "is_simplification_request": is_simplification_or_clarification_request(question),
        "is_pillars_explanation_request": is_pillars_explanation_request(question),
        "is_filters_explanation_request": is_filters_explanation_request(question),
        "data_intelligence_inquiry": detect_data_intelligence_inquiry(question),
        "is_priority_explanation_request": is_priority_explanation_request(question),
        "is_app_guide_request": is_app_guide_request(question),
        "is_chart_request": bool(re.search(r"\b(grafica|gráfica|grafico|gráfico|chart|plot|diagrama|visualiza|curva)\b", q_lower)),
        "is_deepen_single_investigation": bool(
            re.search(r"\b(?:profundic(?:es|e|en|ar)?|detall(?:a|ar|es|en)|h[aá]blame\s+m[aá]s|cu[eé]ntame\s+m[aá]s|m[aá]s\s+informaci[oó]n|enf[oó]cate|espec[ií]fica)\b.*?\b(?:en\s+)?(?:una\s+(?:sola\s+)?(?:de\s+(?:ellas|esas|las\s+investigaciones|los\s+experimentos))|un\s+solo|alguna|esa|este|esta)\b", q_lower) or
            re.search(r"\b(?:una\s+sola\s+de\s+(?:esas|ellas|las)\s+(?:investigaciones|pruebas|experimentos))\b", q_lower) or
            re.search(r"\bprofundic(?:es|e|en|ar)\s+en\s+una\b", q_lower) or
            re.search(r"\b(?:h[aá]blame|cu[eé]ntame|expl[ií]came)\s+de\s+una\s+(?:sola|de\s+ellas|de\s+esas)\b", q_lower)
        ),
        "is_experiment_search": bool(re.search(r"\b(proyectos?|experimentos?|ensayos?)\s+que\s+(?:tengan|cumplan|sean|arman|posean)\b", q_lower)) or bool(re.search(r"\b(centrarme|buscar|encontrar|filtrar)\s+(?:en\s+)?(?:proyectos?|experimentos?|ensayos?)\b", q_lower)),
        "is_summary_of_shown_experiments": bool(
            (
                re.search(r"\b(?:mini\s+)?resumen\b", q_lower) and
                re.search(r"\b(?:experimentos?|ensayos?|proyectos?|cada\s+uno|mostraste|mostrando|muestras|coinciden|tratan)\b", q_lower)
            ) or
            re.search(r"\b(?:explica|expliques|explicame|explícame|cuentame|cuéntame|describeme|descríbeme|detalle|detalla)\b.*?\b(?:cada\s+uno|los\s+experimentos|estos\s+experimentos|los\s+ensayos|estos\s+ensayos|que\s+me\s+(?:est[aá]s\s+mostrando|mostraste|muestras))\b", q_lower) or
            re.search(r"\b(?:de\s+qu[eé]\s+tratan|qu[eé]\s+significan|para\s+qu[eé]\s+sirven|qu[eé]\s+son)\b.*?\b(?:estos|los)\s+(?:experimentos|ensayos|proyectos)\b", q_lower) or
            re.search(r"\bpor\s+qu[eé]\s+(?:coinciden|salieron)\b", q_lower) or
            re.search(r"\b(?:estos|los)\s+experimentos\s+que\s+me\s+(?:est[aá]s\s+mostrando|mostraste|muestras)\b", q_lower) or
            re.search(r"\bcomo\s+(?:un\s+)?(?:mini\s+)?resumen\b", q_lower) or
            re.search(r"\bexpl[ií]came\s+cada\s+uno\b", q_lower) or
            re.search(r"\bexpliques\s+cada\s+uno\b", q_lower)
        ),
        "is_career_link": is_career_or_discipline_connection_requested(question),
        "is_comparison": bool(re.search(r"\b(compara|comparar|comparacion|comparación|diferencia|diferencias|versus|vs|frente a)\b", q_lower)),
        "is_weakness_query": bool(re.search(r"\b(debilidad|debilidades|limitacion|limitaciones|fortalecer|mejorar|carencia|fallas)\b", q_lower)),
        "is_finalize_request": bool(re.search(r"\b(finalizar|terminar|cerrar|acabar|adios|adiós|bye)\s*(?:el\s*)?(?:chat|sesion|sesión)?\b", q_lower)),
        "is_pdf_report_request": bool(re.search(r"\b(pdf|reporte|informe|descarga|descargar|generar\s+pdf|dame\s+el\s+pdf|quiero\s+el\s+pdf|pasa\s+el\s+pdf|manda\s+el\s+pdf|documento\s+pdf|descargar\s+reporte)\b", q_lower)),
        "is_report_affirmation": bool(
            re.search(r"^(si|sí|claro|por favor|genera|generar|descargar|confirmo|crea el pdf|dame el pdf|dale|ok|de acuerdo)\b", q_lower) and
            not re.search(r"\b(pero|aunque|quiero\s+que|explica|resumen|experimento|ensayo)\b", q_lower)
        ) or bool(re.search(r"\b(generar\s+pdf|dame\s+el\s+pdf|quiero\s+el\s+pdf|descargar\s+reporte|crea\s+el\s+reporte)\b", q_lower)),
        "is_report_declined": bool(re.search(r"\b(no|no gracias|paso|as[ií] est[aá] bien|cerrar|cancelar|adi[oó]s|bye|para nada|ninguno)\b", q_lower)),
        "is_simulation_request": bool(re.search(r"\b(simul(?:a|ar|aci[oó]n|ador|emos)?|3d|llama\s*3d|ver\s+fuego|ver\s+llamas?|mostr\w*\s+(?:la\s+|las\s+|una\s+)?llamas?|como\s+arde|c[oó]mo\s+arde)\b", q_lower)),
        "is_greeting": is_greeting_only(question),
        "is_area_declaration": is_area_or_onboarding_declaration(question),
        "is_fragment_or_noise": is_fragment_or_noise(question)
    }


def is_greeting_only(text: str) -> bool:
    """Detecta si el mensaje es únicamente un saludo o cortesía (ej. 'hola', 'holi', 'buenos días', 'qué tal')."""
    t = text.lower().strip()
    t_clean = re.sub(r"[¿?¡!.,;:()\-_]", "", t).strip()
    t_normalized = re.sub(r"\b(marie\s+)?curie\b", "", t_clean).strip()
    greetings = [
        "hola", "holi", "holis", "buenas", "buenos dias", "buenos días", "buenas tardes", "buenas noches",
        "saludos", "hey", "hello", "hi", "que tal", "qué tal", "como estas", "cómo estás"
    ]
    if t_clean in greetings or t_normalized in greetings:
        return True
    for g in greetings:
        if (t_clean.startswith(g) or t_normalized.startswith(g)) and len(t_clean.split()) <= 4 and not any(k in t_clean for k in ["oxigeno", "oxígeno", "fuego", "llama", "nasa", "pmma", "algodon", "algodón", "experimento"]):
            return True
    return False


def is_area_or_onboarding_declaration(text: str) -> bool:
    """Detecta si el usuario está declarando o respondiendo cuál es su área, especialidad o rol."""
    # Si contiene una pregunta, solicitud de información o de utilidad, NUNCA es onboarding
    t = text.lower().strip()
    if any(q_word in t for q_word in [
        "?", "¿", "cómo", "como", "qué", "que", "cuál", "cual", "para qué", "para que",
        "me gustaría saber", "quisiera saber", "podría", "podria", "puede", "sirve",
        "aporta", "aportar", "útil", "util", "explica", "cuéntame", "dime", "háblame"
    ]):
        return False

    # Si contiene verbos de acción ("muéstrame", "ver", "listar") o menciona experimentos/ensayos/proyectos, NO es onboarding
    if re.search(r"\b(mu[eé]str\w*|mostr\w*|dame|ver|listar?|busc\w*|filtr\w*|experimento\w*|ensayo\w*|prueba\w*|corrida\w*|cat[aá]logo|grafic\w*|simul\w*)\b", t):
        return False

    # Si el usuario está solicitando conectar o relacionar experimentos con su área, NO es onboarding
    if is_career_or_discipline_connection_requested(text):
        return False

    t = text.lower().strip()
    t_clean = re.sub(r"[¿?¡!.,;:()\-_]", "", t).strip()

    # Si contiene identificadores de proyectos NASA o códigos PSI/fonéticos, es una consulta científica
    if re.search(r"\b(psi|psy|pci|nasa|cfi-g|cfig|bre|bass|flex|saffire|same|e-field|efield)\b", t_clean):
        return False

    # Si el usuario formula una petición de información ("cuéntame", "dime", "explica", "háblame", etc.)
    if re.search(r"\b(cu[eé]ntame|dime|explica|expl[ií]came|h[aá]blame|quiero\s+saber|qu[eé]\s+es|qu[eé]\s+son|c[oó]mo\s+es)\b", t_clean):
        return False

    patterns = [
        r"^(estoy\s+)?(especializad[oa]\s+(?:en\s+)?)",
        r"^(mi\s+)?(?:[aá]rea|especialidad|carrera|profesi[oó]n|campo)\s+(?:es\s+|de\s+|en\s+)",
        r"^(trabajo|laboro|estudio|investigo)\s+(?:en\s+|como\s+)",
        r"^(soy\s+)?(docente|profesor|profesora|maestr[oa]|estudiante|alumno|alumna|investigador|investigadora|qu[ií]mic[oa]|f[ií]sic[oa]|ingenier[oa])\b",
        r"^(en\s+el\s+[aá]rea\s+de\s+)",
        r"^(en\s+)?(?:lo\s+que\s+es\s+)?(?:el\s+[aá]rea\s+de\s+)?(qu[ií]mica|f[ií]sica|docencia|investigaci[oó]n|carrera|estudiantil|computaci[oó]n|materiales|medicina)",
        r"^(docencia|estudiantil|carrera|investigaci[oó]n|qu[ií]mica|f[ií]sica|ingenier[ií]a)$"
    ]
    for p in patterns:
        if re.search(p, t_clean):
            return True
    disc = detect_user_discipline(text)
    if disc and len(t_clean.split()) <= 8:
        if not re.search(r"\b(pasa|ocurre|arde|quema|prende|compara|cu[aá]l|c[oó]mo|qu[eé]\s+es|por\s+qu[eé]|grafica|ensayo|experimento|ox[ií]geno|flujo)\b", t_clean):
            return True
    return False


def is_fragment_or_noise(text: str) -> bool:
    """Detecta si el texto es un fragmento truncado, ruido de audio o palabras vacías sin sentido físico."""
    t = text.lower().strip()
    t_clean = re.sub(r"[¿?¡!.,;:()\-_]", "", t).strip()
    if len(t_clean) < 3:
        return True
    noise_phrases = [
        "estoy", "estoy especia", "estoy especializa",
        "todos", "todos los", "todos los dias", "todos los días",
        "el", "la", "los", "las", "un", "una", "de", "en", "para", "por",
        "si", "no", "bueno", "pues", "a ver", "probando", "hola si", "1 2 3", "probando probando"
    ]
    if t_clean in noise_phrases:
        return True
    return False


def is_combustion_science_inquiry(text: str, conditions: DetectedConditions) -> bool:
    """Verifica si el mensaje contiene una consulta de combustión, física, seguridad o experimentos NASA."""
    if detect_tier_investigations_request(text):
        return True

    # Si es una consulta conceptual de la plataforma (pilares, filtros, prioridades), NO forzar búsqueda de ensayos cuantitativos
    if is_pillars_explanation_request(text) or is_filters_explanation_request(text) or is_priority_explanation_request(text):
        return False

    if detect_pedagogical_or_ordinal_clarification(text):
        return True

    if (
        conditions.investigation or conditions.investigation_psi_id or
        conditions.fuel or conditions.oxygen_percentage is not None or
        conditions.gravity_level or conditions.flow_velocity is not None or
        conditions.pressure_kpa is not None or conditions.outcome_filter or conditions.pressure_level or conditions.safety_pillar
    ):
        return True
    t = normalize_speech_query(text).lower()
    science_keywords = [
        "fuego", "llama", "flama", "incendio", "combustion", "combustión", "ard", "quem", "prend",
        "apag", "extinc", "extinción", "oxigeno", "oxígeno", "microgravedad", "gravedad", "gravedad cero",
        "flujo", "viento", "presion", "presión", "temperatura", "humo", "radiacion", "radiación",
        "ignicion", "ignición", "pmma", "algodon", "algodón", "acrilico", "acrílico", "polimero", "polímero",
        "propano", "metano", "etileno", "etano", "butano", "combustible", "quemador", "bass", "cir", "flex", "bre", "slice",
        "cfi-g", "cfig", "saffire", "e-field", "efield", "same",
        "nasa", "psi", "espacio", "iss", "estacion", "estación", "nave", "modulo", "módulo", "astronauta",
        "limite", "límite", "seguridad", "experimento", "ensayo", "compar", "grafic", "investigacion", "investigación"
    ]
    for kw in science_keywords:
        if re.search(r"\b" + re.escape(kw) + r"\b", t):
            return True
    return False


def extract_conditions_from_text(
    question: str,
    overrides: Optional[dict[str, Any]] = None
) -> DetectedConditions:
    """
    Analiza la consulta en lenguaje natural, tolerando expresiones coloquiales,
    preguntas vagas y términos cualitativos (ej: "oxigeno d bajo porcentaje al igual que el flujo").
    Extrae variables de combustión distinguiendo explícitas de inferidas.
    """
    text_lower = normalize_speech_query(question)
    # Normalizar contracciones coloquiales comunes ("d bajo" -> "de bajo")
    normalized_text = re.sub(r"\bd\s+", "de ", text_lower)
    items: list[ConditionItem] = []

    detected_investigation: Optional[str] = None
    detected_psi_id: Optional[str] = None
    detected_fuel: Optional[str] = None
    detected_o2: Optional[float] = None
    detected_o2_level: Optional[str] = None
    detected_gravity: Optional[str] = None
    detected_flow: Optional[str] = None
    detected_flow_level: Optional[str] = None
    detected_pressure: Optional[float] = None
    detected_pressure_level: Optional[str] = None
    detected_outcome: Optional[str] = None
    detected_pillar: Optional[str] = None

    # 0. Detección de Investigación Oficial NASA / Código PSI
    psi_match = re.search(r"\b(?:investigaci[oó]n|proyecto|misi[oó]n|ensayo)?\s*(?:nasa\s+)?psi\s*[-_\s]?\s*(\d+)\b", normalized_text)
    if psi_match:
        num = psi_match.group(1)
        if num in NASA_PSI_PROJECTS:
            inv_name, psi_code, inv_desc = NASA_PSI_PROJECTS[num]
            detected_investigation = inv_name
            detected_psi_id = psi_code
            items.append(ConditionItem(variable="investigation", value=f"{inv_name} ({psi_code})", source="user"))
        else:
            detected_investigation = f"PSI-{num}"
            detected_psi_id = f"PSI-{num}"
            items.append(ConditionItem(variable="investigation", value=f"PSI-{num}", source="user"))

    if not detected_investigation:
        sorted_projects = sorted(
            [(k, v) for k, v in NASA_PSI_PROJECTS.items() if not k.isdigit()],
            key=lambda x: len(x[0]),
            reverse=True
        )
        for kw, (inv_name, psi_code, inv_desc) in sorted_projects:
            if re.search(r"\b" + re.escape(kw) + r"\b", normalized_text):
                detected_investigation = inv_name
                detected_psi_id = psi_code
                items.append(ConditionItem(variable="investigation", value=f"{inv_name} ({psi_code})", source="user"))
                break

    if not detected_investigation:
        num_match = re.search(r"\b(?:investigaci[oó]n|proyecto|experimento|ensayo|psi)\s+(\d+)\b", normalized_text)
        if num_match:
            num = num_match.group(1)
            if num in NASA_PSI_PROJECTS:
                inv_name, psi_code, inv_desc = NASA_PSI_PROJECTS[num]
                detected_investigation = inv_name
                detected_psi_id = psi_code
                items.append(ConditionItem(variable="investigation", value=f"{inv_name} ({psi_code})", source="user"))

    # 1. Detección de Combustible / Material
    for pattern, normalized_fuel in KNOWN_FUELS.items():
        if re.search(r"\b" + re.escape(pattern) + r"\b", normalized_text):
            detected_fuel = normalized_fuel
            items.append(ConditionItem(variable="fuel", value=normalized_fuel, source="user"))
            break

    # 2. Detección de Concentración de Oxígeno (% O2) - Numérico o Cualitativo
    # Priorizar coincidencia explícitamente vinculada a oxígeno/O2
    o2_match = re.search(r"(\d+(?:\.\d+)?)\s*(?:%|por ciento)?\s*(?:de\s*)?(?:o2|ox[ií]geno|oxygen)\b", normalized_text)
    if not o2_match:
        o2_match = re.search(r"\b(?:o2|ox[ií]geno|oxygen)\s*(?:al|de|:|del)?\s*(\d+(?:\.\d+)?)\s*%", normalized_text)
    if not o2_match:
        o2_match = re.search(r"\b(?:o2|ox[ií]geno|oxygen)\s*(?:al|de|:|del)?\s*(\d+(?:\.\d+)?)\b", normalized_text)
    if not o2_match:
        o2_match = re.search(r"(\d+(?:\.\d+)?)\s*(?:%|por ciento)\s*(?:de\s*)?(?:o2|ox[ií]geno|oxygen)?", normalized_text)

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

    # 3. Detección de Gravedad (con prioridad anti-falsos positivos para "fuera de la tierra")
    if re.search(r"\b(?:fuera|lejos|no|distinto|apartado)\s+de\s+(?:la\s+)?tierra\b", normalized_text) or \
       re.search(r"\bfuera\s+del\s+planeta\b", normalized_text) or \
       re.search(r"\bno\s+en\s+(?:la\s+)?tierra\b", normalized_text):
        detected_gravity = "Microgravity"
        items.append(ConditionItem(variable="gravity_level", value="Microgravity", source="user"))
    else:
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
        if re.search(r"\b(sin flujo|no flow|quiescent|quieto|quieta|estancado|cero flujo|sin aire|sin viento|aire quieto|aire estancado|sin ventilaci[oó]n)\b", normalized_text):
            detected_flow = "0 cm/s (Quiescent)"
            detected_flow_level = "zero"
            items.append(ConditionItem(variable="flow_velocity", value=detected_flow, source="user"))
        elif re.search(r"\b(flujo bajo|low flow|flujo lento|poco flujo|flujo de bajo|bajo flujo|flujo d bajo|poco aire|brisa leve|aire lento|viento suave)\b", normalized_text) or \
             re.search(r"\bflujo\b.*?\b(bajo|lento|poco|escaso|m[ií]nimo)\b", normalized_text):
            detected_flow = "Low (< 5 cm/s)"
            detected_flow_level = "low"
            items.append(ConditionItem(variable="flow_velocity", value=detected_flow, source="user"))
        elif re.search(r"\b(flujo alto|high flow|ventilaci[oó]n forzada|mucho flujo|fuerte flujo|mucho aire|fuerte viento|aire r[aá]pido|ventarr[oó]n|fuerte corriente)\b", normalized_text):
            detected_flow = "High (> 15 cm/s)"
            detected_flow_level = "high"
            items.append(ConditionItem(variable="flow_velocity", value=detected_flow, source="user"))
        else:
            flow_num = re.search(r"(\d+(?:\.\d+)?)\s*(?:cm/s|cms|cm\/s)", normalized_text)
            if flow_num:
                detected_flow = f"{flow_num.group(1)} cm/s"
                items.append(ConditionItem(variable="flow_velocity", value=detected_flow, source="user"))

    # 5. Detección de Presión (kPa / atm / psia / cualitativa)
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

    # Detección cualitativa de presión (media, baja, alta)
    if not detected_pressure:
        if re.search(r"\b(?:presi[oó]n\s+(?:media|moderada|est[aá]ndar|normal|ambiente|ambiental)|(?:media|moderada|est[aá]ndar|normal)\s+presi[oó]n)\b", normalized_text):
            detected_pressure = 101.35
            detected_pressure_level = "medium"
            items.append(ConditionItem(variable="pressure_kpa", value=101.35, source="inferred"))
            items.append(ConditionItem(variable="pressure_level", value="Media (~101.35 kPa)", source="inferred"))
        elif re.search(r"\b(?:presi[oó]n\s+(?:baja|reducida|m[ií]nima|hipob[aá]rica)|(?:baja|reducida|m[ií]nima|hipob[aá]rica)\s+presi[oó]n)\b", normalized_text):
            detected_pressure = 70.33
            detected_pressure_level = "low"
            items.append(ConditionItem(variable="pressure_kpa", value=70.33, source="inferred"))
            items.append(ConditionItem(variable="pressure_level", value="Baja (<= 70.33 kPa)", source="inferred"))
        elif re.search(r"\b(?:presi[oó]n\s+(?:alta|elevada|m[aá]xima)|(?:alta|elevada|m[aá]xima)\s+presi[oó]n)\b", normalized_text):
            detected_pressure = 150.0
            detected_pressure_level = "high"
            items.append(ConditionItem(variable="pressure_kpa", value=150.0, source="inferred"))
            items.append(ConditionItem(variable="pressure_level", value="Alta (>= 150 kPa)", source="inferred"))

    # 6. Detección de Comportamiento / Tasa de Combustión deseada
    if re.search(r"\b(combusti[oó]n\s+baja|baja\s+combusti[oó]n|quema\s+lenta|llama\s+d[eé]bil|autoextinci[oó]n|se\s+apague|extinguirse|extinci[oó]n|extinguida|apagada)\b", normalized_text):
        detected_outcome = "extinguished"
        items.append(ConditionItem(variable="outcome_filter", value="extinguished", source="user"))
    elif re.search(r"\b(combusti[oó]n\s+sostenida|quema\s+continua|mantenerse\s+encendido|sostenerse|llama\s+estable|sostenida|estable)\b", normalized_text):
        detected_outcome = "sustained"
        items.append(ConditionItem(variable="outcome_filter", value="sustained", source="user"))
    elif re.search(r"\b(combusti[oó]n\s+inestable|inestabilidad|llama\s+oscilante|oscilatoria|inestable)\b", normalized_text):
        detected_outcome = "unstable"
        items.append(ConditionItem(variable="outcome_filter", value="unstable", source="user"))

    # 7. Detección de Pilar de Seguridad
    if detected_investigation:
        inv_up = detected_investigation.upper()
        if any(x in inv_up for x in ["BASS", "FLEX", "PSI-25", "PSI-26", "PSI-68", "PSI-69"]):
            detected_pillar = "Suppression"
        elif any(x in inv_up for x in ["SAME", "DAFT", "SPICE", "PSI-101", "PSI-102"]):
            detected_pillar = "Detection"
        else:
            detected_pillar = "Prevention & Flammability"
        items.append(ConditionItem(variable="safety_pillar", value=detected_pillar, source="derived"))
    elif not is_pillars_explanation_request(question):
        for term, pillar in SAFETY_PILLAR_MAP.items():
            if re.search(r"\b" + re.escape(term) + r"\b", normalized_text):
                if term in ("fuego", "flama", "llama", "incendio", "extinción", "extinguir", "humo"):
                    if not re.search(r"\b(?:pilar|seguridad|categor[ií]a|eje|investigaci[oó]n)\b", normalized_text):
                        continue
                detected_pillar = pillar
                items.append(ConditionItem(variable="safety_pillar", value=pillar, source="user"))
                break

    # 8. Aplicar Overrides del usuario si existen
    if overrides:
        if "investigation" in overrides and overrides["investigation"]:
            detected_investigation = str(overrides["investigation"])
            items = [i for i in items if i.variable != "investigation"]
            items.append(ConditionItem(variable="investigation", value=detected_investigation, source="user"))
        if "investigation_psi_id" in overrides and overrides["investigation_psi_id"]:
            detected_psi_id = str(overrides["investigation_psi_id"])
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
        if "pressure_level" in overrides and overrides["pressure_level"]:
            detected_pressure_level = str(overrides["pressure_level"])
        if "outcome_filter" in overrides and overrides["outcome_filter"]:
            detected_outcome = str(overrides["outcome_filter"])
        if "safety_pillar" in overrides and overrides["safety_pillar"]:
            detected_pillar = str(overrides["safety_pillar"])
            items = [i for i in items if i.variable != "safety_pillar"]
            items.append(ConditionItem(variable="safety_pillar", value=detected_pillar, source="user"))

    # Extraer conteo solicitado de experimentos si aplica
    req_exp_req = detect_pillar_experiments_request(question)
    req_count = req_exp_req.get("count") if req_exp_req else None
    if not req_count:
        count_m = (
            re.search(r"\b(\d+|una?|uno?|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez)\s+(?:de\s+(?:los\s+|estos\s+|sus\s+|ellas\s+|ellos\s+)?)?(?:experimento\w*|ensayo\w*|prueba\w*|corrida\w*)\b", normalized_text) or
            re.search(r"\b(?:mu[eé]str\w*|mostr\w*|dame|ver|ense[ñn]\w*)\s+(\d+|una?|uno?|dos|tres|cuatro|cinco|seis)\b", normalized_text)
        )
        if count_m:
            w2n = {"un": 1, "una": 1, "uno": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7, "ocho": 8, "nueve": 9, "diez": 10}
            val_s = count_m.group(1).lower().strip()
            req_count = w2n.get(val_s, int(val_s) if val_s.isdigit() else None)

    return DetectedConditions(
        investigation=detected_investigation,
        investigation_psi_id=detected_psi_id,
        fuel=detected_fuel,
        oxygen_percentage=detected_o2,
        oxygen_level=detected_o2_level,
        pressure_kpa=detected_pressure,
        pressure_level=detected_pressure_level,
        flow_velocity=detected_flow,
        flow_level=detected_flow_level,
        gravity_level=detected_gravity,
        outcome_filter=detected_outcome,
        safety_pillar=detected_pillar,
        requested_count=req_count,
        items=items
    )
