// Auditoría REAL: todo se calcula a partir del catálogo cargado (nada inventado).
import { experimentsData } from './experimentsData';

const X = Array.isArray(experimentsData) ? experimentsData : (experimentsData?.experiments || []);
// Unidades originales publicadas (Saffire IV–VI reportan kPa; el catálogo las normaliza a atm).
const RAW_P = { saffire4: '100.0 kPa', saffire5: '70.7 kPa', saffire6: '≈54–55 kPa' };
const FIELDS = [['gravity_g', 'Gravedad'], ['o2', 'O₂'], ['pressure_atm', 'Presión'], ['flow_cm_s', 'Flujo']];
const nr = (e) => FIELDS.filter(([k]) => e[k] == null).map(([, l]) => l);
const rng = (r, u) => (Array.isArray(r) ? `${r[0]}–${r[1]}` : r) + u;

const total = X.length * FIELDS.length;
const filled = X.reduce((s, e) => s + FIELDS.filter(([k]) => e[k] != null).length, 0);
const usable = X.filter((e) => e.o2 != null || e.pressure_atm != null).length;

export const DATA_AUDIT_METRICS = {
  rawEntries: X.length,
  curatedEntries: usable,
  discardedEntries: X.length - usable,
  integrityScore: Math.round((100 * filled) / total) + '%',
  traceableToOriginalPaper: Math.round((100 * X.filter((e) => e.source_url).length) / X.length) + '%',
};

export const NR_VS_ZERO_POLICIES = [
  { parameter: 'Gravedad (g)', zeroMeaning: '0 g medido: microgravedad orbital (ISS, Cygnus).', nrMeaning: 'No reportado: la IA NO asume 0 g.', action: 'Se marca UNKNOWN y se excluye de filtros gravitatorios estrictos.' },
  { parameter: 'Flujo / Convección', zeroMeaning: '0 cm/s: atmósfera estancada, transporte difusivo.', nrMeaning: 'No reportado: ventilación no cuantificada en la fuente.', action: 'Se distingue flujo cero de flujo desconocido; no se interpola.' },
  { parameter: 'Presión ambiental (atm)', zeroMeaning: 'Físicamente imposible en combustión (vacío).', nrMeaning: 'No reportado: la presión queda vacía, nunca 0.', action: 'Activa la regla: «Falta la presión: no hay evidencia suficiente».' },
  { parameter: 'Concentración de Oxígeno (% O₂)', zeroMeaning: '0 % O₂: combustión imposible (extinción).', nrMeaning: 'No reportado: atmósfera no cuantificada.', action: 'Bloquea inferencias de sostenimiento de llama.' },
];

let n = 0;
const id = () => 'AUD-' + String(++n).padStart(2, '0');
export const AUDIT_TRANSFORMATION_LOG = X.flatMap((e) => {
  const rows = [];
  if (RAW_P[e.id]) rows.push({ id: id(), experiment: e.name, originalParam: `${RAW_P[e.id]} / ${rng(e.o2, ' % O₂')}`, normalizedValue: `${rng(e.pressure_atm, ' atm')} / ${rng(e.o2, ' % O₂')}`, treatment: 'Normalizado', status: 'ok', reason: 'kPa → atm (÷ 101.325), conservando el valor original en la fuente.' });
  const miss = nr(e);
  if (miss.length) rows.push({ id: id(), experiment: e.name, originalParam: `Sin dato publicado: ${miss.join(', ')}`, normalizedValue: miss.map((m) => m + ' = N/R').join(' · '), treatment: 'Dato N/R', status: 'warn', reason: 'Se conserva como «no reportado» (null), nunca como cero; no entra en la similitud.' });
  return rows;
});