"""
Catálogo Oficial de las 24 Investigaciones de Ciencia de la Combustión de NASA PSI
Contiene los metadatos científicos consolidados, niveles de prioridad (#1 al #24),
pilares de seguridad (Prevención, Detección, Supresión), plataformas de vuelo,
materiales evaluados y justificación científica objetiva para cada proyecto.
"""

from typing import Optional, Any

OFFICIAL_INVESTIGATIONS_CATALOG: list[dict[str, Any]] = [
    {
        "id": "PSI-98",
        "code": "SAFFIRE-I",
        "name": "Spacecraft Fire Safety Experiment-I (SAFFIRE-I)",
        "priority_rank": 1,
        "priority_score": 82.8,
        "priority_tier": "CORE",
        "priority_tier_es": "★ Prioridad 1: Core Flight",
        "priority_tier_en": "★ Priority 1: Core Flight",
        "safety_pillar": "Prevention & Flammability",
        "safety_pillar_es": "🛡️ Prevención e Inflamabilidad",
        "safety_pillar_en": "🛡️ Prevention & Flammability",
        "platform_es": "Nave de carga no tripulada Cygnus (Orbital ATK / Northrop Grumman) tras desacople de la ISS",
        "platform_en": "Cygnus uncrewed resupply vehicle post-ISS departure",
        "fuel_category_es": "Sólido (Tela compuesta SIBAL: 75% algodón / 25% fibra de vidrio, hoja de 1.0 m × 0.4 m)",
        "fuel_category_en": "Solid (SIBAL composite fabric: 75% cotton / 25% fiberglass, 1.0 m × 0.4 m)",
        "why_priority_es": (
            "Es la investigación #1 con la mayor puntuación de relevancia (82.8/100) al ser el primer experimento "
            "histórico de combustión a escala real (muestra de 1 metro) ejecutado dentro de una nave espacial en órbita. "
            "Demostró cuantitativamente que los incendios de gran tamaño no se autoextinguen en microgravedad, cambiando "
            "los estándares de seguridad para Orion y Artemis."
        ),
        "why_priority_en": (
            "Ranked #1 with highest relevance score (82.8/100) as the historic first large-scale solid fire experiment "
            "conducted inside an orbital spacecraft. It proved that large-scale fires do not self-extinguish in microgravity."
        ),
        "why_pillar_es": (
            "Pertenece al pilar de Prevención e Inflamabilidad porque cuantifica los límites de ignición y velocidad de propagación "
            "de materiales sólidos a escala de cabina, definiendo qué compuestos textiles y estructurales son seguros para misiones tripuladas."
        ),
        "why_pillar_en": (
            "Classified under Prevention & Flammability because it establishes large-scale solid material flammability and flame spread thresholds."
        ),
        "key_findings_es": "Propagación continua sostenida a 20 cm/s de flujo forzado en atmósfera ambiental terrestre (21.5% O₂, 101.3 kPa).",
        "aliases": ["saffire-i", "saffire-1", "saffire1", "saffire", "psi-98", "psi 98", "98"]
    },
    {
        "id": "PSI-25",
        "code": "BASS-II",
        "name": "Burning and Suppression of Solids - II (BASS-II)",
        "priority_rank": 2,
        "priority_score": 81.8,
        "priority_tier": "CORE",
        "priority_tier_es": "★ Prioridad 1: Core Flight",
        "priority_tier_en": "★ Priority 1: Core Flight",
        "safety_pillar": "Suppression",
        "safety_pillar_es": "🧯 Supresión y Extinción",
        "safety_pillar_en": "🧯 Suppression & Extinction",
        "platform_es": "Microgravity Science Glovebox (MSG) de la Estación Espacial Internacional (ISS)",
        "platform_en": "ISS Microgravity Science Glovebox (MSG)",
        "fuel_category_es": "Sólido (Polioximetileno POM, Acrílico PMMA, Telas compuestas SIBAL)",
        "fuel_category_en": "Solid (Polyoxymethylene POM, PMMA acrylic, SIBAL fabrics)",
        "why_priority_es": (
            "Ocupa el puesto #2 con 81.8/100 puntos al contar con un banco masivo de datos de vuelo espacial real "
            "(cientos de corridas cuantitativas en la ISS). Validó cómo el flujo de aire residual de la cabina "
            "controla la supervivencia o autoextinción de la flama sólida."
        ),
        "why_priority_en": (
            "Ranked #2 with 81.8/100 points due to its extensive ISS orbital flight dataset quantifying how airflow velocity dictates solid flame survival."
        ),
        "why_pillar_es": (
            "Pertenece al pilar de Supresión porque demostró que al cortar la ventilación forzada por debajo de ~1 cm/s, "
            "las pérdidas de calor por radiación superan a la reacción química, provocando la autoextinción pasiva "
            "por asfixia radiativa (radiative quenching) sin necesidad de liberar extintores químicos tóxicos."
        ),
        "why_pillar_en": (
            "Belongs to Suppression & Extinction because it established passive radiative quenching via ventilation cutoff as an effective fire suppression tactic."
        ),
        "key_findings_es": "Autoextinción espontánea por asfixia radiativa al cortar el flujo de aire por debajo de 1 cm/s.",
        "aliases": ["bass-ii", "bass-2", "bass2", "psi-25", "psi 25", "25"]
    },
    {
        "id": "PSI-26",
        "code": "BASS",
        "name": "Burning and Suppression of Solids (BASS)",
        "priority_rank": 3,
        "priority_score": 81.8,
        "priority_tier": "CORE",
        "priority_tier_es": "★ Prioridad 1: Core Flight",
        "priority_tier_en": "★ Priority 1: Core Flight",
        "safety_pillar": "Suppression",
        "safety_pillar_es": "🧯 Supresión y Extinción",
        "safety_pillar_en": "🧯 Suppression & Extinction",
        "platform_es": "Microgravity Science Glovebox (MSG) de la Estación Espacial Internacional (ISS)",
        "platform_en": "ISS Microgravity Science Glovebox (MSG)",
        "fuel_category_es": "Sólido (Varillas de PMMA, láminas planas de cera, telas ignífugas espaciales)",
        "fuel_category_en": "Solid (PMMA rods, wax slabs, spacecraft-grade textiles)",
        "why_priority_es": (
            "Ocupa el puesto #3 con 81.8/100 puntos al establecer los cimientos del banco de datos de sólidos orbitales de la NASA. "
            "Descubrió que materiales considerados autoextinguibles en Tierra bajo la norma NASA-STD-6001 pueden arder de forma continua en el espacio."
        ),
        "why_priority_en": (
            "Ranked #3 with 81.8/100 points for discovering that materials self-extinguishing in 1 g Earth gravity can burn continuously in microgravity."
        ),
        "why_pillar_es": (
            "Pertenece al pilar de Supresión porque identificó los límites críticos de flujo y concentración de oxígeno requeridos "
            "para extinguir materiales poliméricos en cabinas orbitales."
        ),
        "why_pillar_en": (
            "Classified under Suppression because it determined critical extinction airflow and oxygen boundaries for cabin polymers."
        ),
        "key_findings_es": "Combustión sostenida en microgravedad con brisas leves (1 a 5 cm/s) donde en Tierra a 1 g el fuego se autoextingue.",
        "aliases": ["bass", "psi-26", "psi 26", "26"]
    },
    {
        "id": "PSI-20",
        "code": "ACME BRE",
        "name": "Burning Rate Emulator (ACME BRE)",
        "priority_rank": 4,
        "priority_score": 77.0,
        "priority_tier": "CORE",
        "priority_tier_es": "★ Prioridad 1: Core Flight",
        "priority_tier_en": "★ Priority 1: Core Flight",
        "safety_pillar": "Prevention & Flammability",
        "safety_pillar_es": "🛡️ Prevención e Inflamabilidad",
        "safety_pillar_en": "🛡️ Prevention & Flammability",
        "platform_es": "Combustion Integrated Rack (CIR) de la Estación Espacial Internacional (ISS)",
        "platform_en": "ISS Combustion Integrated Rack (CIR)",
        "fuel_category_es": "Gaseoso (Etileno puro y diluido emulando pirólisis de sólidos poliméricos)",
        "fuel_category_en": "Gas (Ethylene emulating solid polymer degradation)",
        "why_priority_es": (
            "Ocupa el puesto #4 con 77.0/100 puntos por sus extensas corridas en el rack CIR de la ISS, permitiendo aislar la "
            "transferencia de calor de la cinética química para mapear con precisión matemática los límites de inflamabilidad espacial."
        ),
        "why_priority_en": (
            "Ranked #4 with 77.0/100 points for extensive ISS CIR flight trials decoupling heat feedback from chemical kinetics."
        ),
        "why_pillar_es": (
            "Pertenece a Prevención e Inflamabilidad porque cuantifica el límite de concentración de oxígeno (LOC) en atmósferas "
            "enriquecidas (21% a 40% O₂) para garantizar que la atmósfera de las cápsulas espaciales no soporte combustión accidental."
        ),
        "why_pillar_en": (
            "Under Prevention & Flammability for quantifying Limiting Oxygen Concentrations (LOC) across exploration atmospheres (21%–40% O₂)."
        ),
        "key_findings_es": "En aire estándar (21% O₂) se autoextingue por pérdidas radiativas sin flujo; con ≥26.5% O₂ se sostiene de forma estable.",
        "aliases": ["acme bre", "bre", "psi-20", "psi 20", "20"]
    },
    {
        "id": "PSI-159",
        "code": "ACME CFI-G",
        "name": "Cool Flames Investigation with Gases (ACME CFI-G)",
        "priority_rank": 5,
        "priority_score": 76.0,
        "priority_tier": "CORE",
        "priority_tier_es": "★ Prioridad 1: Core Flight",
        "priority_tier_en": "★ Priority 1: Core Flight",
        "safety_pillar": "Prevention & Flammability",
        "safety_pillar_es": "🛡️ Prevención e Inflamabilidad",
        "safety_pillar_en": "🛡️ Prevention & Flammability",
        "platform_es": "Combustion Integrated Rack (CIR) de la Estación Espacial Internacional (ISS)",
        "platform_en": "ISS Combustion Integrated Rack (CIR)",
        "fuel_category_es": "Gaseoso (n-butano, propano, n-pentano diluidos)",
        "fuel_category_en": "Gas (Diluted n-butane, propane, n-pentane)",
        "why_priority_es": (
            "Ocupa el puesto #5 con 76.0/100 puntos al documentar el descubrimiento de llamas frías gaseosas estacionarias "
            "en microgravedad, aportando datos de vuelo únicos para la termodinámica de hidrocarburos espaciales."
        ),
        "why_priority_en": (
            "Ranked #5 with 76.0/100 points for discovering steady gaseous cool diffusion flames in microgravity."
        ),
        "why_pillar_es": (
            "Pertenece a Prevención porque define los límites seguros de almacenamiento y manipulación de solventes "
            "y gases volátiles en hábitats tripulados para evitar regímenes de combustión fría no detectados."
        ),
        "why_pillar_en": (
            "Classified under Prevention for setting flammability thresholds for volatile solvents and gases in closed habitats."
        ),
        "key_findings_es": "Combustión difusiva invisible a baja temperatura (300 °C - 600 °C) sostenida por química de radicales peroxi.",
        "aliases": ["acme cfi-g", "cfi-g", "cfig", "psi-159", "psi 159", "159"]
    },
    {
        "id": "PSI-101",
        "code": "SAME-R",
        "name": "Smoke Aerosol Measurement Experiment-Reflight (SAME-R)",
        "priority_rank": 6,
        "priority_score": 75.8,
        "priority_tier": "CORE",
        "priority_tier_es": "★ Prioridad 1: Core Flight",
        "priority_tier_en": "★ Priority 1: Core Flight",
        "safety_pillar": "Detection",
        "safety_pillar_es": "📡 Detección Temprana",
        "safety_pillar_en": "📡 Early Detection",
        "platform_es": "Microgravity Science Glovebox (MSG) de la Estación Espacial Internacional (ISS)",
        "platform_en": "ISS Microgravity Science Glovebox (MSG)",
        "fuel_category_es": "Sólido y Líquido (Pirólisis de cables de aviónica con aislamiento de Teflón PTFE, Kapton, silicona, celulosa)",
        "fuel_category_en": "Solid & Liquid (Pyrolysis of aircraft cabling with PTFE Teflon, Kapton, silicone, cellulose insulation)",
        "why_priority_es": (
            "Ocupa el puesto #6 con 75.8/100 puntos al pertenecer al grupo Core Flight de vuelo orbital real. "
            "Sus 20 ensayos cuantitativos a bordo de la ISS proporcionaron la primera base de datos experimental "
            "sobre la morfología y tamaño real de las partículas de humo producidas por sobrecalentamiento eléctrico en microgravedad."
        ),
        "why_priority_en": (
            "Ranked #6 with 75.8/100 points in Tier 1 Core Flight. Its 20 quantitative ISS orbital trials provided the first empirical "
            "dataset measuring particulate morphology and size distribution from electrical overheating in zero gravity."
        ),
        "why_pillar_es": (
            "Pertenece al pilar de Detección Temprana porque resolvió la causa por la cual los detectores de humo convencionales "
            "terrestres quedan ciegos o responden con retraso crítico en el espacio: al no existir flotabilidad gravitacional (convección = 0), "
            "el humo no asciende al techo y las partículas coagulan en aglomerados gigantes de estructura fractal. Sus mediciones permitieron "
            "calibrar los detectores ópticos e ionizantes de la ISS, naves comerciales (Dragon, Cygnus) y el programa Artemis."
        ),
        "why_pillar_en": (
            "Classified under Early Detection because it solved why Earth smoke sensors fail in space: lacking buoyancy, smoke does not rise, "
            "coagulating instead into large fractal particulates that bypass optical alarms. Its data calibrated ISS, Dragon, and Artemis detectors."
        ),
        "key_findings_es": "Las partículas de humo de pirólisis en microgravedad coagulan en aglomerados de diámetro aerodinámico mucho mayor que en la Tierra a 1 g.",
        "aliases": ["same-r", "same r", "samer", "psi-101", "psi 101", "101"]
    },
    {
        "id": "PSI-69",
        "code": "FLEX",
        "name": "Flame Extinguishment Experiment (FLEX)",
        "priority_rank": 7,
        "priority_score": 75.8,
        "priority_tier": "CORE",
        "priority_tier_es": "★ Prioridad 1: Core Flight",
        "priority_tier_en": "★ Priority 1: Core Flight",
        "safety_pillar": "Suppression",
        "safety_pillar_es": "🧯 Supresión y Extinción",
        "safety_pillar_en": "🧯 Suppression & Extinction",
        "platform_es": "Multi-User Droplet Combustion Apparatus (CIR / MDCA) de la ISS",
        "platform_en": "ISS Multi-User Droplet Combustion Apparatus (CIR / MDCA)",
        "fuel_category_es": "Líquido (Gotas esféricas libres de heptano, metanol y n-decano)",
        "fuel_category_en": "Liquid (Free-floating spherical droplets of heptane, methanol, n-decane)",
        "why_priority_es": (
            "Ocupa el puesto #7 con 75.8/100 puntos al ser la investigación que realizó el descubrimiento histórico de las "
            "Llamas Frías (Cool Flames) en 2012 a bordo de la ISS, transformando la física de la combustión mundial."
        ),
        "why_priority_en": (
            "Ranked #7 with 75.8/100 points for the historic 2012 discovery of Cool Flames aboard the ISS in liquid droplet combustion."
        ),
        "why_pillar_es": (
            "Pertenece a Supresión porque determinó la efectividad de agentes supresores gaseosos (CO₂, Helio, Nitrógeno) "
            "y demostró que tras la extinción de una llama caliente visible puede persistir combustión fría invisible con riesgo de reignición."
        ),
        "why_pillar_en": (
            "Under Suppression because it quantified inerting agent efficacy (CO₂, He, N₂) and warned against cool flame reignition hazards."
        ),
        "key_findings_es": "Transición de flama difusiva caliente (1,500 K) a combustión fría invisible (600 K - 800 K) tras apagado radiativo.",
        "aliases": ["flex", "psi-69", "psi 69", "69"]
    },
    {
        "id": "PSI-102",
        "code": "SAME",
        "name": "Smoke Aerosol Measurement Experiment (SAME)",
        "priority_rank": 8,
        "priority_score": 69.8,
        "priority_tier": "CORE",
        "priority_tier_es": "★ Prioridad 1: Core Flight",
        "priority_tier_en": "★ Priority 1: Core Flight",
        "safety_pillar": "Detection",
        "safety_pillar_es": "📡 Detección Temprana",
        "safety_pillar_en": "📡 Early Detection",
        "platform_es": "Microgravity Science Glovebox (MSG) de la Estación Espacial Internacional (ISS)",
        "platform_en": "ISS Microgravity Science Glovebox (MSG)",
        "fuel_category_es": "Líquido y Sólido (Gases y partículas de pirólisis de materiales de aviónica)",
        "fuel_category_en": "Liquid & Solid (Pyrolysis gases and particulates from avionics materials)",
        "why_priority_es": (
            "Ocupa el puesto #8 con 69.8/100 puntos en Core Flight por ser la misión precursora en la ISS que demostró que el "
            "humo en microgravedad altera profundamente la dispersión óptica infrarroja debido al prolongado tiempo de residencia."
        ),
        "why_priority_en": (
            "Ranked #8 with 69.8/100 points in Core Flight as the pioneering ISS mission showing how zero-g alters smoke optical scattering."
        ),
        "why_pillar_es": (
            "Pertenece a Detección Temprana porque suministró la base experimental para diseñar detectores de dispersión láser "
            "multiángulo capaces de diferenciar humo de combustión de vapor o condensación en cabina."
        ),
        "why_pillar_en": (
            "Classified under Early Detection for delivering empirical data to develop multi-angle laser sensors distinguishing smoke from cabin vapor."
        ),
        "key_findings_es": "La ausencia de corrientes convectivas produce morfologías de aerosol que alteran la dispersión de luz en sensores comerciales.",
        "aliases": ["same", "psi-102", "psi 102", "102"]
    },
    {
        "id": "PSI-68",
        "code": "FLEX-2",
        "name": "Flame Extinguishment Experiment - 2 (FLEX-2)",
        "priority_rank": 9,
        "priority_score": 69.8,
        "priority_tier": "CORE",
        "priority_tier_es": "★ Prioridad 1: Core Flight",
        "priority_tier_en": "★ Priority 1: Core Flight",
        "safety_pillar": "Suppression",
        "safety_pillar_es": "🧯 Supresión y Extinción",
        "safety_pillar_en": "🧯 Suppression & Extinction",
        "platform_es": "Multi-User Droplet Combustion Apparatus (CIR / MDCA) de la ISS",
        "platform_en": "ISS Multi-User Droplet Combustion Apparatus (CIR / MDCA)",
        "fuel_category_es": "Líquido (Gotas libres y soportadas de mezclas binarias de hidrocarburos)",
        "fuel_category_en": "Liquid (Free and tethered droplets of binary hydrocarbon blends)",
        "why_priority_es": (
            "Ocupa el puesto #9 con 69.8/100 puntos al profundizar en la cinética de extinción en mezclas de combustibles líquidos en la ISS."
        ),
        "why_priority_en": (
            "Ranked #9 with 69.8/100 points for characterizing extinction kinetics in binary fuel blends in zero gravity."
        ),
        "why_pillar_es": (
            "Pertenece a Supresión porque determinó los umbrales de extinción por enfriamiento radiativo en gotas de combustible interactuantes."
        ),
        "why_pillar_en": (
            "Under Suppression for mapping radiative cooling extinction thresholds in interacting droplet arrays."
        ),
        "key_findings_es": "Interacciones entre múltiples gotas en microgravedad retrasan la extinción y prolongan el régimen de llama fría.",
        "aliases": ["flex-2", "flex 2", "flex2", "psi-68", "psi 68", "68"]
    },
    {
        "id": "PSI-99",
        "code": "SAFFIRE-II",
        "name": "Spacecraft Fire Safety Experiment-II (SAFFIRE-II)",
        "priority_rank": 10,
        "priority_score": 67.8,
        "priority_tier": "CORE",
        "priority_tier_es": "★ Prioridad 1: Core Flight",
        "priority_tier_en": "★ Priority 1: Core Flight",
        "safety_pillar": "Prevention & Flammability",
        "safety_pillar_es": "🛡️ Prevención e Inflamabilidad",
        "safety_pillar_en": "🛡️ Prevention & Flammability",
        "platform_es": "Nave de carga Cygnus (Orbital ATK)",
        "platform_en": "Cygnus Cargo Vehicle (Orbital ATK)",
        "fuel_category_es": "Sólido (Muestras múltiples: PMMA, Nomex, Sibal, Teflón de 5 cm × 30 cm)",
        "fuel_category_en": "Solid (Multiple samples: PMMA, Nomex, Sibal, Teflon, 5 cm × 30 cm)",
        "why_priority_es": (
            "Ocupa el puesto #10 con 67.8/100 puntos en Core Flight por ensayar probetas de materiales aeroespaciales en una cabina espacial real."
        ),
        "why_priority_en": (
            "Ranked #10 with 67.8/100 points for orbital testing of multiple aerospace materials in a full-scale spacecraft cabin."
        ),
        "why_pillar_es": (
            "Pertenece a Prevención e Inflamabilidad porque evaluó la Concentración Límite de Oxígeno (LOC) para diversos materiales estructurales."
        ),
        "why_pillar_en": (
            "Classified under Prevention & Flammability for establishing Limiting Oxygen Concentrations (LOC) for structural materials."
        ),
        "key_findings_es": "Identificó los límites de inflamabilidad de materiales sintéticos espaciales en condiciones de microgravedad.",
        "aliases": ["saffire-ii", "saffire-2", "saffire2", "psi-99", "psi 99", "99"]
    },
    {
        "id": "PSI-100",
        "code": "SAFFIRE-III",
        "name": "Spacecraft Fire Safety Experiment-III (SAFFIRE-III)",
        "priority_rank": 11,
        "priority_score": 67.8,
        "priority_tier": "CORE",
        "priority_tier_es": "★ Prioridad 1: Core Flight",
        "priority_tier_en": "★ Priority 1: Core Flight",
        "safety_pillar": "Prevention & Flammability",
        "safety_pillar_es": "🛡️ Prevención e Inflamabilidad",
        "safety_pillar_en": "🛡️ Prevention & Flammability",
        "platform_es": "Nave de carga Cygnus (Northrop Grumman)",
        "platform_en": "Cygnus Cargo Vehicle (Northrop Grumman)",
        "fuel_category_es": "Sólido (Hoja a gran escala de tela SIBAL bajo flujos de ventilación forzada elevados)",
        "fuel_category_en": "Solid (Large-scale SIBAL fabric under elevated forced airflow)",
        "why_priority_es": (
            "Ocupa el puesto #11 con 67.8/100 puntos por sus ensayos a escala real bajo condiciones severas de ventilación en naves orbitales."
        ),
        "why_priority_en": (
            "Ranked #11 with 67.8/100 points for full-scale orbital trials under severe forced ventilation conditions."
        ),
        "why_pillar_es": (
            "Pertenece a Prevención porque determinó la velocidad máxima de propagación de llama ante fallas catastróficas de ventilación de cabina."
        ),
        "why_pillar_en": (
            "Under Prevention for determining worst-case flame spread rates during cabin ventilation malfunctions."
        ),
        "key_findings_es": "La tasa de propagación se incrementa de forma directamente proporcional al flujo forzado de aire en cabina.",
        "aliases": ["saffire-iii", "saffire-3", "saffire3", "psi-100", "psi 100", "100"]
    },
    {
        "id": "PSI-22",
        "code": "ACME E-FIELD",
        "name": "ACME Electric-Field Effects on Laminar Diffusion Flames (E-FIELD)",
        "priority_rank": 12,
        "priority_score": 67.8,
        "priority_tier": "CORE",
        "priority_tier_es": "★ Prioridad 1: Core Flight",
        "priority_tier_en": "★ Priority 1: Core Flight",
        "safety_pillar": "Prevention & Flammability",
        "safety_pillar_es": "🛡️ Prevención e Inflamabilidad",
        "safety_pillar_en": "🛡️ Prevention & Flammability",
        "platform_es": "Combustion Integrated Rack (CIR) de la Estación Espacial Internacional (ISS)",
        "platform_en": "ISS Combustion Integrated Rack (CIR)",
        "fuel_category_es": "Gaseoso (Gas metano y etileno bajo campos eléctricos de alto voltaje hasta 10 kV)",
        "fuel_category_en": "Gas (Methane and ethylene under high-voltage electric fields up to 10 kV)",
        "why_priority_es": (
            "Ocupa el puesto #12 con 67.8/100 puntos en Core Flight por sus experimentos innovadores en la ISS aplicando campos eléctricos "
            "para controlar la estabilidad y emisión de hollín en microgravedad."
        ),
        "why_priority_en": (
            "Ranked #12 with 67.8/100 points in Core Flight for pioneering ISS trials controlling flame stability via electric fields."
        ),
        "why_pillar_es": (
            "Pertenece a Prevención e Inflamabilidad porque analiza cómo los gradientes de potencial electrostático y el viento iónico "
            "pueden estabilizar o perturbar llamas en equipos de aviónica energizados."
        ),
        "why_pillar_en": (
            "Classified under Prevention for analyzing how electrostatic potential gradients and ionic wind affect energized avionics fire risks."
        ),
        "key_findings_es": "El viento iónico generado por voltajes ≥5 kV altera la transferencia térmica y la producción de hollín en microgravedad.",
        "aliases": ["acme e-field", "e-field", "efield", "psi-22", "psi 22", "22"]
    },
    {
        "id": "PSI-39",
        "code": "CFI",
        "name": "Cool Flames Investigation (CFI)",
        "priority_rank": 13,
        "priority_score": 66.8,
        "priority_tier": "SECONDARY",
        "priority_tier_es": "✦ Prioridad 2: Modelado & Catálogo",
        "priority_tier_en": "✦ Priority 2: Modeling & Catalog",
        "safety_pillar": "Prevention & Flammability",
        "safety_pillar_es": "🛡️ Prevención e Inflamabilidad",
        "safety_pillar_en": "🛡️ Prevention & Flammability",
        "platform_es": "Combustion Integrated Rack (CIR / MDCA) de la ISS & Modelos Cinéticos",
        "platform_en": "ISS CIR / MDCA & Chemical Kinetic Modeling",
        "fuel_category_es": "Líquido (Gotas aisladas de n-heptano y n-octano)",
        "fuel_category_en": "Liquid (Isolated n-heptane and n-octane droplets)",
        "why_priority_es": (
            "Encabeza la Prioridad 2 (#13, 66.8/100 puntos) al complementar los vuelos orbitales con modelos cinéticos detallados "
            "de pirólisis y combustión a baja temperatura."
        ),
        "why_priority_en": (
            "Leads Priority 2 (#13, 66.8/100 points) by bridging orbital trials with detailed kinetic modeling of low-temperature combustion."
        ),
        "why_pillar_es": (
            "Pertenece a Prevención e Inflamabilidad porque modela las reacciones químicas de ignición y enfriamiento radiativo en microgravedad."
        ),
        "why_pillar_en": (
            "Classified under Prevention for modeling chemical ignition kinetics and radiative cooling pathways in zero gravity."
        ),
        "key_findings_es": "Validó cinéticas químicas de baja temperatura para predecir la supervivencia de llamas frías espaciales.",
        "aliases": ["cfi", "psi-39", "psi 39", "39"]
    },
    {
        "id": "PSI-117",
        "code": "CFD-CF",
        "name": "Effect of External Thermo-Convective Perturbation on Cool Flame Dynamics",
        "priority_rank": 14,
        "priority_score": 62.8,
        "priority_tier": "SECONDARY",
        "priority_tier_es": "✦ Prioridad 2: Modelado & Catálogo",
        "priority_tier_en": "✦ Priority 2: Modeling & Catalog",
        "safety_pillar": "Suppression",
        "safety_pillar_es": "🧯 Supresión y Extinción",
        "safety_pillar_en": "🧯 Suppression & Extinction",
        "platform_es": "Simulación Numérica Multidimensional CFD acoplada a OpenFOAM",
        "platform_en": "Multidimensional CFD OpenFOAM Numerical Simulation",
        "fuel_category_es": "Modelado CFD (Hidrocarburos líquidos y gaseosos)",
        "fuel_category_en": "CFD Modeling (Liquid and gaseous hydrocarbons)",
        "why_priority_es": "Ocupa el puesto #14 al brindar simulaciones CFD avanzadas para predecir extinción y perturbaciones convectivas.",
        "why_priority_en": "Ranked #14 for delivering advanced CFD simulations predicting extinction and convective perturbations.",
        "why_pillar_es": "Pertenece a Supresión porque evalúa cómo perturbaciones de ventilación pueden extinguir o desestabilizar llamas frías.",
        "why_pillar_en": "Under Suppression for analyzing how ventilation perturbations suppress or destabilize cool flames.",
        "key_findings_es": "Modeló el acoplamiento termo-convectivo en regímenes de extinción por estiramiento de llama.",
        "aliases": ["cfd-cf", "psi-117", "psi 117", "117"]
    },
    {
        "id": "PSI-106",
        "code": "SLICE",
        "name": "Structure and Liftoff In Combustion Experiment (SLICE)",
        "priority_rank": 15,
        "priority_score": 60.8,
        "priority_tier": "SECONDARY",
        "priority_tier_es": "✦ Prioridad 2: Modelado & Catálogo",
        "priority_tier_en": "✦ Priority 2: Modeling & Catalog",
        "safety_pillar": "Prevention & Flammability",
        "safety_pillar_es": "🛡️ Prevención e Inflamabilidad",
        "safety_pillar_en": "🛡️ Prevention & Flammability",
        "platform_es": "Microgravity Science Glovebox (MSG) de la ISS",
        "platform_en": "ISS Microgravity Science Glovebox (MSG)",
        "fuel_category_es": "Gaseoso (Flujo laminar de metano y etileno)",
        "fuel_category_en": "Gas (Laminar methane and ethylene flows)",
        "why_priority_es": "Ocupa el puesto #15 por sus estudios sobre desprendimiento (liftoff) y estabilidad de llama en microgravedad.",
        "why_priority_en": "Ranked #15 for analyzing flame liftoff, attachment, and stability in microgravity.",
        "why_pillar_es": "Pertenece a Prevención porque establece los límites de velocidad de flujo para evitar que una llama se desprenda y propague.",
        "why_pillar_en": "Under Prevention for establishing flow velocity thresholds preventing flame liftoff and runaway propagation.",
        "key_findings_es": "En microgravedad el umbral de desprendimiento (liftoff) se altera al eliminarse la flotabilidad natural.",
        "aliases": ["slice", "psi-106", "psi 106", "106"]
    },
    {
        "id": "PSI-23",
        "code": "ACME s-Flame",
        "name": "Structure and Response of Spherical Diffusion Flames (s-Flame)",
        "priority_rank": 16,
        "priority_score": 60.8,
        "priority_tier": "SECONDARY",
        "priority_tier_es": "✦ Prioridad 2: Modelado & Catálogo",
        "priority_tier_en": "✦ Priority 2: Modeling & Catalog",
        "safety_pillar": "Prevention & Flammability",
        "safety_pillar_es": "🛡️ Prevención e Inflamabilidad",
        "safety_pillar_en": "🛡️ Prevention & Flammability",
        "platform_es": "Combustion Integrated Rack (CIR) de la ISS",
        "platform_en": "ISS Combustion Integrated Rack (CIR)",
        "fuel_category_es": "Gaseoso (Quemador esférico poroso con hidrógeno, metano y etileno)",
        "fuel_category_en": "Gas (Spherical porous burner with hydrogen, methane, ethylene)",
        "why_priority_es": "Ocupa el puesto #16 al modelar llamas esféricas difusivas puras de 1 dimensión sin convección.",
        "why_priority_en": "Ranked #16 for modeling 1D purely diffusive spherical flames without buoyant convection.",
        "why_pillar_es": "Pertenece a Prevención porque valida modelos teóricos fundamentales de radiación y concentración límite de comburente.",
        "why_pillar_en": "Under Prevention for validating 1D radiation and oxidizer flammability boundaries.",
        "key_findings_es": "La geometría esférica en microgravedad aísla el balance térmico-radiativo puro en ausencia de convección.",
        "aliases": ["s-flame", "sflame", "psi-23", "psi 23", "23"]
    },
    {
        "id": "PSI-10",
        "code": "Flame Design",
        "name": "ACME Flame Design",
        "priority_rank": 17,
        "priority_score": 59.8,
        "priority_tier": "SECONDARY",
        "priority_tier_es": "✦ Prioridad 2: Modelado & Catálogo",
        "priority_tier_en": "✦ Priority 2: Modeling & Catalog",
        "safety_pillar": "Prevention & Flammability",
        "safety_pillar_es": "🛡️ Prevención e Inflamabilidad",
        "safety_pillar_en": "🛡️ Prevention & Flammability",
        "platform_es": "Combustion Integrated Rack (CIR) de la ISS",
        "platform_en": "ISS Combustion Integrated Rack (CIR)",
        "fuel_category_es": "Gaseoso (Metano y etileno con diluyentes inertes CO₂ y N₂)",
        "fuel_category_en": "Gas (Methane and ethylene with CO₂ and N₂ diluents)",
        "why_priority_es": "Ocupa el puesto #17 al investigar cómo diseñar químicamente llamas para optimizar eficiencia y minimizar hollín.",
        "why_priority_en": "Ranked #17 for investigating flame chemical design to optimize combustion efficiency and minimize soot.",
        "why_pillar_es": "Pertenece a Prevención e Inflamabilidad porque analiza la reducción de emisiones de hollín inflamable en cabina.",
        "why_pillar_en": "Under Prevention for investigating soot suppression and cleaner microgravity combustion.",
        "key_findings_es": "Inyección controlada de diluyentes inertes reduce drásticamente la formación de precursores de hollín.",
        "aliases": ["flame design", "flamedesign", "psi-10", "psi 10", "10"]
    },
    {
        "id": "PSI-21",
        "code": "CLD Flame",
        "name": "ACME Coflow Laminar Diffusion Flame (CLD Flame)",
        "priority_rank": 18,
        "priority_score": 59.8,
        "priority_tier": "SECONDARY",
        "priority_tier_es": "✦ Prioridad 2: Modelado & Catálogo",
        "priority_tier_en": "✦ Priority 2: Modeling & Catalog",
        "safety_pillar": "Prevention & Flammability",
        "safety_pillar_es": "🛡️ Prevención e Inflamabilidad",
        "safety_pillar_en": "🛡️ Prevention & Flammability",
        "platform_es": "Combustion Integrated Rack (CIR) de la ISS",
        "platform_en": "ISS Combustion Integrated Rack (CIR)",
        "fuel_category_es": "Gaseoso (Llamas de difusión laminar en co-flujo)",
        "fuel_category_en": "Gas (Coflow laminar diffusion flames)",
        "why_priority_es": "Ocupa el puesto #18 por sus mediciones cuantitativas de hollín y límites de extinción en llamas laminares.",
        "why_priority_en": "Ranked #18 for measuring soot inception and extinction limits in coflow laminar flames.",
        "why_pillar_es": "Pertenece a Prevención porque aporta datos sobre la formación de hollín cerca de conductos de flujo forzado.",
        "why_pillar_en": "Under Prevention for establishing soot inception models in forced duct flows.",
        "key_findings_es": "En co-flujo de microgravedad el hollín se forma en zonas más frías debido a la mayor difusión molecular.",
        "aliases": ["cld flame", "cld", "psi-21", "psi 21", "21"]
    },
    {
        "id": "PSI-62",
        "code": "BASS-FGM",
        "name": "Concurrent Flame Spread Modeling using FGM with BASS",
        "priority_rank": 19,
        "priority_score": 59.8,
        "priority_tier": "SECONDARY",
        "priority_tier_es": "✦ Prioridad 2: Modelado & Catálogo",
        "priority_tier_en": "✦ Priority 2: Modeling & Catalog",
        "safety_pillar": "Prevention & Flammability",
        "safety_pillar_es": "🛡️ Prevención e Inflamabilidad",
        "safety_pillar_en": "🛡️ Prevention & Flammability",
        "platform_es": "Simulación Numérica Flamelet Generated Manifolds (FGM) acoplada a tomografía",
        "platform_en": "FGM Numerical Simulation with Two-Color Tomography Validation",
        "fuel_category_es": "Modelado Numérico (Polímeros acrílicos PMMA)",
        "fuel_category_en": "Numerical Modeling (PMMA acrylic polymers)",
        "why_priority_es": "Ocupa el puesto #19 por validar modelos matemáticos FGM con los ensayos experimentales BASS.",
        "why_priority_en": "Ranked #19 for validating FGM mathematical manifolds against BASS orbital flight data.",
        "why_pillar_es": "Pertenece a Prevención porque predice la tasa de propagación sobre materiales sólidos en ductos de ventilación.",
        "why_pillar_en": "Under Prevention for predicting concurrent flame spread velocity over solid surfaces.",
        "key_findings_es": "El método FGM reproduce con alta fidelidad las tasas de propagación de llama medidas en la ISS.",
        "aliases": ["bass-fgm", "bassfgm", "psi-62", "psi 62", "62"]
    },
    {
        "id": "PSI-60",
        "code": "SPICE-Analysis",
        "name": "Computational and Experimental Analysis of SPICE Data Sets",
        "priority_rank": 20,
        "priority_score": 59.8,
        "priority_tier": "SECONDARY",
        "priority_tier_es": "✦ Prioridad 2: Modelado & Catálogo",
        "priority_tier_en": "✦ Priority 2: Modeling & Catalog",
        "safety_pillar": "Prevention & Flammability",
        "safety_pillar_es": "🛡️ Prevención e Inflamabilidad",
        "safety_pillar_en": "🛡️ Prevention & Flammability",
        "platform_es": "Análisis Computacional y Modelado de Cinética de Hollín",
        "platform_en": "Computational Analysis and Soot Kinetics Modeling",
        "fuel_category_es": "Modelado Numérico (Hidrocarburos gaseosos)",
        "fuel_category_en": "Numerical Modeling (Gaseous hydrocarbons)",
        "why_priority_es": "Ocupa el puesto #20 por su análisis numérico riguroso de los conjuntos de datos del proyecto SPICE.",
        "why_priority_en": "Ranked #20 for advanced numerical kinetics analysis of SPICE data sets.",
        "why_pillar_es": "Pertenece a Prevención e Inflamabilidad porque analiza los umbrales de emisión de hollín que preceden a incendios descontrolados.",
        "why_pillar_en": "Under Prevention for modeling critical soot emission thresholds preceding runaway fires.",
        "key_findings_es": "Modeló el enfriamiento radiativo causado por el hollín en la punta de la llama en microgravedad.",
        "aliases": ["spice-analysis", "psi-60", "psi 60", "60"]
    },
    {
        "id": "PSI-107",
        "code": "SPICE",
        "name": "Smoke Point In Co-flow Experiment (SPICE)",
        "priority_rank": 21,
        "priority_score": 58.8,
        "priority_tier": "SECONDARY",
        "priority_tier_es": "✦ Prioridad 2: Modelado & Catálogo",
        "priority_tier_en": "✦ Priority 2: Modeling & Catalog",
        "safety_pillar": "Detection",
        "safety_pillar_es": "📡 Detección Temprana",
        "safety_pillar_en": "📡 Early Detection",
        "platform_es": "Microgravity Science Glovebox (MSG) de la ISS",
        "platform_en": "ISS Microgravity Science Glovebox (MSG)",
        "fuel_category_es": "Gaseoso (Flujos laminares en co-flujo con metano, etileno y propano)",
        "fuel_category_en": "Gas (Laminar co-flow of methane, ethylene, propane)",
        "why_priority_es": "Ocupa el puesto #21 por determinar experimentalmente el punto crítico de emisión de humo (smoke point) en microgravedad.",
        "why_priority_en": "Ranked #21 for experimentally establishing the critical smoke point threshold in microgravity.",
        "why_pillar_es": "Pertenece a Detección Temprana porque determina el umbral exacto de flujo donde el hollín escapa hacia la cabina activando sensores.",
        "why_pillar_en": "Under Early Detection for quantifying the exact fuel flow threshold where unoxidized soot enters the cabin atmosphere.",
        "key_findings_es": "En microgravedad el punto de humo se alcanza a tasas de flujo mucho menores que en la Tierra a 1 g.",
        "aliases": ["spice", "psi-107", "psi 107", "107"]
    },
    {
        "id": "PSI-142",
        "code": "FLEX-Extinction",
        "name": "Cool Flame Transitions at Radiation / Stretch Extinction",
        "priority_rank": 22,
        "priority_score": 58.8,
        "priority_tier": "SECONDARY",
        "priority_tier_es": "✦ Prioridad 2: Modelado & Catálogo",
        "priority_tier_en": "✦ Priority 2: Modeling & Catalog",
        "safety_pillar": "Suppression",
        "safety_pillar_es": "🧯 Supresión y Extinción",
        "safety_pillar_en": "🧯 Suppression & Extinction",
        "platform_es": "Simulación Numérica con Quemadores de Contraflujo y Torres de Caída Libre",
        "platform_en": "Counterflow Burner Numerical Modeling and Drop Tower Facilities",
        "fuel_category_es": "Modelado Cinético (n-alcanos y mezclas de hidrocarburos)",
        "fuel_category_en": "Kinetic Modeling (n-alkanes and hydrocarbon blends)",
        "why_priority_es": "Ocupa el puesto #22 al modelar la transición a llamas frías bajo límites extremos de estiramiento y radiación.",
        "why_priority_en": "Ranked #22 for simulating cool flame transitions under extreme stretch and radiative limits.",
        "why_pillar_es": "Pertenece a Supresión porque analiza cómo extinguir flamas frías persistentes que no responden a técnicas convencionales.",
        "why_pillar_en": "Under Suppression for analyzing how to extinguish persistent cool flames resistant to conventional techniques.",
        "key_findings_es": "Mapeó las tasas de estiramiento aerodinámico necesarias para extinguir llamas frías en gravedad cero.",
        "aliases": ["flex-extinction", "psi-142", "psi 142", "142"]
    },
    {
        "id": "PSI-47",
        "code": "DAFT",
        "name": "Dust and Aerosol Measurement Feasibility Test (DAFT / DAFT-2)",
        "priority_rank": 23,
        "priority_score": 57.8,
        "priority_tier": "SECONDARY",
        "priority_tier_es": "✦ Prioridad 2: Modelado & Catálogo",
        "priority_tier_en": "✦ Priority 2: Modeling & Catalog",
        "safety_pillar": "Detection",
        "safety_pillar_es": "📡 Detección Temprana",
        "safety_pillar_en": "📡 Early Detection",
        "platform_es": "Módulo habitable de la Estación Espacial Internacional (ISS)",
        "platform_en": "ISS Habitation Modules",
        "fuel_category_es": "Aerosoles y Polvo (Partículas de polvo lunar simulado y aerosoles atmosféricos)",
        "fuel_category_en": "Dust & Aerosols (Simulated lunar regolith dust and atmospheric aerosols)",
        "why_priority_es": "Ocupa el puesto #23 por evaluar la detección de partículas en suspensión en hábitats tripulados.",
        "why_priority_en": "Ranked #23 for testing suspended particulate diagnostics in crewed spacecraft cabins.",
        "why_pillar_es": "Pertenece a Detección Temprana porque probó sensores para discriminar entre polvo inerte y humo activo de incendio.",
        "why_pillar_en": "Under Early Detection for validating sensors that discriminate between inert cabin dust and active fire smoke.",
        "key_findings_es": "Demostró la viabilidad de sensores ópticos de condensación para monitoreo de partículas en tiempo real en la ISS.",
        "aliases": ["daft", "daft-2", "daft2", "psi-47", "psi 47", "47"]
    },
    {
        "id": "PSI-115",
        "code": "SAME-Sim",
        "name": "Advanced Modeling and Simulation of Smoke Generation in Micro-Gravity",
        "priority_rank": 24,
        "priority_score": 57.8,
        "priority_tier": "SECONDARY",
        "priority_tier_es": "✦ Prioridad 2: Modelado & Catálogo",
        "priority_tier_en": "✦ Priority 2: Modeling & Catalog",
        "safety_pillar": "Detection",
        "safety_pillar_es": "📡 Detección Temprana",
        "safety_pillar_en": "📡 Early Detection",
        "platform_es": "Simulación Numérica DNS acoplada a datos experimentales SAME",
        "platform_en": "DNS Numerical Modeling calibrated with SAME flight data",
        "fuel_category_es": "Modelado Numérico (Aerosoles de ftalato de dibutilo DBP y pirólisis polimérica)",
        "fuel_category_en": "Numerical Modeling (DBP aerosols and polymer pyrolysis products)",
        "why_priority_es": "Ocupa el puesto #24 al cerrar el catálogo con la simulación numérica DNS de la dispersión de humo en cabina.",
        "why_priority_en": "Ranked #24 for completing the catalog with direct numerical simulations (DNS) of smoke dispersion.",
        "why_pillar_es": "Pertenece a Detección Temprana porque modela la ubicación óptima de sensores en los ductos de ventilación espacial.",
        "why_pillar_en": "Under Early Detection for optimizing smoke detector placement within spacecraft ventilation loops.",
        "key_findings_es": "Las simulaciones DNS demostraron cómo el flujo laminar en ductos transporta los aerosoles hacia los sensores de cabina.",
        "aliases": ["same-sim", "samesim", "psi-115", "psi 115", "115"]
    }
]


# Índices de búsqueda rápida
_BY_ID: dict[str, dict[str, Any]] = {}
_BY_CODE: dict[str, dict[str, Any]] = {}
_BY_ALIAS: dict[str, dict[str, Any]] = {}

for item in OFFICIAL_INVESTIGATIONS_CATALOG:
    _BY_ID[item["id"].upper()] = item
    _BY_CODE[item["code"].upper()] = item
    for alias in item.get("aliases", []):
        _BY_ALIAS[alias.upper()] = item


def get_investigation_catalog_info(identifier: Optional[str]) -> Optional[dict[str, Any]]:
    """
    Busca y retorna los metadatos oficiales de una investigación en el catálogo de 24 proyectos.
    Acepta cualquier código oficial (ej. 'PSI-101'), acrónimo ('SAME-R', 'BASS-II'),
    alias ('same', '101') o nombre parcial.
    """
    if not identifier:
        return None

    clean_id = str(identifier).strip().upper()

    # 1. Búsqueda directa por ID o código
    if clean_id in _BY_ID:
        return _BY_ID[clean_id]
    if clean_id in _BY_CODE:
        return _BY_CODE[clean_id]
    if clean_id in _BY_ALIAS:
        return _BY_ALIAS[clean_id]

    # 2. Búsqueda normalizada por prefijo o número
    num_part = "".join(filter(str.isdigit, clean_id))
    if num_part:
        psi_key = f"PSI-{num_part}"
        if psi_key in _BY_ID:
            return _BY_ID[psi_key]

    # 3. Búsqueda por subcadena en código o nombre
    for item in OFFICIAL_INVESTIGATIONS_CATALOG:
        if clean_id in item["code"].upper() or item["code"].upper() in clean_id:
            return item
        if clean_id in item["name"].upper():
            return item
        for a in item.get("aliases", []):
            if a.upper() == clean_id or a.upper() in clean_id:
                return item

    return None
