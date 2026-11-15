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

    "99": ("SAFFIRE-II", "PSI-99", "Spacecraft Fire Safety - II (SAFFIRE-II)"),
    "psi-99": ("SAFFIRE-II", "PSI-99", "Spacecraft Fire Safety - II (SAFFIRE-II)"),
    "psi 99": ("SAFFIRE-II", "PSI-99", "Spacecraft Fire Safety - II (SAFFIRE-II)"),
    "saffire": ("SAFFIRE-II", "PSI-99", "Spacecraft Fire Safety (SAFFIRE)"),
    "saffire-ii": ("SAFFIRE-II", "PSI-99", "Spacecraft Fire Safety - II (SAFFIRE-II)"),
    "saffire ii": ("SAFFIRE-II", "PSI-99", "Spacecraft Fire Safety - II (SAFFIRE-II)"),

    "101": ("SAME-R", "PSI-101", "Smoke Aerosol Measurement Experiment - Reflight (SAME-R)"),
    "psi-101": ("SAME-R", "PSI-101", "Smoke Aerosol Measurement Experiment - Reflight (SAME-R)"),
    "psi 101": ("SAME-R", "PSI-101", "Smoke Aerosol Measurement Experiment - Reflight (SAME-R)"),
    "same-r": ("SAME-R", "PSI-101", "Smoke Aerosol Measurement Experiment - Reflight (SAME-R)"),
    "samer": ("SAME-R", "PSI-101", "Smoke Aerosol Measurement Experiment - Reflight (SAME-R)"),

    "102": ("SAME", "PSI-102", "Smoke Aerosol Measurement Experiment (SAME)"),
    "psi-102": ("SAME", "PSI-102", "Smoke Aerosol Measurement Experiment (SAME)"),
    "psi 102": ("SAME", "PSI-102", "Smoke Aerosol Measurement Experiment (SAME)"),
    "same": ("SAME", "PSI-102", "Smoke Aerosol Measurement Experiment (SAME)")
}

SPANISH_SPOKEN_NUMBERS = {
    "ciento cincuenta y nueve": "159",
    "ciento cincuenta y ocho": "158",
    "ciento dos": "102",
    "ciento uno": "101",
    "noventa y nueve": "99",
    "sesenta y nueve": "69",
    "sesenta y ocho": "68",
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
    """Identifica el área o disciplina de trabajo/estudio del usuario."""
    text_lower = text.lower()

    # 1. Detección por declaraciones explícitas ("soy de química", "soy estudiante de computación", etc.)
    if re.search(r"\b(?:soy\s+(?:de\s+)?|estudio\s+|mi\s+campo\s+es\s+|mi\s+carrera\s+es\s+)(?:la\s+)?qu[ií]mic[ao]s?\b", text_lower):
        return "Química y Cinética"
    if re.search(r"\b(?:soy\s+(?:de\s+)?|estudio\s+|mi\s+campo\s+es\s+|mi\s+carrera\s+es\s+)(?:ingenier[ií]a\s+en\s+)?(?:computaci[oó]n|sistemas|inform[aá]tica|software|ia)\b", text_lower):
        return "Ingeniería en Computación / IA"
    if re.search(r"\b(?:soy\s+(?:de\s+)?|estudio\s+|mi\s+campo\s+es\s+|mi\s+carrera\s+es\s+)(?:ciencia\s+de\s+)?materiales?\b", text_lower):
        return "Ciencia de Materiales e Ingeniería"
    if re.search(r"\b(?:soy\s+(?:de\s+)?|estudio\s+|mi\s+campo\s+es\s+|mi\s+carrera\s+es\s+)f[ií]sic[ao]s?\b", text_lower):
        return "Física y Astrofísica"
    if re.search(r"\b(?:soy\s+(?:de\s+)?|estudio\s+|mi\s+campo\s+es\s+|mi\s+carrera\s+es\s+)(?:docente|profesor[a]?|maestr[ao]|educaci[oó]n)\b", text_lower):
        return "Docencia y Educación"

    # 2. Búsqueda por prioridades en el diccionario temático
    for area_name, keywords in DISCIPLINE_PATTERNS.items():
        for kw in keywords:
            if re.search(r"\b" + re.escape(kw) + r"\b", text_lower):
                return area_name

    # 3. Mención de 'investigación' solo si se refiere a sí mismo, no a un proyecto de la NASA
    if re.search(r"\b(?:hago|en\s+mi|trabajo\s+en)\s+investigaci[oó]n\b", text_lower):
        return "Investigación Científica"

    return None


def is_career_or_discipline_connection_requested(question: str) -> bool:
    """Detecta si el usuario pide vincular los experimentos/física con su carrera, área o docencia."""
    q_lower = question.lower()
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


def extract_user_intents(question: str) -> dict[str, bool]:
    """Extrae las intenciones interactivas del usuario."""
    q_norm = normalize_speech_query(question)
    q_lower = q_norm.lower()
    return {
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
        "is_simulation_request": bool(re.search(r"\b(simul(?:a|ar|aci[oó]n|ador|emos)?|3d|llama\s*3d|ver\s+fuego|ver\s+llama|como\s+arde|c[oó]mo\s+arde)\b", q_lower)),
        "is_greeting": is_greeting_only(question),
        "is_area_declaration": is_area_or_onboarding_declaration(question),
        "is_fragment_or_noise": is_fragment_or_noise(question)
    }


def is_greeting_only(text: str) -> bool:
    """Detecta si el mensaje es únicamente un saludo o cortesía (ej. 'hola', 'buenos días', 'qué tal')."""
    t = text.lower().strip()
    t_clean = re.sub(r"[¿?¡!.,;:()\-_]", "", t).strip()
    greetings = [
        "hola", "buenos dias", "buenos días", "buenas tardes", "buenas noches",
        "saludos", "hey", "hello", "hi", "que tal", "qué tal", "como estas", "cómo estás", "buenas"
    ]
    if t_clean in greetings:
        return True
    for g in greetings:
        if t_clean.startswith(g) and len(t_clean.split()) <= 3 and not any(k in t_clean for k in ["oxigeno", "oxígeno", "fuego", "llama", "nasa", "pmma", "algodon", "algodón", "experimento"]):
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

    if not detected_investigation:
        for kw, (inv_name, psi_code, inv_desc) in NASA_PSI_PROJECTS.items():
            if not kw.isdigit() and re.search(r"\b" + re.escape(kw) + r"\b", normalized_text):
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
    for term, pillar in SAFETY_PILLAR_MAP.items():
        if re.search(r"\b" + re.escape(term) + r"\b", normalized_text):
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
        items=items
    )
