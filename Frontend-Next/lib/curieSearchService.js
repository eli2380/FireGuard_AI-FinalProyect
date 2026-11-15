'use client';

import { rankedInvestigations } from './data/investigationsData.js';
import { getExperimentsForInvestigation } from './data/investigationExperiments.js';

// Cache de todos los experimentos mapeados por investigación
let _ALL_EXPERIMENTS_CACHE = null;

export function getAllInvestigationExperimentsFlat() {
  if (_ALL_EXPERIMENTS_CACHE) return _ALL_EXPERIMENTS_CACHE;

  const flatList = [];
  for (const inv of rankedInvestigations) {
    const exps = getExperimentsForInvestigation(inv.id, inv.name);
    for (const exp of exps) {
      flatList.push({
        ...exp,
        investigation_id: inv.id,
        investigation_name: inv.name,
        investigation_code: inv.id,
        safety_pillar: inv.safety_pillar,
        priority_tier: inv.priority_tier,
      });
    }
  }
  _ALL_EXPERIMENTS_CACHE = flatList;
  return flatList;
}

/**
 * Extrae variables cuantitativas y cualitativas de una pregunta o texto de usuario
 */
export function extractQueryVariables(query = '') {
  const q = query.toLowerCase();
  const vars = {
    o2: null,
    o2_min: null,
    o2_max: null,
    pressure_kpa: null,
    pressure_atm: null,
    fuel: null,
    gravity: null,
    investigation: null,
    outcome: null,
    flow: null,
  };

  // 1. Oxígeno (ej: "21% oxigeno", "21 % o2", "oxigeno al 30%", "o2 > 25")
  const o2PctMatch = q.match(/(\d+(?:\.\d+)?)\s*%\s*(?:de\s*)?(?:o2|ox[ií]geno)?/) ||
                     q.match(/(?:o2|ox[ií]geno)(?:\s*(?:al|de|en|:)?\s*)(\d+(?:\.\d+)?)\s*%?/);
  if (o2PctMatch) {
    vars.o2 = parseFloat(o2PctMatch[1]);
  }

  // 2. Presión (ej: "1 atm", "1.5 atm", "101 kpa", "101.3 kpa", "presion 1")
  const pAtmM = q.match(/(\d+(?:\.\d+)?)\s*(?:atm|atm[oó]sferas?)/);
  const pKpaM = q.match(/(\d+(?:\.\d+)?)\s*(?:kpa|kilopascales?)/);
  if (pAtmM) {
    vars.pressure_atm = parseFloat(pAtmM[1]);
    vars.pressure_kpa = parseFloat((vars.pressure_atm * 101.325).toFixed(1));
  } else if (pKpaM) {
    vars.pressure_kpa = parseFloat(pKpaM[1]);
    vars.pressure_atm = parseFloat((vars.pressure_kpa / 101.325).toFixed(2));
  }

  // 3. Combustibles y materiales conocidos
  const fuelKeywords = [
    { k: 'Metano', regex: /\b(metano|ch4|methane)\b/ },
    { k: 'Etileno', regex: /\b(etileno|c2h4|ethylene)\b/ },
    { k: 'Heptano', regex: /\b(heptano|heptane|c7h16|gota|droplet)\b/ },
    { k: 'Metanol', regex: /\b(metanol|methanol|alcohol)\b/ },
    { k: 'PMMA (Acrílico)', regex: /\b(pmma|acr[ií]lico|acrylic|plexigl[aá]s)\b/ },
    { k: 'Algodón / SIBAL', regex: /\b(algod[oó]n|cotton|sibal|tela|fabric)\b/ },
    { k: 'Propano', regex: /\b(propano|propane|c3h8)\b/ },
    { k: 'Cera / Parafina', regex: /\b(cera|parafina|wax)\b/ },
    { k: 'Polietileno (PE)', regex: /\b(polietileno|polyethylene|\bpe\b)\b/ },
  ];
  for (const fk of fuelKeywords) {
    if (fk.regex.test(q)) {
      vars.fuel = fk.k;
      break;
    }
  }

  // 4. Gravedad
  if (q.includes('microgravedad') || q.includes('0g') || q.includes('0 g') || q.includes('espacio') || q.includes('orbital') || q.includes('iss')) {
    vars.gravity = 'microgravity';
  } else if (q.includes('luna') || q.includes('lunar') || q.includes('0.16g')) {
    vars.gravity = 'lunar';
  } else if (q.includes('marte') || q.includes('marciana') || q.includes('0.38g')) {
    vars.gravity = 'mars';
  } else if (q.includes('tierra') || q.includes('1g') || q.includes('1 g') || q.includes('terrestre')) {
    vars.gravity = 'earth';
  }

  // 5. Investigaciones específicas (ej: "BRE", "BASS", "FLEX", "SAFFIRE", "CFI-G")
  const invKeywords = [
    { code: 'PSI-20', name: 'BRE', regex: /\b(bre|acme bre|burning rate emulator|psi-20)\b/ },
    { code: 'PSI-25', name: 'BASS-II', regex: /\b(bass-ii|bass 2|bass ii|psi-25)\b/ },
    { code: 'PSI-26', name: 'BASS', regex: /\b(bass|psi-26)\b/ },
    { code: 'PSI-159', name: 'CFI-G', regex: /\b(cfi-g|cfi g|cool flames|psi-159)\b/ },
    { code: 'PSI-69', name: 'FLEX', regex: /\b(flex|droplet|psi-69)\b/ },
    { code: 'PSI-68', name: 'FLEX-2', regex: /\b(flex-2|flex 2|psi-68)\b/ },
    { code: 'PSI-98', name: 'SAFFIRE-I', regex: /\b(saffire-i|saffire 1|saffire i|psi-98)\b/ },
    { code: 'PSI-99', name: 'SAFFIRE-II', regex: /\b(saffire-ii|saffire 2|saffire ii|psi-99)\b/ },
    { code: 'PSI-100', name: 'SAFFIRE-III', regex: /\b(saffire-iii|saffire 3|saffire iii|psi-100)\b/ },
    { code: 'PSI-22', name: 'E-FIELD', regex: /\b(e-field|efield|campo el[eé]ctrico|psi-22)\b/ },
    { code: 'PSI-101', name: 'SAME-R', regex: /\b(same-r|same r|psi-101)\b/ },
  ];
  for (const ik of invKeywords) {
    if (ik.regex.test(q)) {
      vars.investigation = ik.name;
      vars.investigation_code = ik.code;
      break;
    }
  }

  // 6. Desenlace
  if (q.includes('autoextingu') || q.includes('extin') || q.includes('apagada') || q.includes('apago')) {
    vars.outcome = 'extinguished';
  } else if (q.includes('sostenida') || q.includes('estable') || q.includes('ardiendo') || q.includes('quema')) {
    vars.outcome = 'sustained';
  } else if (q.includes('fria') || q.includes('fría') || q.includes('invisible')) {
    vars.outcome = 'cold';
  } else if (q.includes('inestable') || q.includes('oscila')) {
    vars.outcome = 'unstable';
  }

  return vars;
}

/**
 * Busca experimentos coincidentes basándose en variables detectadas o texto libre
 */
export function searchExperimentsByVariables(query = '', detectedConditions = null) {
  const allExps = getAllInvestigationExperimentsFlat();
  const vars = detectedConditions
    ? {
        o2: detectedConditions.oxygen_percentage ?? null,
        pressure_kpa: detectedConditions.pressure_kpa ?? null,
        pressure_atm: detectedConditions.pressure_kpa ? parseFloat((detectedConditions.pressure_kpa / 101.325).toFixed(2)) : null,
        fuel: detectedConditions.fuel ?? null,
        gravity: detectedConditions.gravity_level ?? null,
        investigation: detectedConditions.investigation ?? null,
        outcome: detectedConditions.outcome_filter ?? null,
        ...extractQueryVariables(query),
      }
    : extractQueryVariables(query);

  const q = query.toLowerCase().trim();

  // Puntuar y filtrar candidatos
  const scored = [];

  for (const exp of allExps) {
    let score = 0;
    let matchCount = 0;
    const matchedVars = [];

    // Filtro por Oxígeno (+/- 4% de tolerancia)
    if (vars.o2 != null && exp.o2 != null) {
      const diff = Math.abs(exp.o2 - vars.o2);
      if (diff <= 1.0) {
        score += 35;
        matchCount++;
        matchedVars.push(`O₂=${exp.o2}%`);
      } else if (diff <= 4.0) {
        score += 20;
        matchCount++;
        matchedVars.push(`O₂=${exp.o2}% (~${vars.o2}%)`);
      }
    }

    // Filtro por Presión (+/- 15 kPa o +/- 0.2 atm de tolerancia)
    if (vars.pressure_kpa != null && exp.pressure_kpa != null) {
      const diff = Math.abs(exp.pressure_kpa - vars.pressure_kpa);
      if (diff <= 8.0) {
        score += 30;
        matchCount++;
        matchedVars.push(`P=${exp.pressure_kpa} kPa`);
      } else if (diff <= 25.0) {
        score += 15;
        matchCount++;
        matchedVars.push(`P=${exp.pressure_kpa} kPa`);
      }
    }

    // Filtro por Combustible
    if (vars.fuel && exp.fuel) {
      const expFuel = exp.fuel.toLowerCase();
      const varFuel = vars.fuel.toLowerCase();
      if (expFuel.includes(varFuel) || varFuel.includes(expFuel)) {
        score += 35;
        matchCount++;
        matchedVars.push(`Combustible: ${exp.fuel}`);
      }
    }

    // Filtro por Investigación
    if (vars.investigation) {
      const expInv = (exp.investigation || '').toLowerCase();
      const varInv = vars.investigation.toLowerCase();
      if (expInv.includes(varInv) || exp.investigation_id === vars.investigation_code) {
        score += 40;
        matchCount++;
        matchedVars.push(`Inv: ${exp.investigation}`);
      }
    }

    // Filtro por Gravedad
    if (vars.gravity) {
      if (vars.gravity === 'microgravity' && (exp.gravity_g === 0 || (exp.gravity || '').toLowerCase().includes('micro'))) {
        score += 20;
        matchCount++;
      } else if (vars.gravity === 'earth' && exp.gravity_g === 1) {
        score += 20;
        matchCount++;
      }
    }

    // Filtro por Desenlace
    if (vars.outcome && exp.outcome) {
      const expOut = exp.outcome.toLowerCase();
      if (expOut.includes(vars.outcome) || (vars.outcome === 'cold' && exp.obs_state === 'cold')) {
        score += 25;
        matchCount++;
        matchedVars.push(`Desenlace: ${exp.outcome}`);
      }
    }

    // Coincidencia de texto general si no hubo suficientes variables numéricas
    if (q) {
      const fullText = `${exp.name} ${exp.title} ${exp.investigation} ${exp.fuel} ${exp.facility} ${exp.result}`.toLowerCase();
      const words = q.split(/\s+/).filter((w) => w.length >= 3);
      for (const w of words) {
        if (fullText.includes(w)) {
          score += 10;
        }
      }
    }

    if (score >= 25 || matchCount >= 1) {
      const matchPct = Math.min(100, Math.round(50 + score * 0.8));
      scored.push({
        ...exp,
        score,
        match_percentage: matchPct,
        matched_variables: matchedVars,
      });
    }
  }

  // Ordenar por relevancia y limitar a los 10 mejores
  scored.sort((a, b) => b.score - a.score);
  return scored.slice(0, 10);
}

/**
 * Guarda el filtro de Curie en sessionStorage y emite el evento global para actualizar el frontend
 * Soporta invocación con objeto de opciones ({ query, detectedConditions, experiments })
 * o posicional (experiments, detectedConditions, query)
 */
export function applyCurieFilterToFrontend(arg1, arg2, arg3) {
  if (typeof window === 'undefined') return;

  let query = '';
  let detectedConditions = null;
  let experiments = [];

  if (Array.isArray(arg1)) {
    // Invocado como: applyCurieFilterToFrontend(experiments, detectedConditions, query)
    experiments = arg1;
    detectedConditions = arg2 || null;
    query = typeof arg3 === 'string' ? arg3 : '';
  } else if (arg1 && typeof arg1 === 'object') {
    // Invocado como: applyCurieFilterToFrontend({ query, detectedConditions, experiments })
    query = arg1.query || '';
    detectedConditions = arg1.detectedConditions || null;
    experiments = arg1.experiments || [];
  }

  let finalExps = experiments;
  if (!finalExps || finalExps.length === 0) {
    finalExps = searchExperimentsByVariables(query, detectedConditions);
  }

  // Si no hay query explícita, construir una descripción clara de las variables detectadas
  if (!query && detectedConditions) {
    const parts = [];
    if (detectedConditions.oxygen_percentage != null) parts.push(`O₂: ${detectedConditions.oxygen_percentage}%`);
    if (detectedConditions.pressure_kpa != null) parts.push(`P: ${detectedConditions.pressure_kpa} kPa`);
    if (detectedConditions.fuel) parts.push(`Combustible: ${detectedConditions.fuel}`);
    if (detectedConditions.gravity_level) parts.push(`Gravedad: ${detectedConditions.gravity_level}`);
    if (parts.length > 0) {
      query = parts.join(' · ');
    }
  }

  const investigationMap = {};
  const invCodeSet = new Set();
  const expIdList = [];

  for (const exp of finalExps) {
    const invId = exp.investigation_id || exp.investigation_code || exp.investigation || 'PSI-20';
    const invName = exp.investigation_name || exp.investigation || invId;
    const expId = exp.experiment_name || exp.id || exp.name;

    if (expId) expIdList.push(expId);
    if (invId) invCodeSet.add(invId);
    if (invName) invCodeSet.add(invName);

    if (!investigationMap[invId]) {
      investigationMap[invId] = {
        id: invId,
        name: invName,
        experiments: [],
      };
    }
    investigationMap[invId].experiments.push(exp);
  }

  const payload = {
    query: query || 'Variables experimentales',
    detectedConditions,
    experiments: finalExps,
    experimentIds: expIdList,
    investigations: Array.from(invCodeSet), // Array de strings: ['PSI-20', 'BRE', ...]
    investigationDetails: Object.values(investigationMap),
    timestamp: Date.now(),
  };

  try {
    sessionStorage.setItem('fg_curie_filter', JSON.stringify(payload));
  } catch (e) {
    console.warn('Error saving fg_curie_filter:', e);
  }

  window.dispatchEvent(
    new CustomEvent('curie:filter-experiments', {
      detail: payload,
    })
  );

  return payload;
}

/**
 * Limpia el filtro de Curie del frontend
 */
export function clearCurieFilter() {
  if (typeof window === 'undefined') return;
  try {
    sessionStorage.removeItem('fg_curie_filter');
  } catch (e) {}

  window.dispatchEvent(new CustomEvent('curie:clear-filter'));
}

/**
 * Obtiene el filtro activo de Curie si existe
 */
export function getActiveCurieFilter() {
  if (typeof window === 'undefined') return null;
  try {
    const raw = sessionStorage.getItem('fg_curie_filter');
    if (!raw) return null;
    return JSON.parse(raw);
  } catch (e) {
    return null;
  }
}
