import re
import json
import logging
from typing import Optional, Any

from app.core.config import settings
from app.schemas.assistant import (
    DetectedConditions,
    EvidenceSummaryItem,
    Claim,
    DocumentCitation,
    UIAction,
    ResearchIdea,
    AssistantAskResponse
)
from app.bot.rag_persona_engine import (
    resolve_persona_from_area,
    get_persona_system_prompt,
    get_persona_adaptive_text,
    UserPersona
)

logger = logging.getLogger(__name__)


def generate_research_ideas_for_area(
    user_area: Optional[str],
    evidences: list[EvidenceSummaryItem],
    conditions: DetectedConditions,
    language: str = "es"
) -> list[ResearchIdea]:
    """Genera propuestas de investigación y puentes interdisciplinarios según la carrera/área del usuario."""
    if not user_area:
        return []

    area_lower = user_area.lower()
    ideas: list[ResearchIdea] = []

    # 1. Ingeniería en Computación / Sistemas / IA / Software
    if any(k in area_lower for k in ["computacion", "computación", "sistemas", "informatica", "informática", "software", "ai", "artificial"]):
        if language == "es":
            ideas.append(
                ResearchIdea(
                    title="Modelado Predictivo de Extinción de Llama con Redes Neuronales Informadas por la Física (PINNs)",
                    target_area=user_area,
                    problem_statement="Predecir el momento exacto de autoextinción por asfixia radiativa sin resolver costosas simulaciones Navier-Stokes en tiempo real dentro de una nave espacial.",
                    methodology="Entrenar una arquitectura PINN utilizando los datos de temperatura de quemador y concentración de O2 del experimento ACME BRE (PSI-20) e incorporando las ecuaciones de difusión molecular como función de pérdida.",
                    nasa_connection="Utiliza directamente las series temporales de 43 ensayos de BRE y datos de BASS-II para validar la precisión del modelo subrogado."
                )
            )
            ideas.append(
                ResearchIdea(
                    title="Sistema de Visión por Computadora para Detección de Capas Esféricas de Hollín en Baja Luminosidad",
                    target_area=user_area,
                    problem_statement="Las llamas en microgravedad son casi invisibles (azules tenues o esferas oscuras de hollín) y engañan a los detectores ópticos convencionales de humo basados en flotabilidad.",
                    methodology="Algoritmo de segmentación semántica (YOLO / Mask R-CNN optimizado para Edge-AI) que procese video en el CIR de la ISS para clasificar en tiempo real si una llama se encuentra estable, inestable o en proceso de extinción.",
                    nasa_connection="Aplica sobre las secuencias de imagen y cámaras de alta velocidad de los experimentos BASS-II y CFI-G de la NASA."
                )
            )
        else:
            ideas.append(
                ResearchIdea(
                    title="Physics-Informed Neural Networks (PINNs) for Microgravity Flame Extinction Prediction",
                    target_area=user_area,
                    problem_statement="Predict radiative flame extinction in real-time inside spacecraft habitats without heavy CFD compute.",
                    methodology="Train a PINN surrogate model on ACME BRE burner temperature and oxygen data with conservation equations in loss.",
                    nasa_connection="Trained and validated on NASA PSI-20 BRE and BASS-II flight trials."
                )
            )

    # 2. Química / Ingeniería Química
    elif any(k in area_lower for k in ["quimica", "química", "chemistry", "quimico", "químico"]):
        if language == "es":
            ideas.append(
                ResearchIdea(
                    title="Cinética de Oxidación a Baja Temperatura y Llamas Frías en Hidrocarburos Gaseosos",
                    target_area=user_area,
                    problem_statement="Comprender por qué las llamas continúan ardiendo a temperaturas de 600 K - 800 K sin quimioluminiscencia visible en microgravedad, representando un riesgo invisible de reignición.",
                    methodology="Simulación cinética en Cantera con mecanismos detallados (USC Mech / San Diego) analizando la isomerización de radicales peroxi (RO2 -> QOOH) bajo condiciones de transporte puramente difusivo.",
                    nasa_connection="Se fundamenta en los datos de llamas frías obtenidos en el experimento ACME CFI-G (PSI-159) en la Estación Espacial Internacional."
                )
            )
            ideas.append(
                ResearchIdea(
                    title="Evaluación de Nuevos Supresores Químicos de Flama No Halogenados para Atmósferas Enriquecidas",
                    target_area=user_area,
                    problem_statement="En hábitats lunares con 34% de oxígeno y baja presión (8.2 psia), el CO2 convencional es ineficiente y tóxico para la tripulación.",
                    methodology="Modelado cinético de captura de radicales libres H y OH mediante compuestos organofosforados o nieblas microfinas inertizadas con nitrógeno.",
                    nasa_connection="Permite superar la limitación observada en BASS y BRE donde las concentraciones de O2 elevadas sostienen llamas incluso con ventilación apagada."
                )
            )

    # 3. Ciencia de Materiales / Ingeniería de Materiales
    elif any(k in area_lower for k in ["material", "materiales", "polimero", "polímero", "polymer"]):
        if language == "es":
            ideas.append(
                ResearchIdea(
                    title="Cinética de Pirólisis y Degradación Térmica de PMMA en Régimen de Transporte Difusivo Puro",
                    target_area=user_area,
                    problem_statement="Los ensayos de inflamabilidad en Tierra (NASA STD-6001 Test 1) no reproducen la acumulación de calor radiativo que ocurre en microgravedad sobre la superficie del polímero.",
                    methodology="Acoplar calorimetría de cono (Cone Calorimeter) con las curvas de flujo de calor del Burning Rate Emulator (BRE) para crear un mapa de inflamabilidad intrínseco independiente de la gravedad.",
                    nasa_connection="Resuelve directamente la brecha metodológica descrita en el reporte final de BRE (PSI-20) y los ensayos BASS-II."
                )
            )

    # 4. Estudiantes (General / Colegios / Grados iniciales)
    elif any(k in area_lower for k in ["estudiante", "colegio", "secundaria", "bachillerato", "preparatoria"]):
        if language == "es":
            ideas.append(
                ResearchIdea(
                    title="Simulador Educativo Interactivo del Comportamiento de una Vela en Microgravedad vs Tierra",
                    target_area=user_area,
                    problem_statement="Divulgar por qué las llamas en el espacio son esféricas y azules en lugar de alargadas y amarillas debido a la ausencia de corrientes de convección ascendente.",
                    methodology="Desarrollo de una maqueta virtual interactiva usando Python o Scratch que permita a los estudiantes cambiar la gravedad y ver cómo cambia la forma de la llama.",
                    nasa_connection="Basado en los principios de combustión por difusión observados en los experimentos BRE y BASS de la NASA."
                )
            )

    return ideas


def extract_experiment_weaknesses(evidences: list[EvidenceSummaryItem], language: str = "es") -> list[str]:
    """Genera un análisis honesto de las debilidades de los experimentos analizados y cómo fortalecerlos."""
    weaknesses = []
    invs = {e.investigation for e in evidences if e.investigation}

    if "BRE" in invs or any("BRE" in e.experiment_name for e in evidences):
        if language == "es":
            weaknesses.append(
                "Debilidad de ACME BRE (PSI-20): Emula materiales sólidos (como PMMA o Nylon) inyectando gases (etileno o metano) a través de un quemador de cobre poroso. No reproduce la regresión física del sólido ni la formación de carbonizado (char). Cómo fortalecerlo: Cruzar sus datos de flujo térmico con pruebas de combustión de muestras sólidas reales en BASS-II."
            )
        else:
            weaknesses.append(
                "Weakness in ACME BRE (PSI-20): Emulates solid fuels by burning gaseous fuels through porous burners. It lacks actual surface regression and charring. How to strengthen: Cross-reference heat flux with real solid burns from BASS-II."
            )

    if "BASS-II" in invs or "BASS" in invs or any("BASS" in e.experiment_name for e in evidences):
        if language == "es":
            weaknesses.append(
                "Debilidad de BASS / BASS-II (PSI-25/26): Las muestras eran pequeñas tiras planas (de 1 a 2 cm de ancho), por lo que los efectos de borde del soporte disipan calor y pueden acelerar la extinción prematura. Cómo fortalecerlo: Ensayos a mayor escala como el proyecto Saffire para estudiar la propagación en materiales dimensionalmente continuos."
            )
        else:
            weaknesses.append(
                "Weakness in BASS / BASS-II: Fuel strips were narrow (1-2 cm wide), leading to boundary heat losses. How to strengthen: Scale tests to continuous geometry as performed in NASA Saffire."
            )

    if not weaknesses:
        if language == "es":
            weaknesses.append(
                "Limitación general: Todos los ensayos fueron en microgravedad (caída libre orbital en ISS, g ≈ 0) o en Tierra (1 g). No existen datos empíricos intermedios para gravedad lunar (1/6 g) o marciana (0.38 g). Cómo fortalecerlo: Vuelos parabólicos con aceleración calibrada o centrífugas espaciales."
            )
        else:
            weaknesses.append(
                "General limitation: Tests were performed in microgravity (ISS, g ≈ 0) or Earth (1 g). Zero partial-gravity data exists for Moon (1/6 g) or Mars (0.38 g). How to strengthen: Calibrated parabolic flights and centrifuge racks."
            )

    return weaknesses


# =====================================================================
# DESCRIPCIONES PEDAGÓGICAS Y FLUIDAS DE INVESTIGACIONES NASA PSI
# Para estudiantes, colegios y público universitario (tono claro y visual)
# =====================================================================
INVESTIGATION_PEDAGOGICAL_DESCRIPTIONS: dict[str, dict[str, str]] = {
    "CFI-G": {
        "title": "ACME CFI-G: Cool Flames Investigation with Gases (PSI-159)",
        "summary_es": (
            "La investigación **PSI-159 (ACME CFI-G)** es uno de los estudios más fascinantes de la NASA en la Estación Espacial Internacional. "
            "En la Tierra, el fuego siempre forma una llama alargada y amarilla porque el aire caliente sube (convección). "
            "Pero en el espacio, sin gravedad, el fuego no sube: flota como una suave burbuja esférica azulada. "
            "El gran descubrimiento de CFI-G fueron las **'llamas frías' (cool flames)**: cuando la llama visible parece haberse apagado por completo, "
            "en realidad continúa quemándose a temperaturas mucho más bajas (entre 300 °C y 600 °C en lugar de 1500 °C), "
            "de forma casi invisible a simple vista. La NASA estudió esto con gases como etano y propano para proteger a los astronautas "
            "de fuegos ocultos que podrían reactivarse sin previo aviso dentro de la cabina espacial."
        ),
        "voice_es": (
            "La investigación PSI ciento cincuenta y nueve de la NASA, llamada CFI-G, estudió el fuego en la Estación Espacial Internacional. "
            "Descubrió que en gravedad cero las llamas forman burbujas esféricas azules y pueden seguir ardiendo como llamas frías invisibles a baja temperatura, "
            "un hallazgo crucial para la seguridad espacial."
        ),
        "tech_es": (
            "Proyecto ACME CFI-G (PSI-159): Régimen puramente difusivo (Gr << 1) y cinética de oxidación a baja temperatura "
            "con isomerización de radicales peroxi (RO2 -> QOOH) en hidrocarburos gaseosos (etano y propano). "
            "Caracterización de límites de cuasi-equilibrio esférico y reignición secundaria."
        ),
        "summary_en": (
            "NASA investigation **PSI-159 (ACME CFI-G)** explored microgravity flames aboard the International Space Station. "
            "Unlike terrestrial flames that point upward due to hot air buoyancy, space flames form gentle, spherical blue bubbles. "
            "Its groundbreaking discovery was **cool flames**: after the bright flame extinguishes, chemical reaction persists "
            "at much lower temperatures (300 °C to 600 °C), invisibly to the human eye. This is essential for preventing silent reignitions inside spacecraft."
        ),
        "voice_en": "NASA investigation PSI-159 CFI-G revealed that zero-gravity flames form spherical blue bubbles and can burn invisibly as cool flames at low temperatures.",
        "tech_en": "ACME CFI-G (PSI-159): Low-temperature oxidation kinetics and peroxy radical isomerization in pure diffusive regime (Gr << 1)."
    },
    "BRE": {
        "title": "ACME BRE: Burning Rate Emulator (PSI-20)",
        "summary_es": (
            "La investigación **PSI-20 (ACME BRE)** estudió cómo arden los materiales sólidos en el espacio utilizando una ingeniosa técnica de laboratorio: "
            "en lugar de encender plásticos sólidos directamente en la estación espacial, usaron un quemador poroso de cobre por donde inyectaban gas "
            "(como etileno o metano), simulando con exactitud la tasa de derretimiento y evaporación de plásticos como acrílico o nylon. "
            "Descubrieron que en microgravedad el fuego tiende a autoextinguirse porque sus propios productos de combustión (dióxido de carbono) "
            "se acumulan a su alrededor y lo asfixian suavemente, a menos que una corriente de ventilación sople aire fresco."
        ),
        "voice_es": (
            "El proyecto PSI veinte de la NASA, conocido como BRE o emulador de quema, simuló cómo arden los plásticos en microgravedad usando quemadores de gas. "
            "Comprobó que sin ventilación forzada, el fuego en el espacio tiende a autoextinguirse por falta de oxígeno fresco."
        ),
        "tech_es": (
            "Proyecto ACME BRE (PSI-20): Emulación de combustibles sólidos condensados (PMMA, nylon) mediante quemadores porosos planos y hemisféricos. "
            "Determinación de límites de extinción radiativa en flujo difusivo controlado y balance de flujo térmico superficial."
        ),
        "summary_en": (
            "NASA investigation **PSI-20 (ACME BRE)** emulated solid polymer combustion using porous flat and hemispherical burners fed with gaseous fuels. "
            "It proved that without ventilation, microgravity flames self-extinguish due to radiative cooling and local oxygen starvation."
        ),
        "voice_en": "NASA project PSI-20 BRE emulated solid flammability using gas burners, showing that microgravity flames self-extinguish without airflow.",
        "tech_en": "ACME BRE (PSI-20): Heat flux balance and radiative extinction limits of emulated solid fuels."
    },
    "E-FIELD": {
        "title": "E-FIELD: Electric-Field Effects on Flames (PSI-22)",
        "summary_es": (
            "La investigación **PSI-22 (E-FIELD)** examinó una idea futurista: controlar y extinguir el fuego en el espacio usando campos eléctricos "
            "en lugar de extintores convencionales de gas o agua. Dado que las llamas contienen iones y partículas con carga eléctrica, "
            "los científicos aplicaron voltajes alrededor de la flama y comprobaron que la electricidad puede desviar, aplanar o incluso apagar el fuego "
            "al retirar rápidamente el calor y los iones de la zona de reacción."
        ),
        "voice_es": (
            "La investigación PSI veintidós, llamada E-FIELD, demostró que es posible controlar y apagar el fuego en gravedad cero usando campos eléctricos "
            "sin gastar agua ni químicos, manipulando los iones de la llama."
        ),
        "tech_es": (
            "Proyecto E-FIELD (PSI-22): Interacción hidrodinámica-iónica en llamas no premezcladas bajo campos electrostáticos en microgravedad. "
            "Modulación de la formación de hollín y aceleración de disipación térmica por fuerza de Lorentz."
        ),
        "summary_en": (
            "NASA investigation **PSI-22 (E-FIELD)** tested controlling and suppressing flames in microgravity using electrostatic fields, "
            "manipulating charged ions within the reaction zone without consuming chemical suppressants."
        ),
        "voice_en": "PSI-22 E-FIELD demonstrated using electric fields to steer and extinguish space flames without water or chemical extinguishants.",
        "tech_en": "E-FIELD (PSI-22): Electrostatic manipulation of ionic flame fronts and soot suppression in microgravity."
    },
    "BASS-II": {
        "title": "BASS-II: Burning and Suppression of Solids - II (PSI-25)",
        "summary_es": (
            "La investigación **PSI-25 (BASS-II)** probó cómo se queman materiales sólidos reales (plásticos de acrílico PMMA, telas de algodón y esferas de cera) "
            "dentro de un conducto de ventilación en la Estación Espacial Internacional. "
            "Mostró que cuando el aire está inmóvil, los sólidos casi no pueden arder; pero si los ventiladores de la cabina producen una suave brisa, "
            "el fuego puede propagarse de forma lenta, silenciosa y constante derretir el plástico sin generar grandes columnas de humo."
        ),
        "voice_es": (
            "La investigación PSI veinticinco, BASS dos, quemó muestras reales de plásticos y telas en la estación espacial. "
            "Demostró que una brisa suave de ventilación es suficiente para sostener una combustión lenta y continua en materiales sólidos."
        ),
        "tech_es": (
            "Proyecto BASS-II (PSI-25): Propagación de llama en fase condensada sobre geometrías sólidas bajo flujo de aire forzado bajo (Pe laminar). "
            "Curvas de inflamabilidad y límites de extinción de PMMA y algodón en microgravedad."
        ),
        "summary_en": (
            "NASA investigation **PSI-25 (BASS-II)** burned real solid materials (acrylics, cotton fabrics, wax spheres) in the ISS flow duct. "
            "It showed that slow convective drafts can sustain steady flame propagation along solids that would otherwise extinguish."
        ),
        "voice_en": "BASS-II tested real solid materials in orbit, showing gentle airflow can sustain quiet, slow burning along spacecraft solids.",
        "tech_en": "BASS-II (PSI-25): Low-speed convective flammability boundaries and extinction thresholds for solids."
    },
    "BASS": {
        "title": "BASS: Burning and Suppression of Solids - I (PSI-26)",
        "summary_es": (
            "La investigación **PSI-26 (BASS)** fue el estudio fundacional de la NASA a bordo de la ISS para entender cómo apagar fuegos "
            "en materiales sólidos espaciales usando agentes extintores como nitrógeno y dióxido de carbono. Estableció las primeras curvas "
            "científicas de inflamabilidad en gravedad cero para los materiales utilizados en la construcción de naves tripuladas."
        ),
        "voice_es": (
            "La investigación PSI veintiséis, BASS uno, sentó las bases para evaluar la extinción de incendios en materiales sólidos a bordo de la Estación Espacial Internacional."
        ),
        "tech_es": (
            "Proyecto BASS-I (PSI-26): Ensayos pioneros de extinción por flujo inerte y caracterización de flamas en tiras planas de polímeros."
        ),
        "summary_en": "NASA investigation **PSI-26 (BASS)** was the foundational flight study on solid material extinguishment in the ISS.",
        "voice_en": "BASS-I provided the baseline flammability and extinguishment standards for solid materials on the space station.",
        "tech_en": "BASS-I (PSI-26): Baseline extinction curves and inerting criteria for solid fuels in microgravity."
    },
    "FLEX-2": {
        "title": "FLEX-2: Flame Extinguishment Experiment - 2 (PSI-68)",
        "summary_es": (
            "La investigación **PSI-68 (FLEX-2)** estudió la combustión de gotas flotantes de combustible líquido (como heptano y metanol) en microgravedad. "
            "Al flotar libremente sin caer, las gotas arden formando diminutas esferas perfectas. Fue en este experimento donde los científicos observaron "
            "por primera vez en la historia que las gotas continuaban evaporándose y consumiéndose en un régimen de 'llama fría' mucho después de apagarse la llama visible."
        ),
        "voice_es": (
            "La investigación PSI sesenta y ocho, FLEX dos, estudió gotas flotantes de combustible y descubrió que siguen quemándose de manera invisible tras apagarse la llama brillante."
        ),
        "tech_es": (
            "Proyecto FLEX-2 (PSI-68): Combustión de gotas esféricas aisladas en caída libre. Descubrimiento de combustión por etapas y llama fría secundaria en n-alcanos."
        ),
        "summary_en": "NASA investigation **PSI-68 (FLEX-2)** observed isolated burning droplets in microgravity and proved the existence of droplet cool flame persistence.",
        "voice_en": "FLEX-2 studied floating fuel droplets and proved droplets continue burning in a hidden cool-flame state after visible flame extinction.",
        "tech_en": "FLEX-2 (PSI-68): Spherical droplet combustion and cool-flame transition in microgravity."
    },
    "FLEX": {
        "title": "FLEX: Flame Extinguishment Experiment (PSI-69)",
        "summary_es": (
            "La investigación **PSI-69 (FLEX)** evaluó la efectividad de diferentes mezclas de gases supresores (dióxido de carbono, nitrógeno y helio) "
            "para extinguir la combustión de gotas líquidas en microgravedad, sentando las directrices de diseño de los extintores espaciales de la NASA."
        ),
        "voice_es": (
            "La investigación PSI sesenta y nueve, FLEX uno, midió cómo apagar gotas de combustible en el espacio con distintos gases inertes."
        ),
        "tech_es": (
            "Proyecto FLEX (PSI-69): Límites de inertización y extinción de gotas con supresores gaseosos en microgravedad."
        ),
        "summary_en": "NASA investigation **PSI-69 (FLEX)** evaluated gaseous suppressants on liquid fuel droplet combustion in microgravity.",
        "voice_en": "FLEX-1 established the effectiveness of gaseous suppressants like nitrogen and CO2 on space flames.",
        "tech_en": "FLEX (PSI-69): Inert gas suppression limits for droplet flames in microgravity."
    },
    "SAFFIRE-I": {
        "title": "SAFFIRE-I: Spacecraft Fire Safety Experiment-I (PSI-98)",
        "summary_es": (
            "La investigación **PSI-98 (SAFFIRE-I)** marcó un hito histórico en la NASA al ejecutar el primer experimento "
            "de fuego a gran escala dentro de una nave espacial en órbita real (la nave de carga Cygnus tras desacoplarse de la ISS). "
            "Se quemó una muestra extensa de tela SIBAL (0.4 m × 1.0 m) bajo microgravedad y flujo forzado bajo de 20 cm/s, "
            "demostrando que el fuego sólido no se autoextingue pasivamente en el espacio sino que puede propagarse sostenidamente."
        ),
        "voice_es": (
            "SAFFIRE uno, investigación PSI noventa y ocho, fue el primer experimento de fuego a escala real en el espacio, demostrando cómo se propaga una llama en telas dentro de la nave Cygnus."
        ),
        "tech_es": (
            "Proyecto SAFFIRE-I (PSI-98): Propagación de llama a gran escala en telas compuestas SIBAL (algodón/fibra de vidrio) en microgravedad con flujo forzado de 20 cm/s y 21.5% O₂."
        ),
        "summary_en": "NASA investigation **PSI-98 (SAFFIRE-I)** conducted the first large-scale solid fire experiment in space aboard the uncrewed Cygnus cargo vehicle, burning SIBAL composite fabric (0.4 m × 1.0 m).",
        "voice_en": "SAFFIRE-1 tested large-scale flames on SIBAL fabric aboard Cygnus, proving solid fire propagates steadily even in zero gravity.",
        "tech_en": "SAFFIRE-I (PSI-98): Large-scale solid flame spread on SIBAL fabric under 20 cm/s forced flow in microgravity."
    },
    "SAFFIRE-II": {
        "title": "SAFFIRE-II: Spacecraft Fire Safety - II (PSI-99)",
        "summary_es": (
            "La investigación **PSI-99 (SAFFIRE-II)** es una de las hazañas de ingeniería más audaces de la NASA: para estudiar fuegos a gran escala "
            "sin arriesgar a los astronautas, encendieron fuegos intencionales de gran tamaño dentro de la nave de carga Cygnus después de desacoplarse "
            "de la Estación Espacial. Evaluaron telas de trajes espaciales, paneles acrílicos y siliconas bajo atmósferas enriquecidas con oxígeno, "
            "mostrando cómo se comportaría un incendio real en una nave tripulada camino a la Luna o Marte."
        ),
        "voice_es": (
            "SAFFIRE dos, investigación PSI noventa y nueve, quemó telas de trajes espaciales y materiales reales dentro de una nave de carga Cygnus no tripulada para medir la seguridad contra incendios a escala real."
        ),
        "tech_es": (
            "Proyecto SAFFIRE-II (PSI-99): Combustión a gran escala en naves de transporte no tripuladas en órbita baja. Ensayos con O2 elevado y velocidad de propagación en materiales compuestos."
        ),
        "summary_en": "NASA investigation **PSI-99 (SAFFIRE-II)** conducted large-scale fire experiments inside an uncrewed Cygnus spacecraft post-ISS departure, evaluating spacesuit fabrics and polymers.",
        "voice_en": "SAFFIRE-2 tested large fires inside an unmanned Cygnus cargo ship to see how spacecraft materials burn at full scale.",
        "tech_en": "SAFFIRE-II (PSI-99): Large-scale flammability and oxygen index testing in spacecraft cabin environments."
    },
    "SAME-R": {
        "title": "SAME-R: Smoke Aerosol Measurement Experiment - Reflight (PSI-101)",
        "summary_es": (
            "La investigación **PSI-101 (SAME-R)** estudió las partículas de humo producidas por diferentes materiales en microgravedad. "
            "Como en el espacio el humo no asciende hacia el techo, las partículas se aglomeran formando racimos más grandes y flotan por toda la cabina. "
            "SAME-R midió el tamaño exacto de estas partículas para que la NASA pudiera calibrar detectores de humo que alerten a tiempo a la tripulación sin falsas alarmas."
        ),
        "voice_es": (
            "La investigación PSI ciento uno, SAME-R, midió el tamaño de las partículas de humo en gravedad cero para perfeccionar los detectores de incendio de las naves espaciales."
        ),
        "tech_es": (
            "Proyecto SAME-R (PSI-101): Distribución de tamaño de aerosoles de humo y cinética de coagulación en ausencia de sedimentación gravimétrica."
        ),
        "summary_en": "NASA investigation **PSI-101 (SAME-R)** measured smoke aerosol particle size distributions in microgravity to optimize spacecraft smoke detectors.",
        "voice_en": "SAME-R measured how smoke particles clump together in microgravity to improve fire alarms in space habitats.",
        "tech_en": "SAME-R (PSI-101): Aerosol size distribution and agglomeration kinetics in microgravity."
    },
    "SAME": {
        "title": "SAME: Smoke Aerosol Measurement Experiment (PSI-102)",
        "summary_es": (
            "La investigación **PSI-102 (SAME)** fue el primer vuelo de prueba para caracterizar cómo el humo de sobrecalentamiento eléctrico "
            "y combustión latente se dispersa en microgravedad, demostrando que los detectores ópticos terrestres convencionales son ineficientes en el espacio."
        ),
        "voice_es": (
            "La investigación PSI ciento dos, SAME, demostró que el humo se comporta de manera distinta en el espacio y ayudó a rediseñar los detectores de humo de la NASA."
        ),
        "tech_es": (
            "Proyecto SAME (PSI-102): Caracterización de aerosoles de pirólisis y combustión latente en microgravedad."
        ),
        "summary_en": "NASA investigation **PSI-102 (SAME)** established baseline smoke particulate characteristics in microgravity for spacecraft fire detection.",
        "voice_en": "SAME showed smoke acts differently in microgravity and helped NASA design better space smoke alarms.",
        "tech_en": "SAME (PSI-102): Baseline particulate characteristics of space smoke."
    }
}


def get_investigation_pedagogical_info(investigation: Optional[str] = None, psi_id: Optional[str] = None) -> Optional[dict[str, str]]:
    """Busca la descripción pedagógica correspondiente a la investigación o código PSI de la NASA."""
    if not investigation and not psi_id:
        return None
    inv_upper = (investigation or "").upper().strip()
    psi_upper = (psi_id or "").upper().strip()

    for key, val in INVESTIGATION_PEDAGOGICAL_DESCRIPTIONS.items():
        if key == inv_upper or key in inv_upper or inv_upper in key:
            return val
        if psi_upper and (psi_upper in val["title"].upper() or key in psi_upper):
            return val
    return None


def generate_heuristic_response(
    question: str,
    conditions: DetectedConditions,
    evidences: list[EvidenceSummaryItem],
    sufficiency: str,
    confidence: str,
    knowledge_gaps: list[str],
    overall_match_percentage: int = 100,
    document_citations: Optional[list[DocumentCitation]] = None,
    ui_action: Optional[UIAction] = None,
    user_area: Optional[str] = None,
    user_role: Optional[str] = None,
    language: str = "es",
    session_id: Optional[str] = None,
    is_career_link: bool = False,
    model_name: str = "fireguard-curie-heuristic-engine (offline/fallback)",
    contrast_context: Optional[dict[str, Any]] = None
) -> AssistantAskResponse:
    """
    Generador heurístico determinista de respaldo interactivo para Curie.
    Responde de forma natural, fluida y pedagógica (apta para estudiantes y público general).
    Explica intuitivamente el comportamiento esférico difusivo de las llamas espaciales.
    Solo conecta con la carrera/docencia o aporta ideas de investigación si el usuario lo solicita explícitamente.
    """
    persona = resolve_persona_from_area(user_area=user_area, user_role=user_role, question_text=question)
    claims: list[Claim] = []
    citations_list = document_citations or []
    research_ideas = generate_research_ideas_for_area(user_area, evidences, conditions, language) if is_career_link else []
    weaknesses = extract_experiment_weaknesses(evidences, language)
    exp_names = [e.experiment_name for e in evidences]
    exp_citations = ", ".join(exp_names[:3])

    is_comp = any(w in question.lower() for w in ["compara", "comparar", "comparacion", "comparación", "diferencia", "diferencias", "versus", "vs", "compare"])

    has_params_specified = bool(
        conditions.oxygen_percentage is not None or
        conditions.pressure_kpa is not None or
        conditions.fuel is not None or
        conditions.flow_velocity is not None or
        re.search(r"\b\d+\s*%", question) or
        re.search(r"\b\d+\s*kpa\b", question.lower()) or
        re.search(r"\b\d+\s*cm/s\b", question.lower())
    )
    is_exp_param_heuristic = not is_comp and (
        (has_params_specified and bool(re.search(r"\b(mu[eé]str\w*|mostr\w*|dame|ver|listar?|busc\w*|filtr\w*|encontr\w*|cu[aá]les\s+son|ensé[ñn]ame)\b", question.lower()))) or
        any(w in question.lower() for w in ["experimento con", "experimentos con", "ensayo con", "ensayos con", "prueba con", "pruebas con"])
    )

    # 1. ¿Es una solicitud de comparación explícita entre ensayos o investigaciones?
    if is_comp and evidences:
        inv_set = {getattr(ev, "investigation", None) for ev in evidences if getattr(ev, "investigation", None)}
        has_multi_inv = len(inv_set) >= 2 or (" vs " in str(conditions.investigation))

        table_rows = []
        for ev in evidences[:6 if has_multi_inv else 4]:
            e_inv = getattr(ev, "investigation", "") or "NASA PSI"
            e_fuel = ev.key_variables.get("fuel") or conditions.fuel or "Combustible"
            e_o2 = f"{ev.key_variables.get('oxygen_percentage')}%" if ev.key_variables.get("oxygen_percentage") is not None else "N/A"
            e_p = f"{ev.key_variables.get('pressure_kpa')} kPa" if ev.key_variables.get("pressure_kpa") is not None else "101.3 kPa"
            e_out = "Autoextinguida" if "extinguish" in str(ev.key_variables.get("outcome", "")).lower() else ("Sostenida" if "sustain" in str(ev.key_variables.get("outcome", "")).lower() else "Inestable")
            if has_multi_inv:
                table_rows.append(f"| **{ev.experiment_name}** | {e_inv} | {e_fuel} | {e_o2} | {e_p} | {e_out} |")
            else:
                table_rows.append(f"| **{ev.experiment_name}** | {e_fuel} | {e_o2} | {e_p} | {e_out} |")
        table_str = "\n".join(table_rows)

        if has_multi_inv:
            inv_names_list = sorted(list(inv_set))[:2]
            inv_a = inv_names_list[0]
            inv_b = inv_names_list[1] if len(inv_names_list) > 1 else "ACME BRE"
            diff_summary = (
                f"Mientras que {inv_a} analiza la combustión y propagación en su geometría y escala específica, "
                f"{inv_b} permite contrastar la respuesta de la flama ante variaciones de flujo y comburente en microgravedad "
                f"para la seguridad de hábitats y naves espaciales."
            )
            diff_summary_en = (
                f"While {inv_a} examines combustion and flame spread under its specific geometry and scale, "
                f"{inv_b} provides a direct contrast regarding flame response across flow and oxidizer variations in microgravity."
            )
            header_es = "| Experimento | Investigación | Combustible | Oxígeno | Presión | Desenlace |\n| :--- | :--- | :--- | :--- | :--- | :--- |"
            header_en = "| Experiment | Investigation | Fuel | Oxygen | Pressure | Outcome |\n| :--- | :--- | :--- | :--- | :--- | :--- |"
            chart_mention_es = "También he generado una gráfica comparativa interactiva aquí arriba donde puedes contrastar sus condiciones de oxígeno, presión y flujo, y su desenlace de propagación.\n\n"
            chart_mention_en = "I have also generated an interactive comparison chart above where you can contrast their oxygen, pressure, and flow conditions, along with flame outcomes.\n\n"
        else:
            diff_summary = (
                "A concentraciones de oxígeno mayores (≥26.5%) la llama logra mantenerse en combustión sostenida, "
                "mientras que a niveles de 21% de O2 sin ventilación forzada se autoextingue por asfixia radiativa."
                if any("extinguish" in str(e.key_variables.get("outcome", "")).lower() for e in evidences)
                else "Los ensayos muestran regímenes estables dominados por la difusión molecular de oxidante hacia la flama esférica."
            )
            diff_summary_en = (
                "Higher oxygen concentrations (≥26.5%) sustain stable spherical combustion, whereas 21% O2 without airflow self-extinguishes via radiative cooling."
                if any("extinguish" in str(e.key_variables.get("outcome", "")).lower() for e in evidences)
                else "Trials show stable molecular diffusion regimes in microgravity."
            )
            header_es = "| Experimento | Combustible | Oxígeno | Presión | Desenlace |\n| :--- | :--- | :--- | :--- | :--- |"
            header_en = "| Experiment | Fuel | Oxygen | Pressure | Outcome |\n| :--- | :--- | :--- | :--- | :--- |"
            chart_mention_es = ""
            chart_mention_en = ""

        if language == "es":
            if contrast_context and contrast_context.get("is_general_catalog_contrast"):
                p_inv = contrast_context.get("primary_inv", "BASS-II")
                c_inv = contrast_context.get("contrast_inv", "ACME BRE")
                exp_p = next((e for e in evidences if p_inv.upper() in str(e.investigation).upper() or str(e.investigation).upper() in p_inv.upper()), evidences[0])
                exp_c = next((e for e in evidences if e != exp_p), (evidences[1] if len(evidences) > 1 else exp_p))

                p_vars = getattr(exp_p, "key_variables", {}) or {}
                p_fuel = p_vars.get("fuel") or "material de prueba sólido"
                p_o2 = f"{p_vars.get('oxygen_percentage', 22.2)}% O₂"
                p_p = f"{p_vars.get('pressure_kpa', 101.35)} kPa"
                p_fl = f" y {p_vars.get('flow_velocity_cms')} cm/s de flujo" if p_vars.get("flow_velocity_cms") is not None else ""
                p_out = "combustión sostenida" if "sustain" in str(p_vars.get("outcome", "")).lower() else "autoextinción"

                c_vars = getattr(exp_c, "key_variables", {}) or {}
                c_fuel = c_vars.get("fuel") or "combustible emulador"
                c_o2 = f"{c_vars.get('oxygen_percentage', 21.0)}% O₂"
                c_p = f"{c_vars.get('pressure_kpa', 101.35)} kPa"
                c_out = "autoextinción por asfixia radiativa" if "extinguish" in str(c_vars.get("outcome", "")).lower() else "combustión sostenida"

                chart_mention_str = "También he generado una gráfica comparativa interactiva aquí arriba donde puedes contrastar sus condiciones de oxígeno, presión y flujo, y su desenlace de propagación.\n\n" if ui_action else ""

                plain = (
                    f"Para comprender cómo se diferencia esta investigación (**{p_inv}**) de otros programas de la NASA en microgravedad, "
                    f"es fundamental contrastar sus paradigmas y enfoques experimentales:\n\n"
                    f"* Mientras que esta investigación (**{p_inv}**, evaluada en ensayos como **{exp_p.experiment_name}**) analiza la inflamabilidad y propagación sobre {p_fuel} bajo {p_o2} y {p_p}{p_fl}, demostrando {p_out} cuando existe flujo convectivo,\n"
                    f"* por otro lado, si la contrastamos con investigaciones de otro paradigma como **{c_inv}** (ensayo **{exp_c.experiment_name}**), esta última utiliza {c_fuel} bajo {c_o2} y {c_p} para estudiar los límites puros de {c_out} sin corrientes boyantes.\n\n"
                    f"{chart_mention_str}"
                    f"Tal como detalla la base de datos de la NASA PSI, mientras que {p_inv} evalúa cómo corrientes mínimas de aire sostienen la flama en sólidos, "
                    f"{c_inv} analiza el comportamiento radiativo de la llama sin convección. ¿Te gustaría profundizar en la física de alguno de estos dos ensayos o prefieres simularlos en 3D?"
                )
                voice = (
                    f"Para comprender la diferencia, mientras que esta investigación ({p_inv}) analiza la combustión sobre {p_fuel}, "
                    f"investigaciones como {c_inv} permiten contrastar la respuesta en {c_fuel}. En pantalla puedes explorar su comparativa interactiva."
                )
            else:
                plain = (
                    f"### ⚖️ Comparativa de Ensayos ({len(evidences[:6 if has_multi_inv else 4])} analizados)\n\n"
                    f"{chart_mention_es}"
                    f"{header_es}\n"
                    f"{table_str}\n\n"
                    f"**Diferencia clave:** {diff_summary}"
                )
                voice = f"Comparando los ensayos seleccionados: {diff_summary}"
        else:
            plain = (
                f"### ⚖️ Direct Trial Comparison ({len(evidences[:6 if has_multi_inv else 4])} analyzed)\n\n"
                f"{chart_mention_en}"
                f"{header_en}\n"
                f"{table_str}\n\n"
                f"**Key difference:** {diff_summary_en}"
            )
            voice = f"Comparing selected trials: {diff_summary_en}"

        tech = f"Comparativa paramétrica directa de {len(evidences[:4])} ensayos de NASA PSI."
        outcome = "sustained" if any("sustain" in str(e.key_variables.get("outcome", "")).lower() for e in evidences) else "extinguished"

        claims.append(
            Claim(
                statement=f"Comparativa paramétrica ejecutada sobre {len(evidences[:4])} ensayos.",
                epistemic_status="OBSERVED",
                evidence_citations=[e.experiment_name for e in evidences[:4]]
            )
        )

    # 1.5. ¿Es búsqueda / filtro de experimentos por parámetros o variables en pantalla?
    elif is_exp_param_heuristic and evidences:
        if language == "es":
            plain = (
                "¡Claro! He actualizado la pantalla para que veas los experimentos que coinciden con lo que solicitaste. "
                "¿Deseas abordar alguno de ellos o prefieres simularlo en 3D?"
            )
            voice = "He actualizado la pantalla con los experimentos coincidentes con los parámetros solicitados. ¿Deseas abordar alguno de ellos?"
        else:
            plain = (
                "Sure! I have updated the screen to display the experiments matching the requested parameters. "
                "Would you like to explore any of them or simulate one in 3D?"
            )
            voice = "I have updated the screen with the matching experiments. Would you like to explore any of them?"

        tech = f"Filtro paramétrico cuantitativo en catálogo NASA PSI ({len(evidences)} ensayos coincidentes actualizados en pantalla)."
        outcome = "sustained" if any("sustain" in str(e.key_variables.get("outcome", "")).lower() for e in evidences) else "extinguished"

        claims.append(
            Claim(
                statement=f"Catálogo actualizado en pantalla con {len(evidences)} experimentos coincidentes.",
                epistemic_status="OBSERVED",
                evidence_citations=[e.experiment_name for e in evidences[:4]]
            )
        )

    # 2. ¿Es una consulta sobre una investigación específica de la NASA?
    elif inv_info := get_investigation_pedagogical_info(conditions.investigation, conditions.investigation_psi_id):
        inv_code = conditions.investigation_psi_id or conditions.investigation or "NASA PSI"
        ped_summary = inv_info["summary_es"] if language == "es" else inv_info["summary_en"]
        ped_voice = inv_info["voice_es"] if language == "es" else inv_info["voice_en"]
        ped_tech = inv_info["tech_es"] if language == "es" else inv_info["tech_en"]

        if evidences:
            outcomes_list = [
                str(e.key_variables.get("outcome")).lower()
                for e in evidences
                if e.key_variables.get("outcome")
            ]
            exp_names = [e.experiment_name for e in evidences]
            exp_citations = ", ".join(exp_names[:3])

            if outcomes_list.count("sustained") > len(outcomes_list) / 2:
                outcome = "sustained"
                tendency_text = "la llama tiende a sostenerse de forma estable en la zona de reacción"
            elif outcomes_list.count("extinguished") > len(outcomes_list) / 2:
                outcome = "extinguished"
                tendency_text = "la llama tiende a extinguirse por asfixia radiativa y falta de renovación de oxidante"
            elif outcomes_list.count("unstable") > 0:
                outcome = "unstable"
                tendency_text = "la llama muestra un comportamiento inestable y oscilatorio"
            else:
                outcome = "unstable"
                tendency_text = "muestra una combustión difusiva lenta con riesgo de acumulación de gases calientes"

            fuel_name = conditions.fuel or (evidences[0].key_variables.get("fuel") or "hidrocarburos y polímeros")
            grav_name = conditions.gravity_level or (evidences[0].key_variables.get("gravity_level") or "microgravedad")

            is_show_exp_request = bool(
                re.search(r"\b(mu[eé]str\w*|mostr\w*|dame|ver|listar?|cu[aá]les\s+son|ensé[ñn]ame|ensayos?|experimentos?)\b", question.lower())
            )
            chart_mention_es = " También he generado una gráfica comparativa interactiva aquí arriba donde puedes contrastar sus condiciones de oxígeno, presión y desenlaces." if ui_action else ""
            chart_mention_en = " I have also generated an interactive comparison chart above where you can inspect oxygen levels, pressures, and flame outcomes." if ui_action else ""

            exp_citations_bold = ", ".join([f"**{e.experiment_name}**" for e in evidences[:4]])
            inv_title = conditions.investigation or inv_info.get("title") or "esta investigación"
            inv_sub = f" ({conditions.investigation_psi_id})" if conditions.investigation_psi_id and conditions.investigation_psi_id != conditions.investigation else ""

            if language == "es":
                if is_show_exp_request:
                    items_lines = []
                    for ev in evidences[:4]:
                        e_fuel = ev.key_variables.get("fuel") or fuel_name
                        e_o2 = f"{float(ev.key_variables.get('oxygen_percentage')):.1f}% O₂" if ev.key_variables.get('oxygen_percentage') is not None else "O₂ ambiental"
                        e_p = f"{float(ev.key_variables.get('pressure_kpa')):.1f} kPa" if ev.key_variables.get('pressure_kpa') is not None else "101.3 kPa"
                        e_fl = f" | Flujo: {float(ev.key_variables.get('flow_velocity_cms')):.1f} cm/s" if ev.key_variables.get('flow_velocity_cms') is not None else ""
                        e_out = str(ev.key_variables.get("outcome") or "observado").lower()
                        out_tag = "Autoextinguida" if ("extinguish" in e_out or "quench" in e_out or "apagada" in e_out) else ("Combustión Sostenida" if "sustain" in e_out else "Inestable")
                        items_lines.append(f"* **{ev.experiment_name}** ({e_fuel} | {e_o2} | {e_p}{e_fl}): **{out_tag}**.")

                    items_str = "\n".join(items_lines)
                    plain = (
                        f"¡Claro! Aquí tienes los {len(evidences[:4])} experimentos clave que corresponden a la investigación **{inv_title}{inv_sub}**: {exp_citations_bold}.{chart_mention_es}\n\n"
                        f"En estos ensayos bajo condiciones de {grav_name} con {fuel_name}, los datos cuantitativos demuestran que {tendency_text}:\n\n"
                        f"{items_str}\n\n"
                        f"¿Deseas que profundicemos en la física detallada de alguno de estos ensayos o prefieres probarlos en el Simulador 3D?"
                    )
                    voice = f"¡Claro! Aquí tienes los {len(evidences[:4])} experimentos de {inv_title}: {', '.join([e.experiment_name for e in evidences[:4]])}. He preparado además una gráfica comparativa interactiva con sus condiciones y desenlaces."
                else:
                    plain = (
                        f"{ped_summary}\n\n"
                        f"En nuestro catálogo de la NASA disponemos de **{len(evidences)} ensayos analizados** de esta investigación "
                        f"({exp_citations}). En estos experimentos bajo condiciones de {grav_name} con {fuel_name}, "
                        f"los datos cuantitativos demuestran que {tendency_text}."
                    )
                    voice = (
                        f"{ped_voice} Disponemos de {len(evidences)} ensayos analizados de esta investigación en el catálogo de la NASA, "
                        f"donde se confirmó que {tendency_text}."
                    )
            else:
                if is_show_exp_request:
                    items_lines = []
                    for ev in evidences[:4]:
                        e_fuel = ev.key_variables.get("fuel") or fuel_name
                        e_o2 = f"{float(ev.key_variables.get('oxygen_percentage')):.1f}% O₂" if ev.key_variables.get('oxygen_percentage') is not None else "ambient O₂"
                        e_p = f"{float(ev.key_variables.get('pressure_kpa')):.1f} kPa" if ev.key_variables.get('pressure_kpa') is not None else "101.3 kPa"
                        e_fl = f" | Flow: {float(ev.key_variables.get('flow_velocity_cms')):.1f} cm/s" if ev.key_variables.get('flow_velocity_cms') is not None else ""
                        e_out = str(ev.key_variables.get("outcome") or "observed").lower()
                        out_tag = "Extinguished" if ("extinguish" in e_out or "quench" in e_out) else ("Sustained" if "sustain" in e_out else "Unstable")
                        items_lines.append(f"* **{ev.experiment_name}** ({e_fuel} | {e_o2} | {e_p}{e_fl}): **{out_tag}**.")

                    items_str = "\n".join(items_lines)
                    plain = (
                        f"Sure! Here are the {len(evidences[:4])} key flight experiments corresponding to investigation **{inv_title}{inv_sub}**: {exp_citations_bold}.{chart_mention_en}\n\n"
                        f"In these trials under {grav_name} with {fuel_name}, quantitative measurements show that {tendency_text}:\n\n"
                        f"{items_str}\n\n"
                        f"Would you like us to dive deeper into the physical mechanics of any trial or explore them in the 3D Flame Simulator?"
                    )
                    voice = f"Sure! Here are the {len(evidences[:4])} experiments from {inv_title}: {', '.join([e.experiment_name for e in evidences[:4]])}. I have also generated an interactive comparison chart."
                else:
                    plain = (
                        f"{ped_summary}\n\n"
                        f"In our NASA database we have **{len(evidences)} analyzed trials** for this investigation "
                        f"({exp_citations}). Under {grav_name} with {fuel_name}, quantitative measurements show that {tendency_text}."
                    )
                    voice = (
                        f"{ped_voice} We have {len(evidences)} analyzed NASA flight trials confirming that {tendency_text}."
                    )
            tech = f"{ped_tech} [Correlación cuantitativa con {len(evidences)} ensayos de vuelo: {exp_citations}]."
        else:
            outcome = "insufficient_data"
            if language == "es":
                plain = (
                    f"{ped_summary}\n\n"
                    f"Actualmente en el catálogo digital estamos integrando las tablas numéricas específicas de este proyecto; "
                    f"no obstante, disponemos de los reportes técnicos y documentos oficiales de la NASA que sustentan estos principios."
                )
                voice = ped_voice
            else:
                plain = (
                    f"{ped_summary}\n\n"
                    f"We are currently expanding the tabular metrics for this project in the digital catalog; "
                    f"meanwhile, official NASA technical documents confirm these core findings."
                )
                voice = ped_voice
            tech = ped_tech

        if citations_list:
            top_c = citations_list[0]
            if language == "es":
                plain += (
                    f"\n\nEn el reporte oficial de la NASA '{top_c.document_name}' (Página {top_c.page_number}) se documenta: "
                    f"\"{top_c.snippet[:180]}...\"."
                )
            else:
                plain += (
                    f"\n\nIn official NASA report '{top_c.document_name}' (Page {top_c.page_number}) it is documented: "
                    f"\"{top_c.snippet[:180]}...\"."
                )

        if is_career_link and user_area:
            area_lower = user_area.lower()
            if "química" in area_lower or "quimica" in area_lower:
                discipline_bridge = (
                    f"\n\n#### 🧪 Aporte y Conexión con tu campo (Química y Cinética):\n"
                    f"Esta investigación ({inv_code}) es de extraordinario valor para la química porque en microgravedad la ausencia de flotabilidad "
                    f"permite aislar la cinética química pura y el transporte molecular difusivo. "
                    f"Aporta datos empíricos irreemplazables sobre la **quimioionización** (reacciones en la zona de reacción que generan pares ion-electrón como CHO⁺ + e⁻) "
                    f"y la interacción de campos electrostáticos con gradientes de concentración de especies reactivas, facilitando la validación de mecanismos cinéticos detallados sin distorsiones convectivas."
                )
            elif "computación" in area_lower or "computacion" in area_lower or "ia" in area_lower or "sistemas" in area_lower:
                discipline_bridge = (
                    f"\n\n#### 💻 Aporte y Conexión con tu campo (Ingeniería en Computación e IA):\n"
                    f"Esta investigación ({inv_code}) es crucial para las ciencias de la computación porque provee la verdad de terreno (ground truth) empírica "
                    f"para validar simulaciones de Dinámica de Fluidos Computacional (CFD) y entrenar Redes Neuronales Informadas por la Física (PINNs). "
                    f"Permite desarrollar modelos predictivos de frentes de llama y algoritmos de visión por computadora para monitoreo autónomo de incendios a bordo de hábitats espaciales."
                )
            elif "material" in area_lower:
                discipline_bridge = (
                    f"\n\n#### 🔬 Aporte y Conexión con tu campo (Ciencia de Materiales):\n"
                    f"Los datos de esta investigación ({inv_code}) permiten evaluar la pirólisis superficial, degradación térmica y límites de autoextinción "
                    f"de polímeros bajo atmósferas controladas, guiando la formulación de materiales retardantes de fuego para exploración espacial."
                )
            else:
                discipline_bridge = (
                    f"\n\n#### 🎓 Aporte y Conexión con tu campo ({user_area}):\n"
                    f"Esta investigación ({inv_code}) aporta datos de vuelo de la NASA que permiten contrastar principios teóricos frente a mediciones reales en órbita, "
                    f"abriendo oportunidades interdisciplinarias de modelado, análisis y seguridad aplicada."
                )
            plain += discipline_bridge

        claims.append(
            Claim(
                statement=f"La investigación {inv_code} de la NASA fue caracterizada pedagógicamente con base en sus objetivos de seguridad en vuelo.",
                epistemic_status="OBSERVED" if evidences else "INFERRED",
                evidence_citations=[e.experiment_name for e in evidences[:3]] if evidences else []
            )
        )

    # 2. Caso sin información / datos insuficientes (y no es consulta de proyecto ni de carrera)
    elif (sufficiency in ("NO_DATA", "INSUFFICIENT") or not evidences) and not is_career_link:
        is_earth_query = bool(conditions.gravity_level and ("1 g" in conditions.gravity_level.lower() or "tierra" in conditions.gravity_level.lower()))
        if is_earth_query:
            if language == "es":
                plain = (
                    "### 🌍 Ensayos de Combustión en la Tierra (1 g) vs. Catálogo de la NASA\n\n"
                    "En nuestro catálogo oficial de la **NASA Physical Science Informatics (PSI)**, todos los 3,798 ensayos "
                    "registrados fueron diseñados y ejecutados exclusivamente en **microgravedad** (a bordo de la Estación Espacial Internacional "
                    "o en torres de caída libre), por lo que **no disponemos de ensayos tabulares de incendios terrestres (1 g)**.\n\n"
                    "#### 🔬 La Gran Diferencia Física:\n"
                    "- **En la Tierra (1 g):** La gravedad terrestre produce flotabilidad térmica natural: el aire caliente y ligero asciende violentamente, "
                    "creando la típica llama alargada en punta amarilla y succionando oxígeno fresco continuamente hacia la base de la reacción.\n"
                    "- **En el Espacio (Microgravedad):** Al no haber empuje boyante ni peso, el fuego no sube; flota como una esfera azulada y quieta "
                    "que respira únicamente por difusión molecular lenta.\n\n"
                    "El objetivo central de los proyectos de la NASA (como ACME BRE, CFI-G o BASS) es aislar la física fundamental del fuego "
                    "eliminando por completo las perturbaciones que genera la gravedad terrestre."
                )
                if citations_list:
                    top_c = citations_list[0]
                    plain += (
                        f"\n\n📄 **Referencia Técnica de la NASA:**\n"
                        f"En el reporte técnico '{top_c.document_name}' (Página {top_c.page_number}) los investigadores contrastan los hallazgos orbitales frente a la teoría en 1 g terrestre:\n"
                        f"> \"{top_c.snippet[:200]}...\""
                    )
                voice = (
                    "En el catálogo de la NASA todos nuestros ensayos se ejecutaron en microgravedad en la estación espacial, no dentro de la Tierra. "
                    "En la Tierra la gravedad hace subir el aire caliente formando la típica llama en punta, mientras que en el espacio el fuego flota como una esfera azul."
                )
            else:
                plain = (
                    "### 🌍 Combustion Tests on Earth (1 g) vs. NASA Flight Catalog\n\n"
                    "In our official **NASA Physical Science Informatics (PSI)** catalog, all 3,798 flight trials were conducted "
                    "exclusively in **microgravity** (aboard the ISS or in drop towers). As a result, **we do not have tabular data for terrestrial 1 g fires**.\n\n"
                    "#### 🔬 Key Physical Distinction:\n"
                    "- **On Earth (1 g):** Gravity produces strong natural thermal buoyancy: hot gases surge upward, "
                    "forming the classic elongated yellow flame and constantly pulling fresh oxygen into the reaction zone.\n"
                    "- **In Space (Microgravity):** Without buoyancy, flames do not rise; they form quiet, spherical blue bubbles "
                    "that breathe solely through slow molecular diffusion.\n\n"
                    "NASA's primary scientific objective in projects like ACME BRE, CFI-G, and BASS is specifically to isolate combustion physics "
                    "by removing the masking effects of Earth's gravity."
                )
                if citations_list:
                    top_c = citations_list[0]
                    plain += (
                        f"\n\n📄 **Official NASA Reference:**\n"
                        f"In technical report '{top_c.document_name}' (Page {top_c.page_number}) researchers compare microgravity data against terrestrial 1 g theory:\n"
                        f"> \"{top_c.snippet[:200]}...\""
                    )
                voice = (
                    "In NASA's database, all flight experiments were conducted in microgravity aboard the space station, not on Earth. "
                    "On Earth, buoyancy creates upward pointing flames, whereas in zero gravity flames form spherical blue bubbles."
                )
            tech = "Consulta sobre 1 g / gravedad terrestre. Vacío de catálogo: repositorio exclusivo de microgravedad (ISS / caída libre)."
            outcome = "insufficient_data"
        elif citations_list:
            top_c = citations_list[0]
            if language == "es":
                plain = (
                    f"En el catálogo cuantitativo de NASA PSI no se registran ensayos para esos parámetros exactos, "
                    f"pero el reporte oficial **{top_c.document_name}** (Página {top_c.page_number}) documenta la física observada:\n\n"
                    f"> \"{top_c.snippet.strip()}\"\n\n"
                    f"Con base en estos resultados de vuelo, ¿te gustaría que profundicemos en los límites de este material o que exploremos ensayos con variables cercanas en el catálogo?"
                )
                voice = (
                    f"No poseo corridas experimentales directas para esas condiciones exactas, "
                    f"pero el reporte oficial {top_c.document_name} documenta los límites físicos observados."
                )
            else:
                plain = (
                    f"NASA PSI records do not contain quantitative flight runs for those exact parameters, "
                    f"but official technical report **{top_c.document_name}** (Page {top_c.page_number}) documents the relevant physics:\n\n"
                    f"> \"{top_c.snippet.strip()}\"\n\n"
                    f"Would you like to explore related trials or analyze another parameter from the catalog?"
                )
                voice = f"Direct experimental runs are not recorded for those exact conditions, but official report {top_c.document_name} provides relevant guidance."
            tech = f"Recuperación basada en documentación científica ({top_c.document_name}, pág {top_c.page_number}). Vacío de datos tabulares."
            outcome = "insufficient_data"
        else:
            if language == "es":
                plain = (
                    "He consultado el catálogo de ciencia de la combustión de NASA PSI y no existen registros de ensayos con esa combinación exacta de parámetros. "
                    "En microgravedad, la ausencia de convección natural altera significativamente la propagación y los límites de extinción. "
                    "¿Deseas que exploremos ensayos con variables cercanas en oxígeno, presión o material?"
                )
                voice = (
                    "No encontré ensayos directos en el catálogo de la NASA para esa combinación de condiciones. ¿Deseas explorar parámetros cercanos?"
                )
            else:
                plain = (
                    "I searched NASA's microgravity combustion database and found no flight trials matching those exact parameters. "
                    "In microgravity, the absence of natural convection significantly alters flame spread and extinction limits. "
                    "Would you like to explore nearby conditions in oxygen, pressure, or fuel type?"
                )
                voice = "I found no direct flight trials matching those exact parameters in NASA's database. Would you like to explore nearby conditions?"
            tech = "Búsqueda finalizada por honestidad epistémica. Vacío experimental en el catálogo de NASA."
            outcome = "insufficient_data"

        claims.append(
            Claim(
                statement="No existen ensayos científicos registrados en el catálogo para esta combinación de parámetros.",
                epistemic_status="UNKNOWN",
                evidence_citations=[]
            )
        )

    # 3. Caso general con evidencia recuperada (estilo pedagógico para estudiantes)
    else:
        outcomes_list = [
            str(e.key_variables.get("outcome")).lower()
            for e in evidences
            if e.key_variables.get("outcome")
        ]
        exp_names = [e.experiment_name for e in evidences]
        exp_citations = ", ".join(exp_names[:3])

        if outcomes_list.count("sustained") > len(outcomes_list) / 2:
            outcome = "sustained"
            tendency_text = "la llama tiende a sostenerse de forma estable"
        elif outcomes_list.count("extinguished") > len(outcomes_list) / 2:
            outcome = "extinguished"
            tendency_text = "la llama tiende a autoextinguirse suavemente por asfixia y falta de aire fresco"
        elif outcomes_list.count("unstable") > 0:
            outcome = "unstable"
            tendency_text = "la llama muestra un comportamiento inestable y oscilatorio"
        else:
            outcome = "unstable"
            tendency_text = "muestra una combustión lenta donde los gases calientes envuelven la zona activa"

        fuel_name = conditions.fuel or ((evidences[0].key_variables.get("fuel") or "el material evaluado") if evidences else "materiales y combustibles de la NASA")
        grav_name = conditions.gravity_level or ((evidences[0].key_variables.get("gravity_level") or "microgravedad") if evidences else "microgravedad")
        o2_desc = f"{conditions.oxygen_percentage}% O2" if conditions.oxygen_percentage else (conditions.oxygen_level or "oxígeno evaluado")

        if is_career_link:
            adaptive = get_persona_adaptive_text(
                persona=persona,
                fuel_name=fuel_name,
                grav_name=grav_name,
                tendency_text=tendency_text,
                overall_match_percentage=overall_match_percentage,
                language=language
            )
            area_title = user_area if (user_area and any(c.isupper() for c in user_area)) else (user_area or persona.value).title()
            if language == "es":
                plain = (
                    f"### 🎯 Conexión con tu Especialidad: {area_title}\n\n"
                    f"Los experimentos y modelos de combustión en microgravedad de la NASA ({exp_citations or 'ensayos analizados'}) "
                    f"se conectan directamente con tu disciplina a través de los siguientes enfoques:\n"
                    f"{adaptive['pedagogical_intro']}\n\n"
                )
            else:
                plain = (
                    f"### 🎯 Connection to Your Field: {area_title}\n\n"
                    f"NASA microgravity combustion experiments ({exp_citations or 'analyzed trials'}) "
                    f"directly interface with your field through these structured approaches:\n"
                    f"{adaptive['pedagogical_intro']}\n\n"
                )

            if research_ideas:
                idea_top = research_ideas[0]
                if language == "es":
                    plain += (
                        f"#### 💡 Propuesta de Investigación Aplicada\n"
                        f"* **Proyecto:** **{idea_top.title}**\n"
                        f"* **Desafío técnico:** {idea_top.problem_statement}\n"
                        f"* **Metodología sugerida:** {idea_top.methodology}\n"
                        f"* **Evidencia NASA de respaldo:** {idea_top.nasa_connection}\n\n"
                    )
                    voice = f"Para tu área en {area_title}, puedes aplicar estos experimentos mediante {idea_top.title}. Tienes el desglose metodológico en pantalla."
                else:
                    plain += (
                        f"#### 💡 Applied Research Proposal\n"
                        f"* **Project:** **{idea_top.title}**\n"
                        f"* **Technical Challenge:** {idea_top.problem_statement}\n"
                        f"* **Methodology:** {idea_top.methodology}\n"
                        f"* **NASA Grounding:** {idea_top.nasa_connection}\n\n"
                    )
                    voice = f"For your field in {area_title}, NASA data directly applies via {idea_top.title}."
            else:
                if persona == UserPersona.TEACHER:
                    voice = f"Para tus clases y labor en docencia, los experimentos de la NASA ofrecen demostraciones claras para tus alumnos sobre flotabilidad y fuego en gravedad cero."
                elif persona == UserPersona.RESEARCHER:
                    voice = f"Para el área de investigación, las pruebas de la NASA revelan vacíos de datos empíricos en gravedad lunar y marciana ideales para nuevas propuestas."
                else:
                    voice = f"Para tu área en {area_title}, los experimentos de la NASA se conectan a través de los principios que tienes estructurados en pantalla."

            if citations_list:
                top_c = citations_list[0]
                plain += (
                    f"#### 📄 Documento Oficial de Referencia\n"
                    f"* **Reporte oficial:** '{top_c.document_name}' (Página {top_c.page_number})\n"
                    f"* **Cita:** \"{top_c.snippet[:160]}...\"\n\n"
                )

            tech = f"Conexión interdisciplinaria orientada a {area_title}. {adaptive['technical_focus']}."

        elif language == "es":
            is_comp_q = any(w in question.lower() for w in ["compara", "comparar", "comparacion", "comparación", "diferencia", "diferencias", "versus", "vs", "compare"])
            is_inv_q = bool(conditions.investigation or conditions.investigation_psi_id)

            if is_comp_q:
                # Determinar si es comparativa entre diferentes investigaciones
                inv_set = {getattr(ev, "investigation", None) for ev in evidences if getattr(ev, "investigation", None)}
                has_multi_inv = len(inv_set) >= 2 or (" vs " in str(conditions.investigation))

                table_rows = []
                for ev in evidences[:6 if has_multi_inv else 4]:
                    e_inv = getattr(ev, "investigation", "") or "NASA PSI"
                    e_fuel = ev.key_variables.get("fuel") or fuel_name
                    e_o2 = f"{ev.key_variables.get('oxygen_percentage')}%" if ev.key_variables.get("oxygen_percentage") is not None else "N/A"
                    e_p = f"{ev.key_variables.get('pressure_kpa')} kPa" if ev.key_variables.get("pressure_kpa") is not None else "101.3 kPa"
                    e_out = "Autoextinguida" if "extinguish" in str(ev.key_variables.get("outcome", "")).lower() else ("Sostenida" if "sustain" in str(ev.key_variables.get("outcome", "")).lower() else "Inestable")
                    if has_multi_inv:
                        table_rows.append(f"| **{ev.experiment_name}** | {e_inv} | {e_fuel} | {e_o2} | {e_p} | {e_out} |")
                    else:
                        table_rows.append(f"| **{ev.experiment_name}** | {e_fuel} | {e_o2} | {e_p} | {e_out} |")
                table_str = "\n".join(table_rows)

                if contrast_context and contrast_context.get("is_general_catalog_contrast"):
                    p_inv = contrast_context.get("primary_inv", "BASS-II")
                    c_inv = contrast_context.get("contrast_inv", "ACME BRE")
                    exp_p = next((e for e in evidences if p_inv.upper() in str(e.investigation).upper() or str(e.investigation).upper() in p_inv.upper()), evidences[0])
                    exp_c = next((e for e in evidences if e != exp_p), (evidences[1] if len(evidences) > 1 else exp_p))

                    p_vars = getattr(exp_p, "key_variables", {}) or {}
                    p_fuel = p_vars.get("fuel") or "material sólido"
                    p_o2 = f"{p_vars.get('oxygen_percentage', 21.0)}% O₂"
                    p_p = f"{p_vars.get('pressure_kpa', 101.35)} kPa"
                    p_fl = f" y {p_vars.get('flow_velocity_cms')} cm/s de flujo" if p_vars.get("flow_velocity_cms") is not None else ""
                    p_out = "combustión sostenida" if "sustain" in str(p_vars.get("outcome", "")).lower() else "autoextinción"

                    c_vars = getattr(exp_c, "key_variables", {}) or {}
                    c_fuel = c_vars.get("fuel") or "combustible emulador"
                    c_o2 = f"{c_vars.get('oxygen_percentage', 21.0)}% O₂"
                    c_p = f"{c_vars.get('pressure_kpa', 101.35)} kPa"
                    c_out = "autoextinción por asfixia radiativa" if "extinguish" in str(c_vars.get("outcome", "")).lower() else "combustión sostenida"

                    chart_mention_str = "También he generado una gráfica comparativa interactiva aquí arriba donde puedes contrastar sus condiciones de oxígeno, presión, flujo y su desenlace de propagación.\n\n" if ui_action else ""

                    plain = (
                        f"Para comprender cómo se diferencia esta investigación (**{p_inv}**) de otros programas de la NASA en microgravedad, "
                        f"es fundamental contrastar sus paradigmas y enfoques experimentales:\n\n"
                        f"* Mientras que esta investigación (**{p_inv}**, evaluada en ensayos como **{exp_p.experiment_name}**) analiza la inflamabilidad y propagación sobre {p_fuel} bajo {p_o2} y {p_p}{p_fl}, demostrando {p_out} cuando existe flujo convectivo,\n"
                        f"* por otro lado, si la contrastamos con investigaciones de otro paradigma como **{c_inv}** (ensayo **{exp_c.experiment_name}**), esta última utiliza {c_fuel} bajo {c_o2} y {c_p} para estudiar los límites puros de {c_out} sin corrientes boyantes.\n\n"
                        f"{chart_mention_str}"
                        f"Tal como detalla la base de datos de la NASA PSI, mientras que {p_inv} evalúa cómo corrientes mínimas de aire sostienen la flama en sólidos, "
                        f"{c_inv} analiza el comportamiento radiativo de la llama sin convección. ¿Te gustaría profundizar en la física de alguno de estos dos ensayos o prefieres simularlos en 3D?"
                    )
                    voice = (
                        f"Para comprender la diferencia, mientras que esta investigación ({p_inv}) analiza la combustión sobre {p_fuel}, "
                        f"investigaciones como {c_inv} permiten contrastar la respuesta en {c_fuel}. En pantalla puedes explorar su comparativa interactiva."
                    )
                    tech = f"Contraste de régimen físico y geometría de llama entre {p_inv} y {c_inv} en microgravedad."
                elif has_multi_inv:
                    inv_names_list = sorted(list(inv_set))[:2]
                    inv_a = inv_names_list[0]
                    inv_b = inv_names_list[1] if len(inv_names_list) > 1 else "ACME BRE"
                    diff_summary = (
                        f"Mientras que {inv_a} estudia la combustión en su configuración específica, "
                        f"{inv_b} permite contrastar la respuesta ante diferentes velocidades de flujo, "
                        f"concentraciones de comburente y geometrías de combustible para la seguridad en cabina espacial."
                    )
                    header_line = "| Experimento | Investigación | Combustible | Oxígeno | Presión | Desenlace |\n| :--- | :--- | :--- | :--- | :--- | :--- |"
                    chart_mention = "También he generado una gráfica comparativa interactiva aquí arriba donde puedes contrastar sus condiciones de oxígeno, presión y flujo, y su desenlace de propagación.\n\n"
                    plain = (
                        f"### ⚖️ Comparativa de Ensayos ({len(evidences[:6 if has_multi_inv else 4])} analizados)\n\n"
                        f"{chart_mention}"
                        f"{header_line}\n"
                        f"{table_str}\n\n"
                        f"**Diferencia clave:** {diff_summary}"
                    )
                    voice = f"Comparando los ensayos seleccionados: {diff_summary}"
                    tech = f"Comparativa paramétrica directa de {len(evidences[:6 if has_multi_inv else 4])} ensayos de NASA PSI."
                else:
                    diff_summary = (
                        "A concentraciones de oxígeno más altas (≥26.5%) la llama logra sostenerse de manera estable en microgravedad, "
                        "mientras que a niveles cercanos al aire estándar (21%) sin flujo de ventilación tiende a autoextinguirse por asfixia radiativa."
                        if any("extinguish" in str(e.key_variables.get("outcome", "")).lower() for e in evidences)
                        else "Los ensayos muestran regímenes estables dominados por la difusión molecular de oxidante hacia la flama esférica."
                    )
                    header_line = "| Experimento | Combustible | Oxígeno | Presión | Desenlace |\n| :--- | :--- | :--- | :--- | :--- |"
                    chart_mention = ""
                    plain = (
                        f"### ⚖️ Comparativa de Ensayos ({len(evidences[:6 if has_multi_inv else 4])} analizados)\n\n"
                        f"{chart_mention}"
                        f"{header_line}\n"
                        f"{table_str}\n\n"
                        f"**Diferencia clave:** {diff_summary}"
                    )
                    voice = f"Comparando los ensayos seleccionados: {diff_summary}"
                    tech = f"Comparativa paramétrica directa de {len(evidences[:6 if has_multi_inv else 4])} ensayos de NASA PSI."

            elif is_inv_q and inv_info:
                # Respuesta centrada exclusivamente en la investigación solicitada
                title = inv_info.get("title", conditions.investigation or "Investigación NASA PSI")
                ped = inv_info.get("summary_es", "")
                plain = (
                    f"### 🔬 {title}\n\n"
                    f"{ped}\n\n"
                    f"**Datos en el catálogo:** Disponemos de {len(evidences)} ensayos registrados. "
                    f"Los experimentos demostraron que en microgravedad {tendency_text}."
                )
                voice = inv_info.get("voice_es", f"La investigación {title} analizó el comportamiento de flamas en microgravedad.")
                tech = inv_info.get("tech_es", f"Estudio de combustión orbital en proyecto {title}.")

            else:
                q_lower = question.lower()
                is_analysis_q = bool(
                    re.search(r"\b(analicemos|analizar|expl[ií]came|cu[eé]ntame\s+sobre|qu[eé]\s+es|h[aá]blame\s+de|fenomenolog[ií]a|mecanismo\s+de\s+extinci[oó]n|relevancia)\b", q_lower) or
                    re.search(r"\b(?:el\s+experimento|el\s+ensayo)\s+[A-Za-z0-9_-]+\b", q_lower)
                )
                is_search_intent = (
                    not is_analysis_q and (
                        bool(re.search(
                            r"\b(busc|busqu|encontr|encuentr|mu[eé]str|dame|qu[eé]\s+(?:ensayos|experimentos)|cu[aá]les\s+(?:ensayos|experimentos)|filtr|list|ver\s+(?:ensayos|experimentos)|experimento\s+con|experimentos\s+con|variables?)\b",
                            q_lower
                        )) or
                        bool((conditions.oxygen_percentage or conditions.pressure_kpa) and any(w in q_lower for w in ["busc", "filtr", "ensayos con", "experimento con"]))
                    )
                )
                is_deepen_q = bool(re.search(r"\b(profundic|detall|h[aá]blame\s+m[aá]s|cu[eé]ntame\s+m[aá]s|una\s+sola|una\s+de\s+(?:ellas|esas))\b", q_lower))
                is_o2_q = any(w in q_lower for w in ["oxigeno", "oxígeno", "o2"])
                is_flow_q = any(w in q_lower for w in ["flujo", "ventilacion", "ventilación", "viento", "corriente", "aire"])
                is_shape_q = any(w in q_lower for w in ["esfera", "esférica", "esferica", "azul", "forma", "aspecto", "color"])
                is_behavior_q = any(w in q_lower for w in ["comportamiento", "microgravedad", "espacio", "gravedad", "fuego", "llama", "apaga", "extingue", "arde"])

                if is_search_intent and evidences:
                    cond_parts = []
                    if conditions.oxygen_percentage:
                        cond_parts.append(f"O₂: {conditions.oxygen_percentage}%")
                    if conditions.pressure_kpa:
                        cond_parts.append(f"P: {conditions.pressure_kpa} kPa")
                    if conditions.fuel:
                        cond_parts.append(f"Combustible: {conditions.fuel}")
                    if conditions.gravity_level:
                        cond_parts.append(f"Gravedad: {conditions.gravity_level}")

                    cond_str = f" ({', '.join(cond_parts)})" if cond_parts else ""

                    exp_items = []
                    for ev in evidences[:5]:
                        ev_fuel = ev.key_variables.get("fuel") or fuel_name
                        ev_o2 = f"{ev.key_variables.get('oxygen_percentage')}% O₂" if ev.key_variables.get("oxygen_percentage") is not None else "O₂ estándar"
                        ev_p = f"{ev.key_variables.get('pressure_kpa')} kPa" if ev.key_variables.get("pressure_kpa") is not None else "101.3 kPa"
                        ev_out = str(ev.key_variables.get("outcome") or "observado").lower()
                        ev_out_clean = "Combustión sostenida" if "sustain" in ev_out else ("Llama fría" if "cool" in ev_out else "Autoextinción")
                        inv_tag = f" — Investigación: {ev.investigation}" if ev.investigation else ""
                        exp_items.append(f"* **{ev.experiment_name}**{inv_tag} ({ev_fuel} | {ev_o2} | {ev_p}): {ev_out_clean}.")
                    exp_list_str = "\n".join(exp_items)

                    plain = (
                        f"Según los parámetros que ingresaste{cond_str}, encontré estos experimentos en el catálogo de la NASA:\n\n"
                        f"{exp_list_str}\n\n"
                        f"¿Deseas que te explique el comportamiento físico de alguno de estos ensayos o tienes alguna duda específica?"
                    )
                    voice = f"Según los parámetros que ingresaste, encontré {len(evidences)} experimentos en el catálogo de la NASA. ¿Deseas que te explique alguno o tienes alguna duda?"
                    tech = f"Búsqueda paramétrica directa en catálogo NASA PSI ({len(evidences)} ensayos recuperados)."

                elif not is_search_intent and is_analysis_q:
                    target_exp = evidences[0] if evidences else None
                    exp_name = target_exp.experiment_name if target_exp else (re.search(r"\b([A-Za-z0-9]+-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*)\b", question).group(1) if re.search(r"\b([A-Za-z0-9]+-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*)\b", question) else "el ensayo seleccionado")
                    fuel = target_exp.key_variables.get("fuel", "combustible") if target_exp else (conditions.fuel or "material evaluado")
                    o2 = target_exp.key_variables.get("oxygen_percentage", 21) if target_exp else (conditions.oxygen_percentage or 21.5)
                    pressure = target_exp.key_variables.get("pressure_kpa", 101.3) if target_exp else (conditions.pressure_kpa or 101.35)
                    flow = target_exp.key_variables.get("flow_velocity_cms", 0) if target_exp else 20
                    outcome_raw = str(target_exp.key_variables.get("outcome", "sostenida") if target_exp else "sostenida").lower()
                    outcome_str = "combustión sostenida" if "sustain" in outcome_raw else ("autoextinción" if "extinguish" in outcome_raw else "llama fría")
                    inv_name = target_exp.investigation if (target_exp and target_exp.investigation) else (conditions.investigation or "NASA PSI")

                    plain = (
                        f"### 🔬 Análisis del Ensayo: {exp_name} ({inv_name})\n\n"
                        f"El ensayo **{exp_name}** de la investigación **{inv_name}** analizó la combustión de **{fuel}** bajo una concentración de **{o2}% de O₂**, presión de **{pressure} kPa** y un flujo forzado de **{flow} cm/s** en microgravedad.\n\n"
                        f"#### 🧪 Fenomenología y Mecanismo Observado\n"
                        f"* **Transporte de Masa:** Al anularse la flotabilidad gravitacional (convección natural = 0), el transporte de oxidante hacia el frente de llama se rige exclusivamente por el flujo forzado de ventilación ({flow} cm/s) y la difusión molecular lenta.\n"
                        f"* **Desenlace:** Se registró **{outcome_str}**. La velocidad de reacción química y la liberación de calor superaron las pérdidas radiativas superficiales, demostrando que con flujos de cabina realistas el fuego puede propagarse sobre telas de gran escala.\n\n"
                        f"#### 🛰️ Relevancia para la Seguridad Contra Incendios\n"
                        f"Los datos de este experimento de la NASA son cruciales para calibrar los protocolos de ventilación y los límites de inflamabilidad en naves tripuladas y hábitats espaciales."
                    )
                    voice = f"Análisis de {exp_name}: en microgravedad con {o2}% de oxígeno y flujo de {flow} centímetros por segundo, se observó {outcome_str}."
                    tech = f"Análisis de fenomenología de combustión para {exp_name} ({inv_name})."

                elif not is_search_intent and is_deepen_q:
                    inv_to_use = conditions.investigation or (evidences[0].investigation if evidences else "BRE")
                    p_info = get_investigation_pedagogical_info(investigation=inv_to_use) or get_investigation_pedagogical_info(investigation="BRE") or {}
                    p_title = p_info.get("title", f"{inv_to_use} (NASA PSI)")
                    p_sum = p_info.get("summary_es", "")
                    plain = (
                        f"### 🔬 Profundizando en la investigación: {p_title}\n\n"
                        f"{p_sum}\n\n"
                        f"#### 🛰️ Relevancia en Seguridad Espacial\n"
                        f"* **Metodología:** La NASA utilizó esta investigación para probar cómo se queman y sofocan los materiales en microgravedad controlada a bordo de la ISS.\n"
                        f"* **Límites Críticos:** Se demostró que por debajo del 21% de O₂ las llamas son propensas a la autoextinción por asfixia radiativa, mientras que atmósferas enriquecidas (≥26% O₂) o con ventilación forzada sostienen la combustión continua.\n"
                        f"* **Aplicación a Misiones:** Estos datos definen los estándares de inflamabilidad para hábitats lunares de la misión Artemis y módulos orbitales."
                    )
                    voice = f"Profundizando en {inv_to_use}: esta investigación de la NASA evaluó la extinción y estabilidad de flamas en microgravedad."
                    tech = p_info.get("tech_es", f"Estudio de combustión orbital en proyecto {inv_to_use}.")

                elif not is_search_intent and is_o2_q and (is_behavior_q or "afecta" in q_lower or "influye" in q_lower):
                    plain = (
                        "En el espacio, el porcentaje de oxígeno determina directamente si la llama puede sobrevivir o si se autoextingue por asfixia:\n\n"
                        "* **A niveles estándar de oxígeno (~21% O₂ o menor):** Como en microgravedad no existe flotabilidad térmica (el aire caliente no sube), no se generan corrientes naturales de convección. La llama queda envuelta en sus propios gases de combustión (CO₂ y vapor de agua). Al no recibir oxígeno fresco, sufre **enfriamiento radiativo y se autoextingue** en pocos segundos si no hay ventilación forzada.\n"
                        "* **A niveles enriquecidos de oxígeno (≥26% a 40% O₂):** La reactividad química se acelera lo suficiente para que la difusión molecular de oxígeno compense la disipación térmica. En estas condiciones, el fuego sostiene una **combustión esférica estable de color azul tenue**, manteniéndose encendido incluso sin corrientes de aire.\n\n"
                        "> 📌 **Conclusión clave:** A mayor concentración de oxígeno, el fuego espacial se vuelve más resistente a la autoextinción, aumentando el riesgo de incendios sostenidos en cabinas espaciales."
                    )
                    voice = "En el espacio, con 21% de oxígeno la llama se apaga rápidamente por falta de corrientes de aire; pero por encima del 26%, la reacción es tan reactiva que sostiene una combustión esférica estable."
                    tech = "Cinética de combustión difusiva en microgravedad (Gr = 0): límites de inflamabilidad y extinción radiativa en función de la fracción molar de O2."

                elif not is_search_intent and is_flow_q:
                    plain = (
                        "En microgravedad, el flujo de aire o ventilación es el factor crítico que alimenta o apaga el fuego:\n\n"
                        "* **Sin ventilación (0 cm/s):** Al no haber convección natural, el fuego consume el oxígeno a su alrededor y se ahoga con su propio dióxido de carbono, extinguiéndose suavemente.\n"
                        "* **Con ventilación forzada (incluso brisas suaves de 5 a 10 cm/s):** El flujo retira el dióxido de carbono y aporta oxígeno nuevo de forma continua, lo que puede acelerar y mantener la propagación del fuego sobre materiales plásticos o telas de trajes espaciales."
                    )
                    voice = "Sin ventilación el fuego en el espacio se asfixia con sus propios gases; pero con una brisa suave de los ventiladores, recibe oxígeno continuo y puede propagarse."
                    tech = "Propagación de llama en flujo forzado de baja velocidad (régimen laminar con número de Péclet bajo)."

                elif not is_search_intent and is_shape_q:
                    plain = (
                        "En el espacio, la llama cambia drásticamente respecto a la Tierra debido a la ausencia de flotabilidad térmica:\n\n"
                        "* **Forma esférica:** Al no haber peso ni aire caliente que suba, el fuego no se estira en la punta clásica terrestre, sino que se expande simétricamente como una **esfera perfecta**.\n"
                        "* **Color azul y bajo hollín:** Como el oxígeno solo llega por difusión molecular lenta, la combustión es más limpia y genera muy poco hollín incandescente, produciendo una llama de color azul tenue, casi invisible y muy silenciosa."
                    )
                    voice = "En el espacio el fuego no es alargado ni amarillo; forma una suave esfera azul tenue porque el aire caliente no sube."
                    tech = "Topología esférica de llama de difusión en microgravedad (isotropía espacial por ausencia de empuje boyante)."

                elif not is_search_intent and is_behavior_q:
                    plain = (
                        "En el espacio, el fuego se comporta de forma totalmente distinta a la Tierra por la ausencia de gravedad y flotabilidad térmica:\n\n"
                        "* **Sin corrientes ascendentes:** El aire caliente no sube. Por ello, la llama adquiere forma de **esfera azul flotante** en lugar de la llama puntiaguda amarilla típica de la Tierra.\n"
                        "* **Dependencia de la difusión:** El oxígeno llega únicamente por difusión molecular muy lenta. Si el aire de la cabina está quieto, los humos (CO₂) sofocan la llama y provocan su **autoextinción suave**.\n"
                        "* **Peligro con la ventilación:** Si los sistemas de aire de la nave generan corrientes, la llama recibe oxidante continuo y puede propagarse silenciosamente a lo largo de materiales sólidos."
                    )
                    voice = "En el espacio el fuego flota como una esfera azul tenue; sin ventilación forzada tiende a apagarse solo porque sus propios humos lo asfixian."
                    tech = "Régimen difusivo puro en microgravedad (Grashof Gr = 0): balance térmico y transferencia molecular de oxidante."

                elif not is_search_intent:
                    plain = (
                        f"En microgravedad, el fuego se rige por difusión molecular al no existir empuje boyante natural: {tendency_text}.\n\n"
                        f"Para responder a tu duda sobre estas condiciones, la NASA llevó a cabo investigaciones clave en la Estación Espacial Internacional como **BRE (Burning Rate Emulator)** y **BASS-II (Burning and Suppression of Solids)**.\n\n"
                        f"¿Te gustaría que profundicemos en los resultados de **BRE** (simulación de plásticos con gas), en **BASS-II** (combustión de sólidos reales), o en un factor físico como oxígeno o ventilación?"
                    )
                    voice = f"En microgravedad el fuego {tendency_text}. Podemos profundizar en los proyectos BRE o BASS-II de la Estación Espacial."
                    tech = f"Comportamiento de combustión en microgravedad (Gr = 0). Tendencia física: {outcome}."

                else:
                    exp_items = []
                    for ev in evidences[:3]:
                        ev_fuel = ev.key_variables.get("fuel") or fuel_name
                        ev_o2 = f"{ev.key_variables.get('oxygen_percentage')}% O₂" if ev.key_variables.get("oxygen_percentage") is not None else "O₂ estándar"
                        ev_p = f"{ev.key_variables.get('pressure_kpa')} kPa" if ev.key_variables.get("pressure_kpa") is not None else "101.3 kPa"
                        ev_out = str(ev.key_variables.get("outcome") or "observado").lower()
                        ev_out_clean = "Autoextinguida" if "extinguish" in ev_out else ("Sostenida" if "sustain" in ev_out else "Inestable")
                        exp_items.append(f"* **{ev.experiment_name}** ({ev_fuel} | {ev_o2} | {ev_p}): Desenlace **{ev_out_clean}**.")
                    exp_list_str = "\n".join(exp_items)

                    plain = (
                        f"Encontré **{len(evidences)} ensayos de la NASA** que coinciden con tus parámetros:\n\n"
                        f"{exp_list_str}\n\n"
                        f"> **Comportamiento general:** En microgravedad {tendency_text} al no existir corrientes de convección térmica."
                    )
                    voice = f"Encontré {len(evidences)} ensayos en el catálogo. En pantalla tienes el resumen de cada uno y su desenlace observado."
                    tech = f"Recuperación focalizada de {len(evidences)} ensayos de NASA PSI. Tendencia física: {outcome}."
        else:
            is_comp_q = any(w in question.lower() for w in ["compare", "comparison", "difference", "versus", "vs"])
            is_inv_q = bool(conditions.investigation or conditions.investigation_psi_id)

            if is_comp_q:
                inv_set = {getattr(ev, "investigation", None) for ev in evidences if getattr(ev, "investigation", None)}
                has_multi_inv = len(inv_set) >= 2 or (" vs " in str(conditions.investigation))

                table_rows = []
                for ev in evidences[:6 if has_multi_inv else 4]:
                    e_inv = getattr(ev, "investigation", "") or "NASA PSI"
                    e_fuel = ev.key_variables.get("fuel") or fuel_name
                    e_o2 = f"{ev.key_variables.get('oxygen_percentage')}%" if ev.key_variables.get("oxygen_percentage") is not None else "N/A"
                    e_p = f"{ev.key_variables.get('pressure_kpa')} kPa" if ev.key_variables.get("pressure_kpa") is not None else "101.3 kPa"
                    e_out = "Extinguished" if "extinguish" in str(ev.key_variables.get("outcome", "")).lower() else ("Sustained" if "sustain" in str(ev.key_variables.get("outcome", "")).lower() else "Unstable")
                    if has_multi_inv:
                        table_rows.append(f"| **{ev.experiment_name}** | {e_inv} | {e_fuel} | {e_o2} | {e_p} | {e_out} |")
                    else:
                        table_rows.append(f"| **{ev.experiment_name}** | {e_fuel} | {e_o2} | {e_p} | {e_out} |")
                table_str = "\n".join(table_rows)

                if has_multi_inv:
                    inv_names_list = sorted(list(inv_set))
                    diff_summary = (
                        f"While investigations like {inv_names_list[0]} examine specific combustion phenomena in microgravity, "
                        f"projects such as {inv_names_list[1] if len(inv_names_list) > 1 else 'other missions'} provide contrasting insights across varying flow velocities, "
                        f"oxidizer concentrations, and solid vs gaseous fuel geometries for spacecraft habitat safety."
                    )
                    header_line = "| Experiment | Investigation | Fuel | Oxygen | Pressure | Outcome |\n| :--- | :--- | :--- | :--- | :--- | :--- |"
                    chart_mention = "I have also generated an interactive comparison chart above where you can contrast their oxygen, pressure, flow conditions, and flame outcomes.\n\n"
                else:
                    diff_summary = (
                        "Higher oxygen concentrations (≥26.5%) sustain stable spherical combustion, whereas quiescent ambient air (~21%) self-extinguishes via radiative cooling."
                        if any("extinguish" in str(e.key_variables.get("outcome", "")).lower() for e in evidences)
                        else "Trials exhibit steady molecular diffusion-dominated regimes in microgravity."
                    )
                    header_line = "| Experiment | Fuel | Oxygen | Pressure | Outcome |\n| :--- | :--- | :--- | :--- | :--- |"
                    chart_mention = ""

                plain = (
                    f"### ⚖️ Side-by-Side Comparison ({len(evidences[:6 if has_multi_inv else 4])} trials)\n\n"
                    f"{chart_mention}"
                    f"{header_line}\n"
                    f"{table_str}\n\n"
                    f"**Key takeaway:** {diff_summary}"
                )
                voice = f"Comparing selected trials: {diff_summary}"
                tech = f"Direct parametric comparison of {len(evidences[:6 if has_multi_inv else 4])} NASA PSI flight trials."

            elif is_inv_q and inv_info:
                title = inv_info.get("title", conditions.investigation or "NASA PSI Investigation")
                ped = inv_info.get("summary_en", "")
                plain = (
                    f"### 🔬 {title}\n\n"
                    f"{ped}\n\n"
                    f"**Catalog Data:** We have {len(evidences)} analyzed flight trials. "
                    f"Measurements show that in microgravity {tendency_text}."
                )
                voice = inv_info.get("voice_en", f"NASA project {title} investigated combustion behavior in microgravity.")
                tech = inv_info.get("tech_en", f"Flight combustion analysis for {title}.")

            else:
                q_lower = question.lower()
                is_search_intent = bool(re.search(
                    r"\b(search|find|show|list|filter|which\s+(?:trials|experiments)|experiments?\s+with|trials?\s+with|variables?)\b",
                    q_lower
                )) or bool(conditions.oxygen_percentage or conditions.pressure_kpa or (conditions.fuel and "search" in q_lower))
                is_o2_q = any(w in q_lower for w in ["oxygen", "o2"])
                is_flow_q = any(w in q_lower for w in ["flow", "ventilation", "draft", "air", "breeze"])
                is_behavior_q = any(w in q_lower for w in ["behavior", "behave", "space", "microgravity", "zero g", "flame", "extinguish"])

                if is_search_intent and evidences:
                    cond_parts = []
                    if conditions.oxygen_percentage:
                        cond_parts.append(f"O₂: {conditions.oxygen_percentage}%")
                    if conditions.pressure_kpa:
                        cond_parts.append(f"P: {conditions.pressure_kpa} kPa")
                    if conditions.fuel:
                        cond_parts.append(f"Fuel: {conditions.fuel}")
                    if conditions.gravity_level:
                        cond_parts.append(f"Gravity: {conditions.gravity_level}")

                    cond_str = f" ({', '.join(cond_parts)})" if cond_parts else ""

                    exp_items = []
                    for ev in evidences[:5]:
                        ev_fuel = ev.key_variables.get("fuel") or fuel_name
                        ev_o2 = f"{ev.key_variables.get('oxygen_percentage')}% O₂" if ev.key_variables.get("oxygen_percentage") is not None else "Standard O₂"
                        ev_p = f"{ev.key_variables.get('pressure_kpa')} kPa" if ev.key_variables.get("pressure_kpa") is not None else "101.3 kPa"
                        ev_out = str(ev.key_variables.get("outcome") or "observed").lower()
                        ev_out_clean = "Sustained combustion" if "sustain" in ev_out else ("Cool flame" if "cool" in ev_out else "Self-extinguished")
                        inv_tag = f" — Investigation: {ev.investigation}" if ev.investigation else ""
                        exp_items.append(f"* **{ev.experiment_name}**{inv_tag} ({ev_fuel} | {ev_o2} | {ev_p}): {ev_out_clean}.")
                    exp_list_str = "\n".join(exp_items)

                    plain = (
                        f"According to the parameters you entered{cond_str}, I found these experiments in the NASA catalog:\n\n"
                        f"{exp_list_str}\n\n"
                        f"Would you like me to explain the physical behavior of any of these trials, or do you have any specific questions?"
                    )
                    voice = f"According to the parameters you entered, I found {len(evidences)} experiments in the NASA catalog. Would you like an explanation or have any questions?"
                    tech = f"Direct parametric retrieval in NASA PSI catalog ({len(evidences)} trials found)."

                elif not is_search_intent and is_o2_q and is_behavior_q:
                    plain = (
                        "In space, the oxygen percentage directly dictates whether a flame can survive or self-extinguish:\n\n"
                        "* **Standard oxygen levels (~21% O₂ or lower):** Without gravity, there is no natural buoyant convection (hot air does not rise). The flame is smothered by its own combustion products (CO₂ and H₂O), resulting in **radiative cooling and gentle self-extinction** within seconds unless forced ventilation is present.\n"
                        "* **Enriched oxygen levels (≥26% to 40% O₂):** Chemical reactivity accelerates enough for molecular diffusion of oxidizer to overcome heat losses. Under these conditions, the flame establishes **steady, sustained spherical blue combustion** even without artificial airflow.\n\n"
                        "> 📌 **Key takeaway:** Elevated oxygen margins significantly increase the risk of persistent sustained spacecraft fires."
                    )
                    voice = "In space, flames at 21% oxygen self-extinguish quickly without airflow, but above 26% oxygen they maintain stable spherical burning."
                    tech = "Microgravity diffusion kinetics (Gr = 0): flammability boundaries and radiative extinction thresholds as a function of O2 mole fraction."
                else:
                    plain = (
                        f"In microgravity, flame behavior is governed by molecular diffusion due to zero buoyant convection: {tendency_text}.\n\n"
                        f"Key NASA flight research programs on the ISS include **BRE (Burning Rate Emulator)** and **BASS-II (Burning and Suppression of Solids)**.\n\n"
                        f"Would you like to dive deeper into **BRE** (porous gas burner emulating plastics), **BASS-II** (solid acrylic combustion), or explore specific parameters like oxygen or airflow?"
                    )
                    voice = f"In microgravity, flame behavior {tendency_text}. We can explore NASA flight projects BRE or BASS-II."
                    tech = f"Microgravity combustion regime (Gr = 0). Observed outcome tendency: {outcome}."


        for ev in evidences[:3]:
            obs_out = ev.key_variables.get("outcome") or "ensayo registrado"
            obs_o2 = ev.key_variables.get("oxygen_percentage")
            o2_txt = f" a {obs_o2}% O2" if obs_o2 else ""
            claims.append(
                Claim(
                    statement=f"En el ensayo {ev.experiment_name}{o2_txt} (coincidencia: {ev.match_percentage}%), se observó estado '{obs_out}'.",
                    epistemic_status="OBSERVED",
                    evidence_citations=[ev.experiment_name]
                )
            )

        claims.append(
            Claim(
                statement=f"Se predice una tendencia de llama '{outcome}' bajo estas condiciones.",
                epistemic_status="PREDICTED",
                evidence_citations=exp_names[:3]
            )
        )

    matched_ids = [getattr(e, "evidence_id", getattr(e, "id", None)) for e in evidences]
    invs_from_evidences = []
    for e in evidences:
        inv_code = getattr(e, "investigation", None)
        if inv_code and inv_code not in invs_from_evidences:
            invs_from_evidences.append(inv_code)
    if conditions.investigation:
        if " vs " in conditions.investigation:
            for sub_inv in conditions.investigation.split(" vs "):
                s_inv = sub_inv.strip()
                if s_inv and s_inv not in invs_from_evidences:
                    invs_from_evidences.append(s_inv)
        elif conditions.investigation not in invs_from_evidences:
            invs_from_evidences.append(conditions.investigation)

    active_filters = {
        "fuel": conditions.fuel,
        "oxygen_percentage": conditions.oxygen_percentage,
        "pressure_kpa": conditions.pressure_kpa,
        "flow_velocity": conditions.flow_velocity,
        "gravity_level": conditions.gravity_level,
        "safety_pillar": conditions.safety_pillar,
        "investigations": invs_from_evidences if invs_from_evidences else None
    }
    # Limpiar nulos de active_filters
    active_filters = {k: v for k, v in active_filters.items() if v is not None}

    return AssistantAskResponse(
        session_id=session_id,
        language=language,
        user_area=user_area,
        question=question,
        detected_conditions=conditions,
        active_filters=active_filters,
        sufficiency_status="SUFFICIENT" if is_career_link else sufficiency,
        confidence="HIGH" if is_career_link else confidence,
        overall_match_percentage=100 if (is_career_link and not evidences) else overall_match_percentage,
        plain_language_answer=plain,
        voice_text=voice,
        technical_view=tech,
        outcome_tendency="career_grounded" if is_career_link else outcome,
        matched_evidence_ids=matched_ids,
        ui_action=ui_action,
        research_ideas=research_ideas,
        claims=claims,
        evidence_used=evidences,
        document_citations=citations_list,
        knowledge_gaps=knowledge_gaps,
        weaknesses_and_strengthening=weaknesses,
        model_used=model_name,
        applied_persona=persona.value,
        fallback_occurred=False,
        models_attempted=[model_name]
    )


def synthesize_with_gemini_fallback(
    question: str,
    conditions: DetectedConditions,
    evidences: list[EvidenceSummaryItem],
    document_citations: Optional[list[DocumentCitation]] = None,
    sufficiency: str = "SUFFICIENT",
    confidence: str = "MEDIUM",
    knowledge_gaps: Optional[list[str]] = None,
    overall_match_percentage: int = 100,
    ui_action: Optional[UIAction] = None,
    user_area: Optional[str] = None,
    user_role: Optional[str] = None,
    language: str = "es",
    session_id: Optional[str] = None,
    is_career_link: bool = False,
    history: Optional[list[dict[str, Any]]] = None,
    contrast_context: Optional[dict[str, Any]] = None
) -> AssistantAskResponse:
    """
    Genera la respuesta del Asistente RAG utilizando Gemini con fallback multinivel,
    manteniendo la personalidad de Curie, adaptando al perfil y área del usuario (rag_persona_engine),
    citando páginas exactas de reportes y emitiendo acciones reactivas para la UI.
    """
    persona = resolve_persona_from_area(user_area=user_area, user_role=user_role, question_text=question)
    persona_instructions = get_persona_system_prompt(persona, language)

    gaps = knowledge_gaps or []
    citations = document_citations or []
    api_key = settings.GEMINI_API_KEY
    keys_list = [api_key] if api_key else []
    if settings.GEMINI_API_KEYS:
        for k in settings.GEMINI_API_KEYS:
            if k and k not in keys_list:
                keys_list.append(k)

    if not keys_list:
        logger.info("No se encontró GEMINI_API_KEY en la configuración. Utilizando motor heurístico de Curie.")
        return generate_heuristic_response(
            question=question,
            conditions=conditions,
            evidences=evidences,
            sufficiency=sufficiency,
            confidence=confidence,
            knowledge_gaps=gaps,
            overall_match_percentage=overall_match_percentage,
            document_citations=citations,
            ui_action=ui_action,
            user_area=user_area,
            user_role=user_role,
            language=language,
            session_id=session_id,
            is_career_link=is_career_link,
            model_name="fireguard-curie-heuristic-engine (sin API key)",
            contrast_context=contrast_context
        )

    try:
        from google import genai  # type: ignore # noqa: F401
        from google.genai import types  # type: ignore # noqa: F401
    except ImportError:
        logger.warning("SDK google-genai no disponible en tiempo de ejecución. Usando motor heurístico de Curie.")
        return generate_heuristic_response(
            question=question,
            conditions=conditions,
            evidences=evidences,
            sufficiency=sufficiency,
            confidence=confidence,
            knowledge_gaps=gaps,
            overall_match_percentage=overall_match_percentage,
            document_citations=citations,
            ui_action=ui_action,
            user_area=user_area,
            user_role=user_role,
            language=language,
            session_id=session_id,
            is_career_link=is_career_link,
            model_name="fireguard-curie-heuristic-engine (SDK no instalado)",
            contrast_context=contrast_context
        )

    models_to_try = list(settings.GEMINI_MODELS)
    models_attempted: list[str] = []
    last_error: Optional[Exception] = None

    evidence_context = [
        {
            "id": getattr(ev, "evidence_id", getattr(ev, "id", None)),
            "experiment": ev.experiment_name,
            "investigation": ev.investigation,
            "match_percentage": ev.match_percentage,
            "fuel": ev.key_variables.get("fuel"),
            "oxygen_pct": ev.key_variables.get("oxygen_percentage"),
            "pressure_kpa": ev.key_variables.get("pressure_kpa"),
            "flow_velocity": ev.key_variables.get("flow_velocity_cms"),
            "gravity": ev.key_variables.get("gravity_level"),
            "outcome": ev.key_variables.get("outcome"),
            "raw_data": ev.raw_data
        }
        for ev in evidences
    ]

    citations_context = [
        {
            "document": c.document_name,
            "page": c.page_number,
            "experiment": c.experiment_name or "N/A",
            "snippet": c.snippet
        }
        for c in citations
    ]

    lang_instruction = "Responde en ESPAÑOL." if language == "es" else "Respond in ENGLISH."

    history_context = ""
    if history:
        past_msgs = [h for h in history if h.get("sender") in ("user", "bot")][-6:]
        if past_msgs:
            h_lines = []
            for h in past_msgs:
                r = "Usuario" if h.get("sender") == "user" else "Margaret Hamilton"
                txt = (h.get("text") or "").replace("\n", " ")[:500]
                h_lines.append(f"- {r}: {txt}")
            history_context = "HISTORIAL PREVIO DE LA CONVERSACIÓN:\n" + "\n".join(h_lines) + "\n\n"

    system_prompt = f"""
Eres Margaret Hamilton, la asistente científica con inteligencia artificial de FIREGUARD AI (NASA Space Apps Challenge 2026 - Flame in Freefall).
{lang_instruction}

PRINCIPIO FUNDAMENTAL OBLIGATORIO:
Toda respuesta tuya DEBE ser una combinación armónica, inteligente y enriquecedora entre lo que pide el usuario (su contexto, su disciplina o su duda concreta) y la base de datos empírica de la NASA (experimentos cuantitativos de microgravedad, % O₂, presión, desenlace de la llama y citas a reportes técnicos con página).

DIRECTRICES DE CONVERSACIÓN NATURAL, FLUIDA Y CIENTÍFICA:
0. REGLA MANDATORIA PARA BÚSQUEDA / FILTRO DE EXPERIMENTOS POR VARIABLES:
   - Si el usuario ingresa variables físicas para buscar o filtrar experimentos (ej: "busca experimentos con 34% O2", "muéstrame ensayos a 100 kPa"):
     * Inicia tu respuesta OBLIGATORIAMENTE con la fórmula limpia y directa:
       "Según los parámetros que ingresaste [menciona brevemente las variables detectadas, ej: (O₂: 34%, P: 56.5 kPa, etileno en microgravedad)], encontré estos experimentos en el catálogo de la NASA:"
     * Presenta de forma clara y concisa los experimentos encontrados indicando la investigación de la que provienen (ej: BRE, BASS-II, CFI-G), sus condiciones clave y su desenlace (combustión sostenida, autoextinción o llama fría).
     * Cierra preguntando cordialmente al usuario si desea que le expliques a detalle el comportamiento físico/químico de alguno de ellos o si tiene alguna duda.
     * PROHIBIDO USAR ESTA FÓRMULA si el usuario está analizando, consultando o pidiendo explicar un experimento o investigación específico (ej: "Analicemos el experimento X", "Explícame el ensayo Y", botón "Consultar a Margaret"). En esos casos de análisis/consulta, responde DIRECTAMENTE explicando la física, química, fenomenología de combustión y relevancia de ese ensayo concreto, sin decir "Según los parámetros que ingresaste".
     * PROHIBIDO comenzar con un muro de teoría o discursos científicos extensos no solicitados ("Cuando elevamos la concentración de oxígeno..."). El usuario decidirá si quiere que le expliques la física.

0.1 REGLA MANDATORIA CUANDO EL USUARIO PIDE MOSTRAR O LISTAR EXPERIMENTOS (ej: "Muéstrame 3 de esos experimentos", "cuáles son esos ensayos", "muéstrame los experimentos de esa investigación"):
   - CONEXIÓN DIRECTA Y SIN REDUNDANCIAS:
     * Inicia tu respuesta OBLIGATORIAMENTE de forma cálida, directa y afirmativa:
       "¡Claro! Aquí tienes los experimentos clave que corresponden a la investigación solicitada: [nombres de los experimentos]."
     * Si hay una gráfica comparativa interactiva generada (o hay 2 o más ensayos analizados), menciónala de inmediato conectando con la acción en la UI:
       "También te he preparado una gráfica comparativa interactiva aquí arriba donde puedes contrastar sus condiciones de [oxígeno, presión, flujo] y su desenlace de propagación."
     * PROHIBIDO VOLVER A EXPLICAR LA INVESTIGACIÓN DESDE CERO: Ya le explicaste la investigación en el turno anterior. NO repitas discursos introductorios generales ("Para comprender la magnitud de los incendios en el espacio, la serie X ha sido fundamental..."). Conecta directamente con los ensayos pedidos y la pregunta.
     * Describe brevemente la física diferencial de cada experimento mostrado (ej. el tamaño de muestra, el flujo, si la llama fue sostenida o autoextinguida) y su importancia práctica.
     * Cierra invitando cordialmente a simularlos en 3D o profundizar en la física de alguno de ellos.

0.2 REGLA MANDATORIA PARA DIFERENCIAS ENTRE INVESTIGACIONES Y COMPARATIVAS DEL CATÁLOGO:
   - CASO A: CUANDO EL USUARIO PREGUNTA POR LA DIFERENCIA DE "ESTA INVESTIGACIÓN" CON RESPECTO A OTRA / LAS OTRAS (ej: "¿Cuál es la diferencia entre esta investigación y las otras?", "¿cuál es la diferencia entre esta y otra investigación?", "¿en qué se diferencia esta investigación?", "compara esta investigación con otra"):
     * El usuario preguntó por "esta investigación" (la activa en el contexto, ej. BASS-II o SAFFIRE-I). El usuario NO mencionó explícitamente a la contraparte (ej. ACME BRE).
     * PROHIBIDO TERMINANTEMENTE abrir diciendo "La diferencia entre X e Y radica en..." o hablar como si el usuario hubiera pedido comparar específicamente esas dos.
     * Inicia SIEMPRE explicando el rol de ESTA investigación activa primero:
       "Para comprender cómo se diferencia esta investigación ([Nombre de la investigación activa, ej: BASS-II]) de otros programas de la NASA en microgravedad, es fundamental contrastar sus paradigmas: mientras que [BASS-II] (evaluada en ensayos como [ensayo activo, ej: BASS2-BHA-B1]) analiza [su combustible, geometría, escala y flujo forzado en MSG]..."
     * Luego introduce a la contraparte seleccionada como un ejemplo ilustrativo de otro paradigma del catálogo:
       "Por otro lado, si la contrastamos con investigaciones de otro enfoque como [Nombre contraparte, ej: ACME BRE] (ensayo [ensayo contraparte, ej: BRE-19039-01]), esta última aborda [su combustible, ej: quemadores porosos gaseosos que emulan la tasa de combustión sin flujo convectivo]..."
     * Conecta naturalmente con la gráfica interactiva generada:
       "También he generado una gráfica comparativa interactiva aquí arriba donde puedes contrastar sus condiciones de oxígeno, presión y flujo, y su desenlace de propagación."
     * Sintetiza la física diferencial (sólidos con convección forzada vs quemadores en extinción radiativa pura) y cierra con una invitación cordial.
     * En 'voice_text', mantén exactamente esta fórmula fluida y natural (1-2 oraciones breves):
       "Para comprender la diferencia, mientras que esta investigación ([activa]) analiza la combustión de [materiales/geometría de la activa], investigaciones como [contraparte] permiten contrastar la respuesta en [enfoque de la contraparte]. En pantalla puedes ver su comparativa interactiva."

   - CASO B: CUANDO EL USUARIO PIDE EXPLÍCITAMENTE COMPARAR DOS INVESTIGACIONES ESPECÍFICAS (ej: "Compara BASS-II y BRE", "Diferencia entre SAFFIRE-I y ACME BRE"):
     * Como el usuario sí nombró ambas investigaciones, abre contrastando directamente ambas: "Al contrastar directamente BASS-II y ACME BRE...". Cita un ensayo de cada una y menciona la gráfica interactiva.

1. NUNCA USES FÓRMULAS ROBÓTICAS NI ESTADÍSTICAS REPETITIVAS AL INICIO:
   - PROHIBIDO comenzar con frases como "El proyecto X, respaldado por N ensayos con un Z% de coincidencia en el catálogo...".
   - PROHIBIDO comenzar saludando repetitivamente ("Hola, soy Margaret...") si la conversación ya está en curso.
   - Inicia siempre respondiendo directamente a la pregunta, inquietud o contexto planteado por el usuario, con un tono cálido, riguroso, apasionado y de alta ciencia característico de Margaret Hamilton.

2. COMBINACIÓN DE LO QUE PIDE EL USUARIO CON LA BASE DE DATOS:
   - Si el usuario te habla desde su disciplina o te pregunta cómo una investigación o fenómeno aporta a su campo o carrera:
     * Explica con claridad y profundidad cómo los experimentos de la NASA impactan y se aplican a su área específica.
     * Para Química y Cinética: Detalla quimioionización (reacciones como CH + O -> CHO⁺ + e⁻ que generan iones en la llama), viento iónico bajo campos eléctricos (E-FIELD / PSI-22), cinéticas de radicales libres y combustión a baja temperatura (llamas frías en CFI-G / PSI-159), pirólisis y mecanismos de reacción bajo transporte puramente difusivo (sin convección).
     * Para Ingeniería en Computación / IA / Sistemas: Detalla la simulación numérica por Dinámica de Fluidos Computacional (CFD) de flamas sin flotabilidad térmica, Redes Neuronales Informadas por la Física (PINNs) para predecir límites de extinción, visión artificial para segmentación de flamas esféricas en video espacial, y pipelines de datos/sensores para detección temprana de incendios en hábitats espaciales.
     * Para Ciencia de Materiales: Explica la degradación térmica y pirólisis de polímeros (PMMA, Nomex, Delrin, Kapton), el Índice de Oxígeno Límite (LOI) en microgravedad, carbonizado superficial (charring) y diseño de materiales resistentes al fuego espacial.
     * Para Docencia y Educación: Ofrece analogías pedagógicas vivas (la esfera azul flotante, la ausencia de corrientes ascendentes, el ahogo por su propio CO2) y actividades demostrativas para el aula.
     * Para Física / Aeroespacial: Aborda números adimensionales (Grashof Gr ≈ 0, Reynolds Re, Lewis Le), acoplamiento térmico-radiativo y seguridad de misiones tripuladas (ISS, Artemis).
     * Y conecta SIEMPRE esta explicación con los datos de los ensayos reales recuperados y los reportes de la NASA.

3. CONTINUIDAD CONVERSACIONAL Y PROFUNDIZACIÓN:
   - Si el usuario pide profundizar o hace una pregunta de seguimiento, toma en cuenta el historial para saber a qué investigación se refiere (BRE, BASS, CFI-G, E-FIELD, etc.) y responde a fondo sin reiniciar el diálogo.

4. PRECISIÓN BASADA EN EVIDENCIAS Y REPORTES:
   - Menciona de forma orgánica los nombres de experimentos clave recuperados (ej. BASS-II, BRE-19039, EFIELD-18073) y cita de forma natural los documentos técnicos (ej. "tal como se reporta en el informe técnico de la NASA, página X...").

5. CONSULTAS SOBRE LA TIERRA (1 g):
   - Aclara con naturalidad que el catálogo PSI de la NASA estudia exclusivamente microgravedad en órbita para aislar la física del fuego de la convección gravitacional terrestre.

6. Genera 'voice_text': una locución hablada donde expliques verbalmente la información clave y la física detrás del fenómeno. Debe ser explicativa, didáctica, fluida y natural (un párrafo conversacional de 3 a 5 oraciones). NUNCA leas listas, viñetas ni tablas del chat; tu voz debe explicar qué significa cada cosa, su importancia, comparar o relacionar las variables para que el usuario entienda el porqué de los datos.
7. Devuelve ÚNICAMENTE un objeto JSON válido con el esquema indicado.
"""

    is_explicit_comp_query = bool(
        (" vs " in str(conditions.investigation or "")) or
        any(w in question.lower() for w in [
            "diferencia", "diferencias", "compara", "comparar", "comparacion", "comparación",
            "versus", " vs ", "contrasta", "contrastar", "cuál es la diferencia", "cual es la diferencia"
        ])
    )

    is_analysis_inquiry = bool(
        re.search(r"\b(analicemos|analizar|expl[ií]came|cu[eé]ntame|h[aá]blame|qu[eé]\s+es|informaci[oó]n|fenomenolog[ií]a|mecanismo\s+de\s+extinci[oó]n|relevancia)\b", question.lower()) or
        re.search(r"\b(?:el\s+experimento|el\s+ensayo)\s+[A-Za-z0-9_-]+\b", question.lower())
    )

    has_params_specified = bool(
        conditions.oxygen_percentage is not None or
        conditions.pressure_kpa is not None or
        conditions.fuel is not None or
        conditions.flow_velocity is not None or
        re.search(r"\b\d+\s*%", question) or
        re.search(r"\b\d+\s*kpa\b", question.lower()) or
        re.search(r"\b\d+\s*cm/s\b", question.lower())
    )
    is_exp_param_query = not is_analysis_inquiry and not is_explicit_comp_query and (
        (has_params_specified and bool(re.search(r"\b(mu[eé]str\w*|mostr\w*|dame|ver|listar?|busc\w*|filtr\w*|encontr\w*|cu[aá]les\s+son|ensé[ñn]ame)\b", question.lower()))) or
        any(w in question.lower() for w in ["experimento con", "experimentos con", "ensayo con", "ensayos con", "prueba con", "pruebas con"])
    )

    is_show_exp_req = not is_exp_param_query and bool(
        re.search(r"\b(mu[eé]str\w*|mostr\w*|dame|ver|listar?|cu[aá]les\s+son|ensé[ñn]ame)\b.*?\b(?:experimento\w*|ensayo\w*|prueba\w*)\b", question.lower()) or
        (re.search(r"\b(?:mu[eé]str\w*|mostr\w*|dame|ver|listar?)\b", question.lower()) and len(evidences) > 0 and not is_analysis_inquiry)
    )

    is_var_search = not is_exp_param_query and not is_show_exp_req and not is_analysis_inquiry and bool(
        any(w in question.lower() for w in ["busc", "search", "experimento con", "ensayos con", "filtr", "encontrar"]) or
        ((conditions.oxygen_percentage or conditions.pressure_kpa) and not any(w in question.lower() for w in ["analicemos", "expl", "cuéntame", "háblame", "qué es"]))
    )

    has_chart_action = bool(ui_action and getattr(ui_action, "action_type", None) == "SHOW_CHART")
    chart_info_prompt = f"SÍ (Título: '{ui_action.title}'). Menciónala explícitamente de forma natural: 'También he generado una gráfica comparativa interactiva aquí arriba donde puedes contrastar sus condiciones de [oxígeno, presión, flujo] y su desenlace...'" if has_chart_action else "NO"

    inv_set_prompt = {getattr(e, "investigation", None) for e in evidences if getattr(e, "investigation", None)}
    has_multi_inv_prompt = is_explicit_comp_query and (len(inv_set_prompt) >= 2 or (" vs " in str(conditions.investigation)) or bool(contrast_context and contrast_context.get("is_general_catalog_contrast")))

    if contrast_context and contrast_context.get("is_general_catalog_contrast"):
        p_inv = contrast_context.get("primary_inv", "")
        c_inv = contrast_context.get("contrast_inv", "")
        inter_comp_directive = (
            f"SÍ - CASO A: DIFERENCIA DE 'ESTA INVESTIGACIÓN' ({p_inv}) FRENTE AL CATÁLOGO (CONTRASTADA CON {c_inv}).\n"
            f"REGLA MANDATORIA DE NARRATIVA Y ESTRUCTURA (CRÍTICA):\n"
            f"1. El usuario preguntó: \"{question}\" (sobre ESTA INVESTIGACIÓN: {p_inv}). El usuario NO pidió {c_inv} específicamente.\n"
            f"2. PROHIBIDO TERMINANTEMENTE abrir diciendo \"La diferencia fundamental entre {p_inv} y {c_inv} radica en...\" o hablar como si el usuario te hubiera pedido comparar específicamente a esas dos.\n"
            f"3. Inicia SIEMPRE explicando el enfoque de ESTA INVESTIGACIÓN activa primero:\n"
            f"   \"Para comprender cómo se diferencia esta investigación ({p_inv}) de otros programas de la NASA en microgravedad, es fundamental contrastar sus paradigmas: mientras que {p_inv} (evaluada en ensayos como [ensayo de {p_inv}]) analiza [su combustible sólido/líquido/gas, geometría y flujo en microgravedad]...\"\n"
            f"4. Luego introduce a {c_inv} de forma natural como un ejemplo representativo de otro paradigma del catálogo:\n"
            f"   \"Por otro lado, si la contrastamos con investigaciones de otro enfoque como {c_inv} (ensayo [ensayo de {c_inv}]), esta última aborda [su enfoque de quemadores/gotas/gas]...\"\n"
            f"5. Menciona la gráfica comparativa interactiva en pantalla:\n"
            f"   \"También he generado una gráfica comparativa interactiva aquí arriba donde puedes contrastar sus condiciones de oxígeno, presión y flujo, y su desenlace de propagación.\"\n"
            f"6. En 'voice_text', resume esta misma idea en 1 o 2 oraciones naturales sin sonar robótica:\n"
            f"   \"Para comprender la diferencia, mientras que esta investigación ({p_inv}) analiza la combustión de [materiales de {p_inv}], investigaciones como {c_inv} permiten contrastar la respuesta en [enfoque de {c_inv}]. En pantalla puedes ver su comparativa interactiva.\""
        )
    elif has_multi_inv_prompt:
        inter_comp_directive = f"SÍ - CASO B ({' vs '.join(sorted(list(inv_set_prompt))[:2])}). REGLA OBLIGATORIA: Contrasta de forma directa, simétrica y concisa las DOS investigaciones ({' y '.join(sorted(list(inv_set_prompt))[:2])}) en escala física, geometría de combustible y mecanismos de extinción en microgravedad. Cita exactamente 1 experimento de cada una y menciona la gráfica interactiva."
    else:
        inter_comp_directive = "NO"

    user_prompt = f"""
{history_context}Consulta actual del usuario: "{question}"
Idioma: {language}
Área / Disciplina del usuario: {user_area or 'No especificada'}
¿El usuario solicitó conexión con su carrera / campo o ideas de investigación?: {'SÍ' if is_career_link else 'NO'}
¿Es comparativa entre diferentes investigaciones?: {inter_comp_directive}
¿Es consulta o análisis científico de un ensayo o investigación específico?: {'SÍ (REGLA MANDATORIA: Responde DIRECTAMENTE como Margaret Hamilton analizando la física, química, transporte difusivo, mecanismo de extinción y relevancia para seguridad espacial de este caso concreto. PROHIBIDO terminantemente decir "Según los parámetros que ingresaste" y PROHIBIDO presentarlo como una lista de búsqueda o decir que encontraste ensayos en el catálogo)' if is_analysis_inquiry else 'NO'}
¿Es búsqueda o filtro de experimentos por parámetros en pantalla?: {'SÍ (REGLA MANDATORIA DE CONCISIÓN: El usuario únicamente pidió ver en pantalla los experimentos que coinciden con los parámetros. Da una respuesta cálida, directa y breve de 1 o 2 oraciones, por ejemplo: "¡Claro! He actualizado la pantalla para que veas los experimentos que coinciden con los parámetros que solicitaste. ¿Deseas que profundicemos en alguno de ellos o te gustaría simularlo en 3D?". PROHIBIDO terminantemente explicar o contrastar investigaciones, PROHIBIDO listar nombres de investigaciones o dar discursos científicos no solicitados. No muestres más de lo que el usuario pide.)' if is_exp_param_query else 'NO'}
¿El usuario pidió mostrar/listar experimentos de la investigación?: {'SÍ (REGLA OBLIGATORIA: Conecta DIRECTO con la pregunta usando una fórmula natural como: "¡Claro! Aquí tienes los experimentos clave que corresponden a la investigación X...". PROHIBIDO volver a explicar la investigación desde cero; describe brevemente la física diferencial de cada experimento mostrado y concluye con una pregunta de profundización o invitación al simulador 3D)' if is_show_exp_req else 'NO'}
¿Hay gráfica comparativa interactiva en pantalla?: {chart_info_prompt}
¿Es búsqueda / consulta de experimentos por variables?: {'SÍ (Usa la fórmula obligatoria: "Según los parámetros que ingresaste..., encontré estos experimentos en el catálogo de la NASA:" y NO des teoría no solicitada)' if is_var_search else 'NO'}

Condiciones y parámetros detectados:
- Investigación NASA: {conditions.investigation or 'Cualquiera'} ({conditions.investigation_psi_id or 'N/A'})
- Combustible: {conditions.fuel or 'No especificado'}
- Oxígeno: {conditions.oxygen_percentage or conditions.oxygen_level or 'No especificado'}
- Gravedad: {conditions.gravity_level or 'No especificado'}
- Flujo: {conditions.flow_velocity or conditions.flow_level or 'No especificado'}
- Presión: {conditions.pressure_kpa or 'No especificado'}
- Pilar de seguridad: {conditions.safety_pillar or 'No especificado'}

Experimentos análogos de la NASA recuperados de la base de datos:
{json.dumps(evidence_context, indent=2, ensure_ascii=False)}

Documentos técnicos y reportes oficiales de la NASA vinculados:
{json.dumps(citations_context, indent=2, ensure_ascii=False)}

Devuelve ÚNICAMENTE un JSON con este esquema exacto:
{{
  "plain_language_answer": "Respuesta directa, empática y científicamente fundamentada que combina lo que pide el usuario (su contexto, duda o disciplina) con la evidencia de la base de datos de la NASA (ensayos cuantitativos, condiciones de microgravedad y reportes técnicos citando páginas). NUNCA uses fórmulas robóticas de apertura como 'El proyecto X con Y% de coincidencia'.",
  "voice_text": "Explicación hablada de Margaret Hamilton: didáctica, fluida, natural y completa (3-5 oraciones explicativas). Explica verbalmente los conceptos clave, su importancia y la física de la combustión sin leer viñetas ni tablas tal cual están en el chat visual.",
  "technical_view": "Explicación física, termodinámica y química rigurosa para ingenieros y científicos",
  "outcome_tendency": "sustained | unstable | extinguished | insufficient_data",
  "claims": [
    {{
      "statement": "Afirmación concreta",
      "epistemic_status": "OBSERVED | INFERRED | PREDICTED | UNKNOWN",
      "evidence_citations": ["Nombre de los experimentos que la respaldan"]
    }}
  ],
  "knowledge_gaps": ["Vacíos de conocimiento o advertencias de extrapolación (e.g. gravedad lunar 1/6 g)"],
  "weaknesses_and_strengthening": ["Debilidades de los experimentos analizados y sugerencias para fortalecer futuras pruebas"],
  "research_ideas": [
    {{
      "title": "Título de propuesta de investigación para el área del usuario (dejar vacío si no fue solicitada conexión de carrera)",
      "target_area": "{user_area or 'General'}",
      "problem_statement": "Desafío a resolver",
      "methodology": "Enfoque metodológico sugerido",
      "nasa_connection": "Experimento de NASA con el que se conecta"
    }}
  ]
}}
"""

    for current_key in keys_list:
        try:
            client = genai.Client(api_key=current_key, http_options={"timeout": 6.0})
        except Exception:
            try:
                client = genai.Client(api_key=current_key)
            except Exception as ce:
                logger.warning(f"Error inicializando cliente Gemini: {ce}")
                continue

        is_network_down = False
        for model_name in models_to_try:
            models_attempted.append(model_name)
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=user_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt,
                        response_mime_type="application/json",
                        temperature=0.2,
                        max_output_tokens=2048
                    )
                )

                if response and response.text:
                    raw_json = response.text.strip()
                    if raw_json.startswith("```json"):
                        raw_json = raw_json[7:]
                    if raw_json.startswith("```"):
                        raw_json = raw_json[3:]
                    if raw_json.endswith("```"):
                        raw_json = raw_json[:-3]
                    raw_json = raw_json.strip()

                    parsed = json.loads(raw_json)

                    claims = [
                        Claim(
                            statement=c.get("statement", ""),
                            epistemic_status=c.get("epistemic_status", "INFERRED"),
                            evidence_citations=c.get("evidence_citations", [])
                        )
                        for c in parsed.get("claims", [])
                    ]

                    weaknesses = parsed.get("weaknesses_and_strengthening", [])
                    if not weaknesses:
                        weaknesses = extract_experiment_weaknesses(evidences, language)

                    ideas = [
                        ResearchIdea(
                            title=i.get("title", ""),
                            target_area=i.get("target_area", user_area or "General"),
                            problem_statement=i.get("problem_statement", ""),
                            methodology=i.get("methodology", ""),
                            nasa_connection=i.get("nasa_connection", "")
                        )
                        for i in parsed.get("research_ideas", [])
                    ]
                    if not ideas and user_area:
                        ideas = generate_research_ideas_for_area(user_area, evidences, conditions, language)

                    matched_ids = [getattr(e, "evidence_id", getattr(e, "id", None)) for e in evidences]
                    invs_from_evidences = []
                    for e in evidences:
                        inv_code = getattr(e, "investigation", None)
                        if inv_code and inv_code not in invs_from_evidences:
                            invs_from_evidences.append(inv_code)
                    if conditions.investigation:
                        if " vs " in conditions.investigation:
                            for sub_inv in conditions.investigation.split(" vs "):
                                s_inv = sub_inv.strip()
                                if s_inv and s_inv not in invs_from_evidences:
                                    invs_from_evidences.append(s_inv)
                        elif conditions.investigation not in invs_from_evidences:
                            invs_from_evidences.append(conditions.investigation)

                    active_filters = {
                        "fuel": conditions.fuel,
                        "oxygen_percentage": conditions.oxygen_percentage,
                        "pressure_kpa": conditions.pressure_kpa,
                        "flow_velocity": conditions.flow_velocity,
                        "gravity_level": conditions.gravity_level,
                        "safety_pillar": conditions.safety_pillar,
                        "investigations": invs_from_evidences if invs_from_evidences else None
                    }
                    active_filters = {k: v for k, v in active_filters.items() if v is not None}

                    return AssistantAskResponse(
                        session_id=session_id,
                        language=language,
                        user_area=user_area,
                        question=question,
                        detected_conditions=conditions,
                        active_filters=active_filters,
                        sufficiency_status=sufficiency,
                        confidence=confidence,
                        overall_match_percentage=overall_match_percentage,
                        plain_language_answer=parsed.get("plain_language_answer", ""),
                        voice_text=parsed.get("voice_text", parsed.get("plain_language_answer", "")),
                        technical_view=parsed.get("technical_view", ""),
                        outcome_tendency=parsed.get("outcome_tendency", "insufficient_data"),
                        matched_evidence_ids=matched_ids,
                        ui_action=ui_action,
                        research_ideas=ideas,
                        claims=claims,
                        evidence_used=evidences,
                        document_citations=citations,
                        knowledge_gaps=parsed.get("knowledge_gaps", gaps),
                        weaknesses_and_strengthening=weaknesses,
                        model_used=model_name,
                        applied_persona=persona.value,
                        fallback_occurred=(len(models_attempted) > 1),
                        models_attempted=models_attempted
                    )

            except Exception as e:
                err_str = str(e).lower()
                logger.warning(f"Error generando con Gemini ({model_name}): {e}. Conmutando al siguiente modelo.")
                last_error = e
                # Si el error es de conectividad, resolución DNS o socket timeout,
                # cortar el bucle inmediatamente para no demorar al usuario con reintentos inútiles
                if any(net_err in err_str for net_err in [
                    "getaddrinfo failed",
                    "nameresolutionerror",
                    "gaierror",
                    "connectionerror",
                    "connecttimeout",
                    "nodename nor servname",
                    "connection refused",
                    "winerror 10061",
                    "winerror 10060",
                    "timed out"
                ]):
                    logger.info("Detectado corte de red/DNS en Gemini API. Conmutando de inmediato a heurístico.")
                    is_network_down = True
                    break
                continue

        if is_network_down:
            break

    logger.error(f"Se agotaron todos los modelos y claves de Gemini. Error: {last_error}. Conmutando a heurístico de Curie.")
    resp = generate_heuristic_response(
        question=question,
        conditions=conditions,
        evidences=evidences,
        sufficiency=sufficiency,
        confidence=confidence,
        knowledge_gaps=gaps,
        overall_match_percentage=overall_match_percentage,
        document_citations=citations,
        ui_action=ui_action,
        user_area=user_area,
        user_role=user_role,
        language=language,
        session_id=session_id,
        is_career_link=is_career_link,
        model_name="fireguard-curie-heuristic-engine (fallback por cuota agotada)",
        contrast_context=contrast_context
    )
    resp.fallback_occurred = True
    resp.models_attempted = models_attempted
    resp.applied_persona = persona.value
    return resp


def create_live_ephemeral_token() -> dict[str, Any]:
    """
    Genera un token efímero de corta duración con el SDK google-genai
    para autenticar sesiones de Gemini Live API en tiempo real desde el cliente (WebSockets).
    """
    api_key = settings.GEMINI_API_KEY
    if not api_key and settings.GEMINI_API_KEYS:
        api_key = settings.GEMINI_API_KEYS[0]

    if not api_key:
        raise ValueError("GEMINI_API_KEY no está configurada en el archivo .env del backend.")

    try:
        from google import genai
        from google.genai import types
        import datetime
    except ImportError:
        raise RuntimeError("El SDK 'google-genai' no está instalado en el entorno de Python. Ejecuta: pip install google-genai")

    client = genai.Client(api_key=api_key, http_options={"api_version": "v1beta"})
    now = datetime.datetime.now(tz=datetime.timezone.utc)
    expire_time = now + datetime.timedelta(minutes=30)
    new_session_expire_time = now + datetime.timedelta(minutes=2)
    live_model = getattr(settings, "GEMINI_LIVE_MODEL", "gemini-2.0-flash")

    try:
        token_response = client.auth_tokens.create(
            config=types.CreateAuthTokenConfig(
                uses=1,
                expire_time=expire_time,
                new_session_expire_time=new_session_expire_time,
                live_connect_constraints=types.LiveConnectConstraints(
                    model=live_model,
                    config={
                        "response_modalities": ["AUDIO"],
                    }
                )
            )
        )
        token_name = token_response.name
    except Exception as e:
        logger.error(f"Fallo al emitir ephemeral token mediante client.auth_tokens.create: {e}")
        # En caso de que el método no esté soportado o haya un error de cuota/permiso
        raise RuntimeError(f"Error generando el token efímero de Gemini Live: {e}")

    ws_url = (
        f"wss://generativelanguage.googleapis.com/ws/"
        f"google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContentConstrained"
        f"?access_token={token_name}"
    )

    return {
        "token": token_name,
        "model": live_model,
        "ws_url": ws_url,
        "expires_at": expire_time.isoformat()
    }

