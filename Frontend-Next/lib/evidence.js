import { experimentsData } from './data/experimentsData';

const X = Array.isArray(experimentsData) ? experimentsData : (experimentsData?.experiments || []);

const cl = (x) => Math.max(0, Math.min(1, x));
const rg = (r) => (Array.isArray(r) ? r : [r, r]);
const away = (v, r, s) => {
  r = rg(r);
  return v < r[0] ? (r[0] - v) / s : v > r[1] ? (v - r[1]) / s : 0;
};
export const fmt = (r, u) =>
  r == null
    ? null
    : (Array.isArray(r) && r[0] !== r[1] ? r[0] + '–' + r[1] : rg(r)[0]) + ' ' + u;

export const fuelOk = (e, f) => {
  const s = (e.fuel + ' ' + e.fuel_type).toLowerCase();
  const t = (f || '').toLowerCase();
  return s.includes(t) || (t === 'algodón' && /algod/.test(s));
};

export function match(c, dataset = X) {
  const L = dataset
    .map((e) => {
      const gm = c.g != null && Math.abs(e.gravity_g - c.g) <= 0.05;
      let s = 0;
      let s0 = 0;
      if (gm) {
        const k = [
          e.o2 != null && c.o != null ? 1 - away(c.o, e.o2, 8) : null,
          e.pressure_atm != null && c.p != null ? 1 - away(c.p, e.pressure_atm, 0.4) : null,
        ]
          .filter((v) => v !== null)
          .map(cl);

        s0 = k.length ? (k.reduce((a, b) => a + b) / k.length) * (k.length === 2 ? 1 : 0.5) : 0;
        s = c.fuel && !fuelOk(e, c.fuel) ? s0 * 0.5 : s0;
      }
      const inside =
        gm &&
        (e.o2 == null || c.o == null || away(c.o, e.o2, 1) === 0) &&
        (e.pressure_atm == null || c.p == null || away(c.p, e.pressure_atm, 1) === 0);
      return { e, s, s0, gm, inside };
    })
    .sort((a, b) => b.s - a.s);

  const nearO = L.filter((x) => x.s >= 0.6);
  const top = nearO.slice(0, 3);
  const n = nearO.length;
  const nf = L.filter((x) => x.s0 >= 0.6 && x.s < 0.6).length;
  const atG = L.filter((x) => x.gm).length;
  const conf = n
    ? Math.round((100 * top.reduce((a, x) => a + x.s, 0)) / top.length * Math.min(1, n / 3))
    : null;
  const reason = n
    ? `${n} experimento${n > 1 ? 's' : ''} cercano${n > 1 ? 's' : ''} · similitud media ${Math.round(
        (100 * top.reduce((a, x) => a + x.s, 0)) / top.length
      )} % (confianza = similitud × min(1, n/3); regla sin validar)`
    : nf
    ? `Hay experimentos en estas condiciones, pero ninguno usa ${c.fuel}`
    : atG
    ? `Hay ${atG} experimentos a ${c.g} g, pero ninguno cubre esas condiciones`
    : `Ningún experimento del catálogo a ${c.g} g`;

  return {
    covered: n > 0,
    near: nearO.map((x) => x.e),
    best: nearO[0],
    all: L,
    conf,
    label: conf == null ? 'Sin evidencia' : conf < 40 ? 'Baja' : conf < 70 ? 'Media' : 'Alta',
    reason,
  };
}

export function stateFrom(m, c) {
  const b = m.best;
  if (!b) return null;
  const e = b.e;
  let k = e.obs_state || null;
  if (e.obs_o2_limits && c.o != null) {
    k = c.o < e.obs_o2_limits[0] ? 'out' : c.o < e.obs_o2_limits[1] ? 'deb' : 'sust';
  }
  return k
    ? {
        k,
        kind: b.inside ? 'Observado' : 'Inferido por cercanía',
        name: e.name,
        src: (b.inside ? 'Observado en ' : 'Inferido por cercanía a ') + e.name,
      }
    : null;
}

export function parseP(s) {
  const m = String(s || '').toLowerCase().match(/(\d+(?:[.,]\d+)?)\s*(atm|kpa|bar|psi)?/);
  if (!m) return null;
  const v = +m[1].replace(',', '.');
  const u = m[2] || 'atm';
  return u === 'kpa' ? v / 101.325 : u === 'bar' ? v / 1.01325 : u === 'psi' ? v / 14.696 : v;
}

export function parse(t) {
  t = (t || '').toLowerCase();
  const v = {};
  [
    ['metano', 'metano'],
    ['propano', 'propano'],
    ['hidr[oó]geno', 'hidrógeno'],
    ['heptano', 'heptano'],
    ['metanol', 'metanol'],
    ['papel|algod[oó]n|tela', 'algodón'],
    ['pmma|acr[ií]lico', 'PMMA'],
    ['nomex', 'Nomex'],
    ['silicona', 'silicona'],
  ].some(([r, n]) => new RegExp(r).test(t) && (v.fuel = n));

  let m =
    t.match(/(\d+(?:[.,]\d+)?)\s*%\s*(?:de\s*)?(?:ox|o2|o₂)/) ||
    t.match(/(?:ox[ií]geno|o2|o₂)\D{0,15}(\d+(?:[.,]\d+)?)\s*%/);
  if (m) {
    v.o = +m[1].replace(',', '.');
  } else {
    v.oq = /(alt|mucho|elevad)[a-zéíóá ]{0,20}ox|ox[ií]geno (alto|elevado)/.test(t)
      ? 'alto'
      : /(poco|baj)[a-zéíóá ]{0,12}ox|ox[ií]geno bajo/.test(t)
      ? 'bajo'
      : null;
  }

  m = t.match(/(\d+(?:[.,]\d+)?)\s*(atm|kpa|bar|psi)/);
  if (m) {
    v.p = parseP(m[0]);
  } else {
    v.pq = /baja presi|presi[oó]n baja|poco aire/.test(t)
      ? 'baja'
      : /alta presi|presi[oó]n alta/.test(t)
      ? 'alta'
      : null;
  }

  v.g = /marte|marcian/.test(t)
    ? 0.38
    : /lunar|luna\b/.test(t)
    ? 0.16
    : /microgravedad|\b0 ?g\b|\biss\b|estaci[oó]n espacial|nave|[oó]rbita/.test(t)
    ? 0
    : /tierra|\b1 ?g\b/.test(t)
    ? 1
    : null;

  m = t.match(/ventilaci[oó]n (limitada|baja|alta|nula)|poca ventilaci[oó]n/);
  v.vent = m ? m[0] : null;
  return v;
}

export const OB = [
  [0, 10],
  [10, 20],
  [20, 30],
  [30, 40],
  [40, 101],
];
export const PB = [
  [2, 99],
  [1.2, 2],
  [0.8, 1.2],
  [0.5, 0.8],
  [0, 0.5],
];

export const ov = (r, b) => {
  r = rg(r);
  return r[0] < b[1] && (r[1] > b[0] || (r[0] === r[1] && r[0] >= b[0]));
};

export function gapCells(dataset = X) {
  return PB.map((pb) =>
    OB.map((ob) =>
      dataset.filter(
        (e) =>
          e.gravity_g === 0 &&
          e.o2 != null &&
          e.pressure_atm != null &&
          ov(e.o2, ob) &&
          ov(e.pressure_atm, pb)
      )
    )
  );
}

export function computeStats(dataset = X) {
  const N = dataset.length;
  const kn = dataset.filter((e) => e.o2 != null && e.pressure_atm != null).length;
  const cells = gapCells(dataset);
  const C = cells.flat();
  const cov = C.filter((c) => c.length).length;
  const by = (k) => dataset.reduce((m, e) => ((m[e[k]] = (m[e[k]] || 0) + 1), m), {});
  const ft = by('fuel_type');
  const g0 = dataset.filter((e) => e.gravity_g === 0).length;
  const g1 = dataset.filter((e) => e.gravity_g === 1).length;
  const glun = dataset.filter((e) => Math.abs(e.gravity_g - 0.16) < 0.05).length;

  return {
    N,
    kn,
    cells,
    C,
    cov,
    uncoveredCount: C.length - cov,
    totalCells: C.length,
    covPercent: Math.round((100 * cov) / C.length),
    ft,
    g0,
    g1,
    glun,
    cnt: [g0, g1, glun, 0, 0],
  };
}
