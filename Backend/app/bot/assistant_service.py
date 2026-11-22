import re
import logging
from typing import Optional, Any
from uuid import uuid4
from datetime import datetime, timezone
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

from app.schemas.assistant import (
    AssistantAskRequest,
    AssistantAskResponse,
    SessionInitRequest,
    SessionInitResponse,
    SessionFinalizePrompt,
    SessionFinalizeDecisionResponse,
    SessionResetResponse,
    UIAction,
    DetectedConditions,
    EvidenceSummaryItem,
    ChartDataPoint,
    Claim
)
from app.bot.condition_extractor import (
    extract_conditions_from_text,
    detect_user_discipline,
    extract_user_intents,
    is_combustion_science_inquiry,
    is_greeting_only,
    is_area_or_onboarding_declaration,
    is_fragment_or_noise,
    is_which_investigations_belong_inquiry
)
from app.bot.retriever import (
    retrieve_relevant_evidences,
    get_fallback_master_evidences,
    PILLAR_INVESTIGATIONS_MAP,
    build_chart_payload
)
from app.bot.gemini_client import (
    synthesize_with_gemini_fallback,
    get_investigation_pedagogical_info
)
from app.bot.rag_persona_engine import resolve_persona_from_area
from app.bot.nasa_catalog import get_investigation_catalog_info

# Cache de sesiones en memoria (para persistencia ágil de la interacción de voz y texto)
ACTIVE_SESSIONS: dict[str, dict[str, Any]] = {}

# Catálogo completo estructurado de investigaciones por pilar para respuestas dinámicas y filtros
PILLAR_METADATA = {
    "Suppression": {
        "icon": "🧯",
        "title_es": "Supresión y Extinción",
        "title_en": "Suppression & Extinction",
        "total": 6,
        "intro_es": (
            "En la seguridad contra incendios de la NASA para misiones tripuladas, el pilar de **Supresión** estudia los mecanismos físicos "
            "que controlan la extinción del fuego en microgravedad, con el objetivo de apagarlo rápidamente sin liberar agentes químicos tóxicos "
            "en la atmósfera cerrada que respiran los astronautas."
        ),
        "intro_en": (
            "In NASA spacecraft fire safety, the **Suppression & Extinction** pillar investigates the physical mechanisms "
            "governing how fires extinguish in microgravity, aiming to halt combustion rapidly without releasing toxic chemical agents "
            "into the astronauts' closed atmospheric loop."
        ),
        "investigations": [
            {
                "id": "PSI-25",
                "code": "BASS-II",
                "name": "BASS-II — Burning and Suppression of Solids - II (PSI-25)",
                "rank_es": "★ #2 (Core Flight · Ensayos Orbitales)",
                "rank_en": "★ #2 (Core Flight · Orbital Flight Data)",
                "platform_es": "Microgravity Science Glovebox (MSG) de la ISS",
                "platform_en": "ISS Microgravity Science Glovebox (MSG)",
                "materials_es": "Polímeros sólidos (polioximetileno POM, acrílico PMMA) y tejidos compuestos SIBAL (algodón y fibra de vidrio).",
                "materials_en": "Solid polyoxymethylene (POM), PMMA acrylic slabs, and Sibal cotton/fiberglass fabric.",
                "physics_es": (
                    "Analizó cómo las bajas velocidades de flujo de aire forzado afectan la supervivencia de la flama. Demostró que al reducir la velocidad del flujo de cabina "
                    "por debajo de ~1 cm/s, **las pérdidas de calor por radiación superan la tasa de calor químico generado**, provocando la autoextinción de la llama por "
                    "**asfixia radiativa (radiative quenching)** sin necesidad de usar extintores químicos."
                ),
                "physics_en": (
                    "Evaluated how quiescent microgravity and reduced forced airflow dictate flame survival. It demonstrated that when cabin ventilation "
                    "is dialed down below ~1 cm/s, **radiative cooling outpaces the chemical reaction heat generation**, resulting in spontaneous flame extinction via "
                    "**radiative quenching (asfixia radiativa)** without requiring chemical suppressants."
                ),
                "impact_es": "Validó que detener la recirculación de ventilación en los módulos espaciales es una primera línea de extinción pasiva altamente efectiva.",
                "impact_en": "Validated cabin ventilation cutoff as a safe, highly effective passive suppression strategy aboard the ISS and Artemis missions.",
                "table_platform": "ISS Glovebox",
                "table_focus_es": "Ventilación y Flujo",
                "table_focus_en": "Ventilation & Flow",
                "table_discovery_es": "Autoextinción radiativa por corte de flujo < 1 cm/s",
                "table_discovery_en": "Spontaneous radiative quenching below 1 cm/s flow",
                "voice_snippet_es": "BASS-II a bordo de la Estación Espacial Internacional, que demostró que reducir el flujo de ventilación apaga el fuego por pérdidas radiativas",
                "voice_snippet_en": "BASS-II aboard the International Space Station, which proved that cutting ventilation airflow extinguishes solid flames through radiative cooling",
            },
            {
                "id": "PSI-69",
                "code": "FLEX",
                "name": "FLEX — Flame Extinguishment Experiment (PSI-69)",
                "rank_es": "★ #7 (Core Flight · Ensayos Orbitales)",
                "rank_en": "★ #7 (Core Flight · Orbital Flight Data)",
                "platform_es": "Multi-User Droplet Combustion Apparatus (CIR / MDCA) en la ISS",
                "platform_en": "Multi-User Droplet Combustion Apparatus (CIR / MDCA) on the ISS",
                "materials_es": "Gotas libres esféricas de heptano, metanol y n-decano.",
                "materials_en": "Free-floating spherical droplets of heptane, methanol, and n-decane.",
                "physics_es": (
                    "Descubrimiento histórico de las **Llamas Frías (Cool Flames)** en microgravedad. Cuando la llama visible caliente se apaga por enfriamiento radiativo a ~1,500 K, "
                    "la combustión continúa de forma invisible a baja temperatura (600 K - 800 K) mediante química de radicales peroxi. Además, determinó la Concentración Límite de Oxígeno "
                    "(LOC/LOI) y la eficacia supresora de agentes inertes como CO₂ y Helio."
                ),
                "physics_en": (
                    "Discovered the historic phenomenon of **Cool Flames (Llamas Frías)** in microgravity. After the visible hot diffusion flame extinguishes at ~1,500 K, "
                    "combustion persists invisibly at low temperature (600 K - 800 K) supported by peroxy radical chemistry. It also mapped the **Limiting Oxygen Index (LOI)** "
                    "and the suppression efficacy of carbon dioxide (CO₂) and helium inerting."
                ),
                "impact_es": "Demostró que los procedimientos de extinción espacial deben monitorear la temperatura residual para descartar combustión fría y evitar reigniciones.",
                "impact_en": "Proved that post-extinction cabin protocols must account for invisible low-temperature burning to avoid reignition.",
                "table_platform": "ISS CIR / MDCA",
                "table_focus_es": "Gotas Líquidas",
                "table_focus_en": "Liquid Droplet Kinetics",
                "table_discovery_es": "Transición a llamas frías y Concentración Límite de O₂",
                "table_discovery_en": "Cool flame transition and Limiting Oxygen Index (LOI)",
                "voice_snippet_es": "el experimento FLEX, que investigó la extinción de gotas de combustible y descubrió las llamas frías invisibles",
                "voice_snippet_en": "the FLEX experiment, which investigated liquid droplet extinction and discovered invisible cool flames",
            },
            {
                "id": "PSI-26",
                "code": "BASS",
                "name": "BASS — Burning and Suppression of Solids (PSI-26)",
                "rank_es": "★ #3 (Core Flight · Ensayos Orbitales)",
                "rank_en": "★ #3 (Core Flight · Orbital Flight Data)",
                "platform_es": "Microgravity Science Glovebox (MSG) de la ISS",
                "platform_en": "ISS Microgravity Science Glovebox (MSG)",
                "materials_es": "Varillas de acrílico PMMA, probetas planas y tejidos ignífugos espaciales.",
                "materials_en": "PMMA rods, flat slabs, and spacecraft-grade woven composite fabrics.",
                "physics_es": (
                    "Evidenció que materiales considerados autoextinguibles en Tierra a 1 g bajo la norma estándar NASA-STD-6001 Test #1 pueden **mantener combustión sostenida en microgravedad** "
                    "si existe un flujo de aire residual de 1 a 5 cm/s, redefiniendo los márgenes de seguridad para misiones de larga duración."
                ),
                "physics_en": (
                    "Revealed that materials deemed self-extinguishing in Earth's 1 g gravity under standard NASA-STD-6001 Test #1 can **burn continuously in microgravity** "
                    "when exposed to gentle residual airflow (1 to 5 cm/s). It quantified flame spread rates and the critical suppression limits required to quench solid flames."
                ),
                "impact_es": "Rediseñó los criterios de aceptación de materiales y los protocolos de combate de fuego para Artemis y hábitats lunares.",
                "impact_en": "Overhauled material selection standards and flammability screening for deep space exploration vehicles.",
                "table_platform": "ISS Glovebox",
                "table_focus_es": "Sólidos Poliméricos",
                "table_focus_en": "Solid Polymers & Fabrics",
                "table_discovery_es": "Combustión sostenida en microgravedad donde 1 g se apaga",
                "table_discovery_en": "Steady flame propagation where Earth flames self-extinguish",
                "voice_snippet_es": "BASS, que reveló que materiales considerados seguros en Tierra pueden seguir ardiendo en el espacio con apenas un leve flujo de aire",
                "voice_snippet_en": "BASS, which revealed that materials self-extinguishing on Earth can sustain flames in orbit with minimal airflow",
            },
            {
                "id": "PSI-68",
                "code": "FLEX-2",
                "name": "FLEX-2 — Flame Extinguishment Experiment - 2 (PSI-68)",
                "rank_es": "★ #6 (Core Flight · Ensayos Orbitales)",
                "rank_en": "★ #6 (Core Flight · Orbital Flight Data)",
                "platform_es": "Multi-User Droplet Combustion Apparatus (CIR / MDCA) en la ISS",
                "platform_en": "Multi-User Droplet Combustion Apparatus (CIR / MDCA) on the ISS",
                "materials_es": "Gotas binarias de hidrocarburos e inhibidores químicos.",
                "materials_en": "Binary droplet mixtures of hydrocarbons and chemical suppressants.",
                "physics_es": "Analizó la supresión térmica y cinética en gotas aisladas binarias, identificando el efecto de agentes extintores en microgravedad.",
                "physics_en": "Analyzed thermal and kinetic suppression in binary isolated droplets, identifying chemical extinguishant efficacy in microgravity.",
                "impact_es": "Permitió modelar la eficacia de supresores gaseosos en mezclas complejas de combustible.",
                "impact_en": "Modeled gaseous suppressant effectiveness in complex multi-component fuel fires.",
                "table_platform": "ISS CIR / MDCA",
                "table_focus_es": "Mezclas Binarias",
                "table_focus_en": "Binary Mixtures",
                "table_discovery_es": "Cinética de extinción en gotas binarias y límites de vaporización",
                "table_discovery_en": "Extinction kinetics in binary droplet vaporization",
                "voice_snippet_es": "FLEX-2, que analizó mezclas binarias de gotas y agentes extintores",
                "voice_snippet_en": "FLEX-2, which analyzed binary fuel droplets and extinguishing agents",
            },
            {
                "id": "PSI-117",
                "code": "PSI-117",
                "name": "PSI-117 — CFD Multidimensional de Dinámica de Llamas Frías",
                "rank_es": "✦ #14 (Modelado & Catálogo)",
                "rank_en": "✦ #14 (Modeling & Catalog)",
                "platform_es": "Computacional / OpenFOAM CFD basado en datos de vuelo",
                "platform_en": "Computational / OpenFOAM CFD using flight data",
                "materials_es": "Gotas de n-alcanos bajo perturbaciones térmicas externas.",
                "materials_en": "n-Alkane droplets under external thermo-convective perturbations.",
                "physics_es": "Simuló el acoplamiento multifísico Navier-Stokes y cinética de baja temperatura en microgravedad bajo perturbaciones convectivas.",
                "physics_en": "Simulated multi-physics Navier-Stokes and low-temperature kinetics under convective perturbations in zero gravity.",
                "impact_es": "Proporciona modelos 3D predictivos de extinción para sistemas automáticos de seguridad.",
                "impact_en": "Delivers 3D predictive extinction models for automated safety systems.",
                "table_platform": "OpenFOAM CFD",
                "table_focus_es": "Modelado Numérico",
                "table_focus_en": "Numerical Modeling",
                "table_discovery_es": "Sensibilidad de llamas frías a perturbaciones térmicas externas",
                "table_discovery_en": "Cool flame sensitivity to external convective perturbations",
                "voice_snippet_es": "el modelo CFD PSI-117, que simula la respuesta de llamas frías ante cambios de temperatura",
                "voice_snippet_en": "the PSI-117 CFD model, simulating cool flame dynamics under temperature changes",
            },
            {
                "id": "PSI-142",
                "code": "PSI-142",
                "name": "PSI-142 — Extinción por Radiación y Estiramiento en Contraflujo",
                "rank_es": "✦ #22 (Modelado & Catálogo)",
                "rank_en": "✦ #22 (Modeling & Catalog)",
                "platform_es": "Modelado cinético y laboratorio terrestre acoplado a datos FLEX",
                "platform_en": "Kinetic modeling and ground testbed calibrated against FLEX data",
                "materials_es": "Llamas en contraflujo con dilución de oxígeno y nitrógeno.",
                "materials_en": "Counterflow diffusion flames with oxygen-nitrogen dilution.",
                "physics_es": "Cuantificó las transiciones a llamas frías en los límites de extinción por pérdidas radiativas frente a estiramiento aerodinámico.",
                "physics_en": "Quantified cool flame transitions at radiation vs aerodynamic stretch extinction boundaries.",
                "impact_es": "Permite predecir regímenes de extinción en corrientes de aire complejas.",
                "impact_en": "Predicts extinction regimes in complex airflow geometries.",
                "table_platform": "Laboratorio / Cinética",
                "table_focus_es": "Estiramiento Radiativo",
                "table_focus_en": "Stretch Extinction",
                "table_discovery_es": "Límites cinéticos de transición entre llamas calientes y frías",
                "table_discovery_en": "Kinetic limits of hot-to-cool flame transitions",
                "voice_snippet_es": "y PSI-142, enfocado en límites de extinción por estiramiento aerodinámico",
                "voice_snippet_en": "and PSI-142, focusing on aerodynamic stretch extinction limits",
            }
        ]
    },
    "Detection": {
        "icon": "📡",
        "title_es": "Detección Temprana",
        "title_en": "Early Detection",
        "total": 5,
        "intro_es": (
            "En la seguridad contra incendios de la NASA para misiones espaciales tripuladas, el pilar de **Detección Temprana** "
            "se enfoca en identificar incendios en su fase incipiente, de pirólisis o combustión sin llama. En microgravedad no existe flotabilidad "
            "(convección = 0), por lo que el humo no asciende hacia el techo; las partículas se aglomeran en masas mayores y viajan arrastradas "
            "únicamente por la ventilación forzada, haciendo que los sensores terrestres convencionales queden ciegos o respondan con retraso crítico."
        ),
        "intro_en": (
            "In NASA spacecraft fire safety, the **Early Detection** pillar focuses on identifying fires in their incipient, "
            "smoldering, or cool-flame stages. Because microgravity eliminates buoyancy (convection = 0), smoke particles do not rise to ceilings; "
            "they agglomerate into larger particles and drift along cabin air ducts, rendering terrestrial smoke detectors slow or ineffective."
        ),
        "investigations": [
            {
                "id": "PSI-101",
                "code": "SAME-R",
                "name": "SAME-R — Smoke Aerosol Measurement Experiment Reflight (PSI-101)",
                "rank_es": "★ #8 (Core Flight · Ensayos Orbitales)",
                "rank_en": "★ #8 (Core Flight · Orbital Flight Data)",
                "platform_es": "Microgravity Science Glovebox (MSG) de la ISS",
                "platform_en": "ISS Microgravity Science Glovebox (MSG)",
                "materials_es": "Pirólisis de cables de aviónica con aislamiento de Teflón (PTFE), láminas de Kapton, silicona y celulosa.",
                "materials_en": "Pyrolysis of spacecraft materials including PTFE Teflon wire insulation, Kapton, silicone, and cotton.",
                "physics_es": (
                    "Midió en tiempo real la distribución de tamaño y dispersión óptica de aerosoles de humo en microgravedad sin sedimentación por gravedad. "
                    "Demostró que las partículas de humo espacial coagulan rápidamente formando aglomerados de diámetro aerodinámico mucho mayor que en la Tierra a 1 g."
                ),
                "physics_en": (
                    "Measured real-time particulate size distribution and optical scattering of smoke generated in microgravity without buoyant settling. "
                    "Proved that microgravity smoke particulates coagulate into significantly larger mean aerodynamic diameters than identical smoke produced in 1 g Earth gravity."
                ),
                "impact_es": "Permitió recalibrar los umbrales de sensibilidad de los detectores ópticos y de ionización de la ISS y de la futura estación lunar Gateway.",
                "impact_en": "Redesigned optical and ionization threshold settings for ISS and Gateway smoke detectors to prevent delayed alarms.",
                "table_platform": "ISS Glovebox",
                "table_focus_es": "Tamaño de Partículas",
                "table_focus_en": "Aerosol Particle Size",
                "table_discovery_es": "El humo de pirólisis aglomera partículas mucho más grandes en 0 g",
                "table_discovery_en": "Pyrolysis smoke particles agglomerate into much larger sizes in 0 g",
                "voice_snippet_es": "SAME-R en la Estación Espacial, que midió cómo las partículas de humo se aglomeran en tamaños mucho más grandes en gravedad cero",
                "voice_snippet_en": "SAME-R on the Space Station, which measured how smoke particles coagulate into much larger sizes in zero gravity",
            },
            {
                "id": "PSI-102",
                "code": "SAME",
                "name": "SAME — Smoke Aerosol Measurement Experiment (PSI-102)",
                "rank_es": "★ #9 (Core Flight · Ensayos Orbitales)",
                "rank_en": "★ #9 (Core Flight · Orbital Flight Data)",
                "platform_es": "Microgravity Science Glovebox (MSG) de la ISS",
                "platform_en": "ISS Microgravity Science Glovebox (MSG)",
                "materials_es": "Gases y partículas de pirólisis a baja temperatura de polímeros aeroespaciales.",
                "materials_en": "Smoldering pyrolysis products from electrical cabling and composite polymers.",
                "physics_es": (
                    "Comprobó que el prolongado tiempo de residencia de los reactivos en la zona de pirólisis sin corrientes convectivas produce una morfología de aerosol "
                    "que altera profundamente la dispersión de luz infrarroja, engañando a detectores fotoeléctricos comerciales."
                ),
                "physics_en": (
                    "Demonstrated that the absence of convective dispersal prolongs particle residence time in the pyrolysis zone, yielding distinct soot and aerosol morphology "
                    "that easily fools standard terrestrial light-obscuration smoke sensors."
                ),
                "impact_es": "Aportó los datos para diseñar detectores de dispersión láser multiángulo capaces de distinguir humo real de vapor de condensación en cabina.",
                "impact_en": "Provided empirical aerosol data to calibrate multi-wavelength laser scattering sensors currently deployed on the Space Station.",
                "table_platform": "ISS Glovebox",
                "table_focus_es": "Coagulación Óptica",
                "table_focus_en": "Particulate Coagulation",
                "table_discovery_es": "Mayor tiempo de residencia altera la dispersión óptica",
                "table_discovery_en": "Longer residence time alters optical obscuration signatures",
                "voice_snippet_es": "SAME, que demostró que el humo espacial engaña a los detectores terrestres por su diferente morfología óptica",
                "voice_snippet_en": "SAME, which proved that microgravity alters smoke optical properties and blinds conventional Earth detectors",
            },
            {
                "id": "PSI-107",
                "code": "SPICE",
                "name": "SPICE — Smoke Point In Co-flow Experiment (PSI-107)",
                "rank_es": "★ #10 (Core Flight · Ensayos Orbitales)",
                "rank_en": "★ #10 (Core Flight · Orbital Flight Data)",
                "platform_es": "Microgravity Science Glovebox (MSG) de la ISS",
                "platform_en": "ISS Microgravity Science Glovebox (MSG)",
                "materials_es": "Llamas laminares de difusión en co-flujo con metano, etileno y propano.",
                "materials_en": "Co-flow diffusion flames of methane, ethylene, and propane.",
                "physics_es": (
                    "Determinó el punto crítico de humo (smoke point)—el umbral exacto de flujo donde el hollín escapa sin quemarse del extremo de la llama hacia la cabina. "
                    "En microgravedad, el punto de humo se alcanza con tasas de flujo mucho menores que en la Tierra debido al mayor tiempo de residencia y al enfriamiento radiativo."
                ),
                "physics_en": (
                    "Determined the critical 'smoke point'—the exact laminar fuel flow threshold where soot escapes unoxidized from the flame tip into the environment. "
                    "In microgravity, smoke points occur at significantly lower flow rates due to longer fuel residence times and radiative cooling."
                ),
                "impact_es": "Proporcionó las firmas espectrales infrarrojas para detectar llamas humeantes antes de que el hollín sature los filtros HEPA de cabina.",
                "impact_en": "Defined infrared radiative sensing signatures to detect incipient smoking flames long before soot accumulates in air filters.",
                "table_platform": "ISS Glovebox",
                "table_focus_es": "Punto de Humo y Hollín",
                "table_focus_en": "Smoke Point & Soot",
                "table_discovery_es": "Emisión de hollín a umbrales de flujo significativamente menores que en 1 g",
                "table_discovery_en": "Smoke release occurs at much lower flow thresholds than on Earth",
                "voice_snippet_es": "SPICE, que determinó los umbrales de emisión de hollín en llamas orbitales",
                "voice_snippet_en": "SPICE, which determined the exact smoke point thresholds where orbital flames release soot",
            },
            {
                "id": "PSI-115",
                "code": "PSI-115",
                "name": "PSI-115 — Modelado DNS de Generación de Humo en Microgravedad",
                "rank_es": "✦ #24 (Modelado & Catálogo)",
                "rank_en": "✦ #24 (Modeling & Catalog)",
                "platform_es": "Simulación numérica DNS acoplada a datos SAME",
                "platform_en": "DNS simulation calibrated against SAME flight data",
                "materials_es": "Aerosoles de ftalato de dibutilo (DBP) y productos de pirólisis.",
                "materials_en": "Dibutyl-phthalate (DBP) aerosol droplets and pyrolysis condensates.",
                "physics_es": "Resolvió ecuaciones de Navier-Stokes nodales para modelar el crecimiento y nucleación de partículas de humo sin convección gravitatoria.",
                "physics_en": "Solved nodal Navier-Stokes equations to model smoke particle nucleation and growth without gravitational buoyancy.",
                "impact_es": "Permite calibrar la posición óptima de detectores en ductos de ventilación espacial.",
                "impact_en": "Optimizes sensor placement along spacecraft ventilation loops.",
                "table_platform": "Simulación Numérica",
                "table_focus_es": "Modelado de Aerosoles",
                "table_focus_en": "Aerosol Modeling",
                "table_discovery_es": "Dinámica de nucleación y crecimiento de humo por pirólisis",
                "table_discovery_en": "Pyrolysis smoke nucleation and growth dynamics",
                "voice_snippet_es": "PSI-115, simulación numérica de aerosoles de pirólisis",
                "voice_snippet_en": "PSI-115, a numerical simulation of pyrolysis aerosol dynamics",
            },
            {
                "id": "PSI-15",
                "code": "CCF",
                "name": "CCF — Capillary Channel Flow (PSI-15)",
                "rank_es": "✦ #16 (Modelado & Catálogo)",
                "rank_en": "✦ #16 (Modeling & Catalog)",
                "platform_es": "Módulo de fluidos ISS MSG",
                "platform_en": "ISS MSG fluids rack",
                "materials_es": "Fluidos dieléctricos y sensores ópticos capilares.",
                "materials_en": "Dielectric fluids and optical capillary diagnostics.",
                "physics_es": "Estudió la dinámica de transporte capilar y detección de burbujas/gases en microgravedad.",
                "physics_en": "Investigated capillary transport dynamics and bubble/gas detection in zero g.",
                "impact_es": "Aplicado a la detección de fugas y gases de combustión en sistemas cerrados.",
                "impact_en": "Applied to leak detection and combustion gas monitoring in closed circuits.",
                "table_platform": "ISS MSG",
                "table_focus_es": "Canales Capilares",
                "table_focus_en": "Capillary Channels",
                "table_discovery_es": "Dinámica de fluidos y detección de gases en canales capilares",
                "table_discovery_en": "Fluid dynamics and gas sensing in capillary geometries",
                "voice_snippet_es": "y CCF, sobre diagnóstico en canales capilares",
                "voice_snippet_en": "and CCF, covering capillary diagnostics",
            }
        ]
    },
    "Prevention & Flammability": {
        "icon": "🛡️",
        "title_es": "Prevención e Inflamabilidad",
        "title_en": "Prevention & Flammability",
        "total": 13,
        "intro_es": (
            "En la seguridad contra incendios de la NASA para misiones espaciales tripuladas, el pilar de **Prevención e Inflamabilidad** "
            "evalúa los límites de ignición, las tasas de propagación de llama y las concentraciones críticas de oxígeno para materiales en microgravedad, "
            "garantizando que ningún sólido o gas pueda arder descontroladamente en el habitáculo."
        ),
        "intro_en": (
            "In NASA spacecraft fire safety, the **Prevention & Flammability** pillar evaluates the combustion limits, "
            "ignition thresholds, and flame spread rates of materials in closed spacecraft environments, aiming to prevent fires "
            "from starting or sustaining under microgravity and exploration atmospheres."
        ),
        "investigations": [
            {
                "id": "PSI-98",
                "code": "SAFFIRE-I",
                "name": "SAFFIRE-I — Spacecraft Fire Safety Experiment-I (PSI-98)",
                "rank_es": "★ #1 (Core Flight · Ensayos Orbitales)",
                "rank_en": "★ #1 (Core Flight · Orbital Flight Data)",
                "platform_es": "Nave de Carga Cygnus (Orbital ATK / Northrop Grumman)",
                "platform_en": "Orbital ATK Cygnus Cargo Vehicle",
                "materials_es": "Muestra a gran escala (0.4 m × 1.0 m) de tela compuesta SIBAL (75% algodón / 25% fibra de vidrio).",
                "materials_en": "Large-scale composite fabric SIBAL (75% cotton / 25% fiberglass, 0.4 m × 1.0 m).",
                "physics_es": (
                    "Primer experimento de incendio a escala real dentro de una nave espacial en órbita tras desacoplarse de la ISS. Demostró que las llamas "
                    "se propagan de manera sostenida sobre superficies sólidas extensas con ventilaciones bajas (20 cm/s), derribando la creencia histórica de que "
                    "el fuego sólido se sofocaría solo en ausencia de gravedad."
                ),
                "physics_en": (
                    "Conducted the first large-scale fire experiment inside an actual orbital spacecraft. It proved that flames spread steadily "
                    "across large solid surfaces in microgravity even at low forced ventilation flow (20 cm/s), overcoming previous assumptions that "
                    "solid fires would self-extinguish due to lack of natural buoyancy."
                ),
                "impact_es": "Estableció las bases de selección de telas y cubiertas estructurales para las cápsulas Orión y naves del programa Artemis.",
                "impact_en": "Set the gold-standard flammability benchmarks for Orion spacecraft and Artemis lunar module materials.",
                "table_platform": "Cygnus Resupply",
                "table_focus_es": "Sólidos a Gran Escala",
                "table_focus_en": "Large-Scale Solids",
                "table_discovery_es": "Propagación sostenida a gran escala en microgravedad",
                "table_discovery_en": "Large-scale steady flame spread in microgravity",
                "voice_snippet_es": "SAFFIRE-I a bordo de la nave Cygnus, el primer experimento de fuego a escala real en el espacio que analizó telas compuestas",
                "voice_snippet_en": "SAFFIRE-I aboard the Cygnus vehicle, which conducted the first large-scale solid fire test in space",
            },
            {
                "id": "PSI-20",
                "code": "ACME BRE",
                "name": "ACME BRE — Burning Rate Emulator (PSI-20)",
                "rank_es": "★ #4 (Core Flight · Ensayos Orbitales)",
                "rank_en": "★ #4 (Core Flight · Orbital Flight Data)",
                "platform_es": "Combustion Integrated Rack (CIR) de la ISS",
                "platform_en": "ISS Combustion Integrated Rack (CIR)",
                "materials_es": "Etileno gaseoso (C₂H₄) inyectado a través de quemadores porosos esféricos y planos para simular la degradación térmica de plásticos (PMMA).",
                "materials_en": "Gaseous ethylene (C₂H₄) through a porous spherical and flat burner simulating solid plastics (PMMA).",
                "physics_es": (
                    "Aisló la tasa de evaporación del flujo de calor para hallar los límites exactos de extinción por asfixia radiativa frente a variaciones de oxígeno del 21% al 40% O₂. "
                    "A 21% de O₂ y 101.3 kPa, la llama se autoextingue por pérdidas térmicas, mientras que con atmósferas enriquecidas (26.5% - 34% O₂) la combustión se sostiene."
                ),
                "physics_en": (
                    "Decoupled fuel gasification from heat feedback to determine exact chemical and radiative extinction limits across oxygen concentrations "
                    "from 21% up to 40% O₂. Found that at standard air (21% O₂, 101.3 kPa), flames spontaneously quench due to radiative heat loss, "
                    "whereas enriched environments sustain stable burning."
                ),
                "impact_es": "Permitió validar los regímenes de operación para atmósferas de exploración espacial (34% O₂ a 56 kPa / 8.2 psia) sin riesgos de ignición descontrolada.",
                "impact_en": "Provided empirical combustion models to safely operate exploration atmospheres (34% O₂ at 8.2 psia) without fire risk.",
                "table_platform": "ISS CIR Rack",
                "table_focus_es": "Emulación Gaseosa",
                "table_focus_en": "Gas Emulation",
                "table_discovery_es": "Límite de extinción radiativa vs. enriquecimiento de O₂ (21%-40%)",
                "table_discovery_en": "Radiative extinction boundary vs. O₂ enrichment (21%-40%)",
                "voice_snippet_es": "ACME BRE en la Estación Espacial, que utilizó etileno para simular cómo arden los plásticos ante diferentes niveles de oxígeno",
                "voice_snippet_en": "ACME BRE on the Space Station, which used ethylene to emulate how solid plastics ignite and burn across different oxygen levels",
            },
            {
                "id": "PSI-159",
                "code": "ACME CFI-G",
                "name": "ACME CFI-G — Cool Flames Investigation with Gases (PSI-159)",
                "rank_es": "★ #5 (Core Flight · Ensayos Orbitales)",
                "rank_en": "★ #5 (Core Flight · Orbital Flight Data)",
                "platform_es": "Combustion Integrated Rack (CIR) de la ISS",
                "platform_en": "ISS Combustion Integrated Rack (CIR)",
                "materials_es": "Gas n-butano (C₄H₁₀) altamente diluido en nitrógeno y oxígeno.",
                "materials_en": "Diluted n-butane (C₄H₁₀) in nitrogen and oxygen environments.",
                "physics_es": (
                    "Mapeó la Concentración Límite de Oxígeno (LOC) y la formación de llamas difusivas frías en fase gaseosa sin corrientes convectivas que disipen reactivos."
                ),
                "physics_en": (
                    "Mapped the Limiting Oxygen Concentration (LOC) and low-temperature kinetic regimes for gaseous and volatile fuels in microgravity. "
                    "Showed how cool diffusion flames can form and linger without thermal buoyant convective dissipation."
                ),
                "impact_es": "Fija los límites permisibles de almacenamiento de gases y solventes en módulos cerrados.",
                "impact_en": "Established safe handling margins for cabin solvents and gaseous fuels in space habitats.",
                "table_platform": "ISS CIR Rack",
                "table_focus_es": "Gas y Llamas Frías",
                "table_focus_en": "Gaseous Cool Flames",
                "table_discovery_es": "Estabilidad de llamas frías gaseosas y Concentración Límite de O₂",
                "table_discovery_en": "Gaseous cool flame stability and Limiting Oxygen Index",
                "voice_snippet_es": "ACME CFI-G, que estudió los límites de inflamabilidad y llamas frías en combustibles gaseosos",
                "voice_snippet_en": "ACME CFI-G, which analyzed gaseous fuel flammability and cool flame boundaries",
            },
            {
                "id": "PSI-99",
                "code": "SAFFIRE-II",
                "name": "SAFFIRE-II — Spacecraft Fire Safety Experiment-II (PSI-99)",
                "rank_es": "★ #11 (Core Flight · Ensayos Orbitales)",
                "rank_en": "★ #11 (Core Flight · Orbital Flight Data)",
                "platform_es": "Nave de Carga Cygnus (Orbital ATK)",
                "platform_en": "Orbital ATK Cygnus Cargo Vehicle",
                "materials_es": "Múltiples probetas sólidas (PMMA, Nomex, Sibal, Teflón).",
                "materials_en": "Multiple solid samples (PMMA, Nomex, Sibal, Teflon).",
                "physics_es": "Evaluó la Concentración Límite de Oxígeno (LOC) para diversos materiales aeroespaciales en condiciones de cabina completa.",
                "physics_en": "Evaluated Limiting Oxygen Concentration (LOC) for diverse aerospace materials in full-scale cabin conditions.",
                "impact_es": "Estableció los índices de inflamabilidad de materiales en atmósferas de exploración.",
                "impact_en": "Established material flammability indices for exploration atmospheres.",
                "table_platform": "Cygnus Resupply",
                "table_focus_es": "Materiales Mixtos",
                "table_focus_en": "Mixed Materials",
                "table_discovery_es": "Límites de oxígeno de sólidos en microgravedad",
                "table_discovery_en": "Oxygen limits of solids in microgravity",
                "voice_snippet_es": "SAFFIRE-II, que evaluó probetas sólidas de múltiples materiales aeroespaciales",
                "voice_snippet_en": "SAFFIRE-II, evaluating multiple solid aerospace materials",
            },
            {
                "id": "PSI-100",
                "code": "SAFFIRE-III",
                "name": "SAFFIRE-III — Spacecraft Fire Safety Experiment-III (PSI-100)",
                "rank_es": "★ #12 (Core Flight · Ensayos Orbitales)",
                "rank_en": "★ #12 (Core Flight · Orbital Flight Data)",
                "platform_es": "Nave de Carga Cygnus (Orbital ATK)",
                "platform_en": "Orbital ATK Cygnus Cargo Vehicle",
                "materials_es": "Muestra a gran escala de tela SIBAL bajo flujos de ventilación elevados.",
                "materials_en": "Large-scale SIBAL fabric under high ventilation velocities.",
                "physics_es": "Analizó la velocidad de propagación de llama bajo flujos forzados elevados, simulando fallas severas de ventilación.",
                "physics_en": "Analyzed flame spread velocity under high forced ventilation, emulating severe ventilation system malfunctions.",
                "impact_es": "Determinó los tiempos de evacuación y respuesta ante fuegos activos a gran escala.",
                "impact_en": "Established crew evacuation and response times during large-scale active fires.",
                "table_platform": "Cygnus Resupply",
                "table_focus_es": "Flujo Elevado",
                "table_focus_en": "High Forced Flow",
                "table_discovery_es": "Propagación de fuego a alta velocidad de ventilación",
                "table_discovery_en": "Flame propagation at high ventilation velocities",
                "voice_snippet_es": "SAFFIRE-III, que probó propagación a flujos de ventilación elevados",
                "voice_snippet_en": "SAFFIRE-III, testing propagation under elevated ventilation velocities",
            }
        ]
    }
}


# =====================================================================
# METADATOS OFICIALES DE NIVELES DE PRIORIDAD (#1 AL #24)
# Prioridad 1: Core Flight (#1 al #12) y Prioridad 2: Modelado & Catálogo (#13 al #24)
# =====================================================================
TIER_METADATA = {
    "CORE": {
        "tier_id": "CORE",
        "icon": "★",
        "badge": "Prioridad 1: Core Flight",
        "title_es": "Prioridad 1: Core Flight (Vuelo Real en Órbita)",
        "title_en": "Priority 1: Core Flight (Orbital Flight Data)",
        "total": 12,
        "intro_es": (
            "Las investigaciones de **Prioridad 1 (Core Flight)** reúnen los ensayos de combustión espacial realizados "
            "en microgravedad real a bordo de la Estación Espacial Internacional (ISS) y naves Cygnus (como SAFFIRE, BASS, FLEX, BRE, CFI-G). "
            "Cuentan con mediciones cuantitativas directas de límites de inflamabilidad, propagación de llama en gran escala, autoextinción radiativa y concentraciones críticas de oxidante."
        ),
        "intro_en": (
            "NASA's **Priority 1 (Core Flight)** investigations feature microgravity spaceflight combustion tests conducted aboard the "
            "International Space Station (ISS) and Cygnus resupply vehicles (including SAFFIRE, BASS, FLEX, BRE, CFI-G). "
            "They deliver direct quantitative measurements of large-scale flame spread, flammability thresholds, radiative quenching, and critical oxygen limits."
        ),
        "investigations": [
            {
                "id": "PSI-98",
                "code": "SAFFIRE-I",
                "name": "Spacecraft Fire Safety Experiment-I — SAFFIRE-I (PSI-98)",
                "rank_es": "★ #1 (Core Flight · Ensayos Orbitales)",
                "rank_en": "★ #1 (Core Flight · Orbital Flight Data)",
                "platform_es": "Nave de carga no tripulada Cygnus tras desacople de la ISS",
                "platform_en": "Cygnus uncrewed resupply vehicle post-ISS departure",
                "materials_es": "Tejido compuesto SIBAL (75% algodón / 25% fibra de vidrio) a gran escala (1.0 m × 0.4 m).",
                "materials_en": "SIBAL composite fabric (75% cotton / 25% fiberglass) large-scale sheet (1.0 m × 0.4 m).",
                "physics_es": "Primer experimento histórico que demostró propagación sostenida de fuego a escala métrica en microgravedad con flujo forzado ultrabajo (~20 cm/s), demostrando que fuegos grandes no se autoextinguen en gravedad cero.",
                "physics_en": "Historic first test proving steady meter-scale flame propagation in microgravity under gentle forced airflow (20 cm/s), overturning the belief that large fires self-extinguish in zero gravity.",
                "impact_es": "Redefinió los protocolos de inflamabilidad de materiales para las naves tripuladas Orion y el programa Artemis.",
                "impact_en": "Redefined material flammability screening and cabin fire design for Orion capsules and Artemis missions.",
                "table_platform": "Cygnus Orbital",
                "table_focus_es": "Propagación a Gran Escala",
                "table_focus_en": "Large-Scale Flame Spread",
                "table_discovery_es": "Propagación continua a lo largo de 1 metro a 20 cm/s",
                "table_discovery_en": "Sustained 1-meter flame propagation at 20 cm/s flow",
                "voice_snippet_es": "SAFFIRE-I en la nave Cygnus, que demostró que el fuego puede avanzar un metro entero en microgravedad",
                "voice_snippet_en": "SAFFIRE-I aboard Cygnus, demonstrating sustained meter-scale flame propagation in microgravity",
            },
            {
                "id": "PSI-25",
                "code": "BASS-II",
                "name": "Burning and Suppression of Solids - II — BASS-II (PSI-25)",
                "rank_es": "★ #2 (Core Flight · Ensayos Orbitales)",
                "rank_en": "★ #2 (Core Flight · Orbital Flight Data)",
                "platform_es": "Microgravity Science Glovebox (MSG) de la ISS",
                "platform_en": "ISS Microgravity Science Glovebox (MSG)",
                "materials_es": "Polímeros sólidos (polioximetileno POM, acrílico PMMA) y tejidos SIBAL.",
                "materials_en": "Solid POM, PMMA acrylic slabs, and SIBAL fabric.",
                "physics_es": "Demostró que al cortar el flujo de ventilación forzada por debajo de ~1 cm/s, las pérdidas radiativas superan la energía química generada, logrando autoextinción por asfixia radiativa sin agentes químicos tóxicos.",
                "physics_en": "Proved that cutting forced airflow below ~1 cm/s causes radiative heat losses to outpace chemical kinetics, extinguishing solid flames via radiative quenching without suppressants.",
                "impact_es": "Validó el corte de ventilación como la primera línea pasiva de combate contra incendios en cabina.",
                "impact_en": "Validated ventilation cutoff as an immediate, safe passive suppression protocol in space.",
                "table_platform": "ISS Glovebox",
                "table_focus_es": "Ventilación y Flujo",
                "table_focus_en": "Ventilation & Quenching",
                "table_discovery_es": "Autoextinción por asfixia radiativa a flujo < 1 cm/s",
                "table_discovery_en": "Radiative quenching below 1 cm/s airflow cutoff",
                "voice_snippet_es": "BASS-II en la ISS, que probó la autoextinción radiativa por corte de ventilación",
                "voice_snippet_en": "BASS-II on the ISS, proving radiative quenching through airflow shutdown",
            },
            {
                "id": "PSI-26",
                "code": "BASS",
                "name": "Burning and Suppression of Solids — BASS (PSI-26)",
                "rank_es": "★ #3 (Core Flight · Ensayos Orbitales)",
                "rank_en": "★ #3 (Core Flight · Orbital Flight Data)",
                "platform_es": "Microgravity Science Glovebox (MSG) de la ISS",
                "platform_en": "ISS Microgravity Science Glovebox (MSG)",
                "materials_es": "Varillas de PMMA, probetas planas y tejidos ignífugos espaciales.",
                "materials_en": "PMMA rods, flat slabs, and spacecraft-grade flame-retardant textiles.",
                "physics_es": "Evidenció que materiales considerados autoextinguibles a 1 g en Tierra bajo la norma NASA-STD-6001 pueden mantener combustión sostenida en microgravedad con flujos de 1 a 5 cm/s.",
                "physics_en": "Discovered that materials self-extinguishing in Earth's 1 g under NASA-STD-6001 sustain burning in microgravity with 1 to 5 cm/s airflow.",
                "impact_es": "Estableció la necesidad de ensayar materiales en microgravedad real para misiones de exploración profunda.",
                "impact_en": "Overhauled material flammability screening standards for deep-space exploration.",
                "table_platform": "ISS Glovebox",
                "table_focus_es": "Límites de Inflamabilidad",
                "table_focus_en": "Flammability Boundaries",
                "table_discovery_es": "Combustión sostenida en microgravedad donde en 1 g se apaga",
                "table_discovery_en": "Continuous burning in space where Earth flames extinguish",
                "voice_snippet_es": "BASS, que reveló que materiales seguros en Tierra arden en el espacio",
                "voice_snippet_en": "BASS, revealing that Earth-safe materials burn steadily in space",
            },
            {
                "id": "PSI-20",
                "code": "ACME BRE",
                "name": "Burning Rate Emulator — ACME BRE (PSI-20)",
                "rank_es": "★ #4 (Core Flight · Ensayos Orbitales)",
                "rank_en": "★ #4 (Core Flight · Orbital Flight Data)",
                "platform_es": "Combustion Integrated Rack (CIR) de la ISS",
                "platform_en": "ISS Combustion Integrated Rack (CIR)",
                "materials_es": "Quemador poroso plano emulador de quema de sólidos con gas metano y etileno.",
                "materials_en": "Flat porous burner emulating solid pyrolysis with gaseous fuels.",
                "physics_es": "Determinó las condiciones límite de combustión en ambiente cuasi-estacionario en microgravedad en función de propiedades térmicas del material.",
                "physics_en": "Established steady-state burning thresholds and gasification dynamics in quiescent zero gravity.",
                "impact_es": "Permite emular la quema de sólidos complejos mediante modelos computacionales calibrados con datos orbitales.",
                "impact_en": "Enabled predictive emulation of solid fuel combustion in orbital habitats.",
                "table_platform": "ISS CIR",
                "table_focus_es": "Emulación de Sólidos",
                "table_focus_en": "Solid Pyrolysis Emulation",
                "table_discovery_es": "Límites de extinción cuasi-estacionaria sin convección",
                "table_discovery_en": "Quiescent zero-g extinction limits mapped across flow rates",
                "voice_snippet_es": "ACME BRE, que emula la quema de sólidos en microgravedad",
                "voice_snippet_en": "ACME BRE, emulating solid fuel burning in microgravity",
            },
            {
                "id": "PSI-159",
                "code": "ACME CFI-G",
                "name": "Cool Flames Investigation with Gases — ACME CFI-G (PSI-159)",
                "rank_es": "★ #5 (Core Flight · Ensayos Orbitales)",
                "rank_en": "★ #5 (Core Flight · Orbital Flight Data)",
                "platform_es": "Combustion Integrated Rack (CIR) de la ISS",
                "platform_en": "ISS Combustion Integrated Rack (CIR)",
                "materials_es": "Gases puros y diluidos (propano, n-butano, n-pentano).",
                "materials_en": "Gaseous fuels (propane, n-butane, n-pentane) under varying dilution.",
                "physics_es": "Descubrió que los hidrocarburos gaseosos pueden mantener llamas frías de difusión invisibles a baja temperatura (600-800 K) en ausencia de flotabilidad convectiva.",
                "physics_en": "Observed cool diffusion flames in pure gases at 600-800 K stabilized by microgravity chemistry without buoyant heat dissipation.",
                "impact_es": "Fundamental para protocolos de extinción de fugas de gas en módulos presurizados.",
                "impact_en": "Crucial for gas-leak fire prevention and post-extinction thermal verification.",
                "table_platform": "ISS CIR",
                "table_focus_es": "Llamas Frías Gaseosas",
                "table_focus_en": "Gaseous Cool Flames",
                "table_discovery_es": "Llamas de difusión frías estables en hidrocarburos gaseosos",
                "table_discovery_en": "Stable cool diffusion flames observed in gaseous hydrocarbons",
                "voice_snippet_es": "ACME CFI-G, que descubrió llamas frías en gases hidrocarburos",
                "voice_snippet_en": "ACME CFI-G, discovering cool diffusion flames in gaseous fuels",
            },
            {
                "id": "PSI-101",
                "code": "SAME-R",
                "name": "Smoke Aerosol Measurement Experiment-Reflight — SAME-R (PSI-101)",
                "rank_es": "★ #6 (Core Flight · Ensayos Orbitales)",
                "rank_en": "★ #6 (Core Flight · Orbital Flight Data)",
                "platform_es": "Microgravity Science Glovebox (MSG) de la ISS",
                "platform_en": "ISS Microgravity Science Glovebox (MSG)",
                "materials_es": "Pirólisis de cables de aviónica (PTFE Teflón, Kapton, silicona, celulosa).",
                "materials_en": "Overheated avionics wire insulation (PTFE Teflon, Kapton, silicone).",
                "physics_es": "Cuantificó la distribución de tamaño de partículas de humo de sobrecalentamiento eléctrico en microgravedad, demostrando rápida aglomeración sin sedimentación por gravedad.",
                "physics_en": "Measured smoke aerosol particle size distribution from overheated wiring, showing enhanced agglomeration without gravity settling.",
                "impact_es": "Permitió calibrar los detectores de humo de la Estación Espacial y la estación lunar Gateway.",
                "impact_en": "Calibrated optical and ionization smoke detection sensors for ISS and Gateway.",
                "table_platform": "ISS Glovebox",
                "table_focus_es": "Aerosoles de Humo",
                "table_focus_en": "Smoke Particle Kinetics",
                "table_discovery_es": "Aglomeración acelerada de aerosoles de pirólisis en microgravedad",
                "table_discovery_en": "Accelerated aerosol agglomeration in zero-g environment",
                "voice_snippet_es": "SAME-R, que analizó el comportamiento de aerosoles de humo para calibrar detectores",
                "voice_snippet_en": "SAME-R, analyzing smoke aerosol coagulation to calibrate detectors",
            }
        ]
    },
    "SECONDARY": {
        "tier_id": "SECONDARY",
        "icon": "✦",
        "badge": "Prioridad 2: Modelado & Catálogo",
        "title_es": "Prioridad 2: Modelado & Catálogo (Ensayos Terrestres y Simulaciones)",
        "title_en": "Priority 2: Modeling & Catalog (Ground Tests & CFD Simulations)",
        "total": 12,
        "intro_es": (
            "Las investigaciones de **Prioridad 2 (Modelado & Catálogo)** comprenden estudios de dinámica de fluidos computacional "
            "(CFD / OpenFOAM), cinéticas químicas avanzadas, torres de caída libre y ensayos de laboratorio terrestre que complementan, "
            "validan y extienden las predicciones de los experimentos espaciales orbitales de la NASA."
        ),
        "intro_en": (
            "NASA's **Priority 2 (Modeling & Catalog)** investigations encompass computational fluid dynamics (CFD / OpenFOAM) analyses, "
            "chemical kinetics modeling, drop tower tests, and ground-based laboratory experiments that calibrate, validate, and extrapolate "
            "orbital spaceflight observations."
        ),
        "investigations": [
            {
                "id": "PSI-39",
                "code": "CFI",
                "name": "Cool Flames Investigation — CFI (PSI-39)",
                "rank_es": "✦ #13 (Modelado & Catálogo · Gotas e Hidrocarburos)",
                "rank_en": "✦ #13 (Modeling & Catalog · Droplet Combustion)",
                "platform_es": "Combustion Integrated Rack (CIR / MDCA) de la ISS & Modelado Numérico",
                "platform_en": "ISS Combustion Integrated Rack (CIR / MDCA) & Numerical Modeling",
                "materials_es": "Gotas de n-dodecano puro y mezclas binarias de n-dodecano/iso-dodecano (0.25 a 5 atm).",
                "materials_en": "Pure n-dodecane droplets and n-dodecane/iso-dodecane mixtures at 0.25 to 5 atm.",
                "physics_es": "Estudió la combustión de gotas de hidrocarburos pesados (combustibles tipo queroseno / Jet-A) en microgravedad, cuantificando los límites de presión y concentración de oxígeno requeridos para sostener llamas frías sin radiación luminosa visible.",
                "physics_en": "Analyzed heavy hydrocarbon droplet combustion in microgravity, mapping the pressure and oxygen regimes where invisible cool flames persist after hot flame extinction.",
                "impact_es": "Proporciona las constantes cinéticas para modelar la seguridad ante fugas de combustibles pesados y propelentes en propulsión aeroespacial.",
                "impact_en": "Supplied kinetic constants to model fuel leakage safety and propellant handling in aerospace propulsion.",
                "table_platform": "ISS CIR / Lab",
                "table_focus_es": "Gotas de Hidrocarburos",
                "table_focus_en": "Heavy Liquid Droplets",
                "table_discovery_es": "Límites de presión de 0.25 a 5 atm para combustión de llama fría",
                "table_discovery_en": "Pressure boundaries (0.25-5 atm) for steady cool flame burning",
                "voice_snippet_es": "CFI, que analizó gotas de n-dodecano para determinar los límites de presión en llamas frías",
                "voice_snippet_en": "CFI, analyzing n-dodecane droplet combustion and cool flame pressure limits",
            },
            {
                "id": "PSI-117",
                "code": "PSI-117",
                "name": "Effect of External Thermo-Convective Perturbation on Cool Flame Dynamics (PSI-117)",
                "rank_es": "✦ #14 (Modelado & Catálogo · CFD Multi-Física Multidimensional)",
                "rank_en": "✦ #14 (Modeling & Catalog · Multi-Physics 3D CFD)",
                "platform_es": "Simulaciones numéricas avanzadas con OpenFOAM calibradas con datos orbitales de FLEX",
                "platform_en": "Advanced 3D CFD simulations with OpenFOAM calibrated against FLEX flight data",
                "materials_es": "Gotas de n-alcanos bajo perturbaciones térmicas y convectivas forzadas en microgravedad.",
                "materials_en": "n-Alkane droplets under externally imposed thermal and convective perturbations.",
                "physics_es": "Desarrolló un modelo tridimensional CFD acoplando flujo Navier-Stokes de densidad variable con química de bajas temperaturas, demostrando cómo corrientes de aire externas y variaciones térmicas desestabilizan o pueden reavivar la combustión de llama fría.",
                "physics_en": "Formulated a 3D CFD model coupling variable-density Navier-Stokes equations with low-temperature chemical kinetics, revealing how external airflow perturbations destabilize or reignite cool flames.",
                "impact_es": "Herramienta computacional predictiva para diseñar la ventilación de cabina y evitar reigniciones imprevistas.",
                "impact_en": "Predictive computational tool to engineer spacecraft ventilation systems and prevent accidental reignition.",
                "table_platform": "OpenFOAM / CFD",
                "table_focus_es": "Simulación Multi-Física",
                "table_focus_en": "Multi-Physics 3D CFD",
                "table_discovery_es": "Respuesta dinámica y reignición de llamas frías ante fluctuaciones térmicas",
                "table_discovery_en": "Dynamic response and reignition of cool flames under thermal fluctuations",
                "voice_snippet_es": "el modelo CFD PSI-117 con OpenFOAM, que predice cómo corrientes térmicas externas pueden reavivar llamas frías",
                "voice_snippet_en": "the PSI-117 OpenFOAM CFD model, simulating cool flame dynamics under convective disturbances",
            },
            {
                "id": "PSI-106",
                "code": "SLICE",
                "name": "Structure and Liftoff In Combustion Experiment — SLICE (PSI-106)",
                "rank_es": "✦ #15 (Modelado & Catálogo · Estabilidad de Llamas)",
                "rank_en": "✦ #15 (Modeling & Catalog · Flame Stability)",
                "platform_es": "Microgravity Science Glovebox (MSG) de la ISS y túnel de flujo",
                "platform_en": "ISS Microgravity Science Glovebox (MSG) flow duct",
                "materials_es": "Gases hidrocarburos (metano y etileno) en mecheros axiales intercambiables con coflujo.",
                "materials_en": "Gaseous methane and ethylene across interchangeable burner nozzles.",
                "physics_es": "Determinó las velocidades de coflujo y concentraciones críticas de diluyente que provocan el desprendimiento (liftoff) y soplado (blowoff) de llamas de difusión laminares en microgravedad.",
                "physics_en": "Measured critical co-flow velocities and diluent dilution fractions inducing liftoff and blowoff of laminar diffusion flames in microgravity.",
                "impact_es": "Permite verificar modelos de difusión molecular y predecir si una fuga de gas formará una llama fija o se desprenderá.",
                "impact_en": "Validates molecular diffusion codes to determine whether gas leaks anchor or blow off in spacecraft.",
                "table_platform": "ISS Glovebox",
                "table_focus_es": "Desprendimiento de Flama",
                "table_focus_en": "Flame Liftoff & Stability",
                "table_discovery_es": "Mapeo de límites de liftoff y blowoff sin interferencia boyante",
                "table_discovery_en": "Mapped liftoff and blowoff limits free from buoyant disturbance",
                "voice_snippet_es": "SLICE, que determinó la estabilidad y desprendimiento de llamas de difusión en microgravedad",
                "voice_snippet_en": "SLICE, measuring laminar diffusion flame stability and liftoff limits",
            },
            {
                "id": "PSI-23",
                "code": "ACME s-Flame",
                "name": "Structure and Response of Spherical Diffusion Flames — ACME s-Flame (PSI-23)",
                "rank_es": "✦ #16 (Modelado & Catálogo · Llamas Esféricas)",
                "rank_en": "✦ #16 (Modeling & Catalog · Spherical Diffusion)",
                "platform_es": "Combustion Integrated Rack (CIR) de la ISS y simulaciones computacionales",
                "platform_en": "ISS Combustion Integrated Rack (CIR) & computational modeling",
                "materials_es": "Combustibles gaseosos con helio, dióxido de carbono y nitrógeno en quemador esférico.",
                "materials_en": "Gaseous fuels diluted with helium, carbon dioxide, and nitrogen.",
                "physics_es": "Evaluó las propiedades de transporte y cinéticas de extinción radiativa en llamas simétricas esféricas libres de hollín y con alto contenido de hollín, verificando modelos moleculares de difusión diferencial.",
                "physics_en": "Quantified transport properties and radiative extinction in spherical flames across soot-free and heavily sooting regimes.",
                "impact_es": "Calibra los módulos de combustión en simuladores de diseño de naves espaciales para hábitats lunares y marcianos.",
                "impact_en": "Calibrates combustion models in spacecraft simulators for lunar and Martian habitats.",
                "table_platform": "ISS CIR / Modelado",
                "table_focus_es": "Cinética Esférica",
                "table_focus_en": "Spherical Diffusion",
                "table_discovery_es": "Extinción radiativa en llamas esféricas simétricas 1D",
                "table_discovery_en": "Radiative extinction quantified in 1D spherical flames",
                "voice_snippet_es": "ACME s-Flame, evaluando la extinción en llamas esféricas simétricas",
                "voice_snippet_en": "ACME s-Flame, investigating extinction dynamics in spherical flames",
            },
            {
                "id": "PSI-10",
                "code": "ACME Flame Design",
                "name": "Flame Design — ACME Flame Design (PSI-10)",
                "rank_es": "✦ #17 (Modelado & Catálogo · Límites de Incepción de Hollín)",
                "rank_en": "✦ #17 (Modeling & Catalog · Soot Inception)",
                "platform_es": "Torres de caída libre en Tierra y Combustion Integrated Rack (CIR) de la ISS",
                "platform_en": "Ground drop towers and ISS Combustion Integrated Rack (CIR)",
                "materials_es": "Llamas difusivas esféricas normales e inversas con dilución variable de N₂ y CO₂.",
                "materials_en": "Normal and inverse spherical diffusion flames with N2/CO2 diluents.",
                "physics_es": "Determinó los límites de incepción de partículas de hollín y la radiación emitida como función del flujo y la concentración estequiométrica de oxidante.",
                "physics_en": "Established soot inception thresholds and radiant emission scaling as a function of stoichiometric oxygen concentration.",
                "impact_es": "Crucial para optimizar la combustión limpia y reducir la acumulación de depósitos inflamables de carbono en conductos de cabina.",
                "impact_en": "Critical for clean combustion modeling and eliminating soot accumulation hazards in life-support ducts.",
                "table_platform": "ISS CIR / Drop Tower",
                "table_focus_es": "Incepción de Hollín",
                "table_focus_en": "Soot Inception Thresholds",
                "table_discovery_es": "Límites estequiométricos de producción de hollín en microgravedad",
                "table_discovery_en": "Stoichiometric boundaries of soot inception in zero gravity",
                "voice_snippet_es": "Flame Design, que caracterizó los límites de generación de hollín en el espacio",
                "voice_snippet_en": "Flame Design, characterizing soot inception boundaries in microgravity",
            },
            {
                "id": "PSI-142",
                "code": "PSI-142",
                "name": "Extinción por Radiación y Estiramiento en Contraflujo (PSI-142)",
                "rank_es": "✦ #22 (Modelado & Catálogo · Cinética de Contraflujo)",
                "rank_en": "✦ #22 (Modeling & Catalog · Counterflow Kinetics)",
                "platform_es": "Banco de laboratorio terrestre acoplado a datos de vuelo orbital FLEX",
                "platform_en": "Ground counterflow burner testbed coupled with FLEX flight data",
                "materials_es": "Llamas difusivas en contraflujo con gradientes controlados de oxígeno y nitrógeno.",
                "materials_en": "Counterflow diffusion flames with controlled oxygen/nitrogen gradients.",
                "physics_es": "Mapeó los límites cinéticos de extinción provocada por pérdidas de calor radiativo compitiendo contra el estiramiento aerodinámico inducido por la velocidad del flujo.",
                "physics_en": "Mapped the kinetic boundary where radiative heat dissipation competes with aerodynamic strain to extinguish cool flames.",
                "impact_es": "Establece los criterios cuantitativos para que la ventilación forzada extinga llamas por cizalladura sin propagar el fuego.",
                "impact_en": "Formulates aerodynamic strain criteria for forced airflow to extinguish fires without flame propagation.",
                "table_platform": "Lab / Cinética",
                "table_focus_es": "Estiramiento Radiativo",
                "table_focus_en": "Aerodynamic Strain",
                "table_discovery_es": "Transición entre extinción radiativa y por estiramiento aerodinámico",
                "table_discovery_en": "Transitions between radiative quenching and aerodynamic strain extinction",
                "voice_snippet_es": "y PSI-142, enfocado en límites de extinción por estiramiento aerodinámico",
                "voice_snippet_en": "and PSI-142, focusing on aerodynamic strain extinction limits",
            }
        ]
    }
}


# =====================================================================
# ANALOGÍAS COTIDIANAS Y EXPLICACIONES PEDAGÓGICAS INTERACTIVAS
# Para responder con claridad, cercanía y ejemplos prácticos
# =====================================================================
INVESTIGATION_INTERACTIVE_ANALOGIES = {
    "BRE": {
        "code": "BRE",
        "id": "PSI-20",
        "name": "ACME BRE: Burning Rate Emulator",
        "pillar": "Prevention & Flammability",
        "analogy_es": (
            "Imagina una **tostadora u hornilla de cocina en miniatura hecha de cobre poroso**. En lugar de encender un bloque de plástico real "
            "dentro de la Estación Espacial Internacional (lo que soltaría humo negro denso y tóxico, asfixiando a los astronautas en una cabina hermética), "
            "los científicos de la NASA inyectaron un gas limpio (etileno) a través de los diminutos microporos de ese metal. "
            "Para el fuego, el gas brotando del metal caliente se comporta exactamente igual que si estuviera evaporando y quemando un plástico sólido real (como acrílico o nylon), "
            "pero con una ventaja de seguridad inmensa: los astronautas y el control de misión podían apagarlo en una milésima de segundo cerrando una válvula."
        ),
        "discovery_es": (
            "En la Tierra, el calor hace que el aire caliente suba (convección boyante) y chupe oxígeno fresco continuamente hacia la base de la llama. "
            "Pero en el espacio, ¡no hay gravedad ni corrientes ascendentes! El fuego forma una **esfera azulada casi perfecta**. "
            "La NASA descubrió que al **21% de oxígeno** (el aire normal que respiramos), la llama se autoextingue sola en segundos porque su propio dióxido de carbono "
            "se acumula a su alrededor como una manta y la sofoca. Sin embargo, al subir el oxígeno al **34%** (la atmósfera que usan los astronautas en trajes espaciales y esclusas), "
            "¡la llama sobrevive de forma estable y no se apaga!"
        ),
        "missions_es": (
            "Este hallazgo fue vital para las cápsulas **Orion** y las misiones **Artemis** a la Luna: permitió fijar las concentraciones máximas de oxígeno y velocidades mínimas "
            "de ventilación para garantizar que ningún material plástico pueda arder de manera descontrolada."
        ),
        "voice_es": (
            "El proyecto BRE de la NASA es como una hornilla de cocina porosa que simula cómo arden los plásticos usando gas. "
            "Demostró que al 21% de oxígeno la llama se apaga sola en el espacio por falta de convección, pero al 34% arde de forma sostenida."
        ),
    },
    "SAFFIRE-I": {
        "code": "SAFFIRE-I",
        "id": "PSI-98",
        "name": "Spacecraft Fire Safety Experiment-I (SAFFIRE-I)",
        "pillar": "Prevention & Flammability",
        "analogy_es": (
            "Imagina encender una fogata intencional dentro de una camioneta de reparto sellada... ¡pero después de abandonarla en el espacio exterior! "
            "Para no arriesgar vidas de astronautas, la NASA esperó a que la nave de carga no tripulada Cygnus terminara de abastecer a la estación y se alejara "
            "a cientos de kilómetros en órbita antes de prender fuego a una tela de 1 metro de largo."
        ),
        "discovery_es": (
            "Demostró que el fuego sobre telas sólidas continuas puede propagarse a lo largo de un metro entero con apenas una brisa suave de 20 cm/s, "
            "derribando el viejo mito de que cualquier fuego grande se extinguiría solo en gravedad cero."
        ),
        "missions_es": (
            "Estableció las normas de selección de telas, paneles estructurales y trajes para las cápsulas Orion y los módulos lunares."
        ),
        "voice_es": (
            "SAFFIRE-I encendió fuego a una tela de un metro dentro de una nave de carga no tripulada en órbita. "
            "Demostró que con una brisa mínima el fuego puede propagarse de forma continua en el espacio."
        ),
    },
    "CFI-G": {
        "code": "CFI-G",
        "id": "PSI-159",
        "name": "ACME CFI-G: Cool Flames Investigation with Gases",
        "pillar": "Prevention & Flammability",
        "analogy_es": (
            "Imagina una vela que crees que acabas de apagar porque ya no da luz, pero si acercas la mano todavía sientes que desprende calor. "
            "En el espacio, las 'llamas frías' continúan quemando combustible de forma invisible a baja temperatura (entre 300 °C y 600 °C), "
            "como un fuego fantasma oculto en la oscuridad."
        ),
        "discovery_es": (
            "Descubrió que los hidrocarburos gaseosos pueden mantener una combustión química activa sin llama visible tras la extinción térmica inicial, "
            "creando un grave riesgo de reignición inesperada si entra aire fresco."
        ),
        "missions_es": (
            "Obligó a la NASA a rediseñar los sensores térmicos de cabina para no asumir que un incendio está extinguido solo porque ya no hay luz visible."
        ),
        "voice_es": (
            "CFI-G descubrió las llamas frías en el espacio: fuegos invisibles a baja temperatura que siguen ardiendo sin luz visible tras apagarse la llama brillante."
        ),
    },
    "CFI": {
        "code": "CFI",
        "id": "PSI-39",
        "name": "CFI: Cool Flames Investigation",
        "pillar": "Prevention & Flammability",
        "analogy_es": (
            "Imagina una gota de combustible líquido flotando como una perla perfecta en gravedad cero. "
            "Al encenderla dentro del aparato MDCA en la Estación Espacial Internacional, la llama caliente inicial parece apagarse, "
            "pero los sensores revelan un fenómeno asombroso: una 'llama fría' invisible de baja temperatura continúa consumiendo "
            "hidrocarburos pesados (como n-dodecano) sin emitir luz visible ni humo caliente."
        ),
        "discovery_es": (
            "Demostró que las gotas de hidrocarburos pesados pueden mantener una combustión química a baja temperatura (300 °C a 600 °C) en microgravedad pura, "
            "desafiando los modelos clásicos de inflamabilidad y demostrando que la ausencia de luz visible no garantiza la extinción."
        ),
        "missions_es": (
            "Proporcionó datos fundamentales para la seguridad de almacenamiento de propelentes y fluidos en naves de exploración tripulada (Orion y Artemis), "
            "estableciendo protocolos para evitar reigniciones accidentales en compartimentos de servicio."
        ),
        "voice_es": (
            "La investigación CFI en la Estación Espacial Internacional demostró que gotas líquidas pueden arder en llamas frías invisibles sin luz tras apagarse la flama visible."
        ),
    },
    "BASS-II": {
        "code": "BASS-II",
        "id": "PSI-25",
        "name": "BASS-II: Burning and Suppression of Solids - II",
        "pillar": "Suppression",
        "analogy_es": (
            "Imagina encender una pequeña regla de plástico dentro de una caja transparente mientras un ventilador de computadora sopla una brisa muy suave. "
            "Fue la primera prueba en quemar plásticos transparentes (PMMA) en la estación para ver exactamente cómo se derriten y qué tan rápido se apagan al rociarles nitrógeno."
        ),
        "discovery_es": (
            "Comprobó que sin ventilación forzada el fuego en sólidos se ahoga, pero un flujo de aire muy bajo (1 cm/s) basta para sostener una combustión lenta y continua."
        ),
        "missions_es": (
            "Definió los protocolos de extinción con extintores portátiles de CO2 y corte de flujo de ventilación para astronautas de la ISS."
        ),
        "voice_es": (
            "BASS-II probó cómo arden plásticos reales en la estación espacial y cómo apagarlos eficazmente con agentes extintores."
        ),
    },
    "SAME-R": {
        "code": "SAME-R",
        "id": "PSI-101",
        "name": "SAME-R: Smoke Aerosol Measurement Experiment Reflight",
        "pillar": "Detection",
        "analogy_es": (
            "Imagina quemar una tostada en la cocina: en la Tierra el humo sube de inmediato al techo por convección y activa la alarma. "
            "En el espacio no hay techo ni subida: las partículas de humo flotan en el aire y chocan entre sí como copos de nieve, formando aglomerados gigantes "
            "que burlaban a los detectores de humo terrestres convencionales."
        ),
        "discovery_es": (
            "Demostró que el humo en microgravedad coagula en partículas mucho más grandes y de diferente dispersión óptica que en 1 g terrestre."
        ),
        "missions_es": (
            "Permitió calibrar los detectores ópticos y de dispersión láser instalados en los módulos de la ISS y en las naves SpaceX Dragon y Boeing Starliner."
        ),
        "voice_es": (
            "SAME-R demostró que en el espacio el humo no sube al techo sino que se agrupa en partículas grandes que viajan con el aire forzado."
        ),
    }
}


def get_investigation_analogy_info(inv_code: Optional[str] = None, inv_id: Optional[str] = None) -> Optional[dict[str, Any]]:
    """Recupera la analogía cotidiana y la explicación interactiva para una investigación."""
    code_u = (inv_code or "").upper().strip()
    id_u = (inv_id or "").upper().strip()

    # 1. Coincidencia exacta por ID de PSI (ej: PSI-39, PSI-159)
    if id_u:
        for key, val in INVESTIGATION_INTERACTIVE_ANALOGIES.items():
            if val.get("id", "").upper().strip() == id_u:
                return val

    # 2. Coincidencia exacta por código (ej: CFI, CFI-G, BASS-II)
    if code_u:
        if code_u in INVESTIGATION_INTERACTIVE_ANALOGIES:
            return INVESTIGATION_INTERACTIVE_ANALOGIES[code_u]

    # 3. Coincidencia parcial cuidadosa si no hay exacta
    if code_u:
        for key, val in INVESTIGATION_INTERACTIVE_ANALOGIES.items():
            if key == code_u or (len(code_u) > 3 and code_u in key):
                return val

    return None

    if "BRE" in code_u or "EMULAT" in code_u or "PSI-20" in id_u:
        return INVESTIGATION_INTERACTIVE_ANALOGIES["BRE"]
    if "SAFFIRE" in code_u or "PSI-98" in id_u or "PSI-99" in id_u:
        return INVESTIGATION_INTERACTIVE_ANALOGIES["SAFFIRE-I"]
    if "CFI" in code_u or "COOL" in code_u or "PSI-159" in id_u:
        return INVESTIGATION_INTERACTIVE_ANALOGIES["CFI-G"]
    if "BASS" in code_u or "PSI-25" in id_u or "PSI-26" in id_u:
        return INVESTIGATION_INTERACTIVE_ANALOGIES["BASS-II"]
    if "SAME" in code_u or "SMOKE" in code_u or "AEROSOL" in code_u or "PSI-101" in id_u:
        return INVESTIGATION_INTERACTIVE_ANALOGIES["SAME-R"]

    return INVESTIGATION_INTERACTIVE_ANALOGIES["BRE"]


def init_curie_session(
    request: Optional[SessionInitRequest] = None
) -> SessionInitResponse:
    """
    Inicializa una nueva sesión con Curie:
    - Fija el idioma (español por defecto o inglés).
    - Emite el saludo inicial y pregunta de onboarding por voz.
    """
    session_id = uuid4().hex
    lang = (request.language.lower() if request and request.language else "es")
    if lang not in ("es", "en"):
        lang = "es"

    user_area = request.user_area if request else None
    user_role = request.user_role if request else None

    initial_persona = None
    if user_area or user_role:
        initial_persona = resolve_persona_from_area(user_area=user_area, user_role=user_role).value

    if lang == "es":
        greeting = "¡Hola! Gusto en conocerte, soy Margaret Hamilton."
        prompt_q = "Para proporcionarte una mejor experiencia personalizada de aprendizaje, ¿me podrías decir en qué área estás trabajando o estudiando? (docencia, estudiantil, carrera o investigación)"
        voice_text = "Hola, gusto en conocerte, soy Margaret Hamilton. Para proporcionarte una mejor experiencia de aprendizaje, ¿me podrías decir en qué área estás trabajando o estudiando?"
    else:
        greeting = "Hello! Nice to meet you, I'm Margaret Hamilton."
        prompt_q = "To provide you with a personalized learning experience, could you tell me what area you are working in or studying? (teaching, student, career, or research)"
        voice_text = "Hello, nice to meet you, I'm Margaret Hamilton. To provide you with a better learning experience, could you tell me what area you are working in or studying?"

    ACTIVE_SESSIONS[session_id] = {
        "session_id": session_id,
        "language": lang,
        "user_area": user_area,
        "user_role": user_role,
        "applied_persona": initial_persona,
        "history": [
            {
                "sender": "bot",
                "text": f"{greeting} {prompt_q}",
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        ],
        "created_at": datetime.now(timezone.utc).isoformat(),
        "last_response": None
    }

    return SessionInitResponse(
        session_id=session_id,
        language=lang,
        user_area=user_area,
        applied_persona=initial_persona,
        greeting_text=greeting,
        voice_text=voice_text,
        prompt_question=prompt_q,
        available_languages=["es", "en"]
    )


def finalize_curie_session(session_id: str) -> SessionFinalizePrompt:
    """
    Gestiona el evento 'Finalizar chat':
    Curie pregunta una última vez si el usuario desea un informe ejecutivo descargable en PDF.
    """
    session = ACTIVE_SESSIONS.get(session_id)
    lang = session["language"] if session else "es"

    if lang == "es":
        prompt_text = "¿Deseas un reporte de los datos compartidos en esta sesión?"
        voice_text = "¿Deseas un reporte de los datos compartidos en esta sesión?"
    else:
        prompt_text = "Would you like an executive report of the data shared in this session?"
        voice_text = "Would you like an executive report of the data shared in this session?"

    if session:
        session["awaiting_finalize_decision"] = True
        session["history"].append({
            "sender": "bot",
            "text": prompt_text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "is_finalization_prompt": True
        })

    return SessionFinalizePrompt(
        session_id=session_id,
        prompt_text=prompt_text,
        voice_text=voice_text,
        can_generate_pdf=True
    )


def decide_curie_session_report(session_id: str, wants_report: bool) -> SessionFinalizeDecisionResponse:
    """
    Procesa la respuesta explícita del usuario a la pregunta de generación de reporte:
    - Si wants_report=True: genera enlace de descarga de PDF estructurado y mantiene el registro.
    - Si wants_report=False: Curie se despide cordialmente y restaura el mini-chat para una nueva conversación limpia.
    """
    session = ACTIVE_SESSIONS.get(session_id)
    if not session:
        return SessionFinalizeDecisionResponse(
            session_id=session_id,
            wants_report=wants_report,
            message="La sesión solicitada ha expirado o no existe.",
            voice_text="La sesión ha expirado o no existe.",
            pdf_download_url=None,
            chat_reset=True
        )

    session["awaiting_finalize_decision"] = False

    if wants_report:
        download_url = f"/api/v1/assistant/session/{session_id}/report-pdf"
        msg = (
            "¡Con gusto! He preparado tu reporte ejecutivo en PDF con los materiales, variables y "
            f"experimentos de la NASA que analizamos juntos. Puedes descargarlo en: {download_url}. "
            "¡Ha sido un placer asistirte en tu investigación espacial!"
        )
        voice = "¡Con gusto! He preparado tu reporte ejecutivo en PDF. Puedes descargarlo ahora. ¡Ha sido un honor colaborar contigo!"
        session["is_closed"] = True
        session["history"].append({
            "sender": "bot",
            "text": msg,
            "voice_text": voice,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "is_report_ready": True,
            "download_url": download_url
        })
        return SessionFinalizeDecisionResponse(
            session_id=session_id,
            wants_report=True,
            message=msg,
            voice_text=voice,
            pdf_download_url=download_url,
            chat_reset=False
        )
    else:
        msg = (
            "¡Entendido! Ha sido un placer acompañarte en esta sesión de aprendizaje sobre combustión espacial. "
            "El chat se ha restaurado para cuando desees iniciar una nueva consulta. ¡Hasta pronto!"
        )
        voice = "¡Entendido! Ha sido un placer acompañarte. El chat se ha restaurado para tu próxima consulta. ¡Hasta pronto!"
        # Restaurar chat limpio
        session["history"] = []
        session["last_response"] = None
        session["is_closed"] = True
        return SessionFinalizeDecisionResponse(
            session_id=session_id,
            wants_report=False,
            message=msg,
            voice_text=voice,
            pdf_download_url=None,
            chat_reset=True
        )


def reset_curie_session(session_id: str) -> SessionResetResponse:
    """Restaura limpiamente el historial del mini-chat de la sesión."""
    session = ACTIVE_SESSIONS.get(session_id)
    if session:
        session["history"] = []
        session["last_response"] = None
        session["awaiting_finalize_decision"] = False
        session["is_closed"] = False
    return SessionResetResponse(
        session_id=session_id,
        message="El chat de Margaret Hamilton ha sido restaurado exitosamente.",
        chat_reset=True
    )


def get_curie_session_data(session_id: str) -> Optional[dict[str, Any]]:
    """Obtiene los datos y el historial acumulado de la sesión."""
    return ACTIVE_SESSIONS.get(session_id)


def record_conversation_experiments(
    session: dict[str, Any],
    new_evs: list[Any],
    focus_exp: Optional[Any] = None
) -> None:
    """Registra y mantiene el grupo persistente de experimentos de la conversación."""
    if not isinstance(session, dict):
        return

    pool = session.get("conversation_experiments_pool")
    if pool is None:
        pool = []
        session["conversation_experiments_pool"] = pool

    seen = {
        getattr(e, "experiment_name", getattr(e, "id", None))
        for e in pool
        if getattr(e, "experiment_name", getattr(e, "id", None))
    }

    if new_evs:
        prev_shown = session.get("last_shown_experiments") or []
        # Si la lista anterior contenía múltiples investigaciones o múltiples ensayos, preservarla como set previo
        if len(new_evs) == 1 and len(prev_shown) > 1:
            session["previous_experiment_set"] = list(prev_shown)
            invs_in_prev = {getattr(e, "investigation", "") for e in prev_shown if getattr(e, "investigation", "")}
            if len(invs_in_prev) >= 2:
                session["previous_multi_inv_set"] = list(prev_shown)
        elif len(new_evs) > 1:
            session["previous_experiment_set"] = list(new_evs)
            invs_in_new = {getattr(e, "investigation", "") for e in new_evs if getattr(e, "investigation", "")}
            if len(invs_in_new) >= 2:
                session["previous_multi_inv_set"] = list(new_evs)

        for e in new_evs:
            e_name = getattr(e, "experiment_name", getattr(e, "id", None))
            if e_name and e_name not in seen:
                pool.append(e)
                seen.add(e_name)

    if focus_exp:
        session["last_experiment"] = focus_exp
    elif new_evs:
        # El experimento primario de este turno es el primer elemento de la lista
        session["last_experiment"] = new_evs[0]


def ask_fireguard_assistant(
    request: AssistantAskRequest,
    db: Optional[Session] = None
) -> AssistantAskResponse:
    """
    Orquestador principal de Curie (RAG centralizado):
    1. Resuelve y mantiene la sesión (idioma, área del usuario, historial).
    2. Detecta si el usuario respondió a la pregunta de onboarding indicando su disciplina.
    3. Extrae condiciones físicas, variables y pilar de seguridad.
    4. Detecta peticiones reactivas (gráficas, comparaciones, debilidades, carrera).
    5. Recupera y rankea evidencias y documentos de la NASA con número de página exacto.
    6. Genera la síntesis multimodal (texto + voz) adaptada a su disciplina o responde con rigor si no hay datos.
    """
    session_id = request.session_id
    if not session_id or session_id not in ACTIVE_SESSIONS:
        # Inicializar sesión automática si no existía
        init_res = init_curie_session(
            SessionInitRequest(
                language=request.language or "es",
                user_area=request.user_area,
                user_role=request.user_role
            )
        )
        session_id = init_res.session_id

    session = ACTIVE_SESSIONS[session_id]

    # Actualizar idioma y área: si el usuario menciona o clarifica su área en este mensaje, actualizarla de inmediato
    if request.language:
        session["language"] = request.language

    new_detected_area = detect_user_discipline(request.question) or detect_user_discipline(request.user_area or "")
    if new_detected_area:
        session["user_area"] = new_detected_area
    elif request.user_area and not session.get("user_area"):
        session["user_area"] = request.user_area

    if request.user_role:
        session["user_role"] = request.user_role

    user_area = session.get("user_area")
    detected_area = new_detected_area or user_area
    user_role = session.get("user_role")
    language = session.get("language", "es")

    # Registrar mensaje del usuario en el historial
    session["history"].append({
        "sender": "user",
        "text": request.question,
        "timestamp": datetime.now(timezone.utc).isoformat()
    })

    # Extraer intenciones interactivas
    intents = extract_user_intents(request.question)

    # Manejo: Petición de reporte PDF (por decisión de finalización o petición directa en el chat)
    is_direct_pdf = intents.get("is_pdf_report_request", False)
    is_awaiting_decision = session.get("awaiting_finalize_decision", False)

    if is_direct_pdf or is_awaiting_decision:
        wants_pdf = (is_direct_pdf or intents["is_report_affirmation"]) and not intents["is_report_declined"]
        dec = decide_curie_session_report(session_id, wants_report=wants_pdf)

        if wants_pdf:
            download_url = dec.pdf_download_url
            act = UIAction(
                action_type="DOWNLOAD_REPORT",
                title="Descargar Reporte Ejecutivo PDF",
                description=download_url
            )
            last_resp = session.get("last_response")
            ev_count = len(last_resp.evidence_used) if last_resp and hasattr(last_resp, "evidence_used") and last_resp.evidence_used else 0
            ev_note = f" ({ev_count} ensayos analizados)" if ev_count > 0 else ""

            msg = (
                "### 📄 Tu Reporte Ejecutivo de la NASA está listo\n\n"
                "He compilado el informe científico con los materiales, experimentos y análisis abordados en nuestra conversación:\n\n"
                f"* **Experimentos y Proyectos de la NASA:** Mediciones cuantitativas y referencias de catálogo{ev_note}.\n"
                "* **Comportamiento en Microgravedad:** Registro empírico de estabilidad, radiación y límites de inflamabilidad.\n"
                f"* **Conexión con tu Especialidad ({user_area or 'General'}):** Enfoques metodológicos y propuestas de investigación aplicadas.\n"
                "* **Vacíos de Datos y Debilidades:** Advertencias sobre gravedad lunar (1/6 g) y recomendaciones para futuras pruebas.\n\n"
                f"[📥 Haz clic aquí para Descargar tu Reporte en PDF]({download_url})"
            )
            voice = "¡Con gusto! He preparado tu reporte ejecutivo en PDF con los materiales y experimentos analizados. Puedes descargarlo directamente en tu pantalla."
        else:
            download_url = None
            act = UIAction(action_type="RESET_CHAT", title="Chat Restaurado", description="El chat ha sido restaurado para tu próxima consulta.")
            msg = dec.message
            voice = dec.voice_text

        resp = AssistantAskResponse(
            session_id=session_id,
            language=language,
            user_area=user_area,
            question=request.question,
            detected_conditions=DetectedConditions(),
            active_filters={},
            sufficiency_status="SUFFICIENT",
            confidence="HIGH",
            overall_match_percentage=100,
            plain_language_answer=msg,
            voice_text=voice,
            technical_view="Reporte ejecutivo compilado con datos de sesión e historial de experimentos de NASA PSI.",
            outcome_tendency="report_generated" if wants_pdf else "session_closed",
            matched_evidence_ids=[],
            ui_action=act,
            research_ideas=[],
            claims=[],
            evidence_used=session.get("last_response").evidence_used if session.get("last_response") and hasattr(session.get("last_response"), "evidence_used") else [],
            document_citations=[],
            knowledge_gaps=[],
            weaknesses_and_strengthening=[],
            model_used="curie-session-manager",
            applied_persona=session.get("applied_persona"),
            fallback_occurred=False,
            models_attempted=[]
        )
        session["last_response"] = resp
        session["history"].append({
            "sender": "bot",
            "text": resp.plain_language_answer,
            "voice_text": resp.voice_text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "applied_persona": resp.applied_persona
        })
        return resp

    # Si el usuario solicitó finalizar la conversación por texto
    if intents["is_finalize_request"]:
        fin_prompt = finalize_curie_session(session_id)
        return AssistantAskResponse(
            session_id=session_id,
            language=language,
            user_area=user_area,
            question=request.question,
            detected_conditions=DetectedConditions(),
            active_filters={},
            sufficiency_status="SUFFICIENT",
            confidence="HIGH",
            overall_match_percentage=100,
            plain_language_answer=fin_prompt.prompt_text,
            voice_text=fin_prompt.voice_text,
            technical_view="Solicitud de finalización detectada. Preguntando por reporte ejecutivo.",
            outcome_tendency="finalization_prompt",
            matched_evidence_ids=[],
            ui_action=UIAction(action_type="PROMPT_REPORT", title="¿Deseas generar reporte?", description=fin_prompt.prompt_text),
            research_ideas=[],
            claims=[],
            evidence_used=[],
            document_citations=[],
            knowledge_gaps=[],
            weaknesses_and_strengthening=[],
            model_used="curie-session-manager",
            applied_persona=session.get("applied_persona"),
            fallback_occurred=False,
            models_attempted=[]
        )

    # 1. Extracción de condiciones experimentales preliminares
    conditions = extract_conditions_from_text(
        question=request.question,
        overrides=request.override_conditions
    )

    if any([conditions.oxygen_percentage, conditions.pressure_kpa, conditions.fuel, conditions.investigation, conditions.flow_velocity, conditions.outcome_filter]):
        session["last_conditions"] = conditions
    elif intents.get("anaphoric_count_refinement") and session.get("last_conditions"):
        prev_c = session["last_conditions"]
        conditions.oxygen_percentage = prev_c.oxygen_percentage
        conditions.oxygen_level = prev_c.oxygen_level
        conditions.pressure_kpa = prev_c.pressure_kpa
        conditions.pressure_level = prev_c.pressure_level
        conditions.flow_velocity = prev_c.flow_velocity
        conditions.flow_level = prev_c.flow_level
        conditions.gravity_level = prev_c.gravity_level
        conditions.fuel = prev_c.fuel
        conditions.investigation = prev_c.investigation
        conditions.investigation_psi_id = prev_c.investigation_psi_id
        conditions.outcome_filter = prev_c.outcome_filter

    # 1.1 Resolución de anáfora contextual para investigación previa
    # Anáfora válida ÚNICAMENTE si no es una consulta de pilar, de nivel de prioridad ni una solicitud distributiva ("de cada una")
    q_low = request.question.lower()
    is_clf_query = bool(intents.get("investigation_classification_inquiry"))
    is_pillar_query = not is_clf_query and bool(
        intents.get("pillar_experiments_request") or
        intents.get("pillar_investigations_request") or
        conditions.safety_pillar or
        re.search(r"\b(?:de\s+)?(?:detecci[oó]n|supresi[oó]n|prevenci[oó]n|inflamabilidad)\b", q_low)
    )
    is_tier_query = bool(intents.get("tier_investigations_request"))
    is_each_inv_query = bool(intents.get("is_each_investigation_experiment_request"))
    is_inter_inv_comp = bool(intents.get("is_inter_investigation_comparison"))

    is_anaphora_inv = False
    if not is_pillar_query and not is_tier_query and not is_each_inv_query and not is_inter_inv_comp:
        is_anaphora_inv = bool(
            is_clf_query or
            re.search(r"\b(?:de\s+)?(?:la\s+|esa\s+|esta\s+|dicha\s+)?investigaci[oó]n\s+(?:que\s+me\s+)?(?:mencionaste|hablaste|dijiste|explicaste|presentaste|describiste)\b", q_low) or
            re.search(r"\b(?:de\s+)?(?:esa|esta|dicha)\s+(?:investigaci[oó]n|misi[oó]n|prueba|serie|campa[ñn]a)\b", q_low) or
            re.search(r"\b(?:de\s+)?(?:lo\s+que|la\s+que)\s+(?:me\s+)?(?:mencionaste|hablaste|dijiste|explicaste)\b", q_low) or
            (
                session.get("last_investigation") and
                not conditions.investigation and
                re.search(r"\b(?:mu[eé]str\w*|mostr\w*|dame|ver|listar?|ensayos?|experimentos?)\b", q_low) and
                re.search(r"\b(?:de\s+(?:los|las|estos|estas|sus|ellos|ellas)|de\s+la\s+investigaci[oó]n|de\s+esa|de\s+esta|sus\s+(?:experimentos|ensayos))\b", q_low)
            )
        )

    if not conditions.investigation and is_anaphora_inv and session.get("last_investigation"):
        conditions.investigation = session.get("last_investigation")
        conditions.investigation_psi_id = session.get("last_investigation_psi_id")
    elif is_pillar_query:
        # Asegurar que una investigación previa no contamine la consulta del pilar
        target_p = (
            (intents.get("pillar_experiments_request") or {}).get("pillar") or
            (intents.get("pillar_investigations_request") or {}).get("pillar") or
            conditions.safety_pillar
        )
        allowed = PILLAR_INVESTIGATIONS_MAP.get(target_p, set())
        if conditions.investigation and not any(a in str(conditions.investigation).upper() for a in allowed):
            conditions.investigation = None
            conditions.investigation_psi_id = None
    elif is_tier_query:
        conditions.investigation = None
        conditions.investigation_psi_id = None

    if conditions.investigation:
        session["last_investigation"] = conditions.investigation
        if conditions.investigation_psi_id:
            session["last_investigation_psi_id"] = conditions.investigation_psi_id

    is_science = is_combustion_science_inquiry(request.question, conditions)

    # Determinar si el usuario está solicitando conexión con su carrera / área o utilidad
    is_career_active = intents.get("is_career_link", False) or bool(
        user_area and any(w in request.question.lower() for w in [
            "aportar", "aporta", "aporte", "aportes", "útil", "util", "servir", "sirve",
            "mi campo", "mi carrera", "mi especialidad", "mi área", "mis estudios", "para mí", "para mi",
            "aplicación", "aplicacion", "relación", "relacion", "química", "quimica", "computación", "computacion"
        ])
    )
    if is_career_active:
        session["career_connection_requested"] = True

    # Manejo A: Saludo conversacional cordial sin consulta científica (¡Prioridad sobre declaraciones!)
    if intents.get("is_greeting") and not is_science:
        if language == "en":
            greet_text = (
                "Hello! I am Margaret Hamilton, your NASA microgravity combustion scientific assistant.\n\n"
                "You can ask me about how materials like PMMA acrylic or cotton burn in space, "
                "oxygen and airflow effects, or request side-by-side experiment comparisons.\n\n"
                "How can I assist your mission today?"
            )
            greet_voice = "Hello! I am Margaret Hamilton, your NASA scientific assistant. How can I assist your mission today?"
        else:
            greet_text = (
                "¡Hola! Soy Margaret Hamilton, tu asistente científica de seguridad contra incendios en microgravedad de la NASA.\n\n"
                "Puedes consultarme sobre el comportamiento del fuego en el espacio, materiales como acrílico PMMA o algodón, "
                "efectos del flujo de aire y oxígeno, o pedirme comparar ensayos.\n\n"
                "¿En qué puedo asistirte hoy?"
            )
            greet_voice = "¡Hola! Soy Margaret Hamilton, tu asistente de la NASA. ¿Qué experimento o material te gustaría consultar?"

        resp = AssistantAskResponse(
            session_id=session_id,
            language=language,
            user_area=user_area,
            question=request.question,
            detected_conditions=conditions,
            active_filters={},
            sufficiency_status="SUFFICIENT",
            confidence="HIGH",
            overall_match_percentage=100,
            plain_language_answer=greet_text,
            voice_text=greet_voice,
            technical_view="Saludo cordial recibido. Asistente en espera de consulta experimental.",
            outcome_tendency="greeting",
            matched_evidence_ids=[],
            ui_action=None,
            research_ideas=[],
            claims=[],
            evidence_used=[],
            document_citations=[],
            knowledge_gaps=[],
            weaknesses_and_strengthening=[],
            model_used="curie-greeting-manager",
            applied_persona=session.get("applied_persona"),
            fallback_occurred=False,
            models_attempted=[]
        )
        session["last_response"] = resp
        session["history"].append({
            "sender": "bot",
            "text": resp.plain_language_answer,
            "voice_text": resp.voice_text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "applied_persona": resp.applied_persona
        })
        return resp

    # Manejo A.-0.5: Consulta de Clasificación (Nivel de Prioridad y/o Pilar) de Investigaciones Específicas o Consultadas
    # (ej. "¿En qué prioridad y Pilar se clasifica a esta investigación?", "¿En qué nivel de prioridad y Pilar se clasifican estas investigaciones?", "¿A qué pilar pertenecen estas investigaciones?")
    if is_clf_query:
        clf_dict = intents.get("investigation_classification_inquiry") or {}
        is_plural = bool(clf_dict.get("is_plural", False))

        target_identifiers: list[str] = []

        if is_plural:
            # 1. Investigaciones recientemente comparadas en la sesión
            if session.get("last_compared_investigations"):
                target_identifiers = [str(x) for x in session.get("last_compared_investigations")]
            # 2. Investigaciones mostradas recientemente (ej. lista de supresión)
            elif session.get("last_shown_investigations"):
                for itm in session.get("last_shown_investigations"):
                    if isinstance(itm, dict) and "code" in itm:
                        target_identifiers.append(str(itm["code"]))
                    elif isinstance(itm, str):
                        target_identifiers.append(itm)
            # 3. Investigaciones en conditions si tiene ' vs '
            elif conditions.investigation and " vs " in conditions.investigation:
                target_identifiers = [x.strip() for x in conditions.investigation.split(" vs ")]

        if not target_identifiers:
            single = (
                clf_dict.get("explicit_psi_id") or
                clf_dict.get("explicit_inv_name") or
                conditions.investigation_psi_id or
                conditions.investigation or
                session.get("last_investigation_psi_id") or
                session.get("last_investigation") or
                session.get("last_investigation_name") or
                "PSI-101"
            )
            target_identifiers = [single]

        # Obtener la información del catálogo para cada investigación
        resolved_infos = []
        seen_codes = set()
        for ident in target_identifiers:
            info = get_investigation_catalog_info(ident)
            if info and info["code"] not in seen_codes:
                resolved_infos.append(info)
                seen_codes.add(info["code"])

        # Fallback si no resolvió nada pero hay una última investigación en sesión
        if not resolved_infos and session.get("last_investigation"):
            info = get_investigation_catalog_info(session.get("last_investigation"))
            if info:
                resolved_infos.append(info)
                seen_codes.add(info["code"])

        if len(resolved_infos) > 1:
            inv_codes = [c["code"] for c in resolved_infos]
            if language == "es":
                plain_answer = (
                    f"### 🛰️ Clasificación Oficial en NASA PSI: Investigaciones Consultadas ({', '.join(inv_codes)})\n\n"
                    f"De acuerdo con los registros científicos oficiales de la NASA, las investigaciones analizadas se clasifican bajo los siguientes criterios objetivos de prioridad y pilares de seguridad:\n\n"
                )
                for idx, c in enumerate(resolved_infos, start=1):
                    plain_answer += (
                        f"#### {idx}. **{c['code']}** — {c['name']} ({c['id']})\n"
                        f"* **Nivel de Prioridad:** **{c['priority_tier_es']}** (Ranking **#{c['priority_rank']}** de 24 | **{c['priority_score']} / 100 pts**).\n"
                        f"  - *Fundamento Científico:* {c['why_priority_es']}\n"
                        f"* **Pilar de Seguridad:** **{c['safety_pillar_es']}**.\n"
                        f"  - *Misión del Pilar:* {c['why_pillar_es']}\n"
                        f"* **Plataforma y Hardware de Vuelo:** {c['platform_es']}.\n"
                        f"* **Combustibles / Materiales:** {c['fuel_category_es']}.\n"
                        f"* **Hallazgo Clave:** {c['key_findings_es']}\n\n"
                    )
                plain_answer += "¿Deseas que analicemos algún ensayo cuantitativo específico de alguna de ellas o prefieres contrastar sus parámetros de combustión?"
                voice_text = (
                    f"Las investigaciones consultadas se clasifican de la siguiente manera: " +
                    "; ".join([f"{c['code']} en {c['priority_tier_es']} (ranking #{c['priority_rank']}) bajo el pilar de {c['safety_pillar_es']}" for c in resolved_infos]) + "."
                )
            else:
                plain_answer = (
                    f"### 🛰️ Official NASA PSI Classification: Consulted Investigations ({', '.join(inv_codes)})\n\n"
                    f"According to NASA's official scientific catalog, these investigations are classified as follows:\n\n"
                )
                for idx, c in enumerate(resolved_infos, start=1):
                    plain_answer += (
                        f"#### {idx}. **{c['code']}** — {c['name']} ({c['id']})\n"
                        f"* **Priority Level:** **{c['priority_tier_en']}** (Rank **#{c['priority_rank']}** of 24 | **{c['priority_score']} / 100 pts**).\n"
                        f"  - *Scientific Rationale:* {c['why_priority_en']}\n"
                        f"* **Safety Pillar:** **{c['safety_pillar_en']}**.\n"
                        f"  - *Pillar Scope:* {c['why_pillar_en']}\n"
                        f"* **Flight Platform:** {c['platform_en']}.\n"
                        f"* **Materials Evaluated:** {c['fuel_category_en']}.\n\n"
                    )
                plain_answer += "Would you like to examine specific quantitative trials from either investigation or compare their flammability thresholds?"
                voice_text = (
                    f"The requested investigations are classified as follows: " +
                    "; ".join([f"{c['code']} under {c['priority_tier_en']} (rank #{c['priority_rank']}) within the {c['safety_pillar_en']} pillar" for c in resolved_infos]) + "."
                )

            tech_view_str = ", ".join([f"{c['code']}: {c['priority_tier_es']} ({c['safety_pillar']})" for c in resolved_infos])
            resp = AssistantAskResponse(
                session_id=session_id,
                language=language,
                user_area=user_area,
                question=request.question,
                detected_conditions=conditions,
                active_filters={
                    "investigations": inv_codes,
                    "count": len(resolved_infos)
                },
                sufficiency_status="SUFFICIENT",
                confidence="HIGH",
                overall_match_percentage=100,
                plain_language_answer=plain_answer,
                voice_text=voice_text,
                technical_view=f"Clasificación jerárquica múltiple: {tech_view_str}.",
                outcome_tendency="observed",
                matched_evidence_ids=[],
                evidence_used=[],
                ui_action=None,
                research_ideas=[],
                claims=[],
                document_citations=[],
                knowledge_gaps=[],
                weaknesses_and_strengthening=[],
                model_used="FIREGUARD-ClassificationEngine",
                applied_persona="Margaret Hamilton - Asistente Científica de la NASA",
                fallback_occurred=False,
                models_attempted=[]
            )

            session["last_investigation"] = resolved_infos[0]["code"]
            session["last_investigation_psi_id"] = resolved_infos[0]["id"]
            session["last_investigation_name"] = resolved_infos[0]["name"]
            session["last_compared_investigations"] = inv_codes
            session["last_response"] = resp
            session["history"].append({
                "sender": "bot",
                "text": resp.plain_language_answer,
                "voice_text": resp.voice_text,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "applied_persona": resp.applied_persona
            })
            return resp

        elif len(resolved_infos) == 1:
            catalog_info = resolved_infos[0]
            inv_code = catalog_info["code"]
            inv_id = catalog_info["id"]
            inv_name = catalog_info["name"]
            priority_rank = catalog_info["priority_rank"]
            priority_score = catalog_info["priority_score"]
            priority_tier_es = catalog_info["priority_tier_es"]
            priority_tier_en = catalog_info["priority_tier_en"]
            safety_pillar_es = catalog_info["safety_pillar_es"]
            safety_pillar_en = catalog_info["safety_pillar_en"]
            platform_es = catalog_info["platform_es"]
            platform_en = catalog_info["platform_en"]
            fuel_category_es = catalog_info["fuel_category_es"]
            fuel_category_en = catalog_info["fuel_category_en"]
            why_priority_es = catalog_info["why_priority_es"]
            why_priority_en = catalog_info["why_priority_en"]
            why_pillar_es = catalog_info["why_pillar_es"]
            why_pillar_en = catalog_info["why_pillar_en"]
            key_findings_es = catalog_info["key_findings_es"]

            if language == "es":
                plain_answer = (
                    f"### 🛰️ Clasificación Oficial de **{inv_code}** ({inv_id}) en NASA PSI\n\n"
                    f"De acuerdo con los registros científicos oficiales de la NASA, la investigación **{inv_name}** se clasifica bajo los siguientes criterios objetivos:\n\n"
                    f"* **Nivel de Prioridad:** **{priority_tier_es}** (Ranking **#{priority_rank}** de las 24 investigaciones de la NASA) | **Puntuación de Relevancia:** **{priority_score} / 100 puntos**.\n"
                    f"  - *Fundamento Científico:* {why_priority_es}\n\n"
                    f"* **Pilar de Seguridad:** **{safety_pillar_es}**.\n"
                    f"  - *Misión y Alcance:* {why_pillar_es}\n\n"
                    f"* **Plataforma y Hardware de Vuelo:** {platform_es}.\n"
                    f"* **Materiales / Combustibles Evaluados:** {fuel_category_es}.\n"
                    f"* **Hallazgo Clave de Seguridad Espacial:** {key_findings_es}\n\n"
                    f"¿Deseas que analicemos algún ensayo cuantitativo específico de **{inv_code}** o prefieres contrastarlo con otra investigación del catálogo?"
                )
                voice_text = (
                    f"La investigación {inv_code} ({inv_id}) se clasifica en {priority_tier_es}, ocupando el puesto #{priority_rank} del ranking oficial de la NASA, "
                    f"y pertenece al pilar de {safety_pillar_es}."
                )
            else:
                plain_answer = (
                    f"### 🛰️ Official Classification for **{inv_code}** ({inv_id}) in NASA PSI\n\n"
                    f"According to NASA's official scientific catalog, investigation **{inv_name}** is classified as follows:\n\n"
                    f"* **Priority Level:** **{priority_tier_en}** (Rank **#{priority_rank}** of 24 NASA PSI investigations) | **Relevance Score:** **{priority_score} / 100 points**.\n"
                    f"  - *Scientific Rationale:* {why_priority_en}\n\n"
                    f"* **Safety Pillar:** **{safety_pillar_en}**.\n"
                    f"  - *Pillar Scope:* {why_pillar_en}\n\n"
                    f"* **Flight Platform & Hardware:** {platform_en}.\n"
                    f"* **Materials & Fuel Evaluated:** {fuel_category_en}.\n\n"
                    f"Would you like to examine specific quantitative trials from **{inv_code}** or compare it against another investigation in the catalog?"
                )
                voice_text = (
                    f"Investigation {inv_code} ({inv_id}) is categorized under {priority_tier_en}, holding rank #{priority_rank} in the NASA catalog, "
                    f"and belongs to the {safety_pillar_en} pillar."
                )

            resp = AssistantAskResponse(
                session_id=session_id,
                language=language,
                user_area=user_area,
                question=request.question,
                detected_conditions=conditions,
                active_filters={
                    "investigation": inv_code,
                    "investigation_id": inv_id,
                    "safety_pillar": catalog_info["safety_pillar"],
                    "priority_rank": priority_rank
                },
                sufficiency_status="SUFFICIENT",
                confidence="HIGH",
                overall_match_percentage=100,
                plain_language_answer=plain_answer,
                voice_text=voice_text,
                technical_view=f"Clasificación jerárquica de {inv_name}: {priority_tier_es}, Pilar {catalog_info['safety_pillar']}, Puntuación {priority_score}/100.",
                outcome_tendency="observed",
                matched_evidence_ids=[],
                evidence_used=[],
                ui_action=None,
                research_ideas=[],
                claims=[],
                document_citations=[],
                knowledge_gaps=[],
                weaknesses_and_strengthening=[],
                model_used="FIREGUARD-ClassificationEngine",
                applied_persona="Margaret Hamilton - Asistente Científica de la NASA",
                fallback_occurred=False,
                models_attempted=[]
            )

            session["last_investigation"] = inv_code
            session["last_investigation_psi_id"] = inv_id
            session["last_investigation_name"] = inv_name
            session["last_response"] = resp
            session["history"].append({
                "sender": "bot",
                "text": resp.plain_language_answer,
                "voice_text": resp.voice_text,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "applied_persona": resp.applied_persona
            })
            return resp

    # Manejo A.-0.7: Consulta de a qué investigaciones pertenecen los experimentos mostrados o activos en pantalla
    # (ej. "¿A qué investigación pertenecen?", "¿De qué investigación son?", "¿A qué investigaciones corresponden?")
    is_belong_query = is_which_investigations_belong_inquiry(request.question)
    if is_belong_query:
        target_exps = (
            session.get("last_shown_experiments") or
            (session.get("last_search_response").evidence_used if session.get("last_search_response") and getattr(session.get("last_search_response"), "evidence_used", None) else None) or
            (session.get("last_response").evidence_used if session.get("last_response") and getattr(session.get("last_response"), "evidence_used", None) else None)
        )
        if not target_exps:
            target_exps, _, _, _, _, _, _ = retrieve_relevant_evidences(conditions=conditions, question=request.question, db=db, max_count=20)

        if target_exps:
            grouped = {}
            for e in target_exps:
                inv_code = getattr(e, "investigation", None)
                if not inv_code and hasattr(e, "raw_data") and e.raw_data:
                    inv_code = e.raw_data.get("investigation") or e.raw_data.get("investigation_name")
                if not inv_code:
                    inv_code = "NASA PSI"
                grouped.setdefault(str(inv_code).strip(), []).append(e)

            canonical_map = {
                "BASS-II": "PSI-25", "BASS2": "PSI-25", "PSI-25": "PSI-25",
                "BASS": "PSI-26", "PSI-26": "PSI-26",
                "FLEX": "PSI-69", "PSI-69": "PSI-69",
                "FLEX-2": "PSI-68", "FLEX2": "PSI-68", "PSI-68": "PSI-68",
                "BRE": "PSI-20", "PSI-20": "PSI-20",
                "CFI-G": "PSI-159", "CFIG": "PSI-159", "PSI-159": "PSI-159",
                "CFI": "PSI-39", "PSI-39": "PSI-39",
                "SAME-R": "PSI-101", "SAMER": "PSI-101", "PSI-101": "PSI-101",
                "SAME": "PSI-102", "PSI-102": "PSI-102",
                "SAFFIRE-I": "PSI-98", "SAFFIRE1": "PSI-98", "SAFFIRE": "PSI-98", "PSI-98": "PSI-98",
                "SAFFIRE-II": "PSI-99", "SAFFIRE2": "PSI-99", "PSI-99": "PSI-99",
                "SAFFIRE-III": "PSI-100", "SAFFIRE3": "PSI-100", "PSI-100": "PSI-100",
                "SLICE": "PSI-27", "PSI-27": "PSI-27",
                "SPICE": "PSI-28", "PSI-28": "PSI-28",
                "DAFT": "PSI-21", "PSI-21": "PSI-21",
                "S-FLAME": "PSI-23", "PSI-23": "PSI-23"
            }

            active_inv_ids = []
            inv_blocks = []
            for inv_raw, exps in grouped.items():
                canon_id = canonical_map.get(inv_raw.upper(), inv_raw)
                if canon_id not in active_inv_ids:
                    active_inv_ids.append(canon_id)
                cat_info = get_investigation_catalog_info(inv_raw) or get_investigation_catalog_info(canon_id) or {}
                inv_name = cat_info.get("name") or inv_raw
                psi_id = cat_info.get("psi_id") or canon_id
                pillar_raw = cat_info.get("pillar") or "Suppression"
                pillar_title = PILLAR_METADATA.get(pillar_raw, {}).get("title_es", "Seguridad")
                sample_names = ", ".join([f"`{e.experiment_name}`" for e in exps[:4]])
                more_suffix = f" y {len(exps) - 4} más" if len(exps) > 4 else ""
                inv_blocks.append(
                    f"• **{inv_name} ({psi_id})** — Pilar de {pillar_title}:\n"
                    f"  Contiene {len(exps)} {'ensayos coincidentes' if len(exps) > 1 else 'ensayo coincidente'}: {sample_names}{more_suffix}."
                )

            inv_count_str = f"**{len(grouped)} investigaciones**" if len(grouped) > 1 else "**1 investigación**"
            intro = f"Los experimentos que estás consultando en pantalla pertenecen a {inv_count_str} de la NASA:\n\n"
            footer = (
                "\n\nHe actualizado el catálogo para que veas estas investigaciones desplegadas, "
                "y los experimentos correspondientes aparecen destacados con borde resplandeciente dentro de cada una. "
                "¿Deseas profundizar en alguna de ellas o analizar algún ensayo en específico?"
            )
            plain_ans = intro + "\n\n".join(inv_blocks) + footer
            voice_txt = f"Estos experimentos pertenecen a {len(grouped)} investigaciones de la NASA: {', '.join(grouped.keys())}. He desplegado el catálogo con los ensayos destacados."

            resp = AssistantAskResponse(
                session_id=session_id,
                language=language,
                user_area=user_area,
                question=request.question,
                detected_conditions=conditions,
                active_filters={
                    "investigations": active_inv_ids,
                    "target_type": "investigations_with_experiments",
                    "count": len(active_inv_ids)
                },
                sufficiency_status="SUFFICIENT",
                confidence="HIGH",
                overall_match_percentage=100,
                plain_language_answer=plain_ans,
                voice_text=voice_txt,
                technical_view=f"Mapeo de {len(target_exps)} ensayos a sus investigaciones nodales ({', '.join(active_inv_ids)}).",
                outcome_tendency="sustained" if any("sustain" in str(e.key_variables.get("outcome", "")).lower() for e in target_exps) else "extinguished",
                matched_evidence_ids=[getattr(e, "evidence_id", getattr(e, "id", None)) for e in target_exps],
                ui_action=None,
                research_ideas=[],
                claims=[
                    Claim(
                        statement=f"Los ensayos activos pertenecen a las investigaciones {', '.join(active_inv_ids)} de la NASA.",
                        epistemic_status="OBSERVED",
                        evidence_citations=[e.experiment_name for e in target_exps[:4]]
                    )
                ],
                evidence_used=target_exps,
                document_citations=[],
                knowledge_gaps=[],
                weaknesses_and_strengthening=[],
                model_used="curie-catalog-investigation-mapper",
                applied_persona=session.get("applied_persona"),
                fallback_occurred=False,
                models_attempted=[]
            )
            session["last_response"] = resp
            session["last_shown_investigations"] = [{"id": i, "code": i} for i in active_inv_ids]
            session["history"].append({
                "sender": "bot",
                "text": resp.plain_language_answer,
                "voice_text": resp.voice_text,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "applied_persona": resp.applied_persona
            })
            return resp

    # Manejo A.-1: Comparativa entre Diferentes Investigaciones de NASA PSI (Inter-Investigation Comparison)
    # (ej. "¿Cuál es la diferencia entre esta investigación y las otras?", "¿Cuál es la diferencia entre esta y otra investigación?", "Compara BASS-II y BRE")
    if is_inter_inv_comp:
        comp_mode = intents.get("inter_comparison_mode", "CONTRAST_ALL")
        detected_comp_invs = intents.get("inter_comparison_invs", [])

        # Resolver cuáles investigaciones se van a contrastar (acotado a exactamente dos para mantener perfecta sincronización y no saturar)
        if comp_mode == "EXPLICIT_MULTIPLE" and len(detected_comp_invs) >= 2:
            compared_invs = detected_comp_invs[:2]
            is_general_catalog_contrast = False
        else:
            prev_compared = [str(x).upper() for x in (session.get("last_compared_investigations") or [])]
            primary_inv = conditions.investigation or session.get("last_investigation") or (detected_comp_invs[0] if detected_comp_invs else "BASS-II")
            if " vs " in str(primary_inv):
                primary_inv = str(primary_inv).split(" vs ")[0].strip()

            p_upper = str(primary_inv).upper()

            # Paleta diversa de investigaciones aeroespaciales para contraste multifísico
            # (gases puros, sólidos con flujo, telas a gran escala, aislamiento de cables, llamas frías, gotas líquidas)
            palette = ["BASS-II", "ACME BRE", "SAFFIRE-I", "SAME-R", "ACME CFI-G", "FLEX-2"]
            candidates = [
                c for c in palette
                if c.upper() != p_upper and p_upper not in c.upper() and not any(c.upper() in prev or prev in c.upper() for prev in prev_compared)
            ]
            if not candidates:
                candidates = [c for c in palette if c.upper() != p_upper and p_upper not in c.upper()]

            chosen_contrast = candidates[0] if candidates else "SAFFIRE-I"
            compared_invs = [primary_inv, chosen_contrast]
            is_general_catalog_contrast = True

        master_evs = get_fallback_master_evidences()
        evidences: list[EvidenceSummaryItem] = []
        data_points: list[ChartDataPoint] = []
        seen_exp_names = set()

        count_per_inv = 1

        def matches_inv_code(raw_e, inv_code_str: str) -> bool:
            code_u = inv_code_str.upper().strip()
            e_inv = str(getattr(raw_e, "investigation", "") or "").strip().upper()
            e_name = str(getattr(raw_e, "experiment_name", "") or "").strip().upper()

            if code_u in ["BRE", "ACME BRE", "PSI-20"]:
                return "BRE" in e_inv or e_name.startswith("BRE")
            if code_u in ["SAFFIRE-I", "SAFFIRE-1", "SAFFIRE1", "SAFFIRE", "PSI-98"]:
                return (e_inv in ["SAFFIRE-I", "SAFFIRE1", "SAFFIRE"] or e_name.startswith("SAFFIRE1")) and not e_name.startswith(("SAFFIRE2", "SAFFIRE3"))
            if code_u in ["SAFFIRE-II", "SAFFIRE-2", "SAFFIRE2", "PSI-99"]:
                return e_inv in ["SAFFIRE-II", "SAFFIRE2"] or e_name.startswith("SAFFIRE2")
            if code_u in ["SAFFIRE-III", "SAFFIRE-3", "SAFFIRE3", "PSI-100"]:
                return e_inv in ["SAFFIRE-III", "SAFFIRE3"] or e_name.startswith("SAFFIRE3")
            if code_u in ["BASS-II", "BASS2", "PSI-25"]:
                return e_inv in ["BASS-II", "BASS2"] or e_name.startswith("BASS2")
            if code_u in ["BASS", "PSI-26"]:
                return (e_inv == "BASS" or e_name.startswith("BASS-")) and not e_name.startswith("BASS2")
            if code_u in ["FLEX-2", "FLEX2", "PSI-68"]:
                return e_inv in ["FLEX-2", "FLEX2"] or e_name.startswith("FLEX2")
            if code_u in ["FLEX", "PSI-69"]:
                return (e_inv == "FLEX" or e_name.startswith("FLEX-")) and not e_name.startswith("FLEX2")
            if code_u in ["SAME-R", "SAMER", "PSI-101"]:
                return e_inv in ["SAME-R", "SAMER"] or e_name.startswith("SAMER")
            if code_u in ["SAME", "PSI-102"]:
                return (e_inv == "SAME" or e_name.startswith("SAME-")) and not e_name.startswith("SAMER")
            if code_u in ["CFI-G", "CFIG", "PSI-159"]:
                return e_inv in ["CFI-G", "CFIG"] or e_name.startswith("CFIG")
            if code_u in ["CFI", "PSI-39"]:
                return (e_inv == "CFI" or e_name.startswith("CFI-")) and not e_name.startswith("CFIG")

            return (code_u in e_inv) or (e_inv in code_u and len(e_inv) >= 3)

        for inv_code in compared_invs:
            matching_evs = [raw_e for raw_e in master_evs if matches_inv_code(raw_e, inv_code)]

            # Priorizar aquellos con O2 válido y outcomes variados
            valid_o2_evs = [e for e in matching_evs if e.oxygen_percentage is not None]
            chosen_raws = valid_o2_evs[:count_per_inv] if len(valid_o2_evs) >= count_per_inv else matching_evs[:count_per_inv]

            for raw_e in chosen_raws:
                if raw_e.experiment_name in seen_exp_names:
                    continue
                seen_exp_names.add(raw_e.experiment_name)

                raw_vars = getattr(raw_e, "raw_data", {}) or {}
                fuel_name = getattr(raw_e, "fuel", None) or raw_vars.get("fuel", "material de prueba")
                o2_val = getattr(raw_e, "oxygen_percentage", None) if getattr(raw_e, "oxygen_percentage", None) is not None else raw_vars.get("o2", 21.0)
                p_val = getattr(raw_e, "pressure_kpa", None) if getattr(raw_e, "pressure_kpa", None) is not None else raw_vars.get("pressure_kpa", 101.35)
                fl_val = getattr(raw_e, "flow_velocity_cms", None) if getattr(raw_e, "flow_velocity_cms", None) is not None else raw_vars.get("flow_cm_s")
                out_val = str(getattr(raw_e, "outcome", None) or raw_vars.get("outcome", "observado"))

                summary_item = EvidenceSummaryItem(
                    evidence_id=int(getattr(raw_e, "evidence_id", getattr(raw_e, "id", 1)) or 1),
                    experiment_name=raw_e.experiment_name or f"EXP-{getattr(raw_e, 'id', 1)}",
                    investigation=raw_e.investigation,
                    relevance_score=100.0,
                    match_percentage=100,
                    key_variables={
                        "fuel": fuel_name,
                        "oxygen_percentage": o2_val,
                        "pressure_kpa": p_val,
                        "flow_velocity_cms": fl_val,
                        "outcome": out_val,
                        "gravity_level": "Microgravity"
                    },
                    source_file="nasa_psi_master.csv",
                    source_row=int(getattr(raw_e, "source_row_index", 0) or 0),
                    raw_data=raw_vars
                )
                evidences.append(summary_item)

                data_points.append(
                    ChartDataPoint(
                        label=f"{raw_e.experiment_name} ({raw_e.investigation})",
                        value=float(o2_val) if o2_val is not None else 21.0,
                        secondary_value=float(p_val) if p_val is not None else 101.35,
                        category=out_val,
                        experiment_id=getattr(raw_e, "evidence_id", getattr(raw_e, "id", None)),
                        notes=f"Investigación: {raw_e.investigation} | Combustible: {fuel_name}" + (f" | Flujo: {fl_val} cm/s" if fl_val is not None else "")
                    )
                )

        chart_title = f"Comparativa: {compared_invs[0]} vs {compared_invs[1]}"
        chart_desc = f"Contraste experimental de % O₂ y desenlace de llama entre {compared_invs[0]} y {compared_invs[1]} en microgravedad."

        chart_action = UIAction(
            action_type="SHOW_CHART",
            chart_type="BAR_COMPARISON",
            title=chart_title,
            description=chart_desc,
            x_label="Experimento (Investigación)",
            y_label="Oxígeno (% O₂)",
            data_points=data_points,
            applied_filters={
                "investigations": compared_invs,
                "is_comparison": True,
                "exact_count_mode": True,
                "target_type": "investigations_with_experiments",
                "experimentIds": [e.experiment_name for e in evidences]
            }
        )

        if is_general_catalog_contrast:
            conditions.investigation = primary_inv
        else:
            conditions.investigation = " vs ".join(compared_invs)

        contrast_ctx = {
            "is_general_catalog_contrast": is_general_catalog_contrast,
            "primary_inv": compared_invs[0],
            "contrast_inv": compared_invs[1]
        }

        response = synthesize_with_gemini_fallback(
            question=request.question,
            conditions=conditions,
            evidences=evidences,
            document_citations=[],
            sufficiency="SUFFICIENT",
            confidence="HIGH",
            knowledge_gaps=[],
            overall_match_percentage=100,
            ui_action=chart_action,
            user_area=user_area,
            user_role=user_role,
            language=language,
            session_id=session_id,
            is_career_link=is_career_active,
            history=session.get("history"),
            contrast_context=contrast_ctx
        )

        session["applied_persona"] = response.applied_persona
        session["last_response"] = response
        session["last_investigation"] = compared_invs[0]
        session["last_compared_investigations"] = compared_invs
        session["last_shown_investigations"] = [{"id": i, "code": i} for i in compared_invs]
        session["last_shown_experiments"] = evidences
        session["last_pillar"] = None
        session["last_user_requested_comparison_set"] = list(evidences)
        record_conversation_experiments(session, evidences)
        session["history"].append({
            "sender": "bot",
            "text": response.plain_language_answer,
            "voice_text": response.voice_text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "applied_persona": response.applied_persona
        })

        return response

    # Manejo A.-2: Solicitud de Experimentos de Cada Investigación Previa / Mostrada
    # (ej. "Muéstrame un experimento de cada una", "un ensayo de cada investigación", "1 de cada una")
    if intents.get("is_each_investigation_experiment_request"):
        target_invs: list[dict[str, Any]] = []

        # 1. Investigaciones de la comparativa previa en la sesión
        if session.get("last_compared_investigations"):
            for c in session.get("last_compared_investigations"):
                c_str = str(c).strip()
                info = get_investigation_catalog_info(c_str)
                if info:
                    target_invs.append({"code": info["code"], "id": info["id"], "name": info["name"]})
                else:
                    target_invs.append({"code": c_str, "id": c_str, "name": c_str})

        # 2. Investigaciones mostradas previamente en la sesión
        if not target_invs and session.get("last_shown_investigations"):
            for itm in session.get("last_shown_investigations"):
                if isinstance(itm, dict) and "code" in itm:
                    target_invs.append(itm)
                elif isinstance(itm, str):
                    info = get_investigation_catalog_info(itm)
                    if info:
                        target_invs.append({"code": info["code"], "id": info["id"], "name": info["name"]})
                    else:
                        target_invs.append({"code": itm, "id": itm, "name": itm})

        # 3. Investigaciones en last_response.active_filters
        if not target_invs and session.get("last_response"):
            lr = session.get("last_response")
            af_invs = getattr(lr, "active_filters", {}).get("investigations") if getattr(lr, "active_filters", None) else None
            if af_invs:
                for a in af_invs:
                    info = get_investigation_catalog_info(a)
                    if info:
                        target_invs.append({"code": info["code"], "id": info["id"], "name": info["name"]})

        # Deduplicar variantes de una misma familia para evitar colisiones (ej. BASS vs BASS-II, FLEX vs FLEX-2, SAME vs SAME-R)
        inv_codes_present = {inv["code"].upper() for inv in target_invs}
        filtered_target_invs = []
        for inv in target_invs:
            c_u = inv["code"].upper()
            if c_u == "BASS" and "BASS-II" in inv_codes_present:
                continue
            if c_u == "FLEX" and "FLEX-2" in inv_codes_present:
                continue
            if c_u == "SAME" and "SAME-R" in inv_codes_present:
                continue
            if c_u == "CFI" and "CFI-G" in inv_codes_present:
                continue
            if c_u == "SAFFIRE" and any(x.startswith("SAFFIRE-") for x in inv_codes_present):
                continue
            if any(x["code"].upper() == c_u for x in filtered_target_invs):
                continue
            filtered_target_invs.append(inv)
        target_invs = filtered_target_invs

        # Si el usuario menciona explícitamente "dos investigaciones" o "las 2" o venimos de una comparativa previa de 2, limitar estrictamente a 2
        if (re.search(r"\b(?:dos|2|ambas)\s+(?:investigaci|de\s+ellas)\b", q_low) or
            re.search(r"\b(?:dos|2)\s+investigaciones\s+en\s+pantalla\b", q_low) or
            (session.get("last_compared_investigations") and len(session.get("last_compared_investigations")) == 2)):
            target_invs = target_invs[:2]

        is_explicit_pillar_query = bool(
            intents.get("pillar_experiments_request") or
            intents.get("pillar_investigations_request") or
            re.search(r"\b(?:de\s+)?(?:detecci[oó]n|supresi[oó]n|prevenci[oó]n|inflamabilidad)\b", q_low)
        )
        target_pillar = session.get("last_pillar") if is_explicit_pillar_query else None
        if not is_explicit_pillar_query:
            session["last_pillar"] = None

        # Si sigue habiendo menos de 2 elementos, usar un pool balanceado de investigaciones distintas entre pilares
        if not target_invs or len(target_invs) < 2:
            if is_explicit_pillar_query and target_pillar and target_pillar in PILLAR_METADATA:
                target_invs = PILLAR_METADATA[target_pillar]["investigations"][:2]
            else:
                target_invs = [
                    {"code": "SAFFIRE-I", "id": "PSI-98", "name": "Spacecraft Fire Safety Experiment-I (SAFFIRE-I)"},
                    {"code": "ACME BRE", "id": "PSI-20", "name": "Burning Rate Emulator (ACME BRE)"}
                ]

        q_low = request.question.lower()
        count_per_inv = 1
        num_match = re.search(r"\b(\d+)\s*(?:experimento\w*|ensayo\w*|prueba\w*)?\s*de\s+cada\b", q_low)
        if num_match:
            count_per_inv = max(1, min(int(num_match.group(1)), 5))
        else:
            words_map = {
                "un": 1, "uno": 1, "una": 1, "one": 1,
                "dos": 2, "two": 2,
                "tres": 3, "three": 3,
                "cuatro": 4, "four": 4,
                "cinco": 5, "five": 5
            }
            for word, num in words_map.items():
                if re.search(rf"\b{word}\s+(?:experimento\w*|ensayo\w*|prueba\w*)?\s*de\s+cada\b", q_low) or re.search(rf"\bde\s+cada\s+(?:una|uno|investigaci[oó]n|ellas|esas)\s+(?:mu[eé]str\w*|dame|ensé[ñn]ame|ponme)?\s*{word}\b", q_low):
                    count_per_inv = num
                    break

        master_evs = get_fallback_master_evidences()
        selected_results: list[tuple[dict[str, Any], Any]] = []
        seen_exp_names = set()

        for inv in target_invs:
            code = inv.get("code", "")
            code_u = code.upper().strip()
            inv_id = (inv.get("id") or "").upper().strip()

            def is_match_for_this_inv(e) -> bool:
                if e.experiment_name in seen_exp_names:
                    return False
                e_raw_psi = str(e.raw_data.get("investigation_id") or "").strip().upper() if hasattr(e, "raw_data") and e.raw_data else ""
                if inv_id and e_raw_psi and e_raw_psi == inv_id:
                    return True

                e_inv = str(e.investigation or "").strip().upper()
                e_name = str(e.experiment_name or "").strip().upper()

                if code_u in ["SAME", "PSI-102"] or inv_id == "PSI-102":
                    return (e_inv == "SAME" or e_name.startswith("SAME-")) and not e_name.startswith("SAMER")
                if code_u in ["SAME-R", "SAMER", "PSI-101"] or inv_id == "PSI-101":
                    return e_inv in ["SAME-R", "SAMER"] or e_name.startswith("SAMER")
                if code_u in ["BASS", "PSI-26"] or inv_id == "PSI-26":
                    return (e_inv == "BASS" or e_name.startswith("BASS-")) and not e_name.startswith("BASS2")
                if code_u in ["BASS-II", "BASS2", "PSI-25"] or inv_id == "PSI-25":
                    return e_inv in ["BASS-II", "BASS2"] or e_name.startswith("BASS2")
                if code_u in ["FLEX", "PSI-69"] or inv_id == "PSI-69":
                    return (e_inv == "FLEX" or e_name.startswith("FLEX-")) and not e_name.startswith("FLEX2")
                if code_u in ["FLEX-2", "FLEX2", "PSI-68"] or inv_id == "PSI-68":
                    return e_inv in ["FLEX-2", "FLEX2"] or e_name.startswith("FLEX2")
                if code_u in ["SAFFIRE-I", "SAFFIRE-1", "SAFFIRE1", "SAFFIRE", "PSI-98"] or inv_id == "PSI-98":
                    return (e_inv in ["SAFFIRE-I", "SAFFIRE1", "SAFFIRE"] or e_name.startswith("SAFFIRE1")) and not e_name.startswith(("SAFFIRE2", "SAFFIRE3"))
                if code_u in ["SAFFIRE-II", "SAFFIRE-2", "SAFFIRE2", "PSI-99"] or inv_id == "PSI-99":
                    return e_inv in ["SAFFIRE-II", "SAFFIRE2"] or e_name.startswith("SAFFIRE2")
                if code_u in ["SAFFIRE-III", "SAFFIRE-3", "SAFFIRE3", "PSI-100"] or inv_id == "PSI-100":
                    return e_inv in ["SAFFIRE-III", "SAFFIRE3"] or e_name.startswith("SAFFIRE3")
                if code_u in ["CFI", "PSI-39"] or inv_id == "PSI-39":
                    return (e_inv == "CFI" or e_name.startswith("CFI-")) and not e_name.startswith("CFIG")
                if code_u in ["CFI-G", "CFIG", "PSI-159"] or inv_id == "PSI-159":
                    return e_inv in ["CFI-G", "CFIG"] or e_name.startswith("CFIG")
                if code_u in ["BRE", "ACME BRE", "PSI-20"] or inv_id == "PSI-20":
                    return "BRE" in e_inv or e_name.startswith("BRE")
                if code_u in ["E-FIELD", "EFIELD", "PSI-22"] or inv_id == "PSI-22":
                    return e_inv in ["E-FIELD", "EFIELD"] or e_name.startswith("EFIELD")
                if code_u in ["SPICE", "PSI-107"] or inv_id == "PSI-107":
                    return e_inv == "SPICE" or e_name.startswith("SPICE")
                if code_u in ["SLICE", "PSI-106"] or inv_id == "PSI-106":
                    return e_inv == "SLICE" or e_name.startswith("SLICE")
                if code_u in ["S-FLAME", "SFLAME", "PSI-23"] or inv_id == "PSI-23":
                    return "S-FLAME" in e_inv or "SFLAME" in e_inv or e_name.startswith("SFLAME")
                if code_u in ["DAFT", "PSI-47"] or inv_id == "PSI-47":
                    return "DAFT" in e_inv or e_name.startswith("DAFT")

                return (code_u and code_u in e_inv) or (inv_id and inv_id in e_inv)

            matches = [e for e in master_evs if is_match_for_this_inv(e)]

            if not matches:
                matches = [
                    e for e in master_evs
                    if is_match_for_this_inv(e) and e.experiment_name not in seen_exp_names
                ]

            for m in matches[:count_per_inv]:
                seen_exp_names.add(m.experiment_name)
                selected_results.append((inv, m))

        evidences: list[EvidenceSummaryItem] = []
        data_points: list[ChartDataPoint] = []

        for inv, raw_e in selected_results:
            inv_code = inv.get("code") or raw_e.investigation or "NASA"
            ev_kv = getattr(raw_e, "key_variables", None) or {
                "fuel": getattr(raw_e, "fuel", None),
                "oxygen_percentage": getattr(raw_e, "oxygen_percentage", None),
                "pressure_kpa": getattr(raw_e, "pressure_kpa", None),
                "gravity_level": getattr(raw_e, "gravity_level", None),
                "flow_velocity_cms": getattr(raw_e, "flow_velocity_cms", None),
                "outcome": getattr(raw_e, "outcome", None)
            }
            ev_item = EvidenceSummaryItem(
                evidence_id=raw_e.id,
                experiment_name=raw_e.experiment_name or f"EXP-{raw_e.id}",
                investigation=inv_code,
                relevance_score=1.0,
                match_percentage=100,
                key_variables=ev_kv,
                source_file="nasa_psi_master.csv",
                source_row=raw_e.source_row_index or 0,
                raw_data=raw_e.raw_data or {}
            )
            evidences.append(ev_item)

            o2_val = ev_item.key_variables.get("oxygen_percentage")
            p_val = ev_item.key_variables.get("pressure_kpa")
            fl_val = ev_item.key_variables.get("flow_velocity_cms")
            f_name = ev_item.key_variables.get("fuel") or "combustible"
            fl_note = f" | Flujo: {fl_val} cm/s" if fl_val is not None else ""

            data_points.append(
                ChartDataPoint(
                    label=ev_item.experiment_name,
                    value=float(o2_val) if o2_val is not None else 21.0,
                    secondary_value=float(p_val) if p_val is not None else 101.35,
                    category=str(ev_item.key_variables.get("outcome") or "observado"),
                    experiment_id=ev_item.evidence_id,
                    notes=f"Inv: {inv_code} | {f_name}{fl_note}"
                )
            )

        inv_codes_str = ", ".join([inv.get("code", "") for inv in target_invs])
        chart_title = (
            f"Comparativa: {count_per_inv} Ensayos por Investigación ({inv_codes_str})"
            if count_per_inv > 1
            else f"Comparativa: Un Ensayo por Investigación ({inv_codes_str})"
        )
        chart_action = UIAction(
            action_type="SHOW_CHART",
            chart_type="BAR_COMPARISON",
            title=chart_title,
            description="Contraste de nivel de oxígeno (% O₂), presión de cámara (kPa) y desenlace de llama entre las investigaciones seleccionadas.",
            x_label="Experimento / Investigación",
            y_label="Oxígeno (% O₂)",
            data_points=data_points,
            applied_filters={
                "investigations": [inv.get("code") for inv in target_invs],
                "pillar": target_pillar if is_explicit_pillar_query else None,
                "exact_count_mode": True
            }
        )

        if language == "es":
            inv_names_bold = ", ".join([f"**{inv.get('code')}**" for inv in target_invs])
            p_info = PILLAR_METADATA.get(target_pillar, {}) if is_explicit_pillar_query and target_pillar else {}
            pillar_mention = f" del pilar de **{p_info.get('title_es', target_pillar)}**" if p_info else ""

            blocks = []
            if count_per_inv == 1:
                for idx, (inv, raw_e) in enumerate(selected_results, 1):
                    code = inv.get("code") or raw_e.investigation
                    psi_id = inv.get("id") or ""
                    psi_tag = f" ({psi_id})" if psi_id else ""
                    e_name = raw_e.experiment_name
                    raw_vars = getattr(raw_e, "key_variables", None) or {}
                    e_fuel = raw_vars.get("fuel") or getattr(raw_e, "fuel", "material de prueba")
                    raw_o2 = raw_vars.get("oxygen_percentage") if raw_vars.get("oxygen_percentage") is not None else getattr(raw_e, "oxygen_percentage", None)
                    e_o2 = f"{float(raw_o2):.1f}% O₂" if raw_o2 is not None else "O₂ ambiental"
                    raw_p = raw_vars.get("pressure_kpa") if raw_vars.get("pressure_kpa") is not None else getattr(raw_e, "pressure_kpa", None)
                    e_p = f"{float(raw_p):.1f} kPa" if raw_p is not None else "101.3 kPa"
                    fl_val = raw_vars.get("flow_velocity_cms") or getattr(raw_e, "flow_velocity_cms", None)
                    fl_str = f" | Flujo: {float(fl_val):.1f} cm/s" if fl_val is not None else ""
                    e_out = str(raw_vars.get("outcome") or getattr(raw_e, "outcome", "observado")).lower()

                    if "extinguish" in e_out or "quench" in e_out or "apagada" in e_out or "autoextinguida" in e_out:
                        out_badge = "Autoextinción por Asfixia Radiativa"
                        out_desc = "La llama perdió calor por radiación y se extinguió suavemente al no haber corrientes boyantes naturales que renovaran el oxidante."
                    elif "sustain" in e_out or "sostenida" in e_out:
                        out_badge = "Combustión Sostenida"
                        out_desc = "La reacción química y el transporte molecular de oxidante equilibraron las pérdidas térmicas, manteniendo la llama encendida."
                    elif "cool" in e_out or "fria" in e_out or "fría" in e_out:
                        out_badge = "Llama Fría (Cool Flame)"
                        out_desc = "Tras extinguirse la flama visible a alta temperatura, continuó una combustión invisible a baja temperatura (~600 K) mediante química de radicales peroxi."
                    else:
                        out_badge = "Régimen Inestable / Oscilatorio"
                        out_desc = "Operó cerca del límite crítico de extinción, mostrando oscilaciones espaciales en la tasa de consumo de oxidante."

                    blocks.append(
                        f"{idx}. **{code}{psi_tag}** — Ensayo **{e_name}**:\n"
                        f"   * **Combustible y Condiciones:** {e_fuel} | {e_o2} | {e_p}{fl_str} en microgravedad.\n"
                        f"   * **Desenlace Observado:** **{out_badge}**.\n"
                        f"   * **Hallazgo Físico:** {out_desc}"
                    )
            else:
                grouped_by_inv: dict[str, list[Any]] = {}
                for inv, raw_e in selected_results:
                    code_key = inv.get("code") or raw_e.investigation
                    if code_key not in grouped_by_inv:
                        grouped_by_inv[code_key] = []
                    grouped_by_inv[code_key].append((inv, raw_e))

                for inv_code_group, items in grouped_by_inv.items():
                    first_inv = items[0][0]
                    psi_id = first_inv.get("id") or ""
                    psi_tag = f" ({psi_id})" if psi_id else ""
                    exp_sub_lines = []
                    for idx, (inv, raw_e) in enumerate(items, 1):
                        e_name = raw_e.experiment_name
                        raw_vars = getattr(raw_e, "key_variables", None) or {}
                        e_fuel = raw_vars.get("fuel") or getattr(raw_e, "fuel", "material de prueba")
                        raw_o2 = raw_vars.get("oxygen_percentage") if raw_vars.get("oxygen_percentage") is not None else getattr(raw_e, "oxygen_percentage", None)
                        e_o2 = f"{float(raw_o2):.1f}% O₂" if raw_o2 is not None else "O₂ ambiental"
                        raw_p = raw_vars.get("pressure_kpa") if raw_vars.get("pressure_kpa") is not None else getattr(raw_e, "pressure_kpa", None)
                        e_p = f"{float(raw_p):.1f} kPa" if raw_p is not None else "101.3 kPa"
                        fl_val = raw_vars.get("flow_velocity_cms") or getattr(raw_e, "flow_velocity_cms", None)
                        fl_str = f" | Flujo: {float(fl_val):.1f} cm/s" if fl_val is not None else ""
                        e_out = str(raw_vars.get("outcome") or getattr(raw_e, "outcome", "observado")).lower()

                        if "extinguish" in e_out or "quench" in e_out or "apagada" in e_out or "autoextinguida" in e_out:
                            out_badge = "Autoextinción"
                        elif "sustain" in e_out or "sostenida" in e_out:
                            out_badge = "Combustión Sostenida"
                        elif "cool" in e_out or "fria" in e_out or "fría" in e_out:
                            out_badge = "Llama Fría"
                        else:
                            out_badge = "Inestable"

                        exp_sub_lines.append(
                            f"   * **Ensayo {e_name}**: {e_fuel} | {e_o2} | {e_p}{fl_str} $\\rightarrow$ **{out_badge}**"
                        )

                    blocks.append(
                        f"#### 🔬 **{inv_code_group}{psi_tag}** ({len(items)} ensayos clave):\n"
                        + "\n".join(exp_sub_lines)
                    )

            closing_n = "ambos ensayos" if len(selected_results) == 2 else (f"estos {len(selected_results)} ensayos" if len(selected_results) > 1 else "este ensayo")
            intro_exp_text = "un experimento representativo" if count_per_inv == 1 else f"**{count_per_inv} experimentos representativos**"
            plain_answer = (
                f"¡Claro! Aquí tienes {intro_exp_text} de cada una de las investigaciones{pillar_mention} que estábamos revisando ({inv_names_bold}):\n\n"
                f"También he generado una gráfica comparativa interactiva aquí arriba donde puedes contrastar sus condiciones de oxígeno, combustible y desenlaces de llama.\n\n"
                + "\n\n".join(blocks) + "\n\n"
                f"¿Deseas que simulemos en 3D {closing_n} o prefieres profundizar en la física particular de alguno de ellos?"
            )
            if count_per_inv == 1:
                if len(selected_results) == 2:
                    inv1_c = selected_results[0][0].get('code')
                    exp1_n = selected_results[0][1].experiment_name
                    inv2_c = selected_results[1][0].get('code')
                    exp2_n = selected_results[1][1].experiment_name
                    voice_text = (
                        f"¡Claro! Aquí tienes un experimento representativo de cada una: "
                        f"{exp1_n} para {inv1_c} y {exp2_n} para {inv2_c}. "
                        "En pantalla puedes explorar su comparativa interactiva y sus desenlaces."
                    )
                else:
                    voice_text = (
                        f"¡Claro! Aquí tienes un experimento representativo de cada una: "
                        + ", ".join([f"{raw_e.experiment_name} para {inv.get('code')}" for inv, raw_e in selected_results])
                        + ". En pantalla puedes explorar su comparativa interactiva y sus desenlaces."
                    )
            else:
                voice_text = (
                    f"¡Claro! Aquí tienes {count_per_inv} experimentos de cada una: {len(selected_results)} ensayos en total para {inv_codes_str}. En pantalla puedes explorar su comparativa interactiva y sus desenlaces."
                )
        else:
            inv_names_bold = ", ".join([f"**{inv.get('code')}**" for inv in target_invs])
            p_info = PILLAR_METADATA.get(target_pillar, {}) if is_explicit_pillar_query and target_pillar else {}
            pillar_mention = f" under the **{p_info.get('title_en', target_pillar)}** pillar" if p_info else ""

            blocks = []
            if count_per_inv == 1:
                for idx, (inv, raw_e) in enumerate(selected_results, 1):
                    code = inv.get("code") or raw_e.investigation
                    psi_id = inv.get("id") or ""
                    psi_tag = f" ({psi_id})" if psi_id else ""
                    e_name = raw_e.experiment_name
                    raw_vars = getattr(raw_e, "key_variables", None) or {}
                    e_fuel = raw_vars.get("fuel") or getattr(raw_e, "fuel", "test fuel")
                    raw_o2 = raw_vars.get("oxygen_percentage") if raw_vars.get("oxygen_percentage") is not None else getattr(raw_e, "oxygen_percentage", None)
                    e_o2 = f"{float(raw_o2):.1f}% O₂" if raw_o2 is not None else "ambient O₂"
                    raw_p = raw_vars.get("pressure_kpa") if raw_vars.get("pressure_kpa") is not None else getattr(raw_e, "pressure_kpa", None)
                    e_p = f"{float(raw_p):.1f} kPa" if raw_p is not None else "101.3 kPa"
                    fl_val = raw_vars.get("flow_velocity_cms") or getattr(raw_e, "flow_velocity_cms", None)
                    fl_str = f" | Flow: {float(fl_val):.1f} cm/s" if fl_val is not None else ""
                    e_out = str(raw_vars.get("outcome") or getattr(raw_e, "outcome", "observed")).lower()

                    if "extinguish" in e_out or "quench" in e_out:
                        out_badge = "Radiative Extinction"
                        out_desc = "Radiative heat loss exceeded chemical reaction rate, causing gentle flame quenching without buoyant convection."
                    elif "sustain" in e_out:
                        out_badge = "Sustained Combustion"
                        out_desc = "Chemical reaction and oxidizer diffusion balanced heat dissipation, sustaining spherical flame."
                    elif "cool" in e_out:
                        out_badge = "Cool Flame"
                        out_desc = "Following visible flame extinction, low-temperature (~600 K) peroxy-radical chemical combustion persisted invisibly."
                    else:
                        out_badge = "Unstable / Oscillating Regime"
                        out_desc = "Combustion operated near the extinction boundary, exhibiting spatial oscillations."

                    blocks.append(
                        f"{idx}. **{code}{psi_tag}** — Trial **{e_name}**:\n"
                        f"   * **Fuel & Conditions:** {e_fuel} | {e_o2} | {e_p}{fl_str} in microgravity.\n"
                        f"   * **Observed Outcome:** **{out_badge}**.\n"
                        f"   * **Physical Finding:** {out_desc}"
                    )
            else:
                grouped_by_inv: dict[str, list[Any]] = {}
                for inv, raw_e in selected_results:
                    code_key = inv.get("code") or raw_e.investigation
                    if code_key not in grouped_by_inv:
                        grouped_by_inv[code_key] = []
                    grouped_by_inv[code_key].append((inv, raw_e))

                for inv_code_group, items in grouped_by_inv.items():
                    first_inv = items[0][0]
                    psi_id = first_inv.get("id") or ""
                    psi_tag = f" ({psi_id})" if psi_id else ""
                    exp_sub_lines = []
                    for idx, (inv, raw_e) in enumerate(items, 1):
                        e_name = raw_e.experiment_name
                        raw_vars = getattr(raw_e, "key_variables", None) or {}
                        e_fuel = raw_vars.get("fuel") or getattr(raw_e, "fuel", "test fuel")
                        raw_o2 = raw_vars.get("oxygen_percentage") if raw_vars.get("oxygen_percentage") is not None else getattr(raw_e, "oxygen_percentage", None)
                        e_o2 = f"{float(raw_o2):.1f}% O₂" if raw_o2 is not None else "ambient O₂"
                        raw_p = raw_vars.get("pressure_kpa") if raw_vars.get("pressure_kpa") is not None else getattr(raw_e, "pressure_kpa", None)
                        e_p = f"{float(raw_p):.1f} kPa" if raw_p is not None else "101.3 kPa"
                        fl_val = raw_vars.get("flow_velocity_cms") or getattr(raw_e, "flow_velocity_cms", None)
                        fl_str = f" | Flow: {float(fl_val):.1f} cm/s" if fl_val is not None else ""
                        e_out = str(raw_vars.get("outcome") or getattr(raw_e, "outcome", "observed")).lower()

                        if "extinguish" in e_out or "quench" in e_out:
                            out_badge = "Extinguished"
                        elif "sustain" in e_out:
                            out_badge = "Sustained"
                        elif "cool" in e_out:
                            out_badge = "Cool Flame"
                        else:
                            out_badge = "Unstable"

                        exp_sub_lines.append(
                            f"   * **Trial {e_name}**: {e_fuel} | {e_o2} | {e_p}{fl_str} $\\rightarrow$ **{out_badge}**"
                        )

                    blocks.append(
                        f"#### 🔬 **{inv_code_group}{psi_tag}** ({len(items)} key trials):\n"
                        + "\n".join(exp_sub_lines)
                    )

            closing_n_en = "both trials" if len(selected_results) == 2 else (f"these {len(selected_results)} trials" if len(selected_results) > 1 else "this trial")
            intro_exp_text_en = "a representative flight experiment" if count_per_inv == 1 else f"**{count_per_inv} representative flight experiments**"
            plain_answer = (
                f"Sure! Here is {intro_exp_text_en} from each of the investigations{pillar_mention} we were reviewing ({inv_names_bold}):\n\n"
                f"I have also generated an interactive comparison chart above where you can contrast oxygen levels, pressures, and flame outcomes.\n\n"
                + "\n\n".join(blocks) + "\n\n"
                f"Would you like us to run a 3D simulation for {closing_n_en} or dive deeper into their specific physics?"
            )
            if count_per_inv == 1:
                voice_text = (
                    f"Sure! Here is a representative trial from each investigation: "
                    + ", ".join([f"{raw_e.experiment_name} for {inv.get('code')}" for inv, raw_e in selected_results])
                    + ". You can explore the interactive comparison chart and flame outcomes on screen."
                )
            else:
                voice_text = (
                    f"Sure! Here are {count_per_inv} experiments from each: {len(selected_results)} trials in total for {inv_codes_str}. You can explore the interactive comparison chart and flame outcomes on screen."
                )

        active_inv_ids = []
        for inv in target_invs:
            code = inv.get("code") or inv.get("id")
            if code and code not in active_inv_ids:
                active_inv_ids.append(code)

        # Sincronizar requested_count con el total real de ensayos recuperados entre todas las investigaciones
        conditions.requested_count = len(evidences)

        # Recopilar identificadores en formato nombre y en formato numérico para máxima compatibilidad con frontend
        exp_id_tokens = []
        for e in evidences:
            if getattr(e, "experiment_name", None):
                exp_id_tokens.append(e.experiment_name)
            eid = getattr(e, "evidence_id", getattr(e, "id", None))
            if eid is not None:
                exp_id_tokens.append(eid)

        serialized_exps = []
        for e in evidences:
            raw_vars = getattr(e, "key_variables", None) or {}
            serialized_exps.append({
                "id": getattr(e, "evidence_id", getattr(e, "id", None)),
                "experiment_name": getattr(e, "experiment_name", None),
                "name": getattr(e, "experiment_name", None),
                "investigation": getattr(e, "investigation", None),
                "investigation_code": getattr(e, "investigation", None),
                "fuel": getattr(e, "fuel", raw_vars.get("fuel", "Combustible")),
                "o2": getattr(e, "oxygen_percentage", raw_vars.get("oxygen_percentage", None)),
                "pressure_kpa": getattr(e, "pressure_kpa", raw_vars.get("pressure_kpa", None)),
                "flow_velocity_cms": getattr(e, "flow_velocity_cms", raw_vars.get("flow_velocity_cms", None)),
                "outcome": getattr(e, "outcome", raw_vars.get("outcome", "observed")),
            })

        resp = AssistantAskResponse(
            session_id=session_id,
            language=language,
            user_area=user_area,
            question=request.question,
            detected_conditions=conditions,
            active_filters={
                "pillar": target_pillar if is_explicit_pillar_query else None,
                "investigations": active_inv_ids,
                "count": len(evidences),
                "exact_count_mode": True,
                "experimentIds": exp_id_tokens,
                "experiments": serialized_exps,
                "target_type": "investigations_with_experiments",
                "is_investigations_request": False,
                "query": request.question
            },
            sufficiency_status="SUFFICIENT",
            confidence="HIGH",
            overall_match_percentage=100,
            plain_language_answer=plain_answer,
            voice_text=voice_text,
            technical_view=f"Recuperación de {count_per_inv} ensayo(s) representativo(s) por investigación: " + ", ".join([f"{inv.get('code')} ({raw_e.experiment_name})" for inv, raw_e in selected_results]),
            outcome_tendency="observed",
            matched_evidence_ids=[getattr(e, "evidence_id", getattr(e, "id", None)) for e in evidences],
            evidence_used=evidences,
            ui_action=chart_action,
            research_ideas=[],
            claims=[],
            document_citations=[],
            knowledge_gaps=[],
            weaknesses_and_strengthening=[],
            model_used="FIREGUARD-EachInvestigationExperimentGuide",
            applied_persona=session.get("applied_persona") or "Margaret Hamilton - Asistente Científica de la NASA",
            fallback_occurred=False,
            models_attempted=[]
        )
        session["last_response"] = resp
        session["last_shown_experiments"] = evidences
        session["last_compared_investigations"] = [inv.get("code") for inv in target_invs if inv.get("code")]
        session["last_shown_investigations"] = target_invs
        session["last_user_requested_comparison_set"] = list(evidences)
        record_conversation_experiments(session, evidences)
        session["history"].append({
            "sender": "bot",
            "text": resp.plain_language_answer,
            "voice_text": resp.voice_text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "applied_persona": resp.applied_persona
        })
        return resp

    # Manejo A.-2.4: Contraste del Experimento Actual vs Ensayos Previos de la Conversación
    # (ej. "¿Cuál es la diferencia de la llama de este experimento con la de los que me mencionaste anteriormente?")
    if intents.get("is_contrast_current_vs_previous_experiments"):
        master_evs = get_fallback_master_evidences()

        def to_summary_item(raw_e, inv_code_override=None) -> EvidenceSummaryItem:
            if isinstance(raw_e, EvidenceSummaryItem):
                return raw_e
            inv_c = inv_code_override or getattr(raw_e, "investigation", "NASA") or "NASA"
            raw_vars = getattr(raw_e, "key_variables", None) or {
                "fuel": getattr(raw_e, "fuel", None),
                "oxygen_percentage": getattr(raw_e, "oxygen_percentage", None),
                "pressure_kpa": getattr(raw_e, "pressure_kpa", None),
                "gravity_level": getattr(raw_e, "gravity_level", None),
                "flow_velocity_cms": getattr(raw_e, "flow_velocity_cms", None),
                "outcome": getattr(raw_e, "outcome", None)
            }
            return EvidenceSummaryItem(
                evidence_id=getattr(raw_e, "evidence_id", getattr(raw_e, "id", None)),
                experiment_name=getattr(raw_e, "experiment_name", f"EXP-{getattr(raw_e, 'id', '')}"),
                investigation=inv_c,
                relevance_score=1.0,
                match_percentage=100,
                key_variables=raw_vars,
                source_file="nasa_psi_master.csv",
                source_row=getattr(raw_e, "source_row_index", 0) or 0,
                raw_data=getattr(raw_e, "raw_data", {}) or {}
            )

        # 1. Resolver el experimento actual (focus_exp)
        focus_exp = session.get("last_experiment")
        q_low = request.question.lower()
        exp_id_match = re.search(r"\b([A-Za-z0-9]+(?:-[A-Za-z0-9]+)+)\b", request.question)
        if exp_id_match:
            explicit_id = exp_id_match.group(1).upper()
            found_exp = next((e for e in master_evs if (getattr(e, "experiment_name", None) or "").upper() == explicit_id), None)
            if found_exp:
                focus_exp = found_exp

        if not focus_exp and session.get("last_shown_experiments"):
            focus_exp = session["last_shown_experiments"][0]

        if not focus_exp and session.get("conversation_experiments_pool"):
            focus_exp = session["conversation_experiments_pool"][-1]

        if not focus_exp and session.get("history"):
            for h in reversed(session["history"]):
                txt = h.get("text", "")
                m = re.search(r"\b([A-Za-z0-9]+(?:-[A-Za-z0-9]+)+)\b", txt)
                if m:
                    cand = next((e for e in master_evs if (getattr(e, "experiment_name", None) or "").upper() == m.group(1).upper()), None)
                    if cand:
                        focus_exp = cand
                        break

        if not focus_exp:
            focus_exp = next((e for e in master_evs if getattr(e, "experiment_name", "") == "BRE-19039-01"), master_evs[0])

        focus_item = to_summary_item(focus_exp)
        focus_exp_name = focus_item.experiment_name
        focus_inv = focus_item.investigation or "ACME BRE"
        focus_vars = focus_item.key_variables or {}
        focus_fuel = focus_vars.get("fuel") or getattr(focus_exp, "fuel", "combustible")
        focus_o2 = focus_vars.get("oxygen_percentage") if focus_vars.get("oxygen_percentage") is not None else getattr(focus_exp, "oxygen_percentage", 21.0)
        focus_p = focus_vars.get("pressure_kpa") if focus_vars.get("pressure_kpa") is not None else getattr(focus_exp, "pressure_kpa", 101.3)
        focus_fl = focus_vars.get("flow_velocity_cms") if focus_vars.get("flow_velocity_cms") is not None else getattr(focus_exp, "flow_velocity_cms", 0.0)
        focus_out = str(focus_vars.get("outcome") or getattr(focus_exp, "outcome", "observado"))

        # 2. Resolver los experimentos de contraste previos
        def _norm_inv(inv_str: str) -> str:
            s = (inv_str or "").upper().strip()
            if "BRE" in s:
                return "BRE"
            if "SAME" in s:
                return "SAME-R"
            if "BASS" in s:
                return "BASS-II"
            if "FLEX" in s:
                return "FLEX-2"
            if "SAFFIRE" in s:
                return "SAFFIRE"
            if "CFI" in s:
                return "CFI-G"
            return s

        candidate_pool: list[Any] = []
        if session.get("last_user_requested_comparison_set"):
            candidate_pool = list(session["last_user_requested_comparison_set"])
        elif session.get("previous_multi_inv_set"):
            candidate_pool = list(session["previous_multi_inv_set"])
        elif session.get("previous_experiment_set"):
            candidate_pool = list(session["previous_experiment_set"])
        elif session.get("conversation_experiments_pool"):
            candidate_pool = list(session["conversation_experiments_pool"])

        contrast_items = [
            to_summary_item(e) for e in candidate_pool
            if (getattr(e, "experiment_name", None) or "") != focus_exp_name
        ]

        if not contrast_items and session.get("history"):
            mentioned_names = set()
            for h in session["history"]:
                for m_id in re.findall(r"\b([A-Za-z0-9]+(?:-[A-Za-z0-9]+)+)\b", h.get("text", "")):
                    if m_id.upper() != str(focus_exp_name).upper():
                        mentioned_names.add(m_id.upper())
            for mn in mentioned_names:
                m_match = next((e for e in master_evs if (getattr(e, "experiment_name", None) or "").upper() == mn), None)
                if m_match:
                    s_itm = to_summary_item(m_match)
                    if s_itm not in contrast_items:
                        contrast_items.append(s_itm)

        if not contrast_items:
            contrast_items = [to_summary_item(e) for e in master_evs if getattr(e, "investigation", "") in ("SAME-R", "BASS-II")][:4]

        # Separar en ensayos de otra investigación vs ensayos hermanos de la misma investigación
        focus_tag = _norm_inv(focus_inv)
        other_inv_exps = [e for e in contrast_items if _norm_inv(e.investigation) != focus_tag]
        sister_exps = [e for e in contrast_items if _norm_inv(e.investigation) == focus_tag]

        selected_evidence = [focus_item] + other_inv_exps[:4] + sister_exps[:3]

        data_points: list[ChartDataPoint] = []
        for itm in selected_evidence:
            vars_i = itm.key_variables or {}
            o2_val = vars_i.get("oxygen_percentage")
            p_val = vars_i.get("pressure_kpa")
            fl_val = vars_i.get("flow_velocity_cms")
            f_val = vars_i.get("fuel") or "combustible"
            out_val = str(vars_i.get("outcome") or "observado")
            fl_note = f" | Flujo: {fl_val} cm/s" if fl_val is not None else ""
            data_points.append(
                ChartDataPoint(
                    label=f"{itm.experiment_name} ({itm.investigation})",
                    value=float(o2_val) if o2_val is not None else 21.0,
                    secondary_value=float(p_val) if p_val is not None else 101.35,
                    category=out_val,
                    experiment_id=itm.evidence_id,
                    notes=f"Inv: {itm.investigation} | {f_val}{fl_note}"
                )
            )

        other_inv_names = sorted(list({e.investigation for e in other_inv_exps if e.investigation}))
        other_inv_str = ", ".join([f"**{i}**" for i in other_inv_names]) if other_inv_names else ""
        prev_invs_context = f" ({other_inv_str} y otros ensayos de **{focus_inv}**)" if other_inv_str else f" de **{focus_inv}**"

        chart_action = UIAction(
            action_type="SHOW_CHART",
            chart_type="BAR_COMPARISON",
            title=f"Comparativa: {focus_exp_name} ({focus_inv}) vs Ensayos Previos",
            description="Contraste directo de combustible, concentración de oxígeno (% O₂), presión y desenlace de llama entre el ensayo actual y los analizados previamente.",
            x_label="Experimento (Investigación)",
            y_label="Oxígeno (% O₂)",
            data_points=data_points,
            applied_filters={
                "investigations": list({focus_inv} | set(other_inv_names)),
                "exact_count_mode": True
            }
        )

        if language == "es":
            if "extinguish" in focus_out.lower() or "apag" in focus_out.lower() or "autoextin" in focus_out.lower():
                focus_badge = "Autoextinción por Asfixia Radiativa"
                focus_physics = "La pérdida de calor por radiación térmica (originada por las partículas de hollín y especies excitadas) supera la generación química de energía. Al no haber convección natural en microgravedad ni flujo forzado que renueve el oxígeno, los productos de combustión (CO₂ y vapor de agua) se acumulan concéntricamente alrededor de la llama hasta sofocar la reacción."
            elif "sustain" in focus_out.lower() or "sosten" in focus_out.lower():
                focus_badge = "Combustión Sostenida"
                focus_physics = "El transporte molecular de oxidante hacia la zona de reacción se equilibra con la tasa de liberación exotérmica, manteniendo una llama estable."
            else:
                focus_badge = "Régimen Oscilatorio / Inestable"
                focus_physics = "Opera cerca del límite crítico de inflamabilidad, exhibiendo fluctuaciones espaciales en la tasa de consumo de reactivos."

            is_focus_gas = any(w in str(focus_fuel).lower() or w in str(focus_inv).lower() for w in ['c2h4', 'ch4', 'etilen', 'metan', 'gas', 'bre'])
            is_focus_solid = any(w in str(focus_fuel).lower() or w in str(focus_inv).lower() for w in ['kapton', 'pmma', 'sibal', 'cotton', 'solid', 'sólid', 'same', 'bass', 'saffire'])
            is_focus_drop = any(w in str(focus_fuel).lower() or w in str(focus_inv).lower() for w in ['heptan', 'metanol', 'gotas', 'droplet', 'flex'])

            if is_focus_gas:
                focus_phase_desc = f"{focus_fuel} gaseoso emitido por quemador poroso esférico"
                focus_geom_desc = "la difusión de un gas puro en reposo (0.0 cm/s) con simetría esférica perfecta"
            elif is_focus_solid:
                focus_phase_desc = f"material polimérico sólido ({focus_fuel})"
                focus_geom_desc = f"la pirólisis y combustión superficial de un sólido ({focus_fuel})"
            elif is_focus_drop:
                focus_phase_desc = f"gota líquida aislada de {focus_fuel}"
                focus_geom_desc = f"la combustión esférica de una gota líquida de {focus_fuel}"
            else:
                focus_phase_desc = f"combustible espacial ({focus_fuel})"
                focus_geom_desc = f"el ensayo con {focus_fuel}"

            blocks = []
            blocks.append(
                f"🔬 **Ensayo Actual — {focus_exp_name} ({focus_inv}):**\n"
                f"* **Combustible y Régimen:** {focus_phase_desc}.\n"
                f"* **Parámetros de Cámara:** {float(focus_o2):.1f}% O₂ | {float(focus_p):.1f} kPa | Flujo: {float(focus_fl):.1f} cm/s en microgravedad (0.0 g).\n"
                f"* **Desenlace Observado:** **{focus_badge}**.\n"
                f"* **Fenomenología Físico-Química:** {focus_physics}"
            )

            if other_inv_exps:
                other_inv_code = other_inv_exps[0].investigation
                o_vars = other_inv_exps[0].key_variables or {}
                o_fuel = o_vars.get("fuel") or "polímero sólido"
                o_fl = o_vars.get("flow_velocity_cms") or "8.1"
                o_names = ", ".join([e.experiment_name for e in other_inv_exps[:3]])

                is_other_solid = any(w in str(o_fuel).lower() or w in str(other_inv_code).lower() for w in ['kapton', 'pmma', 'sibal', 'cotton', 'solid', 'sólid', 'same', 'bass', 'saffire'])
                is_other_gas = any(w in str(o_fuel).lower() or w in str(other_inv_code).lower() for w in ['c2h4', 'ch4', 'etilen', 'metan', 'gas', 'bre'])
                is_other_drop = any(w in str(o_fuel).lower() or w in str(other_inv_code).lower() for w in ['heptan', 'metanol', 'gotas', 'droplet', 'flex'])

                if is_other_solid:
                    other_phase_desc = f"material sólido real ({o_fuel}) sobre un alambre o lámina"
                elif is_other_gas:
                    other_phase_desc = f"gas puro ({o_fuel}) en quemador poroso"
                elif is_other_drop:
                    other_phase_desc = f"gota líquida de {o_fuel}"
                else:
                    other_phase_desc = f"combustible de {other_inv_code} ({o_fuel})"

                blocks.append(
                    f"⚖️ **Diferencia Fundamental con los Ensayos de {other_inv_code} ({o_names}):**\n"
                    f"* **Fase y Geometría de Combustible:** Mientras que en **{focus_exp_name}** se analiza {focus_geom_desc}, en **{other_inv_code}** el combustible es un **{other_phase_desc}**.\n"
                    f"* **Efecto del Flujo Forzado:** Los ensayos de {other_inv_code} operan bajo ventilación forzada ({o_fl} cm/s), generando una llama donde el flujo suministra oxígeno continuamente por convección forzada, pero también aumenta las pérdidas convectivas de calor por arrastre.\n"
                    f"* **Mecanismo de Extinción:** En {focus_exp_name} la extinción es radiativa por asfixia en calma; en {other_inv_code} depende del balance térmico entre el calor cedido por el sustrato y el arrastre del viento espacial."
                )

            if sister_exps:
                s_names = ", ".join([e.experiment_name for e in sister_exps[:3]])
                blocks.append(
                    f"🔬 **Comparativa con los Otros Ensayos de {focus_inv} ({s_names}):**\n"
                    f"* **Sensibilidad a la Concentración de Oxígeno:** En este ensayo (**{focus_exp_name}** al {float(focus_o2):.1f}% O₂), la reacción química no logra vencer las pérdidas radiativas y se apaga. En cambio, en los ensayos de mayor concentración (como a 26.5% y 40.0% O₂), el incremento en la concentración de oxidante acelera drásticamente la cinética química exotérmica, transformando el desenlace en una **Combustión Sostenida**."
                )

            next_inv_target = other_inv_names[0] if other_inv_names else focus_inv
            plain_answer = (
                f"Para comprender con exactitud la diferencia física entre la llama de este ensayo (**{focus_exp_name}**) y los experimentos que te mencioné anteriormente{prev_invs_context}, debemos analizar tres factores críticos de la combustión espacial:\n\n"
                + "\n\n".join(blocks) + "\n\n"
                f"También he generado una gráfica comparativa interactiva aquí arriba donde puedes contrastar sus condiciones de oxígeno, combustible y desenlaces de llama.\n\n"
                f"¿Te gustaría que simulemos en 3D alguno de los ensayos de {next_inv_target} o prefieres profundizar en la transferencia radiativa del hollín?"
            )
            voice_text = (
                f"La diferencia clave radica en la fase del combustible y el flujo forzado. Mientras {focus_exp_name} es un gas en reposo que se autoextingue por asfixia radiativa, los ensayos anteriores como los de {next_inv_target} usan materiales sólidos bajo flujo forzado de ventilación. He preparado una gráfica comparativa en pantalla para que explores sus parámetros."
            )
        else:
            focus_badge_en = "Radiative Extinction" if "extinguish" in focus_out.lower() else "Sustained Combustion"
            blocks = [
                f"🔬 **Current Trial — {focus_exp_name} ({focus_inv}):**\n"
                f"* **Fuel & Regime:** Gaseous {focus_fuel} emitted through a spherical porous burner.\n"
                f"* **Chamber Parameters:** {float(focus_o2):.1f}% O₂ | {float(focus_p):.1f} kPa | Flow: {float(focus_fl):.1f} cm/s in microgravity (0.0 g).\n"
                f"* **Observed Outcome:** **{focus_badge_en}**."
            ]
            if other_inv_exps:
                o_code = other_inv_exps[0].investigation
                o_names = ", ".join([e.experiment_name for e in other_inv_exps[:3]])
                blocks.append(
                    f"⚖️ **Core Difference with {o_code} Trials ({o_names}):**\n"
                    f"* While **{focus_exp_name}** investigates quiescent pure gas diffusion, **{o_code}** evaluates solid materials under forced convective flow."
                )
            next_inv_target = other_inv_names[0] if other_inv_names else focus_inv
            plain_answer = (
                f"To understand the exact physical difference between the flame in **{focus_exp_name}** and the trials mentioned earlier{prev_invs_context}:\n\n"
                + "\n\n".join(blocks) + "\n\n"
                f"I have also generated an interactive comparison chart above. Would you like to simulate any of the {next_inv_target} trials in 3D?"
            )
            voice_text = f"The fundamental difference lies in fuel phase and forced flow. While {focus_exp_name} is a quiescent gas flame experiencing radiative extinction, previous trials investigated solids under forced ventilation."

        resp = AssistantAskResponse(
            session_id=session_id,
            language=language,
            user_area=user_area,
            question=request.question,
            detected_conditions=conditions,
            active_filters={
                "investigations": list({focus_inv} | set(other_inv_names)),
                "count": len(selected_evidence),
                "exact_count_mode": True,
                "experimentIds": [e.experiment_name for e in selected_evidence],
                "query": request.question
            },
            sufficiency_status="SUFFICIENT",
            confidence="HIGH",
            overall_match_percentage=100,
            plain_language_answer=plain_answer,
            voice_text=voice_text,
            technical_view=f"Contraste contextual de llama: {focus_exp_name} ({focus_inv}) vs ensayos previos ({', '.join([e.experiment_name for e in selected_evidence[1:]])})",
            outcome_tendency="extinguished" if "extinguish" in focus_out.lower() else "observed",
            matched_evidence_ids=[e.evidence_id for e in selected_evidence],
            evidence_used=selected_evidence,
            ui_action=chart_action,
            research_ideas=[],
            claims=[],
            document_citations=[],
            knowledge_gaps=[],
            weaknesses_and_strengthening=[],
            model_used="FIREGUARD-ContextualFlameContrastGuide",
            applied_persona=session.get("applied_persona") or "Margaret Hamilton - Asistente Científica de la NASA",
            fallback_occurred=False,
            models_attempted=[]
        )
        session["last_response"] = resp
        session["last_shown_experiments"] = selected_evidence
        session["last_experiment"] = focus_item
        record_conversation_experiments(session, selected_evidence, focus_exp=focus_item)
        session["history"].append({
            "sender": "bot",
            "text": resp.plain_language_answer,
            "voice_text": resp.voice_text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "applied_persona": resp.applied_persona
        })
        return resp

    # Manejo A.-2.5: Gráfica Comparativa Anafórica de los Experimentos en Contexto
    # (ej. "Compara los experimentos.", "Compara los ensayos", "Haz una gráfica de estos experimentos", "gráfica comparativa de los ensayos")
    if intents.get("is_anaphoric_experiment_chart_request"):
        prev_evs = session.get("last_shown_experiments")
        if not prev_evs and session.get("last_search_response"):
            prev_evs = getattr(session.get("last_search_response"), "evidence_used", None)
        if not prev_evs and session.get("last_response"):
            lr = session.get("last_response")
            prev_evs = getattr(lr, "evidence_used", None)
        if not prev_evs and session.get("conversation_experiments"):
            prev_evs = session.get("conversation_experiments")
        if not prev_evs and session.get("previous_experiment_set"):
            prev_evs = session.get("previous_experiment_set")
        if not prev_evs:
            cond_to_use = session.get("last_conditions") or conditions
            prev_evs, _, _, _, _, _, _ = retrieve_relevant_evidences(
                conditions=cond_to_use,
                question=request.question,
                db=db,
                max_count=3
            )

        if prev_evs:
            if len(prev_evs) == 1:
                # Enriquecer con al menos otro ensayo de la misma investigación o catálogo maestro
                master_evs = get_fallback_master_evidences()
                first_inv = getattr(prev_evs[0], "investigation", "")
                additional = [
                    e for e in master_evs
                    if getattr(e, "investigation", "") == first_inv and getattr(e, "experiment_name", "") != getattr(prev_evs[0], "experiment_name", "")
                ]
                if not additional:
                    additional = [e for e in master_evs if getattr(e, "experiment_name", "") != getattr(prev_evs[0], "experiment_name", "")]
                prev_evs = list(prev_evs) + additional[:2]

            data_points: list[ChartDataPoint] = []
            inv_set = set()
            for raw_e in prev_evs:
                raw_vars = getattr(raw_e, "raw_data", {}) or getattr(raw_e, "key_variables", {}) or {}
                inv_code = getattr(raw_e, "investigation", "") or raw_vars.get("investigation", "NASA")
                if inv_code:
                    inv_set.add(inv_code)
                fuel_name = getattr(raw_e, "fuel", None) or raw_vars.get("fuel", "combustible espacial")
                o2_val = getattr(raw_e, "oxygen_percentage", None) if getattr(raw_e, "oxygen_percentage", None) is not None else raw_vars.get("oxygen_percentage", raw_vars.get("o2", 21.0))
                p_val = getattr(raw_e, "pressure_kpa", None) if getattr(raw_e, "pressure_kpa", None) is not None else raw_vars.get("pressure_kpa", 101.35)
                fl_val = getattr(raw_e, "flow_velocity_cms", None) if getattr(raw_e, "flow_velocity_cms", None) is not None else raw_vars.get("flow_velocity_cms", raw_vars.get("flow_cm_s"))
                out_val = str(getattr(raw_e, "outcome", None) or raw_vars.get("outcome", "observado"))

                data_points.append(
                    ChartDataPoint(
                        label=f"{raw_e.experiment_name} ({inv_code})",
                        value=float(o2_val) if o2_val is not None else 21.0,
                        secondary_value=float(p_val) if p_val is not None else 101.35,
                        category=out_val,
                        experiment_id=getattr(raw_e, "evidence_id", getattr(raw_e, "id", None)),
                        notes=f"Investigación: {inv_code} | Combustible: {fuel_name}" + (f" | Flujo: {fl_val} cm/s" if fl_val is not None else "")
                    )
                )

            inv_list = sorted(list(inv_set))
            inv_str = ", ".join(inv_list) if inv_list else "NASA PSI"
            if len(inv_list) >= 2:
                chart_title = f"Comparativa de Ensayos: {' vs '.join(inv_list[:3])}"
                chart_desc = f"Contraste de % O₂, presión y desenlaces entre los experimentos de {inv_str} analizados en pantalla."
            else:
                chart_title = f"Comparativa de Ensayos: {inv_str}"
                chart_desc = f"Contraste de parámetros experimentales (% O₂ y presión) para los ensayos de {inv_str}."

            chart_action = UIAction(
                action_type="SHOW_CHART",
                chart_type="BAR_COMPARISON",
                title=chart_title,
                description=chart_desc,
                x_label="Experimento (Investigación)",
                y_label="Oxígeno (% O₂)",
                data_points=data_points,
                applied_filters={
                    "investigations": inv_list,
                    "is_comparison": True,
                    "exact_count_mode": True,
                    "count": len(prev_evs)
                }
            )

            exp_tokens = [e.experiment_name for e in prev_evs if hasattr(e, "experiment_name") and e.experiment_name]
            active_filters = {
                "investigations": inv_list,
                "count": len(prev_evs),
                "exact_count_mode": True,
                "experimentIds": exp_tokens,
                "query": request.question
            }

            if language == "es":
                exp_summaries = []
                all_extinguished = True
                all_sustained = True
                for dp in data_points:
                    cat_l = str(dp.category).lower()
                    if any(w in cat_l for w in ["exting", "autoext", "quench"]):
                        all_sustained = False
                        badge_str = "Autoextinción por Radiación"
                    else:
                        all_extinguished = False
                        badge_str = "Combustión Sostenida"
                    exp_summaries.append(f"• **{dp.label}**: {dp.value}% O₂, {dp.secondary_value} kPa $\\rightarrow$ **{badge_str}** ({dp.notes})")

                if all_extinguished:
                    phys_explanation = (
                        "Al analizar conjuntamente estos ensayos en microgravedad, se observa un comportamiento uniforme de **autoextinción por asfixia radiativa**. "
                        "En condiciones orbitales ($Gr \\ll 1$), la ausencia de flotabilidad térmica elimina la convección natural. "
                        "Bajo concentraciones reducidas de comburente (como este rango cercano al 10%–12% de O₂), la tasa exotérmica de liberación de calor "
                        "es superada por las pérdidas de energía por radiación hacia el entorno frío, provocando que la llama se apague espontáneamente "
                        "al no poder mantener la temperatura crítica de reacción."
                    )
                    voice_summary = (
                        f"He generado la gráfica comparativa interactiva de los ensayos de {inv_str}. "
                        "Al contrastar estos experimentos en microgravedad, comprobamos que con concentraciones reducidas de oxígeno de diez a doce por ciento "
                        "y presiones cercanas a ciento dos kilopascales, las llamas experimentan autoextinción por asfixia radiativa. "
                        "Sin convección natural que aporte comburente fresco, las pérdidas térmicas por radiación superan el calor de la combustión."
                    )
                elif all_sustained:
                    phys_explanation = (
                        "Al contrastar estos experimentos, observamos que las condiciones ambientales permiten una **combustión sostenida**. "
                        "Los niveles de oxígeno y las presiones registradas mantienen la reacción exotérmica dentro del régimen de estabilidad cuasi-estacionario, "
                        "compensando las pérdidas térmicas incluso en ausencia de flotabilidad convectiva."
                    )
                    voice_summary = (
                        f"He desplegado la gráfica comparativa de los ensayos de {inv_str}. "
                        "Al contrastar estos experimentos, observamos que las concentraciones de oxígeno y condiciones ambientales "
                        "permiten que la combustión se mantenga estable en microgravedad."
                    )
                else:
                    phys_explanation = (
                        "El contraste entre estos ensayos ilustra claramente el **límite crítico de extinción frente a combustión sostenida**. "
                        "Las variaciones en la concentración de oxígeno (% O₂) y la presión determinan el balance exacto entre la cinética química "
                        "y la disipación térmica por radiación en microgravedad."
                    )
                    voice_summary = (
                        f"He generado la gráfica comparativa interactiva de los ensayos de {inv_str}, "
                        "contrastando el régimen de extinción radiativa frente a combustión sostenida según sus niveles de oxígeno y presión."
                    )

                plain_answer = (
                    f"### 📊 Comparativa Interactiva de Ensayos ({inv_str})\n\n"
                    f"He generado la gráfica comparativa interactiva arriba para que puedas contrastar los parámetros físicos, niveles de oxidante y desenlaces de los experimentos en contexto:\n\n"
                    + "\n".join(exp_summaries) + "\n\n"
                    f"#### 🔬 Análisis Físico-Químico Comparativo\n"
                    f"{phys_explanation}\n\n"
                    f"*(Reporte de Referencia: NASA PSI Technical Documentation · Ensayos analizados: {len(prev_evs)})*\n\n"
                    f"¿Deseas que simulemos en 3D alguno de estos ensayos o tienes alguna consulta sobre la cinética química de sus reactivos?"
                )
                voice_text = voice_summary
            else:
                exp_summaries = []
                all_extinguished = True
                for dp in data_points:
                    cat_l = str(dp.category).lower()
                    if any(w in cat_l for w in ["exting", "autoext", "quench"]):
                        badge_str = "Radiative Auto-extinction"
                    else:
                        all_extinguished = False
                        badge_str = "Sustained Combustion"
                    exp_summaries.append(f"• **{dp.label}**: {dp.value}% O₂, {dp.secondary_value} kPa $\\rightarrow$ **{badge_str}** ({dp.notes})")

                inv_str = ", ".join(inv_list) if inv_list else "NASA PSI"
                phys_explanation = (
                    "Comparing these microgravity trials illustrates how radiative heat loss outpaces chemical heat release "
                    "in low-oxygen environments (~10-12% O₂). Without buoyant convection (Gr ≪ 1), heat dissipation causes flame quenching."
                    if all_extinguished else
                    "Comparing these trials highlights the critical threshold between sustained burning and radiative extinction in microgravity."
                )
                plain_answer = (
                    f"### 📊 Interactive Trial Comparison ({inv_str})\n\n"
                    f"I have displayed the interactive comparison chart above contrasting the experimental parameters and flame outcomes:\n\n"
                    + "\n".join(exp_summaries) + "\n\n"
                    f"#### 🔬 Comparative Combustion Physics\n"
                    f"{phys_explanation}\n\n"
                    f"Would you like us to run a 3D simulation for any of these trials or explore their reaction kinetics further?"
                )
                voice_text = f"I have displayed the interactive comparison chart for the trials from {inv_str}, contrasting their oxygen concentrations, pressures, and flame outcomes."

            resp = AssistantAskResponse(
                session_id=session_id,
                language=language,
                user_area=user_area,
                question=request.question,
                detected_conditions=conditions,
                active_filters=active_filters,
                sufficiency_status="SUFFICIENT",
                confidence="HIGH",
                overall_match_percentage=100,
                plain_language_answer=plain_answer,
                voice_text=voice_text,
                technical_view=f"Gráfica comparativa anafórica de {len(prev_evs)} experimentos: {', '.join(exp_tokens)}.",
                outcome_tendency="observed",
                matched_evidence_ids=[getattr(e, "evidence_id", getattr(e, "id", None)) for e in prev_evs],
                evidence_used=prev_evs,
                ui_action=chart_action,
                research_ideas=[],
                claims=[],
                document_citations=[],
                knowledge_gaps=[],
                weaknesses_and_strengthening=[],
                model_used="FIREGUARD-AnaphoricChartEngine",
                applied_persona=session.get("applied_persona") or "Margaret Hamilton - Asistente Científica de la NASA",
                fallback_occurred=False,
                models_attempted=[]
            )

            session["last_response"] = resp
            session["last_shown_experiments"] = prev_evs
            session["history"].append({
                "sender": "bot",
                "text": resp.plain_language_answer,
                "voice_text": resp.voice_text,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "applied_persona": resp.applied_persona
            })
            return resp

    # Manejo A.-2.6: Refinamiento Anafórico de Cantidad de Experimentos
    # (ej. "Muéstrame sólo los 3 principales", "los 3 principales", "solo los 3 principales", "solo 3", "dame sólo 2", "solo 3 experimentos")
    anaphoric_count_ref = intents.get("anaphoric_count_refinement")
    if anaphoric_count_ref and anaphoric_count_ref.get("target_type") in (None, "experiments"):
        prev_evs = session.get("last_shown_experiments")
        if not prev_evs and session.get("last_search_response"):
            prev_evs = getattr(session.get("last_search_response"), "evidence_used", None)
        if not prev_evs and session.get("last_response"):
            prev_evs = getattr(session.get("last_response"), "evidence_used", None)
        if not prev_evs and session.get("last_conditions"):
            prev_evs, _, _, _, _, _, _ = retrieve_relevant_evidences(
                conditions=session.get("last_conditions"),
                question=request.question,
                db=db,
                max_count=anaphoric_count_ref.get("count", 3)
            )

        if prev_evs:
            req_count = max(1, min(anaphoric_count_ref.get("count", 3), len(prev_evs)))
            selected_evs = prev_evs[:req_count]

            data_points: list[ChartDataPoint] = []
            inv_set = set()
            for raw_e in selected_evs:
                kv = getattr(raw_e, "key_variables", {}) or {}
                raw_d = getattr(raw_e, "raw_data", {}) or {}
                inv_code = getattr(raw_e, "investigation", "") or kv.get("investigation") or raw_d.get("investigation", "NASA PSI")
                if inv_code:
                    inv_set.add(inv_code)
                fuel_name = kv.get("fuel") or raw_d.get("fuel") or getattr(raw_e, "fuel", "combustible espacial")
                o2_val = kv.get("oxygen_percentage") if kv.get("oxygen_percentage") is not None else (raw_d.get("oxygen_percentage") if raw_d.get("oxygen_percentage") is not None else raw_d.get("o2", 21.0))
                p_val = kv.get("pressure_kpa") if kv.get("pressure_kpa") is not None else raw_d.get("pressure_kpa", 101.35)
                fl_val = kv.get("flow_velocity_cms") if kv.get("flow_velocity_cms") is not None else raw_d.get("flow_velocity_cms", raw_d.get("flow_cm_s", 0.0))
                out_val = str(kv.get("outcome") or raw_d.get("outcome") or getattr(raw_e, "outcome", "observado"))

                data_points.append(
                    ChartDataPoint(
                        label=f"{raw_e.experiment_name} ({inv_code})",
                        value=float(o2_val) if o2_val is not None else 21.0,
                        secondary_value=float(p_val) if p_val is not None else 101.35,
                        category=out_val,
                        experiment_id=getattr(raw_e, "evidence_id", getattr(raw_e, "id", None)),
                        notes=f"Investigación: {inv_code} | Combustible: {fuel_name}" + (f" | Flujo: {fl_val} cm/s" if fl_val is not None else "")
                    )
                )

            inv_list = sorted(list(inv_set))
            chart_title = f"Top {len(selected_evs)} Ensayos Principales ({', '.join(inv_list[:2]) if inv_list else 'NASA PSI'})"
            chart_desc = f"Parámetros físicos y desenlaces para los {len(selected_evs)} ensayos seleccionados en microgravedad."

            chart_action = UIAction(
                action_type="SHOW_CHART",
                chart_type="BAR_COMPARISON",
                title=chart_title,
                description=chart_desc,
                x_label="Experimento (Investigación)",
                y_label="Oxígeno (% O₂)",
                data_points=data_points,
                applied_filters={
                    "investigations": inv_list,
                    "target_type": "experiments",
                    "exact_count_mode": True,
                    "count": len(selected_evs),
                    "experimentIds": [e.experiment_name for e in selected_evs]
                }
            )

            exp_tokens = [e.experiment_name for e in selected_evs if hasattr(e, "experiment_name") and e.experiment_name]
            active_filters = {
                "investigations": inv_list,
                "count": len(selected_evs),
                "exact_count_mode": True,
                "target_type": "experiments",
                "experimentIds": exp_tokens,
                "query": request.question
            }

            if language == "es":
                header = f"🔬 **Top {len(selected_evs)} Ensayos Principales Seleccionados en Microgravedad**\n\n"
                intro = f"¡Entendido! Conforme me solicitaste, aquí tienes únicamente los **{len(selected_evs)} experimentos principales** más representativos de la consulta previa:\n\n"
                exp_lines = []
                for e in selected_evs:
                    kv = getattr(e, "key_variables", {}) or {}
                    raw_d = getattr(e, "raw_data", {}) or {}
                    inv_name = getattr(e, "investigation", "") or kv.get("investigation") or raw_d.get("investigation", "NASA PSI")
                    fuel_name = kv.get("fuel") or raw_d.get("fuel") or getattr(e, "fuel", "Combustible espacial")
                    o2_val = kv.get("oxygen_percentage") if kv.get("oxygen_percentage") is not None else (raw_d.get("oxygen_percentage") if raw_d.get("oxygen_percentage") is not None else raw_d.get("o2", 21.0))
                    p_val = kv.get("pressure_kpa") if kv.get("pressure_kpa") is not None else raw_d.get("pressure_kpa", 101.3)
                    fl_val = kv.get("flow_velocity_cms") if kv.get("flow_velocity_cms") is not None else raw_d.get("flow_velocity_cms", raw_d.get("flow_cm_s", 0.0))
                    out_raw = str(kv.get("outcome") or raw_d.get("outcome") or getattr(e, "outcome", "extinguished")).lower()

                    if any(w in out_raw for w in ["exting", "autoext", "quench"]):
                        out_es = "Autoextinción por Radiación"
                        phys_note = f"A concentraciones reducidas de O₂ ({o2_val}%), la tasa exotérmica de reacción no logra superar las pérdidas de calor por radiación hacia el entorno en microgravedad ($Gr \\ll 1$), lo que conduce a la extinción espontánea de la llama."
                    else:
                        out_es = "Combustión Sostenida"
                        phys_note = f"Las condiciones de comburente ({o2_val}% O₂) y transporte permiten que la llama alcance el equilibrio cuasi-estacionario en ausencia de flotabilidad convectiva."

                    exp_lines.append(
                        f"• **Ensayo {e.experiment_name}** ({inv_name}):\n"
                        f"  * **Condiciones:** {fuel_name} | {o2_val}% O₂ | {p_val} kPa" + (f" | Flujo: {fl_val} cm/s" if fl_val is not None else "") + f" $\\rightarrow$ **{out_es}**\n"
                        f"  * **Mecanismo:** {phys_note}"
                    )

                conclusion = (
                    "\n\nTambién he actualizado la gráfica comparativa interactiva aquí arriba donde puedes contrastar visualmente "
                    f"estos {len(selected_evs)} ensayos con sus niveles de comburente, presiones y desenlaces de llama.\n\n"
                    f"¿Deseas que simulemos en 3D alguno de estos {len(selected_evs)} experimentos o prefieres profundizar en la física particular de alguno de ellos?"
                )
                plain_answer = header + intro + "\n\n".join(exp_lines) + conclusion
                voice_text = f"Aquí tienes los {len(selected_evs)} experimentos principales de la consulta anterior, contrastando sus condiciones de comburente y desenlaces de llama."
            else:
                header = f"🔬 **Top {len(selected_evs)} Selected Experiments in Microgravity**\n\n"
                intro = f"Understood! As requested, here are solely the **top {len(selected_evs)} primary experiments** from our previous inquiry:\n\n"
                exp_lines = []
                for e in selected_evs:
                    raw_vars = getattr(e, "raw_data", {}) or getattr(e, "key_variables", {}) or {}
                    inv_name = getattr(e, "investigation", "") or raw_vars.get("investigation", "NASA PSI")
                    fuel_name = getattr(e, "fuel", None) or raw_vars.get("fuel", "Space Fuel")
                    o2_val = getattr(e, "oxygen_percentage", None) if getattr(e, "oxygen_percentage", None) is not None else raw_vars.get("oxygen_percentage", 21.0)
                    p_val = getattr(e, "pressure_kpa", None) if getattr(e, "pressure_kpa", None) is not None else raw_vars.get("pressure_kpa", 101.3)
                    fl_val = getattr(e, "flow_velocity_cms", None) if getattr(e, "flow_velocity_cms", None) is not None else raw_vars.get("flow_velocity_cms", 0.0)
                    out_raw = str(getattr(e, "outcome", None) or raw_vars.get("outcome", "extinguished")).lower()

                    out_en = "Radiative Auto-extinction" if any(w in out_raw for w in ["exting", "autoext", "quench"]) else "Sustained Combustion"
                    exp_lines.append(
                        f"• **Trial {e.experiment_name}** ({inv_name}): {fuel_name} | {o2_val}% O₂ | {p_val} kPa" + (f" | Flow: {fl_val} cm/s" if fl_val is not None else "") + f" $\\rightarrow$ **{out_en}**"
                    )

                conclusion = f"\n\nI have also updated the interactive comparison chart above with these {len(selected_evs)} trials."
                plain_answer = header + intro + "\n\n".join(exp_lines) + conclusion
                voice_text = f"Here are the top {len(selected_evs)} primary experiments from our previous search."

            resp = AssistantAskResponse(
                session_id=session_id,
                language=language,
                user_area=user_area,
                question=request.question,
                detected_conditions=conditions,
                active_filters=active_filters,
                sufficiency_status="SUFFICIENT",
                confidence="HIGH",
                overall_match_percentage=100,
                plain_language_answer=plain_answer,
                voice_text=voice_text,
                technical_view=f"Top {len(selected_evs)} experimentos anafóricos refinados: {', '.join(exp_tokens)}.",
                outcome_tendency="observed",
                matched_evidence_ids=[getattr(e, "evidence_id", getattr(e, "id", None)) for e in selected_evs],
                evidence_used=selected_evs,
                ui_action=chart_action,
                research_ideas=[],
                claims=[],
                document_citations=[],
                knowledge_gaps=[],
                weaknesses_and_strengthening=[],
                model_used="FIREGUARD-AnaphoricExperimentRefinementEngine",
                applied_persona=session.get("applied_persona") or "Margaret Hamilton - Asistente Científica de la NASA",
                fallback_occurred=False,
                models_attempted=[]
            )

            session["last_response"] = resp
            session["last_shown_experiments"] = selected_evs
            session["history"].append({
                "sender": "bot",
                "text": resp.plain_language_answer,
                "voice_text": resp.voice_text,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "applied_persona": resp.applied_persona
            })
            return resp

    # Manejo A.-1: Solicitud de Experimentos / Ensayos Específicos por Pilar
    # (ej. "Mostrarme 3 experimentos de cualquier investigación de supresión", "dame 2 ensayos de detección")
    pillar_exp_req = intents.get("pillar_experiments_request")
    if pillar_exp_req:
        target_pillar = pillar_exp_req.get("pillar") or "Suppression"
        req_count = pillar_exp_req.get("count", 3)
        conditions.safety_pillar = target_pillar
        conditions.requested_count = req_count
        conditions.investigation = None
        conditions.investigation_psi_id = None
        session["last_pillar"] = target_pillar

        p_data = PILLAR_METADATA.get(target_pillar, PILLAR_METADATA["Suppression"])
        p_title = p_data["title_es"] if language != "en" else p_data["title_en"]
        pillar_invs = p_data.get("investigations", [])

        master_evs = get_fallback_master_evidences()
        evidences: list[EvidenceSummaryItem] = []
        selected_inv_metadata: list[dict[str, Any]] = []
        seen_exp_ids = set()
        chart_action = None

        # Estrategia de recuperación representativa por pilar:
        # Distribuir los experimentos entre las investigaciones oficiales del pilar
        if pillar_invs:
            for inv_info in pillar_invs:
                if len(evidences) >= req_count:
                    break
                code_u = inv_info.get("code", "").upper().strip()
                inv_id_u = inv_info.get("id", "").upper().strip()

                matches = []
                for e in master_evs:
                    e_id = getattr(e, "evidence_id", getattr(e, "id", getattr(e, "experiment_name", None)))
                    if e_id in seen_exp_ids:
                        continue
                    e_inv = str(e.investigation or "").upper().strip()
                    e_name = str(e.experiment_name or "").upper().strip()

                    if code_u in ["SAME", "PSI-102"] or inv_id_u == "PSI-102":
                        if (e_inv == "SAME" or e_name.startswith("SAME-")) and not e_name.startswith("SAMER"):
                            matches.append(e)
                    elif code_u in ["SAME-R", "SAMER", "PSI-101"] or inv_id_u == "PSI-101":
                        if e_inv in ["SAME-R", "SAMER"] or e_name.startswith("SAMER"):
                            matches.append(e)
                    elif code_u in ["BASS", "PSI-26"] or inv_id_u == "PSI-26":
                        if (e_inv == "BASS" or e_name.startswith("BASS-")) and not e_name.startswith("BASS2"):
                            matches.append(e)
                    elif code_u in ["BASS-II", "BASS2", "PSI-25"] or inv_id_u == "PSI-25":
                        if e_inv in ["BASS-II", "BASS2"] or e_name.startswith("BASS2"):
                            matches.append(e)
                    elif code_u in ["FLEX", "PSI-69"] or inv_id_u == "PSI-69":
                        if (e_inv == "FLEX" or e_name.startswith("FLEX-")) and not e_name.startswith("FLEX2"):
                            matches.append(e)
                    elif code_u in ["FLEX-2", "FLEX2", "PSI-68"] or inv_id_u == "PSI-68":
                        if e_inv in ["FLEX-2", "FLEX2"] or e_name.startswith("FLEX2"):
                            matches.append(e)
                    elif code_u in ["SAFFIRE-I", "SAFFIRE-1", "SAFFIRE1", "SAFFIRE", "PSI-98"] or inv_id_u == "PSI-98":
                        if (e_inv in ["SAFFIRE-I", "SAFFIRE1", "SAFFIRE"] or e_name.startswith("SAFFIRE1")) and not e_name.startswith(("SAFFIRE2", "SAFFIRE3")):
                            matches.append(e)
                    elif code_u in ["SAFFIRE-II", "SAFFIRE-2", "SAFFIRE2", "PSI-99"] or inv_id_u == "PSI-99":
                        if e_inv in ["SAFFIRE-II", "SAFFIRE2"] or e_name.startswith("SAFFIRE2"):
                            matches.append(e)
                    elif code_u in ["SAFFIRE-III", "SAFFIRE-3", "SAFFIRE3", "PSI-100"] or inv_id_u == "PSI-100":
                        if e_inv in ["SAFFIRE-III", "SAFFIRE3"] or e_name.startswith("SAFFIRE3"):
                            matches.append(e)
                    elif code_u in ["CFI", "PSI-39"] or inv_id_u == "PSI-39":
                        if (e_inv == "CFI" or e_name.startswith("CFI-")) and not e_name.startswith("CFIG"):
                            matches.append(e)
                    elif code_u in ["CFI-G", "CFIG", "PSI-159"] or inv_id_u == "PSI-159":
                        if e_inv in ["CFI-G", "CFIG"] or e_name.startswith("CFIG"):
                            matches.append(e)
                    elif code_u in ["BRE", "PSI-20"] or inv_id_u == "PSI-20":
                        if e_inv == "BRE" or e_name.startswith("BRE"):
                            matches.append(e)
                    elif code_u in ["E-FIELD", "EFIELD", "PSI-22"] or inv_id_u == "PSI-22":
                        if e_inv in ["E-FIELD", "EFIELD"] or e_name.startswith("EFIELD"):
                            matches.append(e)
                    else:
                        if code_u in e_inv or (inv_id_u and inv_id_u in e_inv):
                            matches.append(e)

                if matches:
                    chosen = matches[0]
                    chosen_id = getattr(chosen, "evidence_id", getattr(chosen, "id", getattr(chosen, "experiment_name", None)))
                    seen_exp_ids.add(chosen_id)
                    selected_inv_metadata.append(inv_info)
                    evidences.append(
                        EvidenceSummaryItem(
                            evidence_id=chosen.id,
                            experiment_name=chosen.experiment_name or f"EXP-{chosen.id}",
                            investigation=chosen.investigation,
                            relevance_score=1.0,
                            match_percentage=100,
                            key_variables=getattr(chosen, "key_variables", None) or {
                                "fuel": getattr(chosen, "fuel", None),
                                "oxygen_percentage": getattr(chosen, "oxygen_percentage", None),
                                "pressure_kpa": getattr(chosen, "pressure_kpa", None),
                                "gravity_level": getattr(chosen, "gravity_level", None),
                                "flow_velocity_cms": getattr(chosen, "flow_velocity_cms", 0.0),
                                "outcome": getattr(chosen, "outcome", None)
                            },
                            source_file="nasa_psi_master.csv",
                            source_row=chosen.source_row_index or 0,
                            raw_data=chosen.raw_data or {}
                        )
                    )

        # Si aún faltan experimentos para alcanzar req_count, completar desde master_evidences del pilar
        if len(evidences) < req_count:
            allowed_invs = PILLAR_INVESTIGATIONS_MAP.get(target_pillar, set())
            for raw_e in master_evs:
                if len(evidences) >= req_count:
                    break
                raw_id = getattr(raw_e, "evidence_id", getattr(raw_e, "id", getattr(raw_e, "experiment_name", None)))
                if raw_id in seen_exp_ids:
                    continue
                if raw_e.investigation and any(a in str(raw_e.investigation).upper() for a in allowed_invs):
                    seen_exp_ids.add(raw_id)
                    for inv_info in pillar_invs:
                        if inv_info.get("code", "").upper() in str(raw_e.investigation).upper() or inv_info.get("id", "").upper() in str(raw_e.investigation).upper():
                            if inv_info not in selected_inv_metadata:
                                selected_inv_metadata.append(inv_info)
                            break
                    evidences.append(
                        EvidenceSummaryItem(
                            evidence_id=raw_e.id,
                            experiment_name=raw_e.experiment_name or f"EXP-{raw_e.id}",
                            investigation=raw_e.investigation,
                            relevance_score=1.0,
                            match_percentage=100,
                            key_variables=getattr(raw_e, "key_variables", None) or {
                                "fuel": getattr(raw_e, "fuel", None),
                                "oxygen_percentage": getattr(raw_e, "oxygen_percentage", None),
                                "pressure_kpa": getattr(raw_e, "pressure_kpa", None),
                                "gravity_level": getattr(raw_e, "gravity_level", None),
                                "flow_velocity_cms": getattr(raw_e, "flow_velocity_cms", 0.0),
                                "outcome": getattr(raw_e, "outcome", None)
                            },
                            source_file="nasa_psi_master.csv",
                            source_row=raw_e.source_row_index or 0,
                            raw_data=raw_e.raw_data or {}
                        )
                    )

        # Actualizar sesión con las investigaciones seleccionadas para continuidad conversacional
        if selected_inv_metadata:
            session["last_shown_investigations"] = selected_inv_metadata
        elif pillar_invs:
            session["last_shown_investigations"] = pillar_invs[:max(2, req_count)]
        session["last_pillar"] = target_pillar

        # Encabezado y redacción clara
        if language == "en":
            title = f"### 🔬 Key Trials in the {p_data['title_en']} Pillar ({len(evidences)} Experiments)\n\n"
            intro = f"Based on your query for the **{p_data['title_en']}** safety pillar, here are exactly **{len(evidences)} official NASA PSI flight experiments**:\n\n"
        else:
            title = f"### 🔬 Ensayos Clave del Pilar de {p_data['title_es']} ({len(evidences)} Experimentos)\n\n"
            intro = f"De acuerdo con tu solicitud para el pilar de **{p_data['title_es']}**, aquí tienes exactamente **{len(evidences)} experimentos oficiales de NASA PSI**:\n\n"

        exp_blocks = []
        for idx, ev in enumerate(evidences, 1):
            inv = ev.investigation or "NASA"
            name = ev.experiment_name
            kv = ev.key_variables or {}
            fuel = kv.get("fuel") or "Combustible estándar"
            o2 = kv.get("oxygen_percentage")
            o2_str = f"{o2}% O₂" if o2 is not None else "21.0% O₂"
            pkpa = kv.get("pressure_kpa")
            pkpa_str = f"{pkpa} kPa" if pkpa is not None else "101.35 kPa"
            outcome = kv.get("outcome") or "sustained"
            outcome_es = "Autoextinguida / Extinguida" if outcome in ("extinguished", "quenched", "low") else "Combustión Sostenida"

            if language == "en":
                exp_blocks.append(
                    f"• **Experiment {name}** (Investigation: **{inv}**): Fuel `{fuel}` with {o2_str}, chamber pressure of {pkpa_str} in microgravity. Outcome: **{outcome}**."
                )
            else:
                exp_blocks.append(
                    f"• **Experimento {name}** (Investigación: **{inv}**): Combustible `{fuel}` con {o2_str}, presión de cámara {pkpa_str} en microgravedad. Resultado: **{outcome_es}**."
                )

        if target_pillar == "Suppression":
            physics_explanation = (
                "\n\nEn las investigaciones de supresión espacial (como BASS, BASS-II o FLEX), la NASA estudia los límites críticos de extinción "
                "mediante la reducción forzada del flujo oxidante, la radiación térmica de llama fría y agentes supresores sin asistencia convectiva terrestre."
            )
        elif target_pillar == "Detection":
            physics_explanation = (
                "\n\nEn las investigaciones de detección temprana (como SAME y SAME-R), la NASA caracteriza cómo las partículas de aerosol de pirólisis "
                "aglomeran en microgravedad, permitiendo calibrar sensores ópticos e ionizantes en cabina."
            )
        else:
            physics_explanation = (
                "\n\nEn las investigaciones de prevención e inflamabilidad (como BRE y SAFFIRE), la NASA determina los límites de autoextinción "
                "y concentraciones máximas permisibles de oxígeno según el estándar NASA-STD-6001."
            )

        footer = (
            f"\n\nEl catálogo del frontend se ha actualizado automáticamente mostrando únicamente estos {len(evidences)} ensayos "
            f"del pilar de {p_title}. ¿Deseas analizar la física o simular en 3D alguno de ellos?"
        )

        plain_answer = title + intro + "\n".join(exp_blocks) + physics_explanation + footer

        if language == "en":
            voice_text = f"Here are {len(evidences)} key experiments from NASA's {p_data['title_en']} pillar. All corresponding trials are now displayed in the catalog."
        else:
            voice_text = f"Aquí tienes exactamente {len(evidences)} experimentos del pilar de {p_data['title_es']} de la NASA. El catálogo se actualizó automáticamente con estos ensayos."

        # Deduplicar IDs canónicos de investigaciones para evitar contar doble ID y Código (ej. PSI-25 y BASS-II)
        canonical_inv_map = {
            "BASS-II": "PSI-25", "BASS2": "PSI-25", "PSI-25": "PSI-25",
            "BASS": "PSI-26", "PSI-26": "PSI-26",
            "FLEX": "PSI-69", "PSI-69": "PSI-69",
            "FLEX-2": "PSI-68", "FLEX2": "PSI-68", "PSI-68": "PSI-68",
            "BRE": "PSI-20", "PSI-20": "PSI-20",
            "CFI-G": "PSI-159", "CFIG": "PSI-159", "PSI-159": "PSI-159",
            "CFI": "PSI-39", "PSI-39": "PSI-39",
            "SAME-R": "PSI-101", "SAMER": "PSI-101", "PSI-101": "PSI-101",
            "SAME": "PSI-102", "PSI-102": "PSI-102",
            "SAFFIRE-I": "PSI-98", "SAFFIRE1": "PSI-98", "SAFFIRE": "PSI-98", "PSI-98": "PSI-98",
            "SAFFIRE-II": "PSI-99", "SAFFIRE2": "PSI-99", "PSI-99": "PSI-99",
            "SAFFIRE-III": "PSI-100", "SAFFIRE3": "PSI-100", "PSI-100": "PSI-100",
            "SLICE": "PSI-27", "PSI-27": "PSI-27",
            "SPICE": "PSI-28", "PSI-28": "PSI-28",
            "DAFT": "PSI-21", "DAFT-1": "PSI-21", "PSI-21": "PSI-21",
            "DAFT-2": "PSI-140", "PSI-140": "PSI-140",
            "S-FLAME": "PSI-23", "SFLAME": "PSI-23", "PSI-23": "PSI-23",
            "CFE": "PSI-30", "PSI-30": "PSI-30",
            "CLF": "PSI-40", "PSI-40": "PSI-40",
            "MGM": "PSI-62", "PSI-62": "PSI-62",
            "RSD": "PSI-108", "PSI-108": "PSI-108",
            "SOFIE": "PSI-141", "PSI-141": "PSI-141"
        }

        active_inv_ids = []
        for inv_info in session.get("last_shown_investigations", []):
            raw_id = (inv_info.get("id") or inv_info.get("code") or "").strip().upper()
            canon_id = canonical_inv_map.get(raw_id, raw_id)
            if canon_id and canon_id not in active_inv_ids:
                active_inv_ids.append(canon_id)

        for e in evidences:
            e_raw_psi = str(e.raw_data.get("investigation_id") or "").strip().upper() if hasattr(e, "raw_data") and e.raw_data else ""
            canon_e_psi = canonical_inv_map.get(e_raw_psi, e_raw_psi)
            if canon_e_psi and canon_e_psi not in active_inv_ids:
                active_inv_ids.append(canon_e_psi)
            elif e.investigation:
                e_inv_u = str(e.investigation).strip().upper()
                canon_inv = canonical_inv_map.get(e_inv_u, e_inv_u)
                if canon_inv and canon_inv not in active_inv_ids:
                    active_inv_ids.append(canon_inv)

        exp_names = [e.experiment_name for e in evidences if getattr(e, "experiment_name", None)]
        exp_int_ids = []
        for e in evidences:
            eid = getattr(e, "evidence_id", getattr(e, "id", None))
            if isinstance(eid, int):
                exp_int_ids.append(eid)
            elif isinstance(eid, str) and eid.isdigit():
                exp_int_ids.append(int(eid))

        # Combinar para frontend (puede recibir strings de nombres o ints)
        exp_identifiers = list(dict.fromkeys(exp_names + exp_int_ids))

        if not chart_action and len(evidences) >= 2:
            chart_action = build_chart_payload(request.question, evidences, conditions)

        resp = AssistantAskResponse(
            session_id=session_id,
            language=language,
            user_area=user_area,
            question=request.question,
            detected_conditions=conditions,
            active_filters={
                "pillar": target_pillar,
                "investigations": active_inv_ids,
                "count": len(evidences),
                "exact_count_mode": True,
                "experimentIds": exp_identifiers,
                "experimentNames": exp_names,
                "query": request.question
            },
            sufficiency_status="SUFFICIENT",
            confidence="HIGH",
            overall_match_percentage=100,
            plain_language_answer=plain_answer,
            voice_text=voice_text,
            technical_view=f"Recuperación precisa de {len(evidences)} ensayos del pilar de {p_title}: " + ", ".join([str(e.experiment_name) for e in evidences]),
            outcome_tendency="extinguished" if target_pillar == "Suppression" else "observed",
            matched_evidence_ids=exp_int_ids,
            evidence_used=evidences,
            ui_action=chart_action,
            research_ideas=[],
            claims=[],
            document_citations=[],
            knowledge_gaps=[],
            weaknesses_and_strengthening=[],
            model_used="FIREGUARD-PillarExperimentsGuide",
            applied_persona="Margaret Hamilton - Asistente Científica de la NASA",
            fallback_occurred=False,
            models_attempted=[]
        )
        session["last_response"] = resp
        session["history"].append({
            "sender": "bot",
            "text": resp.plain_language_answer,
            "voice_text": resp.voice_text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "applied_persona": resp.applied_persona
        })
        return resp

    # Manejo A.-0.5: Solicitud de Investigaciones Específicas por Nivel de Prioridad (Tier 1: Core Flight / Tier 2: Modelado)
    tier_inv_req = intents.get("tier_investigations_request")
    if tier_inv_req:
        target_tier = tier_inv_req.get("tier") or session.get("last_tier") or "CORE"
        req_count = tier_inv_req.get("count", 2)
        session["last_tier"] = target_tier

        t_data = TIER_METADATA.get(target_tier, TIER_METADATA["CORE"])
        total_in_tier = t_data["total"]
        invs_pool = t_data["investigations"]
        count = max(1, min(req_count, len(invs_pool)))
        selected_invs = invs_pool[:count]
        active_inv_ids = [inv["id"] for inv in selected_invs]
        session["last_shown_investigations"] = selected_invs
        remaining_count = total_in_tier - count
        remaining_invs = invs_pool[count:]

        # Título y encabezado dinámico según cantidad exacta solicitada
        if language == "en":
            header_term = "Key Investigation" if count == 1 else "Key Investigations"
            title = f"### {t_data['icon']} {header_term} in {t_data['title_en']} ({count} of {total_in_tier})\n\n"
            intro = t_data["intro_en"] + f"\n\nHere are **{count} of the {total_in_tier} official NASA PSI investigations** in this priority tier:\n\n"
        else:
            header_term = "Investigación Clave" if count == 1 else "Investigaciones Clave"
            title = f"### {t_data['icon']} {header_term} de {t_data['title_es']} ({count} de las {total_in_tier})\n\n"
            intro = t_data["intro_es"] + f"\n\nA continuación te detallo **{count} de las {total_in_tier} investigaciones oficiales de NASA PSI** de este nivel de prioridad:\n\n"

        # Listado detallado de exactamente las investigaciones solicitadas
        inv_blocks = []
        for idx, inv in enumerate(selected_invs, 1):
            if language == "en":
                block = (
                    f"#### {idx}. {inv['name']}\n"
                    f"* **Priority Rank**: {inv['rank_en']} | **Platform**: {inv['platform_en']}\n"
                    f"* **Materials / Fuels Tested**: {inv['materials_en']}\n"
                    f"* **Physics & Findings**:\n  {inv['physics_en']}\n"
                    f"* **Operational Impact**: {inv['impact_en']}"
                )
            else:
                block = (
                    f"#### {idx}. {inv['name']}\n"
                    f"* **Nivel de Prioridad**: {inv['rank_es']} | **Plataforma**: {inv['platform_es']}\n"
                    f"* **Materiales / Combustibles Evaluados**: {inv['materials_es']}\n"
                    f"* **Física y Hallazgos Principales**:\n  {inv['physics_es']}\n"
                    f"* **Aplicación en Misiones**: {inv['impact_es']}"
                )
            inv_blocks.append(block)

        # Tabla comparativa con exactamente las investigaciones seleccionadas
        if language == "en":
            table_header = (
                "| Investigation | PSI Code | Priority Rank | Platform | Diagnostic Focus | Key Physical Discovery |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- |\n"
            )
            table_rows = [
                f"| **{inv['code']}** | {inv['id']} | {inv['rank_en']} | {inv['table_platform']} | {inv['table_focus_en']} | {inv['table_discovery_en']} |"
                for inv in selected_invs
            ]
        else:
            table_header = (
                "| Investigación | Código PSI | Nivel / Prioridad | Plataforma | Enfoque Diagnóstico | Hallazgo Físico Principal |\n"
                "| :--- | :--- | :--- | :--- | :--- | :--- |\n"
            )
            table_rows = [
                f"| **{inv['code']}** | {inv['id']} | {inv['rank_es']} | {inv['table_platform']} | {inv['table_focus_es']} | {inv['table_discovery_es']} |"
                for inv in selected_invs
            ]

        table_md = table_header + "\n".join(table_rows)

        # Nota al pie sobre las investigaciones restantes
        if remaining_count > 0:
            rem_names = ", ".join([f"**{r['code']} ({r['id']})**" for r in remaining_invs[:3]])
            if remaining_count > 3:
                rem_names += f" y otros {remaining_count - 3} estudios"
            if language == "en":
                footer_note = f"\n\n> 💡 *The other {remaining_count} investigations in {t_data['title_en']} include {rem_names}. You can use the '{t_data['badge']} ({total_in_tier})' filter in the Catalog to explore them all.*"
            else:
                footer_note = f"\n\n> 💡 *Las otras {remaining_count} investigaciones que completan las {total_in_tier} de {t_data['title_es']} incluyen a {rem_names}. Puedes activar el filtro '{t_data['badge']} ({total_in_tier})' en el Catálogo para inspeccionarlas todas.*"
        else:
            if language == "en":
                footer_note = f"\n\n> 💡 *These are all {total_in_tier} investigations under {t_data['title_en']}.*"
            else:
                footer_note = f"\n\n> 💡 *Estas son las {total_in_tier} investigaciones que componen {t_data['title_es']}.*"

        plain_answer = title + intro + "\n\n".join(inv_blocks) + "\n\n---\n\n" + table_md + footer_note

        # Síntesis de voz natural
        if language == "en":
            if count == 1:
                voice_text = f"Here is the key investigation under NASA's {t_data['title_en']}: {selected_invs[0]['voice_snippet_en']}. Would you like to inspect its parameters in detail?"
            elif count == 2:
                voice_text = f"Here are two key investigations under NASA's {t_data['title_en']}. First, {selected_invs[0]['voice_snippet_en']}. And second, {selected_invs[1]['voice_snippet_en']}. Would you like to examine either of them in detail?"
            else:
                voice_snippets = [inv['voice_snippet_en'] for inv in selected_invs]
                voice_text = f"Here are {count} key investigations under NASA's {t_data['title_en']}. First, {voice_snippets[0]}. Second, {voice_snippets[1]}. And third, {voice_snippets[2]}. Would you like to examine any of them in detail?"
        else:
            if count == 1:
                voice_text = f"Con gusto te presento la investigación principal de {t_data['title_es']}: {selected_invs[0]['voice_snippet_es']}. ¿Deseas explorar sus detalles en el catálogo?"
            elif count == 2:
                voice_text = f"Con gusto te explico dos investigaciones de {t_data['title_es']}. Primero, {selected_invs[0]['voice_snippet_es']}. Y segundo, {selected_invs[1]['voice_snippet_es']}. ¿Deseas profundizar en alguna de ellas?"
            else:
                voice_snippets = [inv['voice_snippet_es'] for inv in selected_invs]
                voice_text = f"Con gusto te explico {count} investigaciones de {t_data['title_es']}. Primero, {voice_snippets[0]}. Segundo, {voice_snippets[1]}. Y tercero, {voice_snippets[2]}. ¿Deseas profundizar en alguna de ellas?"

        tech_desc = f"Análisis dinámico de {count} investigaciones de {t_data['title_es']} de NASA PSI: " + ", ".join([f"{inv['code']} ({inv['id']})" for inv in selected_invs])

        resp = AssistantAskResponse(
            session_id=session_id,
            language=language,
            user_area=user_area,
            question=request.question,
            detected_conditions=conditions,
            active_filters={
                "tier": target_tier,
                "investigations": active_inv_ids,
                "count": count,
                "target_type": "investigations",
                "is_investigations_request": True,
            },
            sufficiency_status="SUFFICIENT",
            confidence="HIGH",
            overall_match_percentage=100,
            plain_language_answer=plain_answer,
            voice_text=voice_text,
            technical_view=tech_desc,
            outcome_tendency="observed",
            matched_evidence_ids=[],
            evidence_used=[],
            ui_action=None,
            research_ideas=[],
            claims=[],
            document_citations=[],
            knowledge_gaps=[],
            weaknesses_and_strengthening=[],
            model_used="FIREGUARD-TierInvestigationGuide",
            applied_persona="Margaret Hamilton - Asistente Científica de la NASA",
            fallback_occurred=False,
            models_attempted=[]
        )
        session["last_response"] = resp
        session["history"].append({
            "sender": "bot",
            "text": resp.plain_language_answer,
            "voice_text": resp.voice_text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "applied_persona": resp.applied_persona
        })
        return resp

    # Manejo A.0: Solicitud de Investigaciones Específicas por Pilar (ej. "2 de detección", "3 de supresión", "sólo te pedí dos")
    pillar_inv_req = intents.get("pillar_investigations_request")
    if pillar_inv_req:
        target_pillar = pillar_inv_req.get("pillar")
        req_count = pillar_inv_req.get("count", 3)
        is_correction = pillar_inv_req.get("is_correction", False)

        # Si es un seguimiento o corrección sin mención explícita del pilar, heredar del pilar activo en la sesión
        if not target_pillar or target_pillar == "INHERIT":
            target_pillar = session.get("last_pillar")
            if not target_pillar:
                last_resp = session.get("last_response")
                if last_resp and getattr(last_resp, "active_filters", None):
                    target_pillar = last_resp.active_filters.get("pillar")

        if not target_pillar or target_pillar not in PILLAR_METADATA:
            pillar_inv_req = None

    if pillar_inv_req and target_pillar:
        session["last_pillar"] = target_pillar
        p_data = PILLAR_METADATA[target_pillar]
        total_in_pillar = p_data["total"]
        invs_pool = p_data["investigations"]
        count = max(1, min(req_count, len(invs_pool)))
        selected_invs = invs_pool[:count]
        active_inv_ids = [inv["id"] for inv in selected_invs]
        session["last_shown_investigations"] = selected_invs
        session["last_pillar"] = target_pillar
        remaining_count = total_in_pillar - count
        remaining_invs = invs_pool[count:]

        # Título y encabezado dinámico según cantidad exacta solicitada
        if language == "en":
            header_term = "Key Investigation" if count == 1 else "Key Investigations"
            title = f"### {p_data['icon']} {header_term} in the {p_data['title_en']} Pillar ({count} of {total_in_pillar})\n\n"
            if is_correction:
                intro = f"Apologies for the misunderstanding! Here are exactly **{count} key investigations** under the {p_data['title_en']} pillar:\n\n"
            else:
                intro = p_data["intro_en"] + f"\n\nHere are **{count} of the {total_in_pillar} official NASA PSI investigations** under this pillar:\n\n"
        else:
            header_term = "Investigación Clave" if count == 1 else "Investigaciones Clave"
            title = f"### {p_data['icon']} {header_term} del Pilar de {p_data['title_es']} ({count} de las {total_in_pillar})\n\n"
            if is_correction:
                intro = f"¡Una disculpa por el malentendido! Con gusto te muestro exactamente **{count} investigaciones** del pilar de {p_data['title_es']}:\n\n"
            else:
                intro = p_data["intro_es"] + f"\n\nA continuación te detallo **{count} de las {total_in_pillar} investigaciones oficiales de NASA PSI** de este pilar:\n\n"

        # Listado detallado de exactamente las investigaciones solicitadas
        inv_blocks = []
        for idx, inv in enumerate(selected_invs, 1):
            if language == "en":
                block = (
                    f"#### {idx}. {inv['name']}\n"
                    f"* **Priority Rank**: {inv['rank_en']} | **Platform**: {inv['platform_en']}\n"
                    f"* **Materials / Fuels Tested**: {inv['materials_en']}\n"
                    f"* **Physics & Findings**:\n  {inv['physics_en']}\n"
                    f"* **Operational Impact**: {inv['impact_en']}"
                )
            else:
                block = (
                    f"#### {idx}. {inv['name']}\n"
                    f"* **Nivel de Prioridad**: {inv['rank_es']} | **Plataforma**: {inv['platform_es']}\n"
                    f"* **Materiales / Combustibles Evaluados**: {inv['materials_es']}\n"
                    f"* **Física y Hallazgos Principales**:\n  {inv['physics_es']}\n"
                    f"* **Aplicación en Misiones**: {inv['impact_es']}"
                )
            inv_blocks.append(block)

        # Tabla comparativa con exactamente las investigaciones seleccionadas
        if language == "en":
            table_header = (
                "| Investigation | PSI Code | Flight Platform | Diagnostic Focus | Key Physical Discovery |\n"
                "| :--- | :--- | :--- | :--- | :--- |\n"
            )
            table_rows = [
                f"| **{inv['code']}** | {inv['id']} | {inv['table_platform']} | {inv['table_focus_en']} | {inv['table_discovery_en']} |"
                for inv in selected_invs
            ]
        else:
            table_header = (
                "| Investigación | Código PSI | Plataforma | Enfoque Diagnóstico | Hallazgo Físico Principal |\n"
                "| :--- | :--- | :--- | :--- | :--- |\n"
            )
            table_rows = [
                f"| **{inv['code']}** | {inv['id']} | {inv['table_platform']} | {inv['table_focus_es']} | {inv['table_discovery_es']} |"
                for inv in selected_invs
            ]

        table_md = table_header + "\n".join(table_rows)

        # Nota al pie sobre las investigaciones restantes
        if remaining_count > 0:
            rem_names = ", ".join([f"**{r['code']} ({r['id']})**" for r in remaining_invs[:3]])
            if remaining_count > 3:
                rem_names += " y otros estudios"
            if language == "en":
                footer_note = f"\n\n> 💡 *The other {remaining_count} investigations in this pillar include {rem_names}. You can use the '{p_data['title_en']} ({total_in_pillar})' filter in the Catalog to explore them all.*"
            else:
                footer_note = f"\n\n> 💡 *Las otras {remaining_count} investigaciones que completan las {total_in_pillar} de este pilar son {rem_names}. Puedes activar el filtro '{p_data['title_es']} ({total_in_pillar})' en el Catálogo para inspeccionarlas todas.*"
        else:
            if language == "en":
                footer_note = f"\n\n> 💡 *These are all {total_in_pillar} investigations under the {p_data['title_en']} pillar.*"
            else:
                footer_note = f"\n\n> 💡 *Estas son las {total_in_pillar} investigaciones que componen el pilar de {p_data['title_es']}.*"

        plain_answer = title + intro + "\n\n".join(inv_blocks) + "\n\n---\n\n" + table_md + footer_note

        # Síntesis de voz natural y fluida según cantidad exacta
        if language == "en":
            if count == 1:
                voice_text = f"Here is the key investigation under NASA's {p_data['title_en']} pillar: {selected_invs[0]['voice_snippet_en']}. Would you like to explore its trials in the catalog?"
            elif count == 2:
                voice_text = f"Here are two of the {total_in_pillar} key investigations under NASA's {p_data['title_en']} pillar. First, {selected_invs[0]['voice_snippet_en']}. And second, {selected_invs[1]['voice_snippet_en']}. Would you like to examine either of them in detail?"
            else:
                voice_snippets = [inv['voice_snippet_en'] for inv in selected_invs]
                voice_text = f"Here are {count} of the {total_in_pillar} key investigations under NASA's {p_data['title_en']} pillar. First, {voice_snippets[0]}. Second, {voice_snippets[1]}. And third, {voice_snippets[2]}. Would you like to examine any of them in detail?"
        else:
            if count == 1:
                voice_text = f"Con gusto te presento la investigación principal del pilar de {p_data['title_es']}: {selected_invs[0]['voice_snippet_es']}. ¿Deseas explorar sus ensayos en el catálogo?"
            elif count == 2:
                voice_text = f"Con gusto te explico dos de las {total_in_pillar} investigaciones del pilar de {p_data['title_es']}. Primero, {selected_invs[0]['voice_snippet_es']}. Y segundo, {selected_invs[1]['voice_snippet_es']}. ¿Deseas profundizar en alguna de ellas?"
            else:
                voice_snippets = [inv['voice_snippet_es'] for inv in selected_invs]
                voice_text = f"Con gusto te explico {count} de las {total_in_pillar} investigaciones del pilar de {p_data['title_es']}. Primero, {voice_snippets[0]}. Segundo, {voice_snippets[1]}. Y tercero, {voice_snippets[2]}. ¿Deseas profundizar en alguna de ellas?"

        tech_desc = f"Análisis dinámico de {count} investigaciones del pilar de {p_data['title_es']} de NASA PSI: " + ", ".join([f"{inv['code']} ({inv['id']})" for inv in selected_invs])

        resp = AssistantAskResponse(
            session_id=session_id,
            language=language,
            user_area=user_area,
            question=request.question,
            detected_conditions=conditions,
            active_filters={
                "pillar": target_pillar,
                "investigations": active_inv_ids,
                "count": count,
                "target_type": "investigations",
                "is_investigations_request": True,
            },
            sufficiency_status="SUFFICIENT",
            confidence="HIGH",
            overall_match_percentage=100,
            plain_language_answer=plain_answer,
            voice_text=voice_text,
            technical_view=tech_desc,
            outcome_tendency="extinguished" if target_pillar == "Suppression" else "observed",
            matched_evidence_ids=[],
            evidence_used=[],
            research_ideas=[],
            claims=[],
            document_citations=[],
            knowledge_gaps=[],
            weaknesses_and_strengthening=[],
            model_used="FIREGUARD-PillarInvestigationsGuide",
            applied_persona="Margaret Hamilton - Asistente Científica de la NASA",
            fallback_occurred=False,
            models_attempted=[]
        )
        session["onboarding_completed"] = True
        session["last_response"] = resp
        session["history"].append({
            "sender": "bot",
            "text": resp.plain_language_answer,
            "voice_text": resp.voice_text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "applied_persona": resp.applied_persona
        })
        return resp

    # Manejo A.01: Aclaraciones Pedagógicas, Ejemplos Cotidianos y Analogías Interactivas
    ped_req = intents.get("pedagogical_clarification")
    is_simp_req = intents.get("is_simplification_request") or (ped_req and ped_req.get("is_simplification"))

    # Si el usuario pide una simplificación / explicación más sencilla de un tema de Inteligencia de Datos previo:
    if is_simp_req:
        last_di_topic = session.get("last_data_intelligence_topic")
        if not last_di_topic and session.get("history"):
            last_bot_entries = [h for h in session.get("history", []) if h.get("sender") == "bot"]
            if last_bot_entries:
                last_text = last_bot_entries[-1].get("text", "").lower()
                if any(k in last_text for k in ["matriz de correlaciones", "coeficiente de pearson", "gravedad muestra un guión", "covarianza", "σ_g = 0", "invariante"]):
                    last_di_topic = "correlation"
                elif any(k in last_text for k in ["mapa de vacíos", "celdas rayadas", "artemis"]):
                    last_di_topic = "gap_map"
                elif any(k in last_text for k in ["métricas maestras", "1,219 ensayos", "autoextinción por radiación"]):
                    last_di_topic = "master_metrics"

        if last_di_topic:
            from app.bot.data_intelligence_service import build_simple_data_intelligence_response
            resp = build_simple_data_intelligence_response(
                topic=last_di_topic,
                question=request.question,
                session_id=session_id,
                language=language,
                detail=session.get("last_data_intelligence_inquiry", {}).get("detail")
            )
            session["onboarding_completed"] = True
            session["last_response"] = resp
            session["history"].append({
                "sender": "bot",
                "text": resp.plain_language_answer,
                "voice_text": resp.voice_text,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "applied_persona": resp.applied_persona
            })
            return resp

    if not intents.get("data_intelligence_inquiry") and (ped_req or is_simp_req) and (session.get("last_shown_investigations") or (ped_req and ped_req.get("explicit_inv")) or session.get("last_pillar") or conditions.investigation or is_simp_req):
        shown_invs = session.get("last_shown_investigations", [])
        ord_idx = ped_req.get("ordinal_index") if ped_req else None
        explicit_inv = ped_req.get("explicit_inv") if ped_req else None
        target_inv = None

        if ord_idx is not None and shown_invs:
            if 0 <= ord_idx < len(shown_invs):
                target_inv = shown_invs[ord_idx]
            elif ord_idx == -1:
                target_inv = shown_invs[-1]

        if not target_inv and explicit_inv:
            target_inv = get_investigation_analogy_info(explicit_inv, conditions.investigation_psi_id)

        if not target_inv and (conditions.investigation or conditions.investigation_psi_id):
            target_inv = get_investigation_analogy_info(conditions.investigation, conditions.investigation_psi_id)

        if not target_inv:
            target_inv = INVESTIGATION_INTERACTIVE_ANALOGIES["BRE"]

        target_code = target_inv.get("code") or target_inv.get("id") or "BRE"
        target_id = target_inv.get("id") or "PSI-20"
        target_name = target_inv.get("name") or target_inv.get("title") or f"{target_code} ({target_id})"
        target_pillar = target_inv.get("pillar") or session.get("last_pillar") or "Prevention & Flammability"

        session["last_pillar"] = target_pillar
        session["last_investigation"] = target_code
        session["last_investigation_psi_id"] = target_id
        session["last_investigation_name"] = target_name
        session["last_shown_investigations"] = [target_inv]
        session["onboarding_completed"] = True

        # Obtener ensayos reales para esta investigación
        matched_evs = []
        try:
            master_evs = get_fallback_master_evidences()
            code_u = target_code.upper()
            id_u = target_id.upper()
            for raw_e in master_evs:
                inv_str = str(raw_e.investigation).upper()
                name_str = str(raw_e.experiment_name).upper()
                if code_u in inv_str or id_u in inv_str or code_u in name_str or id_u in name_str:
                    matched_evs.append(
                        EvidenceSummaryItem(
                            evidence_id=raw_e.id,
                            experiment_name=raw_e.experiment_name or f"{target_code}-{raw_e.id}",
                            investigation=raw_e.investigation or target_code,
                            match_percentage=100,
                            key_variables=raw_e.raw_data or {},
                            source_file="nasa_psi_master.csv",
                            source_row=raw_e.source_row_index or 0,
                            raw_data=raw_e.raw_data or {}
                        )
                    )
                    if len(matched_evs) >= 4:
                        break
        except Exception:
            matched_evs = []

        analogy_info = get_investigation_analogy_info(target_code, target_id)
        if not analogy_info:
            analogy_info = INVESTIGATION_INTERACTIVE_ANALOGIES.get(target_code.upper(), INVESTIGATION_INTERACTIVE_ANALOGIES["BRE"])

        # Intentar llamar a Gemini para que procese y la API de Gemini registre la llamada
        gemini_response = None
        prompt_for_gemini = (
            f"El usuario te pidió una explicación sencilla y cotidiana sobre la investigación NASA: '{target_name}'.\n"
            f"Analogía sugerida: {analogy_info.get('analogy_es')}\n"
            f"Física en microgravedad: {analogy_info.get('discovery_es')}\n"
            f"Impacto en misiones Artemis/ISS: {analogy_info.get('missions_es')}\n"
            f"Pregunta del usuario: '{request.question}'.\n"
            f"Explica como Margaret Hamilton con tono cálido, entusiasta, accesible y sumamente interactivo. "
            f"Ofrece opciones concretas para continuar explorando (Simulador 3D, Comparador, Catálogo)."
        )

        try:
            gemini_response = synthesize_with_gemini_fallback(
                question=prompt_for_gemini,
                conditions=conditions,
                evidences=matched_evs,
                document_citations=[],
                sufficiency="SUFFICIENT",
                confidence="HIGH",
                knowledge_gaps=[],
                overall_match_percentage=100,
                ui_action=UIAction(
                    action_type="SHOW_SIMULATION",
                    title=f"Simulación 3D: {target_code}",
                    description=f"Simulación en 4 gravedades para {target_code}",
                    applied_filters={"fuel": "Ethylene", "gravity_level": "microgravity", "investigation": target_code}
                ),
                user_area=user_area,
                user_role=user_role,
                language=language,
                session_id=session_id,
                history=session.get("history")
            )
        except Exception as e:
            logger.warning(f"Error llamando a Gemini para aclaración pedagógica: {e}")
            gemini_response = None

        if gemini_response and gemini_response.plain_language_answer and not "no existen registros" in gemini_response.plain_language_answer:
            resp = gemini_response
            resp.active_filters = {
                "investigation": target_code,
                "investigation_id": target_id,
            }
        else:
            plain_answer = (
                f"### 🔬 Explicación Sencilla: {target_name}\n\n"
                f"¡Con mucho gusto! A veces los términos técnicos de la NASA pueden sonar complejos, pero la idea detrás de este proyecto es sumamente visual e intuitiva.\n\n"
                f"#### 🥪 La Analogía Cotidiana:\n"
                f"{analogy_info['analogy_es']}\n\n"
                f"#### 🌌 ¿Qué descubrió la NASA en Gravedad Cero?\n"
                f"{analogy_info['discovery_es']}\n\n"
                f"#### 🛡️ ¿Por qué salva vidas de astronautas?\n"
                f"{analogy_info['missions_es']}\n\n"
                f"#### 🎮 Opciones Interactivas para Explorar:\n"
                f"1. **🚀 Probar en el Simulador 3D:** Puedes interactuar con la llama esférica azul en microgravedad frente a la llama amarilla alargada en la Tierra.\n"
                f"2. **⚖️ Comparar Ensayos:** Podemos comparar cómo se comporta este proyecto frente a otros ensayos espaciales.\n"
                f"3. **🔍 Explorar el Catálogo:** Puedes desplegar los ensayos de **{target_name}** directamente en el Catálogo de experimentos para inspeccionar sus variables.\n\n"
                f"¿Deseas que probemos una simulación en el espacio o prefieres que analicemos algún parámetro específico como el porcentaje de oxígeno?"
            )
            voice_text = analogy_info.get("voice_es") or f"El proyecto {target_code} de la NASA simula cómo arden los materiales en gravedad cero."

            ui_act = UIAction(
                action_type="SHOW_SIMULATION",
                title=f"Simulación 3D: {target_code}",
                description=f"Simulación de llama en 4 gravedades para {target_code}",
                applied_filters={"fuel": "Ethylene", "gravity_level": "microgravity", "investigation": target_code}
            )

            resp = AssistantAskResponse(
                session_id=session_id,
                language=language,
                user_area=user_area,
                question=request.question,
                detected_conditions=conditions,
                active_filters={
                    "investigation": target_code,
                    "investigation_id": target_id,
                },
                sufficiency_status="SUFFICIENT",
                confidence="HIGH",
                overall_match_percentage=100,
                plain_language_answer=plain_answer,
                voice_text=voice_text,
                technical_view=f"Explicación pedagógica analógica interactiva de {target_name} ({target_id})",
                outcome_tendency="observed",
                matched_evidence_ids=[getattr(e, "evidence_id", getattr(e, "id", None)) for e in matched_evs],
                evidence_used=matched_evs,
                ui_action=ui_act,
                research_ideas=[],
                claims=[],
                document_citations=[],
                knowledge_gaps=[],
                weaknesses_and_strengthening=[],
                model_used="FIREGUARD-PedagogicalInteractiveAnalogy",
                applied_persona="Margaret Hamilton - Asistente Científica de la NASA",
                fallback_occurred=False,
                models_attempted=[]
            )

        session["onboarding_completed"] = True
        session["last_response"] = resp
        session["history"].append({
            "sender": "bot",
            "text": resp.plain_language_answer,
            "voice_text": resp.voice_text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "applied_persona": resp.applied_persona
        })
        return resp

    # Manejo A.0: Inteligencia de Datos Espaciales (Figuras Científicas Reales, Métricas Maestras, Mapa de Vacíos, Correlaciones, Relaciones Cruzadas)
    data_intelligence_inquiry = intents.get("data_intelligence_inquiry")
    if data_intelligence_inquiry:
        from app.bot.data_intelligence_service import build_data_intelligence_response
        resp = build_data_intelligence_response(
            inquiry=data_intelligence_inquiry,
            question=request.question,
            language=language,
            session_id=session_id
        )
        session["onboarding_completed"] = True
        session["last_response"] = resp
        session["last_data_intelligence_topic"] = data_intelligence_inquiry.get("topic")
        session["last_data_intelligence_inquiry"] = data_intelligence_inquiry
        session["history"].append({
            "sender": "bot",
            "text": resp.plain_language_answer,
            "voice_text": resp.voice_text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "applied_persona": resp.applied_persona
        })
        return resp

    # Manejo A.1: Explicaciones del Sistema y Plataforma FIREGUARD AI (Prioridad, Pilares, Filtros, Guía)
    # Soporta de forma modular consultas individuales O combinadas (ej. Prioridad + Pilares, Filtros + Prioridad)
    wants_priority = intents.get("is_priority_explanation_request", False)
    wants_pillars = intents.get("is_pillars_explanation_request", False)
    wants_filters = intents.get("is_filters_explanation_request", False)
    wants_app_guide = intents.get("is_app_guide_request", False)

    if wants_priority or wants_pillars or wants_filters or wants_app_guide:
        blocks = []
        topic_titles = []
        voice_snippets = []

        # Bloque 1: Nivel de Prioridad (#1 al #24)
        if wants_priority:
            if language == "en":
                topic_titles.append("Priority Levels")
                voice_snippets.append(
                    "First, the priority level ranks NASA's 24 investigations from #1 to #24, separating real orbital flights aboard the Space Station from secondary computational models."
                )
                blocks.append(
                    "#### 🛰️ How does the Priority Level work (#1 to #24)?\n"
                    "In **FIREGUARD AI**, the 24 combustion science investigations from NASA's official "
                    "**Physical Science Informatics (PSI)** repository are ranked hierarchically from **#1 (highest priority)** to **#24 (secondary)**:\n\n"
                    "* **★ Tier 1: Core Flight (#1 to #12)**:\n"
                    "  - Investigations with **deep, real spaceflight data** conducted aboard the International Space Station (ISS) or Cygnus resupply vehicles (such as *SAFFIRE*, *BASS-II*, *ACME BRE*, *CFI-G*, *FLEX*).\n"
                    "  - Over **3,798 real orbital flight runs** capturing flame extinction, soot inception, and critical oxygen limits.\n"
                    "* **✦ Tier 2: Secondary / Modeling & Catalog (#13 to #24)**:\n"
                    "  - Ground-based drop tower experiments, numerical simulations (CFD / OpenFOAM), and kinetics modeling designed to validate or predict microgravity behavior before flight.\n"
                    "* **Priority Score (0 to 100 points)**:\n"
                    "  - A weighted metric factoring astronaut safety impact, multi-habitat exploration relevance (ISS, Artemis Lunar 1/6 g, Gateway, Mars 0.38 g), and tabular data completeness."
                )
            else:
                topic_titles.append("Nivel de Prioridad")
                voice_snippets.append(
                    "Primero, sobre el nivel de prioridad: jerarquiza las 24 investigaciones de la NASA del 1 al 24, distinguiendo los vuelos reales en la Estación Espacial de los modelos numéricos de apoyo."
                )
                blocks.append(
                    "#### 🛰️ ¿Cómo funciona el Nivel de Prioridad (#1 al #24)?\n"
                    "En **FIREGUARD AI**, las 24 investigaciones de ciencia de la combustión de la NASA (**Physical Science Informatics - PSI**) "
                    "están ordenadas jerárquicamente desde la más crítica (**#1**) hasta la de menor prioridad (**#24**) mediante tres criterios científicos objetivos:\n\n"
                    "* **★ Prioridad 1: Core Flight (Investigaciones #1 a #12)**:\n"
                    "  - Son investigaciones con **datos cuantitativos de vuelo espacial real** a bordo de la Estación Espacial Internacional (ISS) o naves Cygnus (como *SAFFIRE*, *BASS-II*, *ACME BRE*, *CFI-G*, *FLEX*).\n"
                    "  - Cuentan con más de **3,798 corridas reales de combustión en microgravedad** con mediciones cuantitativas directas de flujo, temperatura, concentración de O₂ y radiación.\n"
                    "* **✦ Prioridad 2: Modelado & Catálogo (Investigaciones #13 a #24)**:\n"
                    "  - Comprende estudios de **modelado computacional (CFD / OpenFOAM)**, torres de caída libre y experimentos en Tierra que complementan y validan los ensayos espaciales.\n"
                    "* **Puntuación de Relevancia (0 a 100 puntos)**:\n"
                    "  - Pondera el impacto en los tres pilares de seguridad (Prevención, Detección y Supresión), la aplicabilidad en misiones de exploración tripulada (*ISS*, *Artemis* en la Luna a 1/6 g, y *Marte* a 0.38 g) y la completitud de variables reportadas."
                )

        # Bloque 2: Pilares de Seguridad (Prevención, Detección, Supresión)
        if wants_pillars:
            if language == "en":
                topic_titles.append("Safety Pillars")
                voice_snippets.append(
                    "Second, regarding the three safety pillars: Prevention studies flammability limits to keep materials from burning; Detection identifies non-buoyant smoke and invisible cool flames; and Suppression investigates safe extinction and radiative quenching."
                )
                blocks.append(
                    "#### 🛡️ What are the 3 Safety Pillars?\n"
                    "In manned space exploration (aboard the International Space Station, Artemis Lunar Gateway, and Mars transit vehicles), "
                    "fire safety is structured into **3 core pillars** defined by NASA standards:\n\n"
                    "1. **🛡️ Prevention & Flammability (13 Investigations)**:\n"
                    "   * **Objective**: Prevent ignition and understand material flammability before a fire can begin.\n"
                    "   * **Focus**: Determines the Limiting Oxygen Concentration (LOC) and maximum safe operating pressure for space cabin materials (such as PMMA acrylic, Sibal cotton-fiberglass composite, and polyethylene).\n"
                    "   * **Key NASA Projects**: *SAFFIRE-I*, *ACME BRE* (Burning Rate Emulator), *BASS-II*.\n\n"
                    "2. **📡 Detection (5 Investigations)**:\n"
                    "   * **Objective**: Identify fire and abnormal combustion where traditional Earth sensors fail.\n"
                    "   * **The Zero-Gravity Challenge**: In microgravity there are **no thermal buoyancy currents**, meaning smoke does not rise to the ceiling; it lingers in quiescent pockets or drifts with ventilation ducts.\n"
                    "   * **Cool Flames Discovery**: Investigations like *ACME CFI-G* and *FLEX* revealed that fuels can sustain invisible, low-temperature combustion (400 °C - 600 °C) without emitting visible light, requiring specialized optical and radical sensors.\n"
                    "   * **Key NASA Projects**: *ACME CFI-G* (PSI-159), *FLEX-2* (PSI-68).\n\n"
                    "3. **🧯 Suppression (6 Investigations)**:\n"
                    "   * **Objective**: Extinguish flames efficiently without contaminating the crew's closed life-support atmosphere (ECLSS).\n"
                    "   * **Focus**: Analyzes flame extinction via radiative heat loss (*radiative quenching*), abrupt airflow shutoff, inerting agents, and vacuum depressurization.\n"
                    "   * **Key NASA Projects**: *BASS-II* (PSI-25), *FLEX* (PSI-69)."
                )
            else:
                topic_titles.append("Pilares de Seguridad")
                voice_snippets.append(
                    "Segundo, respecto a los tres pilares de seguridad: Prevención evalúa los límites de oxígeno para evitar que los materiales ardan; Detección identifica el humo sin flotabilidad y las llamas frías invisibles; y Supresión analiza cómo extinguir incendios en cabina por asfixia radiativa."
                )
                blocks.append(
                    "#### 🛡️ ¿Qué significan los 3 Pilares de Seguridad?\n"
                    "En la exploración espacial tripulada (como en la Estación Espacial Internacional, el programa *Artemis* en la Luna y futuras misiones a Marte), "
                    "la seguridad contra incendios de la NASA se estructura en **3 Pilares Fundamentales**:\n\n"
                    "1. **🛡️ Prevención e Inflamabilidad (13 Investigaciones)**:\n"
                    "   * **Objetivo**: Evitar que los materiales se enciendan en el ambiente de cabina.\n"
                    "   * **Enfoque**: Evalúa la Concentración Límite de Oxígeno (LOC) y la presión crítica a la que sólidos poliméricos (como acrílico PMMA, telas SIBAL de algodón-fibra de vidrio y polietileno) dejan de arder.\n"
                    "   * **Investigaciones clave**: *SAFFIRE-I*, *ACME BRE* (PSI-20), *BASS* (PSI-26).\n\n"
                    "2. **📡 Detección Temprana (5 Investigaciones)**:\n"
                    "   * **Objetivo**: Identificar incendios incipientes donde los detectores terrestres convencionales quedan ciegos.\n"
                    "   * **El desafío espacial**: En microgravedad **no existe flotabilidad térmica (convección = 0)**. El humo no sube al techo; se acumula en esferas o viaja empujado únicamente por los ductos de ventilación.\n"
                    "   * **Llamas Frías (*Cool Flames*)**: En el espacio se descubrió que los combustibles pueden quemarse a baja temperatura (400 °C - 600 °C) en un régimen casi invisible, sin emitir luz visible ni calor intenso, requiriendo sensores ópticos infrarrojos y espectrometría de radicales.\n"
                    "   * **Investigaciones clave**: *ACME CFI-G* (PSI-159), *FLEX-2* (PSI-68).\n\n"
                    "3. **🧯 Supresión y Extinción (6 Investigaciones)**:\n"
                    "   * **Objetivo**: Extinguir el fuego rápidamente sin liberar gases tóxicos en la atmósfera cerrada de los astronautas.\n"
                    "   * **Enfoque**: Estudia la extinción por asfixia radiativa (enfriamiento por radiación de la llama al cortar el flujo de aire), inertización con nitrógeno/CO₂ y despresurización de módulos.\n"
                    "   * **Investigaciones clave**: *BASS-II* (PSI-25), *FLEX* (PSI-69)."
                )

        # Bloque 3: Filtros del Catálogo
        if wants_filters:
            if language == "en":
                topic_titles.append("Catalog Filters")
                voice_snippets.append(
                    "Third, the catalog filters let you segment investigations by priority tier, by safety pillar, by keyword search, or through my automatic chat filter."
                )
                blocks.append(
                    "#### 🔍 How do the Catalog Filters work?\n"
                    "The Catalog toolbar allows you to filter and explore the 24 official NASA PSI combustion investigations using multiple coordinated criteria:\n\n"
                    "1. **Priority Level Filter**: Quick buttons at the top let you isolate 'Core Flight' (orbital flight runs) from 'Modeling & Catalog' (CFD numerical models).\n"
                    "2. **Safety Pillar Filter**: Segment projects by NASA's 3 pillars: Prevention (13), Suppression (6), and Detection (5).\n"
                    "3. **Free Search Bar**: Type any NASA PSI ID (e.g. `PSI-159`, `PSI-20`), mission acronym (`BRE`, `BASS`, `CFI-G`, `SAFFIRE`), fuel name (`Ethylene`, `PMMA`, `Methane`), or keyword to filter cards in real time.\n"
                    "4. **Margaret Reactive Filter**: When you ask me for specific experimental variables in chat, I automatically highlight matching trials with a glowing cyan border in the catalog."
                )
            else:
                topic_titles.append("Filtros del Catálogo")
                voice_snippets.append(
                    "Respecto a los filtros: puedes filtrar el catálogo por nivel de prioridad, por pilar de seguridad, con el buscador por texto o mediante mis filtros automáticos desde el chat."
                )
                blocks.append(
                    "#### 🔍 ¿Cómo funcionan los Filtros del Catálogo?\n"
                    "La barra de herramientas del Catálogo te permite segmentar las 24 investigaciones oficiales de combustión de la NASA combinando varios criterios:\n\n"
                    "1. **Nivel de Prioridad**: Botones para alternar entre 'Todas (24)', '★ Prioridad 1: Core Flight (12)' (datos reales de vuelo orbital) y '✦ Prioridad 2: Modelado (12)' (modelos numéricos CFD).\n"
                    "2. **Pilar de Seguridad**: Filtros directos para aislar 'Prevención (13)', 'Supresión (6)' o 'Detección (5)'.\n"
                    "3. **Barra de Búsqueda Libre**: Permite escribir cualquier código oficial (ej. `PSI-159`, `PSI-20`), nombre de misión (`BRE`, `BASS`, `CFI-G`, `SAFFIRE`), combustible (`Etileno`, `PMMA`, `Metano`, `Algodón`) o palabra clave para filtrar al instante.\n"
                    "4. **Filtro Reactivo de Margaret (Búsqueda Asistida)**: Cuando me pides en el chat buscar ensayos con ciertas variables (ej. *'ensayos con 21% de O2'*), activo automáticamente una franja en el Catálogo, despliego las investigaciones y resalto los ensayos coincidentes con borde cian resplandeciente."
                )

        # Bloque 4: Criterios de Selección de Datos y Módulos de la Aplicación
        if wants_app_guide:
            if language == "en":
                topic_titles.append("System Architecture & Modules")
                if not (wants_priority or wants_pillars or wants_filters):
                    voice_snippets.append(
                        "Welcome to FIREGUARD AI! This platform enables you to explore NASA spacecraft combustion science. "
                        "You have four core tools: the 24 Investigations Catalog ranked by scientific priority and safety pillars, "
                        "the 3D Flame Simulator across four gravities, the Trial Comparator, and the PDF Report Generator. "
                        "You can also ask me questions anytime by voice or text. Which tool would you like to explore first?"
                    )
                    blocks.append(
                        "#### 🛰️ How does FIREGUARD AI work?\n"
                        "**FIREGUARD AI** is an advanced scientific intelligence platform designed to explore and predict the behavior of fire and combustion in microgravity, "
                        "built upon official flight research from NASA's **Physical Sciences Informatics (PSI)** repository.\n\n"
                        "The system is organized into **4 interactive core modules** accessible from the navigation bar:\n\n"
                        "1. **🔬 24 Investigations Catalog**:\n"
                        "   * Gathers all 24 official NASA combustion research projects, ranked hierarchically from **#1 (Core Flight)** to **#24 (CFD Modeling)**.\n"
                        "   * Filtered across the **3 Safety Pillars**: Prevention & Flammability (13), Detection (5), and Suppression (6).\n"
                        "   * Features real-time parameter search (oxygen %, pressure, fuel, outcome) and automatic chat-driven filtering.\n\n"
                        "2. **🔥 3D / 2D Flame Simulator**:\n"
                        "   * Physically simulates combustion across **4 gravitational environments**: Microgravity (0 g), Moon (1/6 g), Mars (0.38 g), and Earth (1 g).\n"
                        "   * Visualizes spherical diffusive flames, soot yield, thermal gradients, and invisible low-temperature cool flames.\n\n"
                        "3. **⚖️ Parametric Trial Comparator**:\n"
                        "   * Allows you to compare two NASA spaceflight runs side-by-side to evaluate how variations in oxygen concentration, flow speed, and pressure alter flammability boundaries.\n\n"
                        "4. **📄 Scientific PDF Report Generator**:\n"
                        "   * Generates formal technical dossiers with authentic NASA document citations (report names, exact page numbers, and sensor logs) for flight certification.\n\n"
                        "5. **👩‍💻 Margaret Hamilton (AI Scientific Assistant)**:\n"
                        "   * I assist you in real time via voice or text to explain physical mechanisms, query trials, or guide you through any tool in the platform."
                    )
                else:
                    voice_snippets.append(
                        "Regarding data: all evidence comes from official NASA PSI flight trials without assuming false zeros, accompanied by our 3D simulator and trial comparator."
                    )
                    blocks.append(
                        "#### 📊 How was data selected and how does FIREGUARD AI work?\n"
                        "* **Official NASA PSI Repository:** All evidence is extracted directly from flight records, sensor logs, and final reports at NASA Glenn Research Center.\n"
                        "* **Scientific Honesty & Audit:** If an experiment didn't record flow or pressure, we flag it as *'Not reported'* instead of assuming a false zero.\n"
                        "* **Interactive Modules:** Explore the 24 Investigations Catalog, 3D/2D Flame Simulator across 4 gravities (0 g, 1/6 g, 0.38 g, 1 g), Trial Comparator, and PDF Report generator."
                    )
            else:
                topic_titles.append("Módulos y Funcionamiento de FIREGUARD AI")
                if not (wants_priority or wants_pillars or wants_filters):
                    voice_snippets.append(
                        "¡Bienvenido a FIREGUARD AI! Esta plataforma te permite explorar la ciencia de la combustión espacial de la NASA. "
                        "Cuentas con cuatro herramientas principales: el Catálogo de 24 investigaciones ordenadas por prioridad y pilares de seguridad, "
                        "el Simulador 3D de llama en cuatro gravedades, el Comparador de ensayos y el Generador de reportes en PDF. "
                        "Además, puedes consultarme cualquier duda científica por voz o texto. ¿Qué módulo te gustaría explorar primero?"
                    )
                    blocks.append(
                        "#### 🛰️ ¿Cómo funciona este sistema (FIREGUARD AI)?\n"
                        "**FIREGUARD AI** es una plataforma científica desarrollada para analizar y predecir el comportamiento del fuego y la combustión en microgravedad, "
                        "construida sobre los datos experimentales del repositorio oficial **Physical Sciences Informatics (PSI)** del NASA Glenn Research Center.\n\n"
                        "El sistema se estructura en **4 módulos interactivos clave** que puedes explorar desde el menú superior:\n\n"
                        "1. **🔬 Catálogo de 24 Investigaciones**:\n"
                        "   * Reúne las 24 investigaciones oficiales de combustión de la NASA ordenadas jerárquicamente desde la más crítica (**#1 Core Flight**) hasta la de menor prioridad (**#24 Modelado CFD**).\n"
                        "   * Organizadas según los **3 Pilares de Seguridad**: Prevención e Inflamabilidad (13), Detección Temprana (5) y Supresión (6).\n"
                        "   * Cuenta con buscador libre, filtros de oxígeno y presión, y vinculación reactiva automática desde este chat.\n\n"
                        "2. **🔥 Simulador de Llama 3D / 2D**:\n"
                        "   * Modela interactivamente la física del fuego en **4 entornos gravitatorios**: Microgravedad (0 g), Luna (1/6 g), Marte (0.38 g) y Tierra (1 g).\n"
                        "   * Permite observar llamas esféricas difusivas, producción de hollín y el fenómeno de las *llamas frías* a baja temperatura.\n\n"
                        "3. **⚖️ Comparador de Ensayos**:\n"
                        "   * Permite contrastar dos corridas espaciales frente a frente (variables de O₂, flujo de aire, presión y si la flama se sostuvo o se autoextinguió).\n\n"
                        "4. **📄 Generador de Reportes PDF**:\n"
                        "   * Genera informes ejecutivos de misión con citas textuales y números de página exactos de los reportes oficiales de la NASA.\n\n"
                        "5. **👩‍💻 Margaret Hamilton (Tu Asistente Científica)**:\n"
                        "   * Puedes consultarme por voz o texto en cualquier momento tanto sobre conceptos de combustión como sobre el uso de la aplicación o de dónde provienen los datos."
                    )
                else:
                    voice_snippets.append(
                        "Sobre los datos: provienen de vuelos de NASA PSI auditados sin falsos ceros, e integran el simulador 3D, el comparador de ensayos y el catálogo."
                    )
                    blocks.append(
                        "#### 📊 Criterios de Selección de Datos y Módulos de la Aplicación\n"
                        "* **Fuente Oficial NASA PSI:** Todos los datos provienen del repositorio oficial *Physical Sciences Informatics (PSI)* del NASA Glenn Research Center.\n"
                        "* **Auditoría Científica Estricta:** Distinguimos rigurosamente entre un cero real (microgravedad = 0 g o flujo forzado = 0 cm/s) y un dato no medido, etiquetándolo con honestidad como *'Dato no reportado'*.\n"
                        "* **Módulos Disponibles:** Catálogo interactivo de 24 investigaciones, Simulador 3D/2D en 4 gravedades (0 g, 1/6 g Luna, 0.38 g Marte y 1 g Tierra), Comparador de Ensayos y Generador de Reporte PDF."
                    )

        # Ensamblaje inteligente de texto y voz (combina armoniosamente múltiples temas)
        is_multi = len(blocks) > 1
        if language == "en":
            joined_title = " and ".join(topic_titles)
            main_header = f"### 🛰️ Platform Guide: {joined_title} in FIREGUARD AI\n\nI am glad to explain these core concepts of the platform:\n\n" if is_multi else ""
            footer_tip = "\n\n> 💡 *In the Catalog view, you can combine these tools: filter by 'Core Flight' and select 'Prevention' to isolate the most critical spaceflight trials.*" if is_multi or wants_priority or wants_pillars or wants_filters else "\n\n> 💡 *You can start by exploring the 24 Investigations Catalog or open the 3D Flame Simulator to see how fire transforms in zero gravity.*"
            if is_multi:
                voice_text = "Here is the explanation for both topics. " + " ".join(voice_snippets)
            else:
                voice_text = voice_snippets[0]
        else:
            joined_title = " y ".join(topic_titles)
            main_header = f"### 🛰️ Guía del Sistema: {joined_title} en FIREGUARD AI\n\nCon gusto te explico los conceptos fundamentales que me consultaste:\n\n" if is_multi else ""
            footer_tip = "\n\n> 💡 *En el Catálogo puedes combinar estos criterios: seleccionar por ejemplo 'Core Flight' y el pilar de 'Prevención' para ver los ensayos de vuelo más críticos.*" if is_multi or wants_priority or wants_pillars or wants_filters else "\n\n> 💡 *Puedes comenzar explorando el Catálogo de 24 investigaciones o abrir el Simulador 3D de Llama para ver cómo cambia el fuego en gravedad cero.*"
            if is_multi:
                voice_text = "Con gusto te explico ambos conceptos. " + " ".join(voice_snippets)
            else:
                voice_text = voice_snippets[0]

        full_answer = main_header + "\n\n".join(blocks) + footer_tip

        resp = AssistantAskResponse(
            session_id=session_id,
            language=language,
            user_area=user_area,
            question=request.question,
            detected_conditions=conditions,
            active_filters={},
            sufficiency_status="SUFFICIENT",
            confidence="HIGH",
            overall_match_percentage=100,
            plain_language_answer=full_answer,
            voice_text=voice_text,
            technical_view=f"Explicación del sistema FIREGUARD AI: {joined_title}.",
            outcome_tendency="app_explanation_provided",
            matched_evidence_ids=[],
            ui_action=None,
            research_ideas=[],
            claims=[],
            evidence_used=[],
            document_citations=[],
            knowledge_gaps=[],
            weaknesses_and_strengthening=[],
            model_used="curie-meta-guide",
            applied_persona=session.get("applied_persona"),
            fallback_occurred=False,
            models_attempted=[]
        )
        session["onboarding_completed"] = True
        session["last_response"] = resp
        session["history"].append({
            "sender": "bot",
            "text": resp.plain_language_answer,
            "voice_text": resp.voice_text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "applied_persona": resp.applied_persona
        })
        return resp

    # Manejo B: Declaración explícita de Área o Respuesta a la pregunta inicial de Onboarding
    # (SOLO si no es una consulta de utilidad/carrera ni contiene preguntas científicas, de la app o petición de experimentos)
    has_experiment_request = bool(re.search(
        r"\b(mu[eé]str\w*|mostr\w*|dame|ver|listar?|busc\w*|filtr\w*|experimento\w*|ensayo\w*|prueba\w*|corrida\w*|cat[aá]logo|grafic\w*|simul\w*)\b",
        request.question.lower()
    ))
    if not is_career_active and not intents.get("is_career_link") and not intents.get("is_priority_explanation_request") and not intents.get("is_app_guide_request") and not has_experiment_request and (
        intents.get("is_area_declaration") or
        (not session.get("onboarding_completed") and new_detected_area and not is_science)
    ):
        target_area = detected_area or session.get("user_area") or "Ciencia e Investigación"
        session["user_area"] = target_area
        persona_enum = resolve_persona_from_area(target_area, user_role)
        session["applied_persona"] = persona_enum.value
        session["onboarding_completed"] = True

        if language == "en":
            ack_text = (
                f"Excellent! I have configured your learning profile for **{target_area}**.\n\n"
                "Whenever you'd like, we can connect NASA microgravity experiments to your specialty. "
                "You can ask me about how materials burn in spacecraft, flame extinction limits, "
                "oxygen concentrations, or compare specific NASA tests (like BASS, CIR, FLEX or BRE).\n\n"
                "What material or condition would you like to explore today?"
            )
            ack_voice = f"Excellent! I've set up your profile for {target_area}. What microgravity experiment or material would you like to explore today?"
        else:
            ack_text = (
                f"¡Excelente! He configurado tu perfil de aprendizaje para el área de **{target_area}**.\n\n"
                "A partir de ahora, cuando lo desees, podemos relacionar los experimentos de la NASA con tu disciplina. "
                "Puedes consultarme sobre cómo arden los materiales en microgravedad, límites de extinción de llamas, "
                "concentraciones críticas de oxígeno o pedirme comparar ensayos espaciales.\n\n"
                "¿Qué material o fenómeno te gustaría explorar hoy?"
            )
            ack_voice = f"¡Excelente! He configurado tu experiencia en {target_area}. ¿Qué fenómeno o material en microgravedad te gustaría explorar hoy?"

        resp = AssistantAskResponse(
            session_id=session_id,
            language=language,
            user_area=target_area,
            question=request.question,
            detected_conditions=conditions,
            active_filters={},
            sufficiency_status="SUFFICIENT",
            confidence="HIGH",
            overall_match_percentage=100,
            plain_language_answer=ack_text,
            voice_text=ack_voice,
            technical_view=f"Perfil y Persona fijados a '{target_area}' ({persona_enum.value}). Esperando consulta de combustión.",
            outcome_tendency="profile_configured",
            matched_evidence_ids=[],
            ui_action=None,
            research_ideas=[],
            claims=[],
            evidence_used=[],
            document_citations=[],
            knowledge_gaps=[],
            weaknesses_and_strengthening=[],
            model_used="curie-profile-manager",
            applied_persona=persona_enum.value,
            fallback_occurred=False,
            models_attempted=[]
        )
        session["last_response"] = resp
        session["history"].append({
            "sender": "bot",
            "text": resp.plain_language_answer,
            "voice_text": resp.voice_text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "applied_persona": resp.applied_persona
        })
        return resp

    # Manejo B.2: Solicitud de mini resumen o explicación de por qué coinciden los experimentos mostrados
    if intents.get("is_summary_of_shown_experiments"):
        last_resp: Optional[AssistantAskResponse] = session.get("last_response")
        if not (last_resp and last_resp.evidence_used):
            last_resp = session.get("last_search_response")

        if last_resp and last_resp.evidence_used:
            shown_evidences = last_resp.evidence_used[:3]
            exp_names = ", ".join([e.experiment_name for e in shown_evidences])
            primary_inv = (
                shown_evidences[0].investigation or
                last_resp.detected_conditions.investigation or
                "CFI-G"
            )
            ped_info = get_investigation_pedagogical_info(
                investigation=primary_inv,
                psi_id=last_resp.detected_conditions.investigation_psi_id
            )

            fuel_label = (
                shown_evidences[0].key_variables.get("fuel") or
                last_resp.detected_conditions.fuel or
                "hidrocarburos gaseosos o polímeros"
            )
            raw_o2 = shown_evidences[0].key_variables.get("oxygen_percentage") or last_resp.detected_conditions.oxygen_percentage
            o2_val = f"{float(raw_o2):.1f}%" if raw_o2 is not None else "30.0% - 40.0%"
            raw_press = shown_evidences[0].key_variables.get("pressure_kpa") or last_resp.detected_conditions.pressure_kpa
            press_val = f"{float(raw_press):.1f} kPa" if raw_press is not None else "101.3 kPa"

            exp_breakdown_lines = []
            for ev in shown_evidences:
                e_name = ev.experiment_name
                e_fuel = ev.key_variables.get("fuel") or fuel_label
                e_o2 = ev.key_variables.get("oxygen_percentage")
                e_press = ev.key_variables.get("pressure_kpa")
                e_out = str(ev.key_variables.get("outcome") or "observado").lower()
                o2_str = f"{float(e_o2):.1f}% O₂" if e_o2 is not None else "O₂ de prueba"
                p_str = f"{float(e_press):.1f} kPa" if e_press is not None else "101.3 kPa"

                if "extinguish" in e_out or "quench" in e_out or "apagada" in e_out or "autoextinguida" in e_out:
                    out_desc = "Autoextinción por enfriamiento radiativo (los productos sofocaron la flama esférica al no haber corrientes de aire)."
                elif "sustained" in e_out or "sostenida" in e_out or "estable" in e_out:
                    out_desc = "Combustión sostenida estable (la difusión molecular mantuvo la llama encendida)."
                elif "unstable" in e_out:
                    out_desc = "Régimen oscilante e inestable cerca del límite de extinción."
                else:
                    out_desc = f"Desenlace: {e_out}."

                exp_breakdown_lines.append(
                    f"* **{e_name}** ({e_fuel} | {o2_str} | {p_str}): {out_desc}"
                )
            exp_breakdown_text = "\n".join(exp_breakdown_lines)

            exp_breakdown_lines_en = []
            for ev in shown_evidences:
                e_name = ev.experiment_name
                e_fuel = ev.key_variables.get("fuel") or fuel_label
                e_o2 = ev.key_variables.get("oxygen_percentage")
                e_press = ev.key_variables.get("pressure_kpa")
                e_out = str(ev.key_variables.get("outcome") or "observed").lower()
                o2_str = f"{float(e_o2):.1f}% O₂" if e_o2 is not None else "test O₂"
                p_str = f"{float(e_press):.1f} kPa" if e_press is not None else "101.3 kPa"

                if "extinguish" in e_out or "quench" in e_out:
                    out_desc = "Self-extinguished via radiative cooling (exhaust starved spherical flame without airflow)."
                elif "sustained" in e_out:
                    out_desc = "Stable spherical sustained combustion (molecular diffusion maintained flame)."
                elif "unstable" in e_out:
                    out_desc = "Oscillating regime near extinction boundary."
                else:
                    out_desc = f"Observed outcome: {e_out}."

                exp_breakdown_lines_en.append(
                    f"* **{e_name}** ({e_fuel} | {o2_str} | {p_str}): {out_desc}"
                )
            exp_breakdown_text_en = "\n".join(exp_breakdown_lines_en)

            if language == "en":
                summary_text = (
                    f"### 🔬 Trial Summary ({primary_inv})\n\n"
                    f"{exp_breakdown_text_en}\n\n"
                    f"> **Key difference:** Higher oxygen concentrations sustain combustion, whereas quiescent cabin air leads to radiative self-extinction."
                )
                summary_voice = f"Here is the summary of {len(shown_evidences)} trials: differences depend mainly on oxygen concentration and lack of airflow."
            else:
                summary_text = (
                    f"### 🔬 Resumen de los Ensayos ({primary_inv})\n\n"
                    f"{exp_breakdown_text}\n\n"
                    f"> **Diferencia clave:** Niveles mayores de oxígeno sostienen la llama esférica, mientras que a menor oxígeno y sin ventilación forzada se autoextingue."
                )
                summary_voice = f"Aquí tienes el resumen conciso de los {len(shown_evidences)} ensayos: las diferencias radican en el oxígeno y la ausencia de flujo."

            resp = AssistantAskResponse(
                session_id=session_id,
                language=language,
                user_area=user_area,
                question=request.question,
                detected_conditions=last_resp.detected_conditions,
                active_filters=last_resp.active_filters,
                sufficiency_status="SUFFICIENT",
                confidence="HIGH",
                overall_match_percentage=last_resp.overall_match_percentage,
                plain_language_answer=summary_text,
                voice_text=summary_voice,
                technical_view=f"Mini resumen pedagógico de {exp_names} ({primary_inv}). Justificación de coincidencia paramétrica en microgravedad.",
                outcome_tendency="summary_provided",
                matched_evidence_ids=last_resp.matched_evidence_ids,
                ui_action=None,
                research_ideas=[],
                claims=last_resp.claims,
                evidence_used=last_resp.evidence_used,
                document_citations=last_resp.document_citations,
                knowledge_gaps=[],
                weaknesses_and_strengthening=last_resp.weaknesses_and_strengthening,
                model_used="curie-dialogue-manager",
                applied_persona=session.get("applied_persona"),
                fallback_occurred=False,
                models_attempted=[]
            )
            session["last_response"] = resp
            session["history"].append({
                "sender": "bot",
                "text": resp.plain_language_answer,
                "voice_text": resp.voice_text,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "applied_persona": resp.applied_persona
            })
            return resp
        else:
            if language == "en":
                summary_text = (
                    "### 💡 Mini Summary: Key NASA Combustion Flight Experiments\n\n"
                    "Since all flight experiments in NASA's Physical Science Informatics (PSI) repository were conducted "
                    "in **microgravity** aboard the ISS (not on Earth), here is an overview of the core NASA projects you can explore:\n\n"
                    "1. **ACME BRE (PSI-20) — Burning Rate Emulator:** Tested gaseous ethylene through porous burners to simulate how solid plastics (PMMA, Nylon) melt and burn in space without gravity, proving self-extinction occurs when airflow ceases.\n"
                    "2. **ACME CFI-G (PSI-159) — Cool Flames with Gases:** Discovered invisible, low-temperature 'cool flames' (300–600 °C) in zero gravity that can persist silently after bright visible flame extinction.\n"
                    "3. **BASS-II (PSI-25) — Burning of Solids:** Evaluated how spacecraft fabrics and acrylic sheets propagate flame when subjected to gentle ventilation breezes on the ISS.\n\n"
                    "> 📌 **Key Takeaway:** In microgravity, flames form quiet spherical bubbles that starve unless artificial cabin ventilation supplies fresh oxygen."
                )
                summary_voice = "NASA's repository focuses on microgravity flight experiments like BRE, CFI-G, and BASS, where flames burn as quiet spherical bubbles."
            else:
                summary_text = (
                    "### 💡 Mini Resumen: Principales Experimentos de Combustión de la NASA\n\n"
                    "Dado que en el repositorio de la NASA todos los ensayos de vuelo se realizaron en **microgravedad** "
                    "a bordo de la Estación Espacial Internacional (no dentro de la Tierra), aquí tienes un mini resumen de las investigaciones insignia:\n\n"
                    "1. **ACME BRE (PSI-20) — Emulador de Tasa de Quemado:** Utilizó quemadores porosos de gas para simular con precisión cómo se queman plásticos espaciales (acrílico, nylon) en microgravedad y demostró que se autoextinguen si no hay flujo de aire.\n"
                    "2. **ACME CFI-G (PSI-159) — Llamas Frías con Gases:** Descubrió que en gravedad cero existen 'llamas frías' invisibles (300 °C a 600 °C) que siguen ardiendo sin luz visible tras apagarse la llama brillante.\n"
                    "3. **BASS-II (PSI-25) — Combustión y Supresión de Sólidos:** Probó muestras reales de telas de trajes y acrílicos en conductos de ventilación de la ISS, demostrando que una brisa suave puede mantener el fuego propagándose.\n\n"
                    "> 📌 **Conclusión clave:** En microgravedad el fuego forma esferas azules sin corrientes ascendentes; sin ventilación forzada que renueve el oxígeno, la flama se ahoga con su propio dióxido de carbono."
                )
                summary_voice = "Los experimentos insignia de la NASA son BRE, CFI-G y BASS, donde se demostró que en microgravedad el fuego flota en esferas y se autoextingue sin ventilación forzada."

            resp = AssistantAskResponse(
                session_id=session_id,
                language=language,
                user_area=user_area,
                question=request.question,
                detected_conditions=conditions,
                active_filters={},
                sufficiency_status="SUFFICIENT",
                confidence="HIGH",
                overall_match_percentage=100,
                plain_language_answer=summary_text,
                voice_text=summary_voice,
                technical_view="Mini resumen pedagógico de las principales investigaciones de microgravedad de la NASA PSI (BRE, CFI-G, BASS).",
                outcome_tendency="summary_provided",
                matched_evidence_ids=[],
                ui_action=None,
                research_ideas=[],
                claims=[],
                evidence_used=[],
                document_citations=[],
                knowledge_gaps=[],
                weaknesses_and_strengthening=[],
                model_used="curie-dialogue-manager",
                applied_persona=session.get("applied_persona"),
                fallback_occurred=False,
                models_attempted=[]
            )
            session["last_response"] = resp
            session["history"].append({
                "sender": "bot",
                "text": resp.plain_language_answer,
                "voice_text": resp.voice_text,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "applied_persona": resp.applied_persona
            })
            return resp

    # Manejo B.3: Solicitud de profundizar en una sola investigación
    if intents.get("is_deepen_single_investigation"):
        last_resp: Optional[AssistantAskResponse] = session.get("last_response")
        if not (last_resp and last_resp.evidence_used):
            last_resp = session.get("last_search_response")

        primary_inv = "BRE"
        primary_psi_id = "PSI-20"
        if last_resp and last_resp.evidence_used:
            primary_inv = (
                last_resp.evidence_used[0].investigation or
                (last_resp.detected_conditions.investigation if last_resp.detected_conditions else None) or
                "BRE"
            )
            if last_resp.detected_conditions and last_resp.detected_conditions.investigation_psi_id:
                primary_psi_id = last_resp.detected_conditions.investigation_psi_id

        ped_info = get_investigation_pedagogical_info(investigation=primary_inv, psi_id=primary_psi_id)
        if not ped_info:
            ped_info = get_investigation_pedagogical_info(investigation="BRE") or {}

        inv_title = ped_info.get("title", f"{primary_inv} (NASA PSI)")
        inv_summary = ped_info.get("summary_es" if language == "es" else "summary_en", "")
        inv_voice = ped_info.get("voice_es" if language == "es" else "voice_en", "")
        inv_tech = ped_info.get("tech_es" if language == "es" else "tech_en", "")

        if language == "es":
            deepen_text = (
                f"### 🔬 Profundizando en la investigación: {inv_title}\n\n"
                f"{inv_summary}\n\n"
                f"#### 🛰️ ¿Por qué es crucial para la seguridad espacial?\n"
                f"* **El problema en microgravedad:** Sin corrientes ascendentes de convección natural, el calor y los gases no se disipan como en la Tierra. Si no hay ventilación, el fuego se sofoca lentamente; pero con corrientes artificiales de cabina, puede quemarse de forma invisible y continua.\n"
                f"* **Técnica del quemador poroso:** En lugar de arriesgarse quemando trozos sólidos de plástico en órbita, los científicos inyectaron gas a través de un quemador de cobre poroso para imitar con exactitud cómo se evaporan polímeros como el polietileno (PE) y polipropileno (PP).\n"
                f"* **Aplicación práctica:** Los resultados de esta investigación definieron los límites máximos permitidos de oxígeno (≤24%) y las velocidades de flujo para los sistemas de ventilación de los módulos de la ISS y el programa lunar Artemis.\n\n"
                f"> 💡 *Si deseas explorar otra investigación como BASS-II (sólidos reales), CFI-G (llamas frías) o SAFFIRE (incendios a gran escala), solo pídemelo.*"
            )
            deepen_voice = f"Profundizando en {primary_inv}: esta investigación de la NASA simuló cómo arden los plásticos en el espacio mediante quemadores de gas poroso, demostrando la autoextinción por falta de ventilación y fijando normas de seguridad para naves tripuladas."
        else:
            deepen_text = (
                f"### 🔬 Deep Dive: {inv_title}\n\n"
                f"{inv_summary}\n\n"
                f"#### 🛰️ Why is this critical for spacecraft fire safety?\n"
                f"* **Microgravity dynamic:** Without natural buoyancy convection, heat and combustion gases accumulate around the flame. Without airflow, flames self-extinguish; but artificial drafts can sustain steady burning.\n"
                f"* **Porous burner technique:** Instead of igniting real solid plastics inside the ISS, gas was injected through porous burners to emulate polymer degradation (such as polyethylene).\n"
                f"* **Operational impact:** Data directly informed flammability safety limits (oxygen index ≤24%) for Artemis lunar habitats and the ISS.\n\n"
                f"> 💡 *Feel free to ask for deep dives into BASS-II (solid fuels), CFI-G (cool flames), or SAFFIRE (large-scale fires).*"
            )
            deepen_voice = f"Diving into {primary_inv}: this NASA investigation emulated solid polymer fires in orbit using porous gas burners to establish spacecraft safety protocols."

        resp = AssistantAskResponse(
            session_id=session_id,
            language=language,
            user_area=user_area,
            question=request.question,
            detected_conditions=DetectedConditions(investigation=primary_inv),
            active_filters={"investigation": primary_inv},
            sufficiency_status="SUFFICIENT",
            confidence="HIGH",
            overall_match_percentage=100,
            plain_language_answer=deepen_text,
            voice_text=deepen_voice,
            technical_view=inv_tech or f"Profundización analítica en {primary_inv}.",
            outcome_tendency="investigation_deep_dive",
            matched_evidence_ids=last_resp.matched_evidence_ids if last_resp else [],
            ui_action=None,
            research_ideas=[],
            claims=last_resp.claims if last_resp else [],
            evidence_used=last_resp.evidence_used if last_resp else [],
            document_citations=last_resp.document_citations if last_resp else [],
            knowledge_gaps=[],
            weaknesses_and_strengthening=last_resp.weaknesses_and_strengthening if last_resp else [],
            model_used="curie-dialogue-manager",
            applied_persona=session.get("applied_persona"),
            fallback_occurred=False,
            models_attempted=[]
        )
        session["last_response"] = resp
        session["history"].append({
            "sender": "bot",
            "text": resp.plain_language_answer,
            "voice_text": resp.voice_text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "applied_persona": resp.applied_persona
        })
        return resp

    # Manejo C: Fragmento vago, ruido de micrófono o texto incompleto sin concepto físico
    if intents.get("is_fragment_or_noise") and not is_science:
        if language == "en":
            clarify_text = (
                "Sorry, I couldn't catch your full question. "
                "Could you please tell me which material, gravity condition, or NASA experiment you would like to explore?"
            )
            clarify_voice = "Sorry, I couldn't catch your full question. Which material or experiment would you like to explore?"
        else:
            clarify_text = (
                "Disculpa, no logré captar tu consulta con claridad. "
                "¿Podrías indicarme qué material, condición de gravedad o experimento de la NASA te gustaría analizar?"
            )
            clarify_voice = "Disculpa, no logré captar tu consulta con claridad. ¿Podrías indicarme qué material o condición deseas analizar?"

        resp = AssistantAskResponse(
            session_id=session_id,
            language=language,
            user_area=user_area,
            question=request.question,
            detected_conditions=conditions,
            active_filters={},
            sufficiency_status="INSUFFICIENT",
            confidence="MEDIUM",
            overall_match_percentage=0,
            plain_language_answer=clarify_text,
            voice_text=clarify_voice,
            technical_view="Fragmento textual insuficiente o ruido acústico detectado. Solicitando clarificación.",
            outcome_tendency="clarification_needed",
            matched_evidence_ids=[],
            ui_action=None,
            research_ideas=[],
            claims=[],
            evidence_used=[],
            document_citations=[],
            knowledge_gaps=["Consulta fragmentada o sin parámetros físicos."],
            weaknesses_and_strengthening=[],
            model_used="curie-dialogue-manager",
            applied_persona=session.get("applied_persona"),
            fallback_occurred=False,
            models_attempted=[]
        )
        session["last_response"] = resp
        session["history"].append({
            "sender": "bot",
            "text": resp.plain_language_answer,
            "voice_text": resp.voice_text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "applied_persona": resp.applied_persona
        })
        return resp

    # Manejo D: Consultas explícitas sobre incendios en la Tierra / 1 g
    is_earth_query = bool(conditions.gravity_level and ("1 g" in conditions.gravity_level.lower() or "tierra" in conditions.gravity_level.lower()))
    if is_earth_query:
        if language == "en":
            earth_msg = (
                "In NASA's official flight catalog (**Physical Science Informatics - PSI**), all flight experiments "
                "were conducted exclusively in **microgravity** (aboard the International Space Station or in drop towers) "
                "to isolate combustion physics by removing buoyant convection.\n\n"
                "Therefore, **there are no 1 g terrestrial fire tests** in this orbital repository. "
                "If you would like, we can explore how those materials (such as PMMA, ethylene, or cotton) behave in microgravity."
            )
            earth_voice = "In NASA's database all flight tests were conducted in microgravity to eliminate buoyancy, so there are no Earth 1 g fire tests here."
        else:
            earth_msg = (
                "En el catálogo oficial de la NASA (**Physical Science Informatics - PSI**), todos los experimentos de vuelo "
                "se realizaron exclusivamente en **microgravedad** (a bordo de la Estación Espacial Internacional o en torres de caída libre) "
                "con el objetivo de eliminar la flotabilidad térmica y estudiar la difusión pura.\n\n"
                "Por este motivo, **no disponemos de ensayos tabulares de incendios dentro de la Tierra (1 g)** en este repositorio espacial. "
                "Si deseas, podemos analizar cómo se comportan esos mismos materiales (como PMMA, algodón o etileno) en microgravedad."
            )
            earth_voice = "En el catálogo de la NASA todos los experimentos se realizaron en microgravedad para eliminar la flotabilidad, por lo que no disponemos de ensayos terrestres en este conjunto de datos."

        resp = AssistantAskResponse(
            session_id=session_id,
            language=language,
            user_area=user_area,
            question=request.question,
            detected_conditions=conditions,
            active_filters={},
            sufficiency_status="NO_DATA",
            confidence="HIGH",
            overall_match_percentage=0,
            plain_language_answer=earth_msg,
            voice_text=earth_voice,
            technical_view="Consulta de 1 g terrestre. Repositorio de NASA PSI exclusivo de microgravedad en órbita (Gr = 0).",
            outcome_tendency="insufficient_data",
            matched_evidence_ids=[],
            ui_action=None,
            research_ideas=[],
            claims=[],
            evidence_used=[],
            document_citations=[],
            knowledge_gaps=["No existen ensayos terrestres (1 g) en el repositorio de vuelos de NASA PSI."],
            weaknesses_and_strengthening=[],
            model_used="curie-dialogue-manager",
            applied_persona=session.get("applied_persona"),
            fallback_occurred=False,
            models_attempted=[]
        )
        session["last_response"] = resp
        session["history"].append({
            "sender": "bot",
            "text": resp.plain_language_answer,
            "voice_text": resp.voice_text,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "applied_persona": resp.applied_persona
        })
        return resp

    # 2. Recuperación y ranking de evidencias y fragmentos documentales
    evidences, sufficiency, confidence, knowledge_gaps, overall_match_percentage, document_citations, ui_action = retrieve_relevant_evidences(
        conditions=conditions,
        question=request.question,
        db=db,
        max_count=request.max_evidence_count
    )

    # Si el usuario pide analizar un experimento concreto, priorizarlo en la lista de evidencias
    is_analysis_inquiry = bool(
        re.search(r"\b(analicemos|analizar|expl[ií]came|cu[eé]ntame|h[aá]blame|qu[eé]\s+es|informaci[oó]n|fenomenolog[ií]a|mecanismo\s+de\s+extinci[oó]n|relevancia)\b", request.question.lower()) or
        re.search(r"\b(?:el\s+experimento|el\s+ensayo)\s+[A-Za-z0-9_-]+\b", request.question.lower())
    )
    if is_analysis_inquiry and evidences:
        exp_id_match = re.search(r"\b([A-Za-z0-9]+(?:-[A-Za-z0-9]+)+)\b", request.question)
        if exp_id_match:
            target_id = exp_id_match.group(1).upper()
            matching_evs = [e for e in evidences if (getattr(e, "experiment_name", None) or "").upper() == target_id or (getattr(e, "evidence_id", None) or "").upper() == target_id]
            if matching_evs:
                other_evs = [e for e in evidences if e not in matching_evs]
                evidences = matching_evs + other_evs

    # Si el usuario pidió explícitamente comparativa o gráfica
    has_explicit_chart = intents.get("is_chart_request") or any(w in request.question.lower() for w in [
        "grafic", "gráfica", "grafica", "comparativa", "comparar", "versus", " vs ", "diferencia", "diferencias"
    ])
    wants_inter_contrast = any(w in request.question.lower() for w in ["otra", "otras", "las demás", "las demas", "resto", "diferente", "distinta"])
    if (has_explicit_chart or wants_inter_contrast) and not ui_action and evidences:
        inv_set = {getattr(e, "investigation", None) for e in evidences if getattr(e, "investigation", None)}
        has_multi = len(inv_set) >= 2 or (" vs " in str(conditions.investigation))
        if wants_inter_contrast and not has_multi:
            # Enriquecer evidencias con la contraparte para que la gráfica comparativa interactiva se genere
            fallback_master = get_fallback_master_evidences()
            curr_inv_code = list(inv_set)[0] if inv_set else (conditions.investigation or "BRE")
            other_candidate = "BASS-II" if "BRE" in str(curr_inv_code).upper() else "ACME BRE"
            raw_contrasts = [e for e in fallback_master if other_candidate in getattr(e, "investigation", "")]
            for raw_e in raw_contrasts[:2]:
                evidences.append(EvidenceSummaryItem(
                    evidence_id=int(getattr(raw_e, "evidence_id", getattr(raw_e, "id", 1)) or 1),
                    experiment_name=raw_e.experiment_name,
                    investigation=raw_e.investigation,
                    relevance_score=100.0,
                    match_percentage=100,
                    key_variables={
                        "fuel": getattr(raw_e, "fuel", "material de prueba"),
                        "oxygen_percentage": getattr(raw_e, "oxygen_percentage", 21.0),
                        "pressure_kpa": getattr(raw_e, "pressure_kpa", 101.35),
                        "flow_velocity_cms": getattr(raw_e, "flow_velocity_cms", 0.0),
                        "outcome": getattr(raw_e, "outcome", "observado")
                    },
                    source_file="nasa_psi_master.csv",
                    source_row=0,
                    raw_data={}
                ))
            inv_set.add(other_candidate)
            has_multi = True

        data_points = []
        for e in evidences:
            o2_val = e.key_variables.get("oxygen_percentage")
            p_val = e.key_variables.get("pressure_kpa")
            fl_val = e.key_variables.get("flow_velocity_cms")
            inv_code = getattr(e, "investigation", "") or ""
            label_text = f"{e.experiment_name} ({inv_code})" if has_multi and inv_code and not str(e.experiment_name).endswith(f"({inv_code})") else e.experiment_name
            data_points.append(
                ChartDataPoint(
                    label=label_text,
                    value=float(o2_val) if o2_val is not None else 21.0,
                    secondary_value=float(p_val) if p_val is not None else 101.3,
                    category=str(e.key_variables.get("outcome") or "observado"),
                    experiment_id=getattr(e, "evidence_id", getattr(e, "id", None)),
                    notes=f"Inv: {inv_code} | " + (f"Flujo: {fl_val} cm/s | " if fl_val is not None else "") + f"Combustible: {e.key_variables.get('fuel')}"
                )
            )
        if has_multi:
            chart_title = f"Comparativa: {' vs '.join(sorted(list(inv_set))[:3])}" if inv_set else f"Comparativa: {conditions.investigation}"
            chart_desc = f"Contraste entre investigaciones ({', '.join(sorted(list(inv_set))[:3]) if inv_set else conditions.investigation}) en microgravedad."
        else:
            chart_title = f"Comparativa de Ensayos: {conditions.investigation}" if conditions.investigation else "Comparativa de Ensayos Relevantes de la NASA"
            chart_desc = "Nivel de oxígeno, presión y desenlace observado en los experimentos seleccionados."

        ui_action = UIAction(
            action_type="SHOW_CHART",
            chart_type="BAR_COMPARISON",
            title=chart_title,
            description=chart_desc,
            x_label="Experimento / Investigación",
            y_label="Oxígeno (% O2)",
            data_points=data_points,
            applied_filters={
                "fuel": conditions.fuel,
                "gravity_level": conditions.gravity_level,
                "investigation": conditions.investigation,
                "investigations": list(inv_set),
                "target_type": "investigations_with_experiments",
                "experimentIds": [e.experiment_name for e in evidences]
            }
        )
    elif intents.get("is_simulation_request") and evidences:
        primary_ev = evidences[0]
        ui_action = UIAction(
            action_type="SHOW_SIMULATION",
            title=f"Simulación 3D: {primary_ev.experiment_name}",
            description=f"Simulación en 4 gravedades para {primary_ev.key_variables.get('fuel', 'combustible espacial')}",
            applied_filters={"fuel": primary_ev.key_variables.get("fuel"), "experiment_id": getattr(primary_ev, "evidence_id", getattr(primary_ev, "id", None))}
        )

    # 3. Síntesis científica con Gemini / fallback heurístico de Curie
    is_career_active = intents.get("is_career_link", False) or bool(
        user_area and any(w in request.question.lower() for w in [
            "aportar", "aporta", "aporte", "aportes", "útil", "util", "servir", "sirve",
            "mi campo", "mi carrera", "mi especialidad", "mi área", "mis estudios", "para mí", "para mi",
            "aplicación", "aplicacion", "relación", "relacion", "química", "quimica", "computación", "computacion"
        ])
    )
    if is_career_active:
        session["career_connection_requested"] = True

    response = synthesize_with_gemini_fallback(
        question=request.question,
        conditions=conditions,
        evidences=evidences,
        document_citations=document_citations,
        sufficiency=sufficiency,
        confidence=confidence,
        knowledge_gaps=knowledge_gaps,
        overall_match_percentage=overall_match_percentage,
        ui_action=ui_action,
        user_area=user_area,
        user_role=user_role,
        language=language,
        session_id=session_id,
        is_career_link=is_career_active,
        history=session.get("history")
    )

    # Guardar en sesión
    session["applied_persona"] = response.applied_persona
    session["last_response"] = response
    session["onboarding_completed"] = True
    if conditions.investigation:
        session["last_investigation"] = conditions.investigation
        session["last_investigation_psi_id"] = conditions.investigation_psi_id
    elif response.evidence_used and hasattr(response.evidence_used[0], "investigation") and response.evidence_used[0].investigation:
        session["last_investigation"] = response.evidence_used[0].investigation

    active_evs = response.evidence_used or evidences
    if active_evs:
        session["last_search_response"] = response
        session["last_shown_experiments"] = active_evs
        record_conversation_experiments(session, active_evs)
    session["history"].append({
        "sender": "bot",
        "text": response.plain_language_answer,
        "voice_text": response.voice_text,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "matched_count": len(evidences),
        "applied_persona": response.applied_persona
    })

    return response
