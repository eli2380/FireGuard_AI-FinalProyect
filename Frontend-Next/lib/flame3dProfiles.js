// =========================================================================
// FIREGUARD AI · MODELOS FÍSICOS DE LLAMA 3D PARA EXPERIMENTOS NASA PSI
// Mapea combustible, oxígeno, flujo, temperatura, tiempo y geometría
// =========================================================================

export const FUEL_PROFILES = {
  methane: {
    id: 'methane',
    name: 'Metano (100% CH₄)',
    category: 'Gas Alcano',
    flameModelName: 'Llama de Difusión Limpia (Quimioluminiscencia CH*)',
    baseColorName: 'Azul Eléctrico Puro Translúcido',
    flameColorHex: '#00f0ff',
    description: 'Combustión limpia con nula formación de hollín negro. En microgravedad emite una llama azul translúcida esférica debida a la excitación óptica de radicales CH* y C₂*.',
    colors: {
      core: 0x00f0ff,     // Azul cian radiante de reacción
      inner: 0x0284c7,    // Azul profundo de difusión
      outer: 0x38bdf8,    // Halo azul tenue
      glow: 0x00d4ff,     // Luz ambiental azul
      particle: 0x7dd3fc, // Iones/radicales libres luminosos
    },
    rgbPalette: {
      core: [0.85, 0.98, 1.0],   // Cyan-blanco incandescente
      mid: [0.08, 0.55, 1.0],    // Azul radical CH*
      edge: [0.04, 0.18, 0.88],  // Azul real profundo
      root: [0.0, 0.95, 1.0],    // Cian eléctrico
      glow: [0.0, 0.80, 1.0],
    },
    baseTempC: 1380,
    sootAlpha: 0.06,      // Prácticamente sin hollín
    luminousIntensity: 2.2,
    sootTendency: 'Nula (Solo emisión molecular azul)',
  },
  ethylene: {
    id: 'ethylene',
    name: 'Etileno (C₂H₄)',
    category: 'Gas Hidrocarburo',
    flameModelName: 'Llama Difusiva con Hollín Radiativo (ACME BRE)',
    baseColorName: 'Azul en raíz con casquete naranja/dorado',
    flameColorHex: '#f97316',
    description: 'En microgravedad forma una envoltura esférica con base azul y casquete superior de hollín incandescente. Si el O₂ cae a ≤21% sin ventilación, el hollín se enfría y se autoextingue por asfixia radiativa.',
    colors: {
      core: 0xfffbeb,     // Blanco-amarillo incandescente (exacto a la foto)
      inner: 0xf97316,    // Ámbar dorado de hollín caliente
      outer: 0xdc2626,    // Rojo fuego lenguas de llamarada
      glow: 0xff7a14,     // Resplandor cálido
      particle: 0xfde047, // Chispas de hollín caliente
    },
    rgbPalette: {
      core: [1.0, 0.98, 0.90],   // Blanco incandescente cegador (satura a blanco puro al centro)
      mid: [1.0, 0.58, 0.08],    // Ámbar fuego vivo dorado
      edge: [0.88, 0.18, 0.04],  // Carmesí / naranja lenguas de fuego
      root: [0.15, 0.52, 1.0],   // Raíz azul radical en la base del quemador
      glow: [1.0, 0.48, 0.08],
    },
    baseTempC: 1420,
    sootAlpha: 0.45,
    luminousIntensity: 3.4,
    sootTendency: 'Moderada (Forma casquete caliente)',
  },
  heptane: {
    id: 'heptane',
    name: 'Heptano en Gotas (Llama Fría)',
    category: 'Gotas Líquidas',
    flameModelName: 'Combustión en Dos Etapas / Llama Fría (FLEX)',
    baseColorName: 'Azul Violeta Espectral Ultratenue',
    flameColorHex: '#818cf8',
    description: 'Descubrimiento histórico de la NASA en la ISS (FLEX): tras apagarse la llama visible a 1400°C, continúa una "llama fría" esférica a solo 450°C-550°C que consume la gota sin producir humo ni radiación visible a la luz del día.',
    colors: {
      core: 0xf5f3ff,     // Lavanda pálido espectral
      inner: 0xa855f7,    // Violeta cuántico frío
      outer: 0x6366f1,    // Índigo periférico
      glow: 0x9333ea,     // Radiación luminosa suave
      particle: 0xc084fc, // Radicales de baja temperatura
    },
    rgbPalette: {
      core: [0.96, 0.92, 1.0],   // Lavanda espectral blanco
      mid: [0.65, 0.45, 1.0],    // Violeta frío cuántico (FLEX)
      edge: [0.35, 0.15, 0.85],  // Índigo ultravioleta
      root: [0.75, 0.50, 1.0],
      glow: [0.58, 0.35, 0.95],
    },
    baseTempC: 510,
    sootAlpha: 0.04,
    luminousIntensity: 1.2,
    sootTendency: 'Cero (Combustión de baja temperatura sin pirólisis de hollín)',
  },
  pmma: {
    id: 'pmma',
    name: 'Acrílico Sólido PMMA',
    category: 'Sólido Termoplástico',
    flameModelName: 'Capa Límite de Pirólisis Sólida (BASS / BASS-II)',
    baseColorName: 'Amarillo Incandescente Brillante / Blanco Cálido',
    flameColorHex: '#facc15',
    description: 'El plástico sólido se descompone térmicamente en la superficie. Los vapores de MMA generan una llama espesa, altamente luminosa y caliente con una pequeña raíz azul pegada al material y abundante emisión de hollín incandescente.',
    colors: {
      core: 0xffffff,     // Raíz blanca cegadora
      inner: 0xfacc15,    // Oro incandescente
      outer: 0xea580c,    // Cúspide ámbar
      glow: 0xf59e0b,     // Radiación luminosa intensa
      particle: 0xfde047, // Emisión abundante de hollín
    },
    rgbPalette: {
      core: [1.0, 1.0, 0.94],    // Blanco solar cegador
      mid: [1.0, 0.72, 0.14],    // Amarillo oro incandescente
      edge: [0.92, 0.35, 0.05],  // Ámbar intenso
      root: [0.22, 0.65, 1.0],   // Raíz de pirólisis azul
      glow: [1.0, 0.65, 0.10],
    },
    baseTempC: 1540,
    sootAlpha: 0.75,
    luminousIntensity: 4.8,
    sootTendency: 'Alta (Abundante radiación térmica incandescente)',
  },
  cotton: {
    id: 'cotton',
    name: 'Algodón / Tejido Sibal',
    category: 'Tejido Celulósico',
    flameModelName: 'Llama Difusiva con Carbonización y Brasas (SAFFIRE)',
    baseColorName: 'Ámbar Oscuro con Núcleo de Rescoldo Rojo',
    flameColorHex: '#ea580c',
    description: 'Combustión de telas espaciales en túnel de viento. La tela se carboniza dejando una estela de brasas incandescentes rojizas (smoldering) que desprenden gases inflamables en microgravedad.',
    colors: {
      core: 0xfed7aa,     // Núcleo de brasa incandescente
      inner: 0xea580c,    // Cuerpo de llama ámbar
      outer: 0x991b1b,    // Penacho rojo oscuro
      glow: 0xd97706,     // Resplandor rojizo
      particle: 0xff4444, // Brasas y chispas de rescoldo
    },
    rgbPalette: {
      core: [1.0, 0.82, 0.55],   // Núcleo de brasa ámbar
      mid: [0.92, 0.34, 0.08],   // Naranja carbón
      edge: [0.65, 0.12, 0.04],  // Carmesí oscuro de rescoldo
      root: [0.95, 0.45, 0.10],
      glow: [0.85, 0.28, 0.08],
    },
    baseTempC: 1150,
    sootAlpha: 0.55,
    luminousIntensity: 2.8,
    sootTendency: 'Moderada-Alta (Carbón y fibras incandescentes)',
  },
  alcohol: {
    id: 'alcohol',
    name: 'Metanol / Etanol',
    category: 'Líquido Volátil',
    flameModelName: 'Evaporación Líquida Limpia',
    baseColorName: 'Azul Pálido Casi Transparente',
    flameColorHex: '#38bdf8',
    description: 'Llama casi invisible en condiciones diurnas. Emisión pura de vapor de agua y dióxido de carbono sin residuos sólidos.',
    colors: {
      core: 0xf0f9ff,
      inner: 0x38bdf8,
      outer: 0x0284c7,
      glow: 0x0284c7,
      particle: 0x7dd3fc,
    },
    rgbPalette: {
      core: [0.85, 0.95, 1.0],   // Hielo celeste
      mid: [0.25, 0.65, 1.0],    // Azul etanol translúcido
      edge: [0.10, 0.35, 0.85],  // Azul cielo profundo
      root: [0.0, 0.85, 1.0],
      glow: [0.20, 0.65, 1.0],
    },
    baseTempC: 1280,
    sootAlpha: 0.05,
    luminousIntensity: 1.6,
    sootTendency: 'Nula',
  }
};

// =========================================================================
// 6 EXPERIMENTOS PREDESTINADOS REPRESENTATIVOS DE LA NASA PSI
// =========================================================================
export const BENCHMARK_EXPERIMENTS = [
  {
    id: 'METHANE-ACME-01',
    name: 'ACME · Methane (100% CH₄)',
    title: 'ACME · Llama Azul Esférica en Microgravedad',
    investigation: 'ACME (Advanced Combustion via Microgravity Experiments)',
    facility: 'ISS · CIR (Combustion Integrated Rack)',
    gravity: 'Microgravity',
    gravity_g: 0,
    fuel: 'Methane (100% CH4)',
    fuel_type: 'Gas',
    fuelProfileId: 'methane',
    o2: 25.0,
    pressure_kpa: 101.3,
    flow_cm_s: 0.0,
    temp_c: 1380,
    result: 'Llama azul esférica pura sin hollín observada en CIR.',
    outcome: 'sustained',
    flameColorLabel: 'Azul Eléctrico Translúcido',
    flameColorHex: '#00f0ff',
    verified: true,
  },
  {
    id: 'BRE-19039-01',
    name: 'BRE-19039-01',
    title: 'BRE · Ethylene (Autoextinción por Asfixia Radiativa)',
    investigation: 'BRE (Burning Rate Emulator)',
    facility: 'ISS · ACME BRE',
    gravity: 'Microgravity',
    gravity_g: 0,
    fuel: 'Ethylene (100% C2H4)',
    fuel_type: 'Gas',
    fuelProfileId: 'ethylene',
    o2: 21.0,
    pressure_kpa: 101.35,
    flow_cm_s: 0.0,
    temp_c: 1020,
    result: 'Autoextinción por asfixia radiativa sin convección al 21% O₂.',
    outcome: 'extinguished',
    flameColorLabel: 'Azul tenue en extinción',
    flameColorHex: '#38bdf8',
    verified: true,
  },
  {
    id: 'BRE-19039-02',
    name: 'BRE-19039-02',
    title: 'BRE · Ethylene (Combustión Sostenida a 26.5% O₂)',
    investigation: 'BRE (Burning Rate Emulator)',
    facility: 'ISS · ACME BRE',
    gravity: 'Microgravity',
    gravity_g: 0,
    fuel: 'Ethylene (100% C2H4)',
    fuel_type: 'Gas',
    fuelProfileId: 'ethylene',
    o2: 26.5,
    pressure_kpa: 70.33,
    flow_cm_s: 0.0,
    temp_c: 1420,
    result: 'Combustión sostenida con casquete de hollín a 26.5% O₂.',
    outcome: 'sustained',
    flameColorLabel: 'Azul en base con casquete naranja',
    flameColorHex: '#f97316',
    verified: true,
  },
  {
    id: 'FLEX-COOL-01',
    name: 'FLEX-COOL-01',
    title: 'FLEX · Gotas de Heptano (Llama Fría Espectral)',
    investigation: 'FLEX (Flame Extinguishment Experiment)',
    facility: 'ISS · CIR Multi-user Chamber',
    gravity: 'Microgravity',
    gravity_g: 0,
    fuel: 'Heptane Droplets (n-Heptane C7H16)',
    fuel_type: 'Liquid Droplet',
    fuelProfileId: 'heptane',
    o2: 21.0,
    pressure_kpa: 101.3,
    flow_cm_s: 0.0,
    temp_c: 510,
    result: 'Descubrimiento de llama fría a 510°C tras extinción visible.',
    outcome: 'sustained',
    flameColorLabel: 'Azul Violeta Espectral (Llama Fría)',
    flameColorHex: '#818cf8',
    verified: true,
  },
  {
    id: 'BASS-18042-01',
    name: 'BASS-II · PMMA Film',
    title: 'BASS-II · Pirólisis de Acrílico Sólido PMMA',
    investigation: 'BASS-II (Burning and Suppression of Solids - II)',
    facility: 'ISS · Microgravity Science Glovebox (MSG)',
    gravity: 'Microgravity',
    gravity_g: 0,
    fuel: 'PMMA Film (Polymethyl methacrylate)',
    fuel_type: 'Solid',
    fuelProfileId: 'pmma',
    o2: 30.0,
    pressure_kpa: 101.3,
    flow_cm_s: 3.5,
    temp_c: 1540,
    result: 'Combustión superficial con estela luminosa incandescente.',
    outcome: 'sustained',
    flameColorLabel: 'Amarillo Incandescente / Blanco',
    flameColorHex: '#facc15',
    verified: true,
  },
  {
    id: 'SAFFIRE-01',
    name: 'SAFFIRE-I · Sibal Fabric',
    title: 'SAFFIRE-I · Fuego en Tejido de Algodón/Vidrio',
    investigation: 'SAFFIRE (Spacecraft Fire Safety Experiment-I)',
    facility: 'Cygnus Vehicle Post-Deorbit',
    gravity: 'Microgravity',
    gravity_g: 0,
    fuel: 'Sibal Fabric (75% Cotton, 25% Fiberglass)',
    fuel_type: 'Solid Fabric',
    fuelProfileId: 'cotton',
    o2: 21.0,
    pressure_kpa: 101.3,
    flow_cm_s: 20.0,
    temp_c: 1180,
    result: 'Propagación laminar de llama en tela a escala real en nave espacial.',
    outcome: 'sustained',
    flameColorLabel: 'Ámbar Rojizo con Brasas Smoldering',
    flameColorHex: '#ea580c',
    verified: true,
  }
];

// =========================================================================
// FUNCIÓN PARA DETECTAR EL PERFIL DE COMBUSTIBLE AUTOMÁTICAMENTE
// =========================================================================
export function detectFuelProfile(fuelString = '', fuelType = '', title = '') {
  const s = `${fuelString} ${fuelType} ${title}`.toLowerCase();
  if (s.includes('methan') || s.includes('metano') || s.includes('ch4')) return 'methane';
  if (s.includes('heptan') || s.includes('droplet') || s.includes('gota') || s.includes('flex') || s.includes('cool flame') || s.includes('fria')) return 'heptane';
  if (s.includes('pmma') || s.includes('acril') || s.includes('acrylic') || s.includes('plastic') || s.includes('sólido') || s.includes('solido')) return 'pmma';
  if (s.includes('cotton') || s.includes('sibal') || s.includes('algod') || s.includes('fabric') || s.includes('tela') || s.includes('saffire')) return 'cotton';
  if (s.includes('methanol') || s.includes('ethanol') || s.includes('alcohol')) return 'alcohol';
  if (s.includes('ethylen') || s.includes('etileno') || s.includes('c2h4') || s.includes('bre')) return 'ethylene';
  return 'ethylene';
}

// =========================================================================
// CÁLCULO FÍSICO MULTI-VARIABLE PARA LA SIMULACIÓN 3D
// =========================================================================
export function calculateFlamePhysics({
  experiment,
  environmentKey = 'space',
  envGravity = 0.0,
  o2Level = 26.5,
  flowVelocity = 0.0,
  pressureKpa = 101.3,
  simTime = 10.0,
  isExtinguishedManual = false,
}) {
  const fuelProfileKey = experiment?.fuelProfileId || detectFuelProfile(experiment?.fuel, experiment?.fuel_type, experiment?.title || experiment?.name);
  const profile = FUEL_PROFILES[fuelProfileKey] || FUEL_PROFILES.ethylene;

  // 1. Efecto del Tiempo (Evolución de la llama 0s - 30s)
  // 0s-2.5s: Ignición inicial
  // 2.5s-20s: Estado cuasi-estacionario
  // 20s-30s: Decaimiento / posible extinción radiativa si outcome='extinguished'
  let timeFactor = 1.0;
  let phaseName = 'Combustión Estable';
  let isPhaseExtinguished = false;

  if (simTime < 2.5) {
    // Ignición
    timeFactor = Math.sin((simTime / 2.5) * (Math.PI / 2));
    phaseName = 'Ignición Inicial (Chispa y Expansión)';
  } else if (simTime >= 20.0) {
    if (experiment?.outcome === 'extinguished' || (envGravity === 0 && o2Level <= 21.0 && flowVelocity < 1.0)) {
      // Extinción radiativa por asfixia
      const decayProgress = Math.min(1.0, (simTime - 20.0) / 7.0);
      timeFactor = Math.max(0.05, 1.0 - decayProgress * 0.95);
      phaseName = decayProgress >= 0.9 ? 'Llama Extinguida (Asfixia Radiativa)' : 'Colapso Radiativo';
      if (decayProgress >= 0.9) isPhaseExtinguished = true;
    } else {
      phaseName = 'Régimen Sostenido Continuo';
    }
  }

  // Si está apagada manualmente o por física
  const isFinalOut = isExtinguishedManual || isPhaseExtinguished || o2Level < 12.0;

  // 2. Concentración de Oxígeno (% O2) -> Tamaño de Reacción
  const o2Factor = Math.pow(Math.max(0.2, o2Level / 21.0), 0.75);

  // 3. Geometría según la Gravedad
  let geomName = 'Esfera Difusiva Pura';
  let scaleX = 1.6;
  let scaleY = 1.6;
  let scaleZ = 1.6;
  let flickerSpeed = 2.0;
  let particleAscentSpeed = 0.25;

  if (envGravity >= 0.9) {
    // Tierra: Cono alto alargado boyante
    geomName = 'Cono Elongado Boyante (Kelvin-Helmholtz)';
    scaleX = 0.9 * o2Factor;
    scaleY = 3.3 * o2Factor * (1.0 + flowVelocity * 0.015);
    scaleZ = 0.9 * o2Factor;
    flickerSpeed = 12.0;
    particleAscentSpeed = 2.0;
  } else if (envGravity >= 0.3) {
    // Marte: Cono intermedio achatado
    geomName = 'Cono Ancho de Gravedad Reducida';
    scaleX = 1.25 * o2Factor;
    scaleY = 2.3 * o2Factor;
    scaleZ = 1.25 * o2Factor;
    flickerSpeed = 7.5;
    particleAscentSpeed = 0.9;
  } else if (envGravity >= 0.1) {
    // Luna: Cúpula achatada con base ancha
    geomName = 'Cúpula Achatada Semiesférica';
    scaleX = 1.45 * o2Factor;
    scaleY = 1.95 * o2Factor;
    scaleZ = 1.45 * o2Factor;
    flickerSpeed = 5.0;
    particleAscentSpeed = 0.55;
  } else {
    // Espacio (Microgravedad): Esfera perfecta si flujo=0, o estela si flujo>0
    if (flowVelocity > 0.5) {
      geomName = 'Estela Elipsoidal Convectiva en Microgravedad';
      scaleX = 1.5 * o2Factor;
      scaleY = 1.4 * o2Factor;
      scaleZ = 1.5 * o2Factor;
    } else {
      geomName = 'Esfera Azul Perfecta (Régimen Difusivo Puro)';
      scaleX = 1.65 * o2Factor;
      scaleY = 1.65 * o2Factor;
      scaleZ = 1.65 * o2Factor;
    }
  }

  // 4. Flujo de aire -> Deformación e inclinación
  const flowShiftX = (flowVelocity / 30.0) * 1.1;
  const flowTiltZ = -(flowVelocity / 30.0) * 0.35; // radianes

  // 5. Temperatura (°C) calculada
  // Modulada por O2 y presión
  const baseT = profile.baseTempC;
  const o2TempMod = (o2Level - 21.0) * 12.0;
  const pressureMod = (pressureKpa - 101.3) * 0.8;
  const calculatedTempC = Math.round(Math.max(22, baseT + o2TempMod + pressureMod));

  // 6. Intensidad Luminosa
  const luminousIntensity = profile.luminousIntensity * o2Factor * (isFinalOut ? 0.0 : 1.0);

  return {
    profile,
    fuelProfileKey,
    phaseName,
    geomName,
    isFinalOut,
    timeFactor,
    calculatedTempC: isFinalOut ? 22 : calculatedTempC,
    luminousIntensity,
    flowShiftX,
    flowTiltZ,
    scale: {
      x: scaleX * timeFactor,
      y: scaleY * timeFactor,
      z: scaleZ * timeFactor,
    },
    flickerSpeed,
    particleAscentSpeed,
    colors: profile.colors,
    rgbPalette: profile.rgbPalette || {
      core: [1.0, 0.98, 0.90],
      mid: [1.0, 0.58, 0.08],
      edge: [0.88, 0.18, 0.04],
      root: [0.15, 0.52, 1.0],
      glow: [1.0, 0.48, 0.08],
    },
    sootAlpha: profile.sootAlpha,
  };
}
