import { experimentsData } from './data/experimentsData';
import { match, parse } from './evidence';

// Obtener la URL base del Backend de FireGuard AI
export function getApiUrl() {
  if (typeof window !== 'undefined') {
    if (window.FG_CONFIG?.API_URL) return window.FG_CONFIG.API_URL;
    // En el navegador, usar ruta relativa para que Next.js rewrite proxee a FastAPI
    return '';
  }
  return process.env.NEXT_PUBLIC_API_URL || 'https://fireguard-backend-iql6.onrender.com';
}

export const API = getApiUrl();

// Mapeo unificado de un experimento del catálogo o del backend
export function mapBackendEvidence(e) {
  const raw = e.raw_data || {};
  const pKpa = e.pressure_kpa != null ? Number(e.pressure_kpa) : null;
  const pAtm = pKpa != null ? Number((pKpa / 101.325).toFixed(3)) : (e.pressure_atm != null ? Number(e.pressure_atm) : null);
  const o2Val = e.oxygen_percentage != null ? Number(e.oxygen_percentage) : (e.o2 != null ? e.o2 : null);
  const flowVal = e.flow_velocity_cms != null ? Number(e.flow_velocity_cms) : (e.flow_cm_s != null ? Number(e.flow_cm_s) : null);

  return {
    id: String(e.id || e.evidence_id || e.experiment_name),
    evidence_id: e.evidence_id || e.id,
    name: e.experiment_name || e.name || `EXP-${e.id}`,
    title: e.title || raw.title || `${e.investigation || 'NASA'} - ${e.experiment_name || ''}`,
    facility: e.facility || (e.investigation ? `ISS · ${e.investigation}` : 'ISS Microgravedad'),
    investigation: e.investigation || raw.investigation || 'NASA PSI',
    gravity: e.gravity || e.gravity_level || (e.gravity_g != null ? `${e.gravity_g} g` : '0 g (Microgravedad)'),
    gravity_g: e.gravity_g != null ? e.gravity_g : 0,
    fuel: e.fuel || raw.fuel || 'Hidrocarburo / Polímero',
    fuel_type: e.fuel_type || raw.fuel_type || (e.fuel && e.fuel.includes('PMMA') ? 'Sólido' : 'Gas / Líquido'),
    year: e.year || (raw.test_date ? parseInt(raw.test_date) : 2019),
    o2: o2Val,
    pressure_kpa: pKpa,
    pressure_atm: pAtm,
    flow_cm_s: flowVal,
    temp_c: e.temp_c != null ? Number(e.temp_c) : (raw.temp_c != null ? Number(raw.temp_c) : null),
    result: e.result || e.outcome || raw.result || 'Observado en microgravedad',
    outcome: e.outcome || 'observed',
    epistemic_status: e.epistemic_status || 'OBSERVED',
    objective: e.objective || raw.notes || raw.objective || 'Ensayo de combustión de la NASA para evaluar límites de inflamabilidad y extinción.',
    method: e.method || null,
    authors: e.authors || null,
    institution: e.institution || raw.institution || 'NASA Glenn Research Center / ISS',
    data_url: e.data_url || 'https://psi.nasa.gov/',
    source: {
      title: e.source_title || (e.source && e.source.title) || e.source_file || 'NASA Physical Sciences Informatics (PSI)',
      url: e.source_url || (e.source && e.source.url) || 'https://psi.nasa.gov/',
      verified: e.verified ?? true,
    },
    verified: e.verified ?? true,
    raw_data: raw,
  };
}

// Catálogo base enriquecido con los ensayos reales de la NASA
const rawList = Array.isArray(experimentsData) ? experimentsData : (experimentsData?.experiments || []);
export const catalogExperiments = rawList.map(mapBackendEvidence);

// Sesión persistente en memoria para el diálogo con Curie
let activeSessionId = null;

// Obtener token efímero para Gemini Live API (WebSockets)
export async function getLiveToken() {
  const url = getApiUrl();
  try {
    const res = await fetch(`${url}/api/assistant/live/token`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
    });
    if (res.ok) {
      return await res.json();
    }
  } catch (err) {
    console.warn('[FireGuard] No se pudo obtener el token efímero de Gemini Live:', err);
  }
  return null;
}

export async function initAssistantSession(lang = 'es', userArea = null, userRole = null) {
  const url = getApiUrl();
  try {
    const res = await fetch(`${url}/api/assistant/session/start`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        language: lang,
        user_area: userArea || undefined,
        user_role: userRole || undefined,
      }),
    });
    if (res.ok) {
      const data = await res.json();
      activeSessionId = data.session_id;
      return data;
    }
  } catch (err) {
    console.warn('[FireGuard] No se pudo conectar al endpoint de inicio de sesión:', err);
  }
  return null;
}

export async function finalizeSessionApi(sessionId) {
  const url = getApiUrl();
  try {
    const res = await fetch(`${url}/api/assistant/session/${sessionId}/finalize`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
    });
    if (res.ok) return await res.json();
  } catch (err) {
    console.warn('[FireGuard] Error al finalizar sesión:', err);
  }
  return null;
}

export async function decideFinalizeReportApi(sessionId, wantsReport = true) {
  const url = getApiUrl();
  try {
    const res = await fetch(`${url}/api/assistant/session/${sessionId}/finalize-decision`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ wants_report: wantsReport }),
    });
    if (res.ok) return await res.json();
  } catch (err) {
    console.warn('[FireGuard] Error en decideFinalizeReportApi:', err);
  }
  return null;
}

export async function resetSessionApi(sessionId) {
  const url = getApiUrl();
  try {
    const res = await fetch(`${url}/api/assistant/session/${sessionId}/reset`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
    });
    if (res.ok) return await res.json();
  } catch (err) {
    console.warn('[FireGuard] Error en resetSessionApi:', err);
  }
  return null;
}

export function getReportPdfDownloadUrl(sessionId) {
  const url = getApiUrl();
  return `${url}/api/assistant/session/${sessionId}/report-pdf`;
}

// Recupera lista de experimentos desde el backend (o catálogo local de respaldo)
export async function fetchExperiments(params = {}) {
  const url = getApiUrl();
  try {
    const qs = new URLSearchParams();
    qs.set('limit', String(params.limit || 100));
    if (params.search) qs.set('search', params.search);
    if (params.fuel) qs.set('fuel', params.fuel);
    if (params.investigation) qs.set('investigation', params.investigation);
    if (params.gravity_level) qs.set('gravity_level', params.gravity_level);

    const res = await fetch(`${url}/api/evidence?${qs.toString()}`);
    if (res.ok) {
      const data = await res.json();
      if (data.items && data.items.length > 0) {
        return data.items.map(mapBackendEvidence);
      }
    }
  } catch (err) {
    console.warn('[FireGuard] Backend no disponible para fetchExperiments, usando catálogo local:', err);
  }
  return catalogExperiments;
}

// Recupera un experimento por su ID numérico o nombre
export async function fetchExperiment(id) {
  const url = getApiUrl();
  try {
    const res = await fetch(`${url}/api/evidence/${id}`);
    if (res.ok) {
      const data = await res.json();
      return mapBackendEvidence(data);
    }
  } catch (err) {
    console.warn(`[FireGuard] Error cargando experimento ${id} del backend:`, err);
  }
  const found = catalogExperiments.find(
    (x) => x.id === id || String(x.evidence_id) === String(id) || x.name.toLowerCase() === String(id).toLowerCase()
  );
  if (!found) throw new Error('Experimento no encontrado (404)');
  return found;
}

// Comparador de 2 a 5 experimentos con backend real
export async function compareExperiments(evidenceIds) {
  const url = getApiUrl();
  if (Array.isArray(evidenceIds) && evidenceIds.length >= 2) {
    try {
      const numIds = evidenceIds.map((id) => Number(id)).filter((n) => !isNaN(n));
      if (numIds.length >= 2) {
        const res = await fetch(`${url}/api/evidence/compare`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ evidence_ids: numIds }),
        });
        if (res.ok) {
          return await res.json();
        }
      }
    } catch (err) {
      console.warn('[FireGuard] Error en compareExperiments:', err);
    }
  }
  return null;
}

// Variables summary y auditoría de datos del backend
export async function fetchVariablesSummary() {
  const url = getApiUrl();
  try {
    const res = await fetch(`${url}/api/evidence/variables/summary`);
    if (res.ok) return await res.json();
  } catch (e) {
    console.warn('[FireGuard] Error en fetchVariablesSummary:', e);
  }
  return null;
}

// Rankings de hábitats espaciales (ISS, Gateway, Lunar, Martian)
export async function fetchHabitatsRanking() {
  const url = getApiUrl();
  try {
    const res = await fetch(`${url}/api/rankings/habitats`);
    if (res.ok) return await res.json();
  } catch (e) {
    console.warn('[FireGuard] Error en fetchHabitatsRanking:', e);
  }
  return null;
}

// Catálogo consolidado de las 24 investigaciones de NASA PSI
export async function fetchCatalogInvestigaciones() {
  const url = getApiUrl();
  try {
    const res = await fetch(`${url}/api/catalog`);
    if (res.ok) return await res.json();
  } catch (e) {
    console.warn('[FireGuard] Error en fetchCatalogInvestigaciones:', e);
  }
  return null;
}

// Matriz 3D de simulación de llama para Three.js / Canvas
export async function fetchSimulationMatrix() {
  const url = getApiUrl();
  try {
    const res = await fetch(`${url}/api/simulation/matrix`);
    if (res.ok) return await res.json();
  } catch (e) {
    console.warn('[FireGuard] Error en fetchSimulationMatrix:', e);
  }
  return null;
}

// Conexión real con Curie (POST /api/assistant/ask).
const askBackend = async (message, options = {}) => {
  const url = getApiUrl();
  try {
    const payload = {
      question: message,
      language: options.language || 'es',
      session_id: options.sessionId || activeSessionId || undefined,
      user_area: options.userArea || undefined,
      user_role: options.userRole || undefined,
    };
    const r = await fetch(`${url}/api/assistant/ask`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (!r.ok) return null;
    const d = await r.json();
    if (d.session_id) {
      activeSessionId = d.session_id;
    }

    const sections = [{ title: 'Respuesta', text: d.plain_language_answer }];
    if (d.technical_view && !d.plain_language_answer.includes(d.technical_view)) {
      sections.push({ title: 'Detalle Técnico', text: d.technical_view });
    }
    if (d.knowledge_gaps && d.knowledge_gaps.length > 0) {
      sections.push({ title: 'Límites de Catálogo y Vacíos', text: d.knowledge_gaps.join('\n\n') });
    }

    const refs = (d.evidence_used || []).map((e) => e.experiment_name || e.id);

    return {
      answerable: d.sufficiency_status !== 'NO_DATA',
      sections,
      refs,
      voice_text: d.voice_text,
      ui_action: d.ui_action,
      confidence: d.confidence,
      outcome_tendency: d.outcome_tendency,
      evidence_used: d.evidence_used || [],
      claims: d.claims || [],
      raw: d,
    };
  } catch (e) {
    console.warn('[FireGuard] Error al consultar askBackend:', e);
    return null;
  }
};

// Asistente de chat principal de Curie conectado al backend
export async function chatAssistant(message, options = {}) {
  const live = await askBackend(message, options);
  if (live) return live;

  // Fallback local enriquecido si el backend está apagado
  const s = (message || '').toLowerCase();
  const A = (t, r, refs) => ({
    answerable: true,
    sections: [
      { title: 'Respuesta', text: t },
      { title: 'Límites', text: r },
    ],
    refs,
  });

  const n0 = catalogExperiments.filter((e) => e.gravity_g === 0);
  const k4 = n0.filter((e) => e.o2 != null && e.pressure_atm != null).length;

  if (/llama fr[ií]a|cool|fr[ií]a/.test(s)) {
    return A(
      'En FLEX y CFI-G de la NASA, cuando se apagó la llama brillante visible, el combustible continuó quemándose silenciosamente como una llama fría entre 300 y 600 °C.',
      'Descubrimiento experimental de microgravedad en la ISS.',
      ['flex', 'cfi-g']
    );
  }
  if (/ox[ií]geno|o2|l[ií]mite|apag/.test(s)) {
    return A(
      'En microgravedad el límite de extinción de oxígeno es mayor sin flujo forzado; al cesar la brisa, el fuego se asfixia con su propio CO₂.',
      'Registrado en los proyectos ACME BRE y BASS-II de la NASA.',
      ['bre-19039-01', 'bass-ii']
    );
  }
  if (/tierra|1 ?g|gravedad normal/.test(s)) {
    return A(
      'En el catálogo de la NASA todos los 3,798 ensayos tabulares se realizaron en microgravedad (ISS). En la Tierra la gravedad genera flotabilidad ascendente, mientras que en el espacio el fuego flota como una esfera azul difusiva.',
      'La base de datos es un catálogo de microgravedad espacial.',
      []
    );
  }

  return {
    answerable: true,
    sections: [
      {
        title: 'Catálogo de Combustión Espacial de la NASA',
        text: `Disponemos de ${catalogExperiments.length} ensayos reales de la NASA en el catálogo local (y 3,798 en la base de datos completa de FireGuard).`,
      },
    ],
    refs: catalogExperiments.slice(0, 3).map((e) => e.name),
  };
}

// Analizador de escenarios de combustión conectado al asistente / motor de RAG
export async function analyzeScenarioApi(text) {
  const url = getApiUrl();
  try {
    const res = await fetch(`${url}/api/assistant/ask`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question: text, language: 'es' }),
    });
    if (res.ok) {
      const d = await res.json();
      const conds = d.detected_conditions || {};
      const missing = [];
      if (!conds.fuel) missing.push('Combustible');
      if (conds.oxygen_percentage == null && !conds.oxygen_level) missing.push('Oxígeno');
      if (conds.pressure_kpa == null && !conds.pressure_level) missing.push('Presión');
      if (!conds.gravity_level) missing.push('Gravedad');

      const stateLabel =
        d.outcome_tendency === 'sustained'
          ? 'Llama sostenida estable'
          : d.outcome_tendency === 'extinguished'
          ? 'Llama autoextinguida (asfixia radiativa)'
          : d.outcome_tendency === 'unstable'
          ? 'Llama inestable / límite crítico'
          : 'Indeterminado por vacío de datos';

      return {
        calculated: [
          { k: 'Tendencia estimada', v: stateLabel },
          { k: 'Coincidencia con NASA', v: `${d.overall_match_percentage || 0}%` },
          { k: 'Gravedad detectada', v: conds.gravity_level || 'Microgravity' },
          { k: 'Oxígeno detectado', v: conds.oxygen_percentage ? `${conds.oxygen_percentage}%` : conds.oxygen_level || 'Normal' },
        ],
        estimated: [
          { k: 'Diagnóstico físico', v: d.plain_language_answer?.slice(0, 200) + '...' },
          { k: 'Detalle termodinámico', v: d.technical_view || 'Análisis difusivo' },
        ],
        unavailable: missing,
        evidence: (d.evidence_used || []).map((e) => e.experiment_name || e.id),
        evidence_items: d.evidence_used || [],
        confidence: d.confidence === 'HIGH' ? 0.9 : d.confidence === 'MEDIUM' ? 0.7 : 0.35,
        confidenceLabel: d.confidence || 'MEDIUM',
        reason: d.knowledge_gaps?.join(' · ') || d.technical_view || 'Análisis fundamentado en catálogo oficial NASA PSI.',
        ui_action: d.ui_action,
        raw: d,
      };
    }
  } catch (err) {
    console.warn('[FireGuard] Backend no disponible para analyzeScenarioApi, usando análisis local:', err);
  }

  // Fallback local con parser de evidencia
  const v = parse(text);
  const m = match(v);
  const missing = [];
  if (v.fuel == null) missing.push('Combustible');
  if (v.o == null) missing.push('Oxígeno');
  if (v.p == null) missing.push('Presión');
  if (v.g == null) missing.push('Gravedad');

  return {
    calculated: [],
    estimated: [
      {
        k: 'Estado de combustión',
        v: missing.includes('Oxígeno') ? 'Indeterminado' : 'Llama esférica difusiva',
      },
    ],
    unavailable: missing,
    evidence: m.near.map((e) => e.id),
    confidence: m.conf,
    confidenceLabel: m.label,
    reason: m.reason,
    matchResult: m,
    parsed: v,
  };
}

// Verificación de cobertura física en el mapa dimensional
export async function checkCoverage(c) {
  const url = getApiUrl();
  try {
    const res = await fetch(`${url}/api/rankings/environment`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        oxygen_percentage: c.o2 || 21.0,
        pressure_kpa: c.pressure ? c.pressure * 101.325 : 101.3,
        flow_velocity_cms: c.flow || 0.0,
      }),
    });
    if (res.ok) {
      const data = await res.json();
      return {
        covered: data.top_experiments && data.top_experiments.length > 0,
        similar: data.top_experiments || [],
        reason: `Evaluado contra ${data.total_candidates_evaluated || 3798} ensayos de la NASA.`,
      };
    }
  } catch (e) {
    // fallback local
  }

  const m = match({ g: 0, o: c.o2, p: c.pressure });
  return {
    covered: m.covered,
    similar: m.near,
    reason: m.covered
      ? `${m.near.length} experimentos parecidos encontrados.`
      : 'La base simulada no tiene oxígeno ni presión cargados para estas condiciones.',
  };
}

// Widget flotante de Curie conectado al backend
export async function askCurieBackend(message, lang = 'es', options = {}) {
  const url = getApiUrl();
  try {
    const payload = {
      question: message,
      language: lang,
      session_id: options.sessionId || activeSessionId || undefined,
      user_area: options.userArea || undefined,
    };
    const r = await fetch(`${url}/api/assistant/ask`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (!r.ok) {
      console.warn('[FireGuard] askCurieBackend recibió estado HTTP:', r.status);
      return null;
    }
    const d = await r.json();
    if (d.session_id) {
      activeSessionId = d.session_id;
    }

    let text = d.plain_language_answer || '';

    let drawerId = null;
    let action = null;
    if (d.ui_action) {
      if (d.ui_action.action_type === 'SHOW_CHART') {
        drawerId = 'charts';
        action = 'open_drawer';
      } else if (d.ui_action.action_type === 'DOWNLOAD_REPORT') {
        drawerId = 'report';
        action = 'open_drawer';
      }
    }

    return {
      ...d,
      text,
      speech: d.plain_language_answer || d.voice_text || text,
      pose: d.sufficiency_status === 'NO_DATA' ? 'pensando' : 'explicando',
      lang,
      action,
      drawerId,
      ui_action: d.ui_action,
      evidence_used: d.evidence_used || [],
      claims: d.claims || [],
      technical_view: d.technical_view,
      knowledge_gaps: d.knowledge_gaps || [],
      session_id: d.session_id || activeSessionId,
      active_filters: d.active_filters || {},
      detected_conditions: d.detected_conditions || null,
      sufficiency_status: d.sufficiency_status,
      model_used: d.model_used,
      raw: d,
    };
  } catch (e) {
    console.warn('[FireGuard] Error en askCurieBackend:', e);
    return null;
  }
}
