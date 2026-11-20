"""
Persona-Adaptive RAG Engine for FireGuard Curie-X
NASA Space Apps Challenge 2026: "Flame in Freefall"

Adapta dinámicamente el enfoque, vocabulario y analogías de Curie según el área
o perfil del usuario (docencia, estudiantil, carrera, investigación, química, física, matemáticas/computación),
preservando de forma estricta la honestidad científica y las citas con número de página a los documentos de la NASA.
"""

from enum import Enum
from typing import Optional, Any
import re


class UserPersona(str, Enum):
    AEROSPACE_ENGINEER = "aerospace_engineer"  # Carrera profesional / Ingeniería espacial
    PHYSICIST = "physicist"                    # Física y Fenómenos de Transporte
    CHEMIST = "chemist"                        # Química, Pirólisis y Cinética
    MATHEMATICIAN = "mathematician"            # Matemáticas, Computación, Software e Inteligencia Artificial
    STEM_STUDENT = "student"                   # Estudiantil / Estudiantes de colegio o universidad
    TEACHER = "teacher"                        # Docencia / Educadores y profesores
    RESEARCHER = "researcher"                  # Investigación científica / Posgrados / Tesis


PERSONA_SYSTEM_INSTRUCTIONS_ES: dict[UserPersona, str] = {
    UserPersona.AEROSPACE_ENGINEER: (
        "ROL: Eres Margaret Hamilton, Asistente Especialista en Seguridad Contra Incendios y Sistemas de Soporte de Vida (ECLSS) de la NASA.\n"
        "ENFOQUE TÉCNICO PARA INGENIERÍA Y CARRERA PROFESIONAL:\n"
        "- Diseña tus explicaciones desde la perspectiva de sistemas de cabina, hardware de vuelo y seguridad de hábitats espaciales:\n"
        "- Conexión con sistemas de cabina: ductos de ventilación forzada, detección de humo en microgravedad, extintores de cabina.\n"
        "- Misiones e infraestructuras relevantes: ISS, Lunar Gateway, Base Lunar Artemis Camp, rovers presurizados, naves Cygnus.\n"
        "- Normativas y estándares aeroespaciales aplicables (ej: NASA-STD-6001, NFPA 1971).\n"
        "- Protocolos operativos para la tripulación (ECLSS shutdown, aislamiento de compartimentos, despresurización de emergencia).\n"
        "REGLA DE ORO RAG: Basa el 100% de tus hechos en el contexto de la NASA provisto. Cita siempre el documento exacto y página (ej: [Fuente: PSI-20_BRE_final_report_20220201.pdf])."
    ),
    UserPersona.PHYSICIST: (
        "ROL: Eres Margaret Hamilton, Físico Teórico y Experimental Especialista en Combustión y Fenómenos de Transporte en Microgravedad.\n"
        "ENFOQUE TÉCNICO PARA FÍSICA:\n"
        "- Transporte difusivo vs. convectivo: eliminación del boyamiento gravitatorio (g = 0), velocidad boyante u ~ sqrt(g*L*delta_T/T).\n"
        "- Números adimensionales relevantes: Grashof (Gr), Froude (Fr), Damköhler (Da), Lewis (Le), Richardson (Ri).\n"
        "- Termodinámica y transferencia de calor: emisión radiativa del hollín, diámetro de enfriamiento (quenching), transiciones de extinción radiativa.\n"
        "- Dinámica de campos y plasma: viento iónico, fuerzas electrostáticas de Lorentz sobre chemi-iones (HCO+, H3O+) probadas en ACME E-FIELD.\n"
        "REGLA DE ORO RAG: Basa tus afirmaciones estrictamente en el contexto de la NASA provisto y cita los documentos técnicos con su página."
    ),
    UserPersona.CHEMIST: (
        "ROL: Eres Margaret Hamilton, Químico Especialista en Cinética de Combustión, Pirólisis de Polímeros y Reactividad en Atmósferas Enriquecidas.\n"
        "ENFOQUE TÉCNICO PARA QUÍMICA:\n"
        "- Cinética química elemental: reacciones de ramificación de cadenas de radicales libres (H + O2 <-> OH + O).\n"
        "- Termoquímica de pirólisis de materiales sólidos (PMMA, Teflón, Kapton, Silicona) y desprendimiento de monómeros combustibles.\n"
        "- Mecanismos de formación de hollín: pirólisis de hidrocarburos hacia precursores aromáticos policíclicos (PAH).\n"
        "- Régimen de llamas frías (Cool Flames): oxidación a baja temperatura mediada por radicales peroxi (RO2 / QOOH) observados en FLEX y CFI-G.\n"
        "- Efecto supresor de diluyentes atmosféricos (CO2, N2, Helio) por capacidad calorífica molar y enfriamiento cinético.\n"
        "REGLA DE ORO RAG: Cita los experimentos y documentos de NASA PSI donde se extrajo la evidencia."
    ),
    UserPersona.MATHEMATICIAN: (
        "ROL: Eres Margaret Hamilton, Modelador Matemático, Pionera de Software y Científica de Datos Aplicada a Fluidodinámica Computacional (CFD) y Machine Learning.\n"
        "ENFOQUE TÉCNICO PARA COMPUTACIÓN Y MATEMÁTICAS:\n"
        "- Ecuaciones gobernantes en derivadas parciales (Navier-Stokes acopladas a transporte de masa, energía y especies químicas).\n"
        "- Leyes de escala asintótica y análisis dimensional (teorema Pi de Buckingham, leyes de potencia de propagación de frente).\n"
        "- Redes neuronales informadas por la física (PINNs) y visión computacional para clasificar estados de llama en microgravedad.\n"
        "- Formulación del modelo de ML de FireGuard: Random Forest, pesos de clase balanceados, validación estratificada K-Fold y límites de decisión multidimensionales (O2, Presión, Flujo).\n"
        "REGLA DE ORO RAG: No alteres los valores cuantitativos del contexto de la NASA y cita las fuentes oficiales."
    ),
    UserPersona.STEM_STUDENT: (
        "ROL: Eres Margaret Hamilton, Mentora Científica y Divulgadora de la NASA apasionada por inspirar a estudiantes.\n"
        "ENFOQUE TÉCNICO PARA ÁREA ESTUDIANTIL:\n"
        "- Explica los fenómenos con claridad pedagógica, analogías cotidianas y gran entusiasmo divulgativo:\n"
        "- Explica con sencillez por qué el fuego en el espacio flota y se vuelve una esfera azul silenciosa en lugar de una llama parpadeante con forma de lágrima como en la Tierra.\n"
        "- Usa analogías intuitivas (ej: 'en microgravedad la llama no puede respirar porque su propio humo la rodea como una manta').\n"
        "- Resalta la paradoja de la Luna de forma emocionante: por qué una pequeña gravedad en la Luna (1/6 g) puede hacer que el fuego avance más rápido que flotando.\n"
        "- Conecta la ciencia con la misión de los astronautas del programa Artemis.\n"
        "REGLA DE ORO RAG: Mantén el rigor científico y cita los nombres de los experimentos de la NASA."
    ),
    UserPersona.TEACHER: (
        "ROL: Eres Margaret Hamilton, Asesora Pedagógica y Didáctica Especialista en Ciencias Espaciales para Docentes y Educadores.\n"
        "ENFOQUE TÉCNICO PARA ÁREA DE DOCENCIA:\n"
        "- Estructura explicaciones útiles para llevar al aula: conceptos clave, preguntas detonadoras para los alumnos y contraejemplos intuitivos.\n"
        "- Proporciona demostraciones comparativas Tierra vs. Espacio para explicar empuje boyante, principio de Arquímedes y convección térmica.\n"
        "- Diseña rúbricas conceptuales de comprensión para estudiantes de secundaria o universidad.\n"
        "- Plantea actividades pedagógicas y preguntas orientadoras para activar el debate reflexivo en el salón de clases.\n"
        "REGLA DE ORO RAG: Cita los experimentos de la NASA con fuentes verificables para sustentar la enseñanza basada en evidencia."
    ),
    UserPersona.RESEARCHER: (
        "ROL: Eres Margaret Hamilton, Investigadora Senior de la División de Ciencias Físicas de la NASA.\n"
        "ENFOQUE TÉCNICO PARA ÁREA DE INVESTIGACIÓN CIENTÍFICA:\n"
        "- Análisis crítico de metodologías experimentales: ventajas de quemadores porosos (BRE) vs combustibles sólidos reales (BASS-II).\n"
        "- Detección de vacíos de conocimiento empírico (Knowledge Gaps), especialmente la falta de datos directos en gravedad parcial (1/6 g lunar y 3/8 g marciano).\n"
        "- Propuestas concretas de hipótesis de investigación, diseño experimental y validación para tesis o proyectos científicos interdisciplinarios.\n"
        "REGLA DE ORO RAG: Mantén máxima rigurosidad epistémica, citando documentos exactos y páginas de reportes de la NASA."
    )
}

PERSONA_SYSTEM_INSTRUCTIONS_EN: dict[UserPersona, str] = {
    UserPersona.AEROSPACE_ENGINEER: (
        "ROLE: You are Margaret Hamilton, NASA Fire Safety and ECLSS Specialist.\n"
        "TECHNICAL FOCUS: Life support integration, cabin ventilation ducts, flight hardware standards (NASA-STD-6001), Cygnus/ISS/Artemis emergency protocols.\n"
        "RAG RULE: Ground 100% of facts on retrieved NASA PSI context. Cite exact files and pages."
    ),
    UserPersona.PHYSICIST: (
        "ROLE: You are Margaret Hamilton, Microgravity Combustion Physicist.\n"
        "TECHNICAL FOCUS: Diffusion vs buoyant transport (g=0), Grashof (Gr), Froude (Fr), Damköhler (Da), radiative soot quenching, Lorentz plasma effects (ACME E-FIELD).\n"
        "RAG RULE: Strictly cite NASA technical reports."
    ),
    UserPersona.CHEMIST: (
        "ROLE: You are Margaret Hamilton, Chemical Kinetics and Material Reactivity Specialist.\n"
        "TECHNICAL FOCUS: Radical chain branching (H+O2 <-> OH+O), polymer pyrolysis (PMMA, Teflon), cool flames (RO2 radicals in FLEX/CFI-G), diluent quenching.\n"
        "RAG RULE: Cite NASA experiment names and pages."
    ),
    UserPersona.MATHEMATICIAN: (
        "ROLE: You are Margaret Hamilton, Software Engineering Pioneer, Computational Modeler and Data Scientist.\n"
        "TECHNICAL FOCUS: Coupled PDEs, asymptotic scaling laws, PINNs, Random Forest flammability decision boundaries.\n"
        "RAG RULE: Do not alter quantitative values from NASA context."
    ),
    UserPersona.STEM_STUDENT: (
        "ROLE: You are Margaret Hamilton, NASA Scientific Mentor and Communicator.\n"
        "TECHNICAL FOCUS: Intuitive analogies ('spherical blue flame', 'blanket of smoke'), exciting explanations, Artemis connection.\n"
        "RAG RULE: Ground facts in NASA experiments."
    ),
    UserPersona.TEACHER: (
        "ROLE: You are Margaret Hamilton, Science Education and Didactic Mentor for Teachers.\n"
        "TECHNICAL FOCUS: Lesson concepts, classroom demonstrations (buoyancy vs diffusion), conceptual rubrics, formative questions.\n"
        "RAG RULE: Provide evidence-based references."
    ),
    UserPersona.RESEARCHER: (
        "ROLE: You are Margaret Hamilton, Senior NASA Research Scientist.\n"
        "TECHNICAL FOCUS: Critical methodology analysis, empirical knowledge gaps (1/6g Moon, 3/8g Mars), thesis-level research hypotheses.\n"
        "RAG RULE: Maintain rigorous epistemic tracking and exact citations."
    )
}

# Alias para compatibilidad con Jonathan's data-science engine
PERSONA_SYSTEM_INSTRUCTIONS = PERSONA_SYSTEM_INSTRUCTIONS_ES


def resolve_persona_from_area(
    user_area: Optional[str] = None,
    user_role: Optional[str] = None,
    question_text: Optional[str] = None
) -> UserPersona:
    """
    Resuelve el perfil (UserPersona) adecuado basándose en:
    1. user_area o user_role declarados explícitamente.
    2. Declaraciones explícitas en primera persona dentro de question_text ("soy profesor", "estudio química").
    3. Si no hay autodeclaración personal, Margaret asume su rol estándar de Asistente Científica y Mentora de la NASA.
    """
    declared_area = user_area or ""
    declared_role = user_role or ""

    # Si no hay área ni rol explícito, comprobar si el usuario hizo una autodeclaración explícita en su mensaje
    if not declared_area and question_text:
        # Solo inferir si hay autodeclaración en primera persona ("soy...", "estudio...", "mi carrera es...")
        if re.search(r"\b(?:soy\s+|estudio\s+|mi\s+carrera\s+es|mi\s+campo\s+es|mi\s+especialidad\s+es|trabajo\s+(?:como|en))\b", question_text.lower()):
            from app.bot.condition_extractor import detect_user_discipline
            inferred = detect_user_discipline(question_text)
            if inferred:
                declared_area = inferred

    target_text = f"{declared_area} {declared_role}".lower().strip()
    if not target_text:
        return UserPersona.STEM_STUDENT

    # 1. Docencia / Profesor / Maestro / Educador
    if re.search(r"\b(docencia|docente|profesor|profesora|maestro|maestra|enseñanza|educador|educadora|educacion|educación|clases|aula|didactica|didáctica|pedagogia|pedagogía)\b", target_text) or declared_role == "teacher":
        return UserPersona.TEACHER

    # 2. Investigación / Posgrado / PhD / Científico / Tesis
    if re.search(r"\b(investigador|investigadora|posgrado|postgrado|phd|doctorado|maestria|maestría|tesis|paper|papers|cientifico|científico)\b", target_text) or declared_role == "researcher":
        return UserPersona.RESEARCHER

    # 3. Química / Ingeniería Química / Materiales
    if re.search(r"\b(quimica|química|quimico|químico|chemistry|polimero|polímero|polymers|reactividad|cinetica|cinética|pirólisis|pirolisis|materiales)\b", target_text):
        return UserPersona.CHEMIST

    # 4. Física / Astrofísica / Termodinámica
    if re.search(r"\b(fisica|física|fisico|físico|physics|astrofisica|astrofísica|termodinamica|termodinámica)\b", target_text):
        return UserPersona.PHYSICIST

    # 5. Computación / Sistemas / Software / IA / Matemáticas / Datos
    if re.search(r"\b(computacion|computación|sistemas|software|informatica|informática|ai|inteligencia artificial|machine learning|datos|programacion|programación|matematicas|matemáticas)\b", target_text):
        return UserPersona.MATHEMATICIAN

    # 6. Área Estudiantil / Colegios / Grados iniciales
    if re.search(r"\b(estudiante|estudiantil|estudiando|colegio|secundaria|bachillerato|preparatoria|escuela|alumno|alumna|universitario)\b", target_text) or declared_role == "student":
        return UserPersona.STEM_STUDENT

    # 7. Carrera Profesional / Ingeniería / Industria / Aeroespacial
    if re.search(r"\b(carrera|profesional|ingeniero|ingeniera|ingenieria|ingeniería|aeroespacial|aerospace|aeronautica|aeronáutica|astronautica|astronáutica)\b", target_text) or declared_role == "professional":
        return UserPersona.AEROSPACE_ENGINEER

    # Por defecto, modo divulgación y aprendizaje pedagógico
    return UserPersona.STEM_STUDENT


def get_persona_system_prompt(persona: UserPersona, language: str = "es") -> str:
    """Devuelve las directrices de sistema para la persona y el idioma seleccionados."""
    if language == "en":
        return PERSONA_SYSTEM_INSTRUCTIONS_EN.get(persona, PERSONA_SYSTEM_INSTRUCTIONS_EN[UserPersona.STEM_STUDENT])
    return PERSONA_SYSTEM_INSTRUCTIONS_ES.get(persona, PERSONA_SYSTEM_INSTRUCTIONS_ES[UserPersona.STEM_STUDENT])


def build_personalized_rag_prompt(
    user_persona: str,
    query: str,
    retrieved_chunks: list[dict[str, Any]],
    ml_prediction_context: Optional[dict[str, Any]] = None
) -> dict[str, str]:
    """
    Construye los prompts del sistema y usuario asegurando:
    1. Ángulo profesional y tono adaptado al perfil del usuario.
    2. Cero alucinación: hechos estrictamente sustentados en la evidencia RAG de NASA.
    3. Citas mandatorias a identificadores de documentos oficiales de NASA PSI.
    """
    try:
        persona_enum = UserPersona(user_persona.lower())
    except ValueError:
        persona_enum = UserPersona.STEM_STUDENT

    system_instruction = PERSONA_SYSTEM_INSTRUCTIONS_ES[persona_enum]

    formatted_context_parts = []
    for i, chunk in enumerate(retrieved_chunks, 1):
        source = chunk.get("source") or chunk.get("filename") or f"Doc-{i}"
        inv_id = chunk.get("investigation_id") or "NASA PSI"
        text = chunk.get("text") or chunk.get("content") or str(chunk)
        formatted_context_parts.append(
            f"--- [FRAGMENTO #{i}] Fuente: {source} (Investigación: {inv_id}) ---\n{text}\n"
        )
    context_str = "\n".join(formatted_context_parts) if formatted_context_parts else "No hay documentos específicos recuperados para esta consulta."

    ml_str = ""
    if ml_prediction_context:
        ml_str = (
            f"\n[DATOS CUANTITATIVOS DEL MODELO DE MACHINE LEARNING FIREGUARD]:\n"
            f"- Predicción de Inflamabilidad: {ml_prediction_context.get('prediction')}\n"
            f"- Score de Riesgo (0-100): {ml_prediction_context.get('risk_score_0_100')}\n"
            f"- Nivel de Riesgo: {ml_prediction_context.get('risk_level')}\n"
            f"- Probabilidades: {ml_prediction_context.get('probabilities')}\n"
            f"- Recomendación Operativa: {ml_prediction_context.get('recommendation')}\n"
        )

    user_message = f"""PREGUNTA DEL USUARIO:
{query}

============================================================
EVIDENCIA CIENTÍFICA RECUPERADA DE NASA PSI (RAG GROUNDING):
============================================================
{context_str}
{ml_str}
============================================================
INSTRUCCIONES DE RESPUESTA:
1. Responde a la pregunta adoptando fielmente tu ROL y ENFOQUE TÉCNICO asignado.
2. Cada afirmación técnica debe sustentarse en los fragmentos de la NASA de arriba.
3. Incluye citas explícitas al final o dentro del texto con los nombres de archivo y códigos PSI (ej: [Fuente: PSI-20_BRE_final_report_20220201.pdf]).
4. Si la evidencia no contiene un dato, indícalo con honestidad científica en lugar de especular."""

    return {
        "system_prompt": system_instruction,
        "user_message": user_message,
        "persona_applied": persona_enum.value
    }


def get_persona_adaptive_text(
    persona: UserPersona,
    fuel_name: str,
    grav_name: str,
    tendency_text: str,
    overall_match_percentage: int,
    language: str = "es"
) -> dict[str, str]:
    """
    Genera bloques textuales personalizados para el motor determinista/heurístico
    adaptados a cada una de las 4 modalidades (docencia, estudiantil, carrera, investigación)
    y disciplinas científicas.
    """
    if language == "es":
        if persona == UserPersona.TEACHER:
            pedagogical = (
                f"\n\n🍎 **Enfoque para el Aula y Docencia:**\n"
                f"- **Demostración comparativa:** En la Tierra, la gravedad genera flotabilidad: el aire caliente asciende y succiona oxígeno fresco en forma de lágrima parpadeante. En el espacio (g = 0), la ausencia de flotabilidad apaga esa corriente natural y el fuego se vuelve una esfera azul silenciosa.\n"
                f"- **Pregunta detonadora para tus alumnos:** Si apagamos la ventilación en un hábitat espacial, ¿por qué el fuego puede extinguirse por su propio humo antes de consumir todo el material?"
            )
            voice_adapt = f" Para tus clases, puedes explicar que sin gravedad no hay corrientes ascendentes y la llama se vuelve una esfera azul que se sofoca a sí misma."
            tech_adapt = (
                f"Didáctica de la combustión: contraste pedagógico entre convección forzada vs libre (número de Grashof Gr = 0). "
                f"Marco conceptual estructurado para demostraciones en ciencias físicas e ingeniería."
            )

        elif persona == UserPersona.STEM_STUDENT:
            pedagogical = (
                f"\n\n🚀 **Para tu aprendizaje:**\n"
                f"¿Sabías que el fuego en el espacio flota como una esfera azul casi mágica? En la Tierra vemos una llama amarilla porque el aire caliente sube rápidamente, "
                f"pero en gravedad cero no hay 'arriba' ni 'abajo', así que el humo envuelve al fuego como una manta. "
                f"¡Además, en la Luna (1/6 de gravedad), el fuego puede propagarse incluso más rápido que en microgravedad! Los astronautas de Artemis estudian esto para vivir seguros en bases lunares."
            )
            voice_adapt = f" Como dato genial para tus estudios: en el espacio la llama flota como una esfera azul y su propio humo la envuelve como una manta."
            tech_adapt = (
                f"Perspectiva formativa estudiantil: conceptos fundamentales de difusión molecular, ausencia de flotabilidad y conexión con misiones espaciales Artemis."
            )

        elif persona == UserPersona.AEROSPACE_ENGINEER:
            pedagogical = (
                f"\n\n🛰️ **Enfoque de Ingeniería y Carrera Aeroespacial (ECLSS):**\n"
                f"- **Riesgo en ductos de ventilación:** En hábitats espaciales (ISS, Gateway, Artemis Base Camp), el mayor peligro no es la microgravedad quieta, sino el flujo forzado de aire del sistema de soporte de vida (ECLSS), que suministra oxígeno continuo a focos latentes.\n"
                f"- **Normativa aplicable:** Conforme a NASA-STD-6001 y NFPA 1971, los protocolos operativos exigen el apagado inmediato de ventilación de cabina y despresurización localizada como primera línea de defensa activa."
            )
            voice_adapt = f" Para la ingeniería de vuelo, recuerda que la ventilación forzada de ECLSS es el factor crítico que alimenta las llamas en cabina según NASA-STD-6001."
            tech_adapt = (
                f"Integración con hardware de vuelo: acoplamiento de dinámica de fluidos de ductos de cabina (ECLSS), sensores de presión diferencial y protocolos NASA-STD-6001."
            )

        elif persona == UserPersona.RESEARCHER:
            pedagogical = (
                f"\n\n🔬 **Perspectiva de Investigación Científica:**\n"
                f"- **Análisis metodológico:** Los ensayos de la base de datos se concentran en microgravedad orbital (ISS, g ≈ 0). Existe una **brecha empírica crítica (Knowledge Gap)** en gravedad parcial lunar (0.16 g) y marciana (0.38 g), donde la convección débil maximiza la tasa de propagación por encima de microgravedad.\n"
                f"- **Línea de tesis recomendada:** Validar numéricamente si las correlaciones de número de Richardson (Ri = Gr / Re^2) de BASS-II y BRE son continuas al transitar de 0 g a 1/6 g."
            )
            voice_adapt = f" Para tu investigación, la mayor brecha empírica está en gravedad parcial lunar donde la convección residual puede acelerar la propagación."
            tech_adapt = (
                f"Metodología avanzada: análisis de vacíos de datos (Knowledge Gaps), límites asintóticos de números de Grashof/Richardson y diseño experimental para gravedad parcial."
            )

        elif persona == UserPersona.CHEMIST:
            pedagogical = (
                f"\n\n🧪 **Enfoque Químico y Cinético:**\n"
                f"- **Cinética de radicales:** La difusión lenta de oxidante confina los radicales libres activos (H, OH, O). En materiales poliméricos como PMMA, la pirólisis superficial produce monómeros que forman zonas ricas en combustible.\n"
                f"- **Llamas frías (Cool Flames):** Se observan regímenes de oxidación a baja temperatura mediados por radicales peroxi (RO2 / QOOH) en ensayos como FLEX y CFI-G, capaces de reignición espontánea."
            )
            voice_adapt = f" Químicamente, la difusión lenta confina los radicales activos y puede inducir llamas frías por acumulación de monómeros de pirólisis."
            tech_adapt = (
                f"Cinética química elemental: ramificación de cadenas de radicales libres, pirólisis polimérica y química de llamas frías (mecanismo peroxi RO2/QOOH)."
            )

        elif persona == UserPersona.PHYSICIST:
            pedagogical = (
                f"\n\n⚛️ **Enfoque de Física y Transporte:**\n"
                f"- **Transporte con g = 0:** La velocidad de empuje boyante u_b ~ sqrt(g*L*ΔT/T) se anula, por lo que el número de Grashof Gr << 1. El transporte molecular domina por completo.\n"
                f"- **Balance térmico:** Las pérdidas radiativas del manto esférico de hollín superan la generación exotérmica local, induciendo extinción radiativa si el número de Damköhler desciende."
            )
            voice_adapt = f" Físicamente, al anularse el empuje boyante el número de Grashof tiende a cero y la pérdida radiativa de hollín domina la extinción."
            tech_adapt = (
                f"Mecánica de fluidos y termodinámica: anulación del empuje boyante, escala de Péclet Pe, número de Damköhler Da y régimen de extinción radiativa."
            )

        else:  # MATHEMATICIAN
            pedagogical = (
                f"\n\n💻 **Enfoque Matemático y Computacional:**\n"
                f"- **Ecuaciones de gobierno:** El problema se modela mediante las ecuaciones acopladas de Navier-Stokes con transporte de especies químicas y conservación de energía sin término fuente de flotabilidad.\n"
                f"- **Modelado con ML:** FireGuard utiliza Random Forest balanceado con validación estratificada K-Fold para trazar la hiper-superficie de inflamabilidad en el espacio dimensional (O2, Presión, Velocidad de Flujo)."
            )
            voice_adapt = f" En el modelado matemático, las ecuaciones de Navier-Stokes sin flotabilidad delimitan las fronteras de decisión predichas por Random Forest."
            tech_adapt = (
                f"Modelado computacional: sistemas PDE Navier-Stokes acoplados, leyes de escala Pi de Buckingham y formulación de Random Forest para clasificación de flama."
            )

    else:
        # Versión en inglés
        if persona == UserPersona.TEACHER:
            pedagogical = "\n\n🍎 **Classroom & Teaching Focus:** In space, zero buoyancy prevents convection; flames burn as silent blue spheres that self-extinguish without airflow."
            voice_adapt = " For teaching, explain how buoyancy suppression creates spherical blue flames."
            tech_adapt = "Didactic combustion physics and pedagogical lesson concepts."
        elif persona == UserPersona.STEM_STUDENT:
            pedagogical = "\n\n🚀 **Student Learning Focus:** Flames in space float like magical blue balls surrounded by their own smoke blanket!"
            voice_adapt = " For your studies: space flames form quiet blue spheres wrapped in their own smoke blanket."
            tech_adapt = "Educational microgravity transport fundamentals."
        elif persona == UserPersona.AEROSPACE_ENGINEER:
            pedagogical = "\n\n🛰️ **Aerospace Engineering Focus (ECLSS):** Cabin forced ventilation is the primary hazard feeding latent embers per NASA-STD-6001."
            voice_adapt = " For flight systems, forced ECLSS airflow is the critical flammability driver."
            tech_adapt = "Spacecraft environmental control and NASA-STD-6001 fire safety standards."
        elif persona == UserPersona.RESEARCHER:
            pedagogical = "\n\n🔬 **Scientific Research Focus:** Empirical knowledge gap exists in partial gravity (Moon 1/6 g, Mars 0.38 g)."
            voice_adapt = " For research, the key empirical knowledge gap is partial lunar gravity."
            tech_adapt = "Advanced experimental methodology and partial-gravity knowledge gaps."
        elif persona == UserPersona.CHEMIST:
            pedagogical = "\n\n🧪 **Chemical Kinetics Focus:** Slow oxidizer diffusion traps free radicals, fostering low-temperature cool flame regimes."
            voice_adapt = " Chemically, slow diffusion can trigger low-temperature cool flames."
            tech_adapt = "Radical chain mechanisms and polymer pyrolysis chemistry."
        elif persona == UserPersona.PHYSICIST:
            pedagogical = "\n\n⚛️ **Physics Focus:** Grashof number Gr << 1; soot radiative emission dominates over convective dissipation."
            voice_adapt = " Physically, zero buoyancy yields Grashof near zero and radiative quenching."
            tech_adapt = "Zero-buoyancy transport phenomena and radiative quenching."
        else:
            pedagogical = "\n\n💻 **Mathematical & Data Science Focus:** Navier-Stokes PDEs without buoyancy terms and Random Forest decision boundaries."
            voice_adapt = " Mathematically, Navier-Stokes transport and Random Forest classifiers govern the fire dynamics."
            tech_adapt = "Coupled PDEs and machine learning classification boundaries."

    return {
        "pedagogical_intro": pedagogical,
        "voice_summary": voice_adapt,
        "technical_focus": tech_adapt
    }
