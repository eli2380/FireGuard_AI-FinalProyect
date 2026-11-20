'use client';

import { rankedInvestigations } from './data/investigationsData.js';
import { getExperimentsForInvestigation } from './data/investigationExperiments.js';

export const CODE_TO_PSI_MAP = {
  BRE: 'PSI-20',
  'ACME BRE': 'PSI-20',
  'ACME-BRE': 'PSI-20',
  'CFI-G': 'PSI-159',
  CFIG: 'PSI-159',
  'ACME CFI-G': 'PSI-159',
  'ACME-CFI-G': 'PSI-159',
  CFI: 'PSI-39',
  'ACME CFI': 'PSI-39',
  'BASS-II': 'PSI-25',
  'BASS-2': 'PSI-25',
  BASS2: 'PSI-25',
  BASS: 'PSI-26',
  'BASS-I': 'PSI-26',
  FLEX: 'PSI-69',
  'FLEX-2': 'PSI-68',
  FLEX2: 'PSI-68',
  'SAFFIRE-I': 'PSI-98',
  SAFFIRE1: 'PSI-98',
  'SAFFIRE-II': 'PSI-99',
  SAFFIRE2: 'PSI-99',
  'SAFFIRE-III': 'PSI-100',
  SAFFIRE3: 'PSI-100',
  'E-FIELD': 'PSI-22',
  EFIELD: 'PSI-22',
  'SAME-R': 'PSI-101',
  SAMER: 'PSI-101',
  SAME: 'PSI-102',
  SPICE: 'PSI-107',
  DAFT: 'PSI-47',
  SLICE: 'PSI-106',
  'S-FLAME': 'PSI-23',
  SFLAME: 'PSI-23',
  'FLAME DESIGN': 'PSI-10',
  FLAMEDESIGN: 'PSI-10',
  'CLD FLAME': 'PSI-21',
  CLD: 'PSI-21',
  'CFD BASS': 'PSI-62',
  'CFD SPICE': 'PSI-60',
  'CFD COOL FLAMES': 'PSI-117',
  'CFD-TCP': 'PSI-117',
  'QUANTITATIVE COOL FLAMES': 'PSI-142',
  MIST: 'PSI-115',
};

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
    { code: 'PSI-25', name: 'BASS-II', regex: /\b(bass-ii|bass 2|bass ii|bass2|psi-25)\b/ },
    { code: 'PSI-26', name: 'BASS', regex: /\b(bass|psi-26)\b/ },
    { code: 'PSI-159', name: 'CFI-G', regex: /\b(cfi-g|cfi g|acme cfi-g|psi-159)\b/ },
    { code: 'PSI-39', name: 'CFI', regex: /\b(cfi|cool flames investigation|acme cfi|psi-39)\b/ },
    { code: 'PSI-68', name: 'FLEX-2', regex: /\b(flex-2|flex 2|flex2|psi-68)\b/ },
    { code: 'PSI-69', name: 'FLEX', regex: /\b(flex|droplet|psi-69)\b/ },
    { code: 'PSI-98', name: 'SAFFIRE-I', regex: /\b(saffire-i|saffire 1|saffire i|saffire1|psi-98)\b/ },
    { code: 'PSI-99', name: 'SAFFIRE-II', regex: /\b(saffire-ii|saffire 2|saffire ii|saffire2|psi-99)\b/ },
    { code: 'PSI-100', name: 'SAFFIRE-III', regex: /\b(saffire-iii|saffire 3|saffire iii|saffire3|psi-100)\b/ },
    { code: 'PSI-22', name: 'E-FIELD', regex: /\b(e-field|efield|campo el[eé]ctrico|psi-22)\b/ },
    { code: 'PSI-101', name: 'SAME-R', regex: /\b(same-r|same r|samer|psi-101)\b/ },
    { code: 'PSI-102', name: 'SAME', regex: /\b(same|psi-102)\b/ },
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

// Estado del filtro de Curie exclusivamente en memoria para la sesión activa (efímero: se reinicia a null al recargar)
let _ACTIVE_CURIE_FILTER = null;

/**
 * Aplica el filtro de Curie en memoria y emite el evento global para sincronizar vistas activas
 * Soporta invocación con objeto de opciones ({ query, detectedConditions, experiments })
 * o posicional (experiments, detectedConditions, query)
 */
export function applyCurieFilterToFrontend(arg1, arg2, arg3) {
  if (typeof window === 'undefined') return;

  let query = '';
  let detectedConditions = null;
  let experiments = [];
  let explicitInvs = [];
  let pillar = null;
  let tier = null;
  let count = null;
  let exactCountMode = false;
  let isInvestigationsRequest = false;

  if (Array.isArray(arg1)) {
    // Invocado como: applyCurieFilterToFrontend(experiments, detectedConditions, query)
    experiments = arg1;
    detectedConditions = arg2 || null;
    query = typeof arg3 === 'string' ? arg3 : '';
    count = detectedConditions?.requested_count || null;
  } else if (arg1 && typeof arg1 === 'object') {
    // Invocado como: applyCurieFilterToFrontend({ query, detectedConditions, experiments, investigations, pillar, tier, count, exact_count_mode, is_investigations_request, target_type })
    query = arg1.query || '';
    detectedConditions = arg1.detectedConditions || null;
    experiments = arg1.experiments || [];
    explicitInvs = Array.isArray(arg1.investigations) ? arg1.investigations : [];
    pillar = arg1.pillar || null;
    tier = arg1.tier || arg1.active_filters?.tier || null;
    count = (arg1.count || arg1.active_filters?.count) ?? detectedConditions?.requested_count ?? null;
    exactCountMode = Boolean(arg1.exact_count_mode || arg1.exactCountMode || arg1.active_filters?.exact_count_mode);
    isInvestigationsRequest = Boolean(
      arg1.is_investigations_request ||
      arg1.target_type === 'investigations' ||
      arg1.active_filters?.is_investigations_request ||
      arg1.active_filters?.target_type === 'investigations'
    );
  }

  const qLower = String(query).toLowerCase();
  const isConsultation = Boolean(
    (arg1 && typeof arg1 === 'object' && (arg1.preserveCatalog || arg1.isConsultation)) ||
    (/\b(analicemos|analizar|expl[ií]came|cu[eé]ntame|h[aá]blame|qu[eé]\s+es|informaci[oó]n|fenomenolog[ií]a|mecanismo\s+de\s+extinci[oó]n|relevancia)\b/i.test(qLower) &&
      !/\b(mu[eé]str\w*|mostr\w*|dame|listar?|busc\w*|filtr\w*)\b/i.test(qLower)) ||
    /\b(?:el\s+experimento|el\s+ensayo)\s+[A-Za-z0-9_-]+\b/i.test(qLower)
  );

  // Si es una consulta directa o análisis sobre un ensayo o investigación, NO alterar ni filtrar el catálogo
  if (isConsultation) {
    return;
  }

  const mentionsExperiments = /\b(?:experimento|ensayo|prueba|corrida|caso|trial)s?\b/i.test(qLower);
  const mentionsInvestigations = /\b(?:investiga\w*|estudio\w*|proyecto\w*|pilar)\b/i.test(qLower);

  // Es una consulta exclusiva de investigaciones si:
  // 1. Viene marcado explícitamente desde el backend o caller como is_investigations_request
  // 2. O se especifican investigaciones explícitas, NO se pasaron experimentos explícitos,
  //    y la consulta del usuario habla de investigaciones y NO menciona experimentos
  const isStrictlyInvestigations = arg1?.target_type !== 'investigations_with_experiments' && (
    isInvestigationsRequest || (
      explicitInvs.length > 0 &&
      experiments.length === 0 &&
      !mentionsExperiments &&
      mentionsInvestigations
    )
  );

  let finalExps = isStrictlyInvestigations ? [] : (Array.isArray(experiments) ? [...experiments] : []);
  // Solo buscar heurísticamente si NO se han especificado investigaciones explícitas y NO es consulta de investigaciones
  if (!isStrictlyInvestigations && explicitInvs.length === 0 && finalExps.length === 0 && query && detectedConditions) {
    finalExps = searchExperimentsByVariables(query, detectedConditions);
  }

  // Si se solicitó una cantidad exacta (ej. 3 experimentos), acotar inmediatamente finalExps (salvo si exactCountMode ya preparó la lista exacta)
  if (!isStrictlyInvestigations && !exactCountMode && count && finalExps.length > count) {
    finalExps = finalExps.slice(0, count);
  }

  const investigationMap = {};
  const canonicalInvSet = new Set();
  const expIdList = [];

  // 1. Agregar investigaciones explícitas pasadas por Marie Curie (ej. desde active_filters)
  if (explicitInvs.length > 0) {
    for (const invId of explicitInvs) {
      const invIdUp = String(invId).toUpperCase();
      const matchedInv = rankedInvestigations.find(
        (r) => r.id?.toUpperCase() === invIdUp || r.name?.toUpperCase().includes(invIdUp) || (CODE_TO_PSI_MAP[invIdUp] && r.id?.toUpperCase() === CODE_TO_PSI_MAP[invIdUp])
      );
      const canonicalId = matchedInv ? matchedInv.id : (CODE_TO_PSI_MAP[invIdUp] || invIdUp);
      canonicalInvSet.add(canonicalId);
      const invName = matchedInv ? matchedInv.name : invId;

      // Extraer experimentos reales mapeados a esta investigación ÚNICAMENTE si no estamos en exact_count_mode,
      // no tenemos ya experimentos explícitos y NO es una consulta exclusiva de investigaciones
      if (!isStrictlyInvestigations && !exactCountMode && (!count || finalExps.length === 0)) {
        if (mentionsExperiments || !mentionsInvestigations) {
          const invExps = getExperimentsForInvestigation(matchedInv?.id || invId, invName);
          if (Array.isArray(invExps) && invExps.length > 0) {
            for (const e of invExps) {
              const eId = e.id || e.experiment_name || e.name;
              if (eId) expIdList.push(eId);
              if (!finalExps.some((x) => (x.id || x.experiment_name || x.name) === eId)) {
                finalExps.push({
                  ...e,
                  investigation_id: matchedInv?.id || invId,
                  investigation_name: invName,
                  investigation_code: matchedInv?.id || invId,
                });
              }
            }
          }
        }
      }
    }
  }

  // 2. Extraer de finalExps (respetando estrictamente explicitInvs si existe)
  if (!isStrictlyInvestigations) {
    for (const exp of finalExps) {
      const rawInvId = exp.investigation_id || exp.investigation_code || exp.investigation;
      if (!rawInvId) continue;
      const invIdUp = String(rawInvId).toUpperCase();
      const mappedPsi = CODE_TO_PSI_MAP[invIdUp] || rawInvId;
      const invId = mappedPsi;

      if (explicitInvs.length > 0) {
        const isAllowed = explicitInvs.some((ex) => {
          const exUp = String(ex).toUpperCase();
          return invIdUp === exUp || invId === exUp || (CODE_TO_PSI_MAP[exUp] && (invId === CODE_TO_PSI_MAP[exUp] || invIdUp === CODE_TO_PSI_MAP[exUp]));
        });
        if (!isAllowed) continue;
      }

      const invName = exp.investigation_name || exp.investigation || invId;
      const expId = exp.experiment_name || exp.id || exp.name;

      if (expId) expIdList.push(expId);
      if (invId) {
        canonicalInvSet.add(invId);
      }

      if (!investigationMap[invId]) {
        investigationMap[invId] = {
          id: invId,
          name: invName,
          experiments: [],
        };
      }
      investigationMap[invId].experiments.push(exp);
    }
  }

  // Si se solicitó una cantidad específica (ej. 3 experimentos), acotar estrictamente al número pedido (salvo si exactCountMode ya preparó la lista exacta)
  if (!isStrictlyInvestigations && !exactCountMode && count && count > 0 && finalExps.length > count) {
    finalExps = finalExps.slice(0, count);
  }

  const uniqueExpIds = isStrictlyInvestigations ? [] : Array.from(new Set(expIdList));
  const finalExpIds = isStrictlyInvestigations ? [] : ((!exactCountMode && count && count > 0 && uniqueExpIds.length > count)
    ? uniqueExpIds.slice(0, count)
    : uniqueExpIds);

  // Si no hay query explícita, construir una descripción clara
  if (!query && pillar) {
    const pEs = pillar === 'Detection' ? 'Detección' : pillar === 'Suppression' ? 'Supresión' : 'Prevención';
    if (isStrictlyInvestigations) {
      query = `Pilar: ${pEs} (${canonicalInvSet.size} ${canonicalInvSet.size === 1 ? 'investigación' : 'investigaciones'})`;
    } else {
      const expCount = count || finalExps.length;
      query = `Pilar: ${pEs} (${expCount} ${expCount === 1 ? 'experimento' : 'experimentos'})`;
    }
  } else if (!query && detectedConditions) {
    const parts = [];
    if (detectedConditions.oxygen_percentage != null) parts.push(`O₂: ${detectedConditions.oxygen_percentage}%`);
    if (detectedConditions.pressure_kpa != null) parts.push(`P: ${detectedConditions.pressure_kpa} kPa`);
    if (detectedConditions.fuel) parts.push(`Combustible: ${detectedConditions.fuel}`);
    if (detectedConditions.gravity_level) parts.push(`Gravedad: ${detectedConditions.gravity_level}`);
    if (parts.length > 0) {
      query = parts.join(' · ');
    }
  }

  const payload = {
    query: query || (isStrictlyInvestigations ? 'Investigaciones NASA PSI' : 'Variables experimentales'),
    detectedConditions,
    experiments: isStrictlyInvestigations ? [] : finalExps,
    experimentIds: isStrictlyInvestigations ? [] : finalExpIds,
    investigations: Array.from(canonicalInvSet), // Array de strings canónicos: ['PSI-101', 'PSI-102', ...]
    investigationDetails: Object.values(investigationMap),
    pillar: pillar || null,
    tier: tier || null,
    count: isStrictlyInvestigations ? canonicalInvSet.size : (count || finalExps.length),
    exact_count_mode: exactCountMode || Boolean(count),
    is_investigations_request: isStrictlyInvestigations,
    target_type: isStrictlyInvestigations ? 'investigations' : 'experiments',
    timestamp: Date.now(),
  };

  _ACTIVE_CURIE_FILTER = payload;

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
  _ACTIVE_CURIE_FILTER = null;
  if (typeof window === 'undefined') return;
  try {
    sessionStorage.removeItem('fg_curie_filter');
  } catch (e) {}

  window.dispatchEvent(new CustomEvent('curie:clear-filter'));
}

/**
 * Obtiene el filtro activo de Curie si existe (en memoria)
 */
export function getActiveCurieFilter() {
  return _ACTIVE_CURIE_FILTER;
}

/**
 * Determina si la consulta del usuario fue una petición explícita de buscar, listar o filtrar experimentos,
 * o si se trata de una pregunta conceptual/explicativa donde no deben mostrarse tarjetas de experimentos.
 */
export function shouldShowExperimentsList(query, detectedConditions, uiAction) {
  if (!query) return false;
  const q = String(query).toLowerCase().trim();

  const mentionsExperiments = /\b(?:experimento|ensayo|prueba|corrida|caso|trial)s?\b/i.test(q);
  const mentionsInvestigations = /\b(?:investiga\w*|estudio\w*|proyecto\w*|pilar)\b/i.test(q);

  // Si la consulta es un análisis, explicación o consulta sobre un experimento o investigación concreto, NO mostrar lista de experimentos
  const isAnalysisOrConsultation = /\b(analicemos|analizar|expl[ií]came|cu[eé]ntame|h[aá]blame|qu[eé]\s+es|fenomenolog[ií]a|mecanismo\s+de\s+extinci[oó]n|relevancia)\b/i.test(q) ||
    /\b(?:el\s+experimento|el\s+ensayo)\s+[A-Za-z0-9_-]+\b/i.test(q);
  const mentionsExplicitSearch = /\b(mu[eé]str\w*|mostr\w*|dame|ver|listar?|busc\w*|filtr\w*)\b/i.test(q);

  if (isAnalysisOrConsultation && !mentionsExplicitSearch) {
    return false;
  }

  // Si la consulta pregunta explícitamente por investigaciones o pilares y NO menciona experimentos, NO mostrar lista de experimentos
  if (mentionsInvestigations && !mentionsExperiments) {
    return false;
  }

  // 1. Si el usuario solicitó un número explícito de experimentos (ej. "muéstrame 3 experimentos...")
  if (detectedConditions?.requested_count && detectedConditions.requested_count > 0 && mentionsExperiments) {
    return true;
  }

  // 2. Si el backend emitió una acción UI explícita de listado de experimentos
  if (uiAction?.action_type === 'FILTER_EXPERIMENTS' || uiAction?.action_type === 'SHOW_EXPERIMENTS') {
    return true;
  }

  // 3. Intenciones explícitas de listado, búsqueda o despliegue de experimentos
  const searchPatterns = [
    /\b(?:busc(?:ar|a|ame|ame)?|search|find)\b/i,
    /\b(?:mu[eé]strame|mostrarme|mostrar|dame|ver|listar?|ens[eé][ñn]ame)\s+(?:\d+\s+)?(?:experimento|ensayo|prueba|corrida|caso)s?\b/i,
    /\b(?:lista|listado|cat[aá]logo|tabla)\s+de\s+(?:experimento|ensayo|prueba)s?\b/i,
    /\b(?:cu[aá]les|cu[aá]ntos)\s+(?:son\s+los\s+)?(?:experimento|ensayo)s?\b/i,
    /\bfiltr(?:ar?|o)\s+(?:por|de)?\b/i,
    /\bexperimentos?\s+(?:con|en|donde|que)\b/i,
    /\bensayos?\s+(?:con|en|donde|que)\b/i,
    /\bshow\s+(?:me\s+)?(?:the\s+)?(?:experiments?|trials?)\b/i,
    /\blist\s+(?:of\s+)?(?:experiments?|trials?)\b/i,
  ];

  const hasExplicitSearchIntent = searchPatterns.some((pattern) => pattern.test(q));

  // 4. Preguntas claramente explicativas o conceptuales ("háblame de", "cuéntame de", "qué es", "cómo funciona", "explica", "por qué", etc.)
  const isExplainingQuery = /^(h[aá]blame|cu[eé]ntame|expl[ií]came|explica|dime|plat[ií]came|qu[eé]\s+es|c[oó]mo\s+funciona|de\s+qu[eé]\s+trata|por\s+qu[eé]|para\s+qu[eé])\b/i.test(q);

  if (isExplainingQuery && !hasExplicitSearchIntent) {
    return false;
  }

  if (hasExplicitSearchIntent) {
    return true;
  }

  // 5. Búsqueda por variables numéricas específicas (ej. "21% o2", "101.35 kpa") sin ser pregunta explicativa
  const hasSpecificNumericVariables = (
    (detectedConditions?.oxygen_percentage != null || detectedConditions?.pressure_kpa != null) &&
    /\b(\d+(?:\.\d+)?\s*%(?:\s*o2)?|\d+(?:\.\d+)?\s*kpa)\b/i.test(q) &&
    !isExplainingQuery
  );

  return hasSpecificNumericVariables;
}
