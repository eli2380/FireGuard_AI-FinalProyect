import { experimentsData } from './data/experimentsData';
import { match } from './evidence';

const defaultDataset = Array.isArray(experimentsData) ? experimentsData : (experimentsData?.experiments || []);

const rg = (r) => (Array.isArray(r) ? r : [r, r]);
const mid = (r) => (r == null ? null : (rg(r)[0] + rg(r)[1]) / 2);
const cl = (x) => Math.max(0, Math.min(1, x));
const dist = (v, r, s) => { r = rg(r); return cl(1 - (v < r[0] ? r[0] - v : v > r[1] ? v - r[1] : 0) / s); };

// Etiqueta de resultado observada por ensayo (null = sin etiqueta → no entrena el modelo)
const label = (e, o) =>
  e.obs_o2_limits && o != null ? (o < e.obs_o2_limits[0] ? 'out' : o < e.obs_o2_limits[1] ? 'inest' : 'sust')
  : e.obs_state === 'deb' ? 'inest' : e.obs_state || null;

/** Capa D · tendencia explicable: voto ponderado por similitud entre ensayos comparables y etiquetados. */
export function predictTrend(c, ds = defaultDataset) {
  const V = { sust: 0, inest: 0, out: 0 }, used = [];
  match(c, ds).all.forEach((x) => {
    const k = x.gm && x.s > 0.3 ? label(x.e, c.o) : null;
    if (!k) return;
    let w = x.s;
    if (c.flow != null && x.e.flow_cm_s != null) w *= 0.5 + 0.5 * cl(1 - Math.abs(c.flow - x.e.flow_cm_s) / 40);
    V[k] += w; used.push({ e: x.e, k, w });
  });
  const tot = V.sust + V.inest + V.out;
  if (used.length < 2) return { status: 'insufficient', n: used.length, reason: `solo ${used.length} ensayo(s) comparable(s) con resultado etiquetado (mínimo 2); no se estima.` };
  const p = {}; // suavizado: nunca 100 % seguro con datos escasos
  Object.keys(V).forEach((k) => (p[k] = (V[k] + 0.15) / (tot + 0.45)));
  const top = Object.keys(p).sort((a, b) => p[b] - p[a])[0];
  const conf = Math.round(100 * Math.min(0.85, p[top] * Math.min(1, used.length / 4) * (tot / used.length)));
  const avg = (f) => { const a = used.map(f).filter((v) => v != null); return a.length ? a.reduce((s, v) => s + v, 0) / a.length : null; };
  const drivers = [
    ['O₂', avg((u) => (c.o != null && u.e.o2 != null ? dist(c.o, u.e.o2, 8) : null))],
    ['Presión', avg((u) => (c.p != null && u.e.pressure_atm != null ? dist(c.p, u.e.pressure_atm, 0.4) : null))],
    ['Flujo', avg((u) => (c.flow != null && u.e.flow_cm_s != null ? dist(c.flow, u.e.flow_cm_s, 40) : null))],
  ].filter((d) => d[1] != null).map(([k, v]) => ({ k, v }));
  return {
    status: 'ok', p, top, conf, label: conf < 40 ? 'Baja' : conf < 70 ? 'Media' : 'Alta', n: used.length, drivers,
    used: used.map((u) => u.e.name),
    note: `Voto ponderado por similitud de ${used.length} ensayos etiquetados. Modelo sin calibrar: es una tendencia, no una predicción física.`,
  };
}

/** Validación leave-one-out honesta: dice cuándo no es informativa. */
export function looValidation(ds = defaultDataset) {
  const T = ds.filter((e) => label(e, mid(e.o2)) && (e.o2 != null || e.pressure_atm != null));
  let ok = 0, n = 0;
  T.forEach((e) => {
    const r = predictTrend({ g: e.gravity_g, o: mid(e.o2), p: mid(e.pressure_atm), flow: e.flow_cm_s ?? null }, ds.filter((x) => x.id !== e.id));
    if (r.status === 'ok') { n++; if (r.top === label(e, mid(e.o2))) ok++; }
  });
  const classes = new Set(T.map((e) => label(e, mid(e.o2)))).size;
  return { candidates: T.length, n, ok, informative: n >= 3 && classes > 1,
    note: n < 3 ? `Validación no computable: solo ${n} ensayos reproducibles (hacen falta ≥3).` : classes < 2 ? `Aciertos ${ok}/${n}, pero todos los ensayos tienen la misma etiqueta: no informativo.` : `Aciertos ${ok}/${n} (leave-one-out).` };
}

const pear = (a, b) => {
  const P = a.map((v, i) => [v, b[i]]).filter((q) => q[0] != null && q[1] != null);
  if (P.length < 3) return null;
  const ma = P.reduce((s, q) => s + q[0], 0) / P.length, mb = P.reduce((s, q) => s + q[1], 0) / P.length;
  const sa = Math.sqrt(P.reduce((s, q) => s + (q[0] - ma) ** 2, 0)), sb = Math.sqrt(P.reduce((s, q) => s + (q[1] - mb) ** 2, 0));
  return sa && sb ? Math.abs(P.reduce((s, q) => s + (q[0] - ma) * (q[1] - mb), 0) / (sa * sb)) : null;
};
/** Correlaciones reales del catálogo (|r|); null = datos insuficientes (<3 pares). */
export function correlations(ds = defaultDataset) {
  const cols = [['Oxígeno', (e) => mid(e.o2)], ['Presión', (e) => mid(e.pressure_atm)], ['Flujo', (e) => e.flow_cm_s ?? null], ['Año', (e) => e.year ?? null], ['Gravedad', (e) => e.gravity_g]];
  const X = cols.map(([, f]) => ds.map(f));
  return { labels: cols.map((c) => c[0]), matrix: X.map((a, i) => X.map((b, j) => (i === j ? 1 : pear(a, b)))) };
}