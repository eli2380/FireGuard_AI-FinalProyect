import { experimentsData } from './data/experimentsData';
import { match, parse } from './evidence';

const EX = [
  ['flex', 'FLEX', 'Combustión de gotas líquidas', 'Microgravedad (ISS)', 'Líquido', 2019],
  ['sofie', 'SoFIE', 'Combustibles sólidos', 'Microgravedad (ISS)', 'Sólido', 2017],
  ['bass', 'BASS', 'Quemado y supresión de sólidos', 'Microgravedad (ISS)', 'Sólido', 2016],
  ['dtc', 'Drop Tower Combustion', 'Combustión en caída libre', 'Caída libre (0 g)', null, 2014],
  ['saffire', 'Saffire', 'Incendio en nave espacial', 'Microgravedad (nave)', 'Sólido', 2013],
  ['iss', 'ISS Combustion Study', 'Estudio de combustión', 'Microgravedad (ISS)', null, 2008],
].map(([id, name, title, gravity, fuel, year]) => ({
  id,
  name,
  title,
  gravity,
  fuel,
  year,
  o2: null,
  pressure: null,
  temp: null,
  result: null,
  objective: null,
  method: null,
  authors: null,
  institution: 'NASA (por confirmar)',
  source: {
    title: 'NASA Physical Sciences Informatics',
    url: 'https://psi.nasa.gov',
    verified: false,
  },
  verified: false,
}));

export const catalogExperiments = experimentsData.experiments.map((e) => ({
  id: e.id,
  name: e.name,
  title: e.title,
  facility: e.facility,
  gravity: e.gravity_g + ' g',
  gravity_g: e.gravity_g,
  fuel: e.fuel,
  fuel_type: e.fuel_type,
  year: e.year,
  o2: e.o2,
  pressure_atm: e.pressure_atm,
  temp_c: e.temp_c,
  result: e.result,
  objective: e.objective,
  method: null,
  authors: null,
  institution: e.institution,
  data_url: e.data_url,
  source: {
    title: e.source_title,
    url: e.source_url,
    verified: e.verified,
  },
  verified: e.verified,
  flow_cm_s: e.flow_cm_s,
}));

// URL del backend FireGuard (se define en .env.local → NEXT_PUBLIC_API_URL)
const API = process.env.NEXT_PUBLIC_API_URL;

const remote = async (path, body) => {
  if (!API) return null;
  try { const r = await fetch(API + path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }); return r.ok ? await r.json() : null; } catch (e) { return null; }
};

// Conexión real con Curie (POST /api/assistant/ask).
// Traduce la respuesta del backend al formato que usa el chat del frontend.
// Si el backend está apagado o falla, devuelve null y se usan las respuestas locales.
const askBackend = async (message) => {
  if (!API) return null;
  try {
    const r = await fetch(API + '/api/assistant/ask', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question: message, language: 'es' }),
    });
    if (!r.ok) return null;
    const d = await r.json();
    return {
      answerable: d.sufficiency_status !== 'NO_DATA',
      sections: [
        { title: 'Respuesta', text: d.plain_language_answer },
        {
          title: 'Límites',
          text: (d.knowledge_gaps || []).join(' ') || d.technical_view || '',
        },
      ],
      refs: [],
      raw: d, // respuesta completa del backend por si se necesita después
    };
  } catch (e) {
    return null;
  }
};

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

export async function fetchExperiments() {
  await sleep(300);
  return catalogExperiments;
}

export async function fetchExperiment(id) {
  await sleep(200);
  const found = catalogExperiments.find((x) => x.id === id);
  if (!found) throw new Error('Experimento no encontrado (404)');
  return found;
}

export async function analyzeScenarioApi(text) {
  await sleep(600);
  const s = (text || '').toLowerCase();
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
        v: missing.includes('Oxígeno') ? 'Indeterminado' : 'Llama sostenida (regla heurística)',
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

export async function chatAssistant(message) {
  const live = await askBackend(message);
  if (live) return live;
  await sleep(400);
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
      'En FLEX, cuando se apagó la llama visible de gotas grandes de heptano, la gota siguió ardiendo con una llama fría que las cámaras no veían.',
      'Se dedujo por el quemado sostenido; no se vio directamente.',
      ['flex']
    );
  }
  if (/ox[ií]geno|o2|l[ií]mite|apag/.test(s)) {
    return A(
      'En FLEX el índice límite de oxígeno fue ≈ 12–14 % para metanol y ≈ 15–17 % para heptano (según el diluyente), con presiones de 0.7 a 3 atm.',
      'Solo gotas líquidas en microgravedad; no se extrapola a sólidos.',
      ['flex']
    );
  }
  if (/saffire|nave|cygnus|presi[oó]n|cabina/.test(s)) {
    return A(
      'Saffire-IV, V y VI quemaron materiales a 100.0 kPa con 22.0 % O₂, 70.7 kPa con 26.2 % y 54–55 kPa con 28.8–31.0 %, con flujo de 20 cm/s.',
      'Son ensayos de materiales concretos (SIBAL, algodón, PMMA), no un mapa continuo.',
      ['saffire4', 'saffire5', 'saffire6']
    );
  }
  if (/luna|lunar|marte|tierra|1 ?g/.test(s)) {
    return A(
      'El catálogo no tiene ningún experimento a 0.16 g, 0.38 g ni 1 g: es un vacío de datos.',
      `El catálogo local tiene ${catalogExperiments.length} experimentos; la base completa de NASA PSI puede tener más.`,
      []
    );
  }
  if (/micro|0 ?g|gravedad|iss|estaci/.test(s)) {
    return A(
      `El catálogo tiene ${n0.length} experimentos a 0 g (ISS y Cygnus); solo ${k4} registran O₂ y presión.`,
      'Faltan los datos completos de PSI.',
      ['flex', 'saffire4', 'sofie']
    );
  }
  if (/azul|color/.test(s)) {
    return A(
      'El azul suele asociarse a combustión más completa; en microgravedad la llama puede verse azulada.',
      'Depende del combustible y de las condiciones.',
      ['dtc']
    );
  }
  if (/fireguard|qu[eé] es/.test(s)) {
    return A(
      'FIREGUARD AI cruza tu escenario con experimentos NASA de combustión y muestra en qué se basa, o que no hay evidencia.',
      'Prototipo; la generación libre de respuestas requiere backend.',
      []
    );
  }

  return { answerable: false, sections: [], refs: [] };
}

export async function checkCoverage(c) {
  const live = await remote('/coverage', c);
  if (live) return live;
  await sleep(350);
  const m = match({ g: 0, o: c.o2, p: c.pressure });
  return {
    covered: m.covered,
    similar: m.near,
    reason: m.covered
      ? `${m.near.length} experimentos parecidos encontrados.`
      : 'La base simulada no tiene oxígeno ni presión cargados para estas condiciones.',
  };
}

// Para el widget de Curie: pregunta al backend y devuelve el formato que usa el widget.
// Si el backend está apagado o falla, devuelve null y el widget usa su cerebro local.
export async function askCurieBackend(message, lang = 'es') {
  if (!API) return null;
  try {
    const r = await fetch(API + '/api/assistant/ask', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question: message, language: lang }),
    });
    if (!r.ok) return null;
    const d = await r.json();
    let text = d.plain_language_answer || '';
    if (d.technical_view) {
      text += `\n\n🔬 ${lang === 'en' ? 'Technical detail' : 'Detalle técnico'}\n${d.technical_view}`;
    }
    (d.knowledge_gaps || []).forEach((g) => {
      text += `\n⚠️ ${g}`;
    });
    return {
      text,
      speech: d.voice_text || d.plain_language_answer,
      pose: 'explicando',
      lang,
      raw: d,
    };
  } catch (e) {
    return null;
  }
}