export const FLAME_STATES = {
  sust: { label: 'Sostenida', color: '#FF762E', defaultO2: 21 },
  inest: { label: 'Inestable', color: '#FFCA65', defaultO2: 19 },
  deb: { label: 'Debilitándose', color: '#4C9EFF', defaultO2: 15 },
  cold: { label: 'Llama Fría', color: '#A77AFF', defaultO2: 10 },
  out: { label: 'Apagada', color: '#A0A9B7', defaultO2: 4 },
  unk: { label: 'Datos insuficientes', color: '#A0A9B7', defaultO2: null },
};

export const FLAME_MESSAGES = {
  sust: 'Modo Sostenida: la llama se mantiene estable y brillante.',
  inest: 'Modo Inestable: la llama oscila cerca del límite de combustión.',
  deb: 'Modo Debilitándose: menos oxígeno reduce la intensidad y el tamaño de la llama.',
  cold: 'Modo Llama Fría: reacción muy débil, casi sin llama visible.',
  out: 'Modo Apagada: no hay combustión sostenida.',
};

export const FLAME_FILTERS = {
  sust: 'none',
  inest: 'hue-rotate(28deg) saturate(1.4) brightness(1.15)',
  deb: 'hue-rotate(195deg) saturate(1.3) brightness(.9)',
  cold: 'hue-rotate(245deg) saturate(1.2)',
  out: 'grayscale(1) brightness(.2)',
  unk: 'grayscale(1) brightness(.6)',
};

export const PAL = {
  sust: { c: [255, 205, 110], m: [255, 130, 25], e: [225, 50, 8], a: 1, H: 1, W: 1, rate: 1, flick: 0.12, sway: 1, emb: 1 },
  inest: { c: [255, 238, 150], m: [255, 205, 60], e: [255, 140, 20], a: 1, H: 0.92, W: 0.95, rate: 1, flick: 0.6, sway: 2.8, emb: 1.6 },
  deb: { c: [225, 240, 255], m: [76, 158, 255], e: [24, 70, 210], a: 0.9, H: 0.5, W: 0.7, rate: 0.6, flick: 0.28, sway: 1.3, emb: 0 },
  cold: { c: [240, 228, 255], m: [167, 122, 255], e: [90, 45, 180], a: 0.5, H: 0.55, W: 1.15, rate: 0.45, flick: 0.08, sway: 0.5, emb: 0 },
  out: { c: [150, 155, 165], m: [110, 115, 125], e: [70, 75, 85], a: 0.26, H: 0.22, W: 0.8, rate: 0.35, flick: 0.1, sway: 0.8, emb: 0 },
  unk: { c: [190, 195, 205], m: [150, 155, 165], e: [100, 105, 115], a: 0.5, H: 0.85, W: 1, rate: 0.7, flick: 0.05, sway: 0.6, emb: 0 },
};

const NUM = ['a', 'H', 'W', 'rate', 'flick', 'sway', 'emb'];
const mix = (a, b, t) => [
  (a[0] + (b[0] - a[0]) * t) | 0,
  (a[1] + (b[1] - a[1]) * t) | 0,
  (a[2] + (b[2] - a[2]) * t) | 0,
];
const lerp = (a, b, k) => a + (b - a) * k;

const IW = 833;
const IH = 411;
const FX = 433;
const FB = 292;

export class FlameRenderer {
  constructor(canvas) {
    this.c = canvas;
    this.p = [];
    this.k = 'sust';
    this.P = null;
    this.lt = 0;
    this.hand = null; // {x,y,vx,vy,active} desde HandControl
    this.hx = null;
    this.hy = null;
  }

  draw(t, k = 'sust', gv = 0) {
    const c = this.c;
    if (!c) return;

    if (c.clientWidth && (c.width !== c.clientWidth || c.height !== c.clientHeight)) {
      c.width = c.clientWidth;
      c.height = c.clientHeight;
    }
    const w = c.width;
    const h = c.height;
    if (!w || !h) return;

    const x = c.getContext('2d');
    if (!x) return;

    const dt = Math.min(64, this.lt ? Math.max(1, t - this.lt) : 16.7);
    const f = dt / 16.7;
    this.lt = t;

    const T = PAL[k] || PAL.sust;
    const rt = gv === 0 ? 0.45 : gv < 0.5 ? 0.2 : 0;

    if (!this.P) {
      this.P = { c: T.c.slice(), m: T.m.slice(), e: T.e.slice(), r: rt };
      NUM.forEach((n) => (this.P[n] = T[n]));
      this.p = [];
    }

    const P = this.P;
    const kk = 1 - Math.exp(-dt / 320);
    P.c = mix(P.c, T.c, kk);
    P.m = mix(P.m, T.m, kk);
    P.e = mix(P.e, T.e, kk);
    P.r = lerp(P.r, rt, kk);
    NUM.forEach((n) => (P[n] = lerp(P[n], T[n], kk)));

    const s = Math.max(w / IW, h / IH);
    const ox = (w - IW * s) / 2;
    const oy = (h - IH * s) / 2;
    // Seguimiento de mano: la llama se desplaza suave hacia la palma; la velocidad la agita
    const hd = this.hand && this.hand.active ? this.hand : null;
    const cx0 = ox + FX * s;
    const base0 = oy + (FB + 14) * s;
    this.hx = lerp(this.hx ?? cx0, hd && !hd.lockX ? hd.x * w : cx0, 0.2);
    this.hy = lerp(this.hy ?? base0, hd && !hd.lockY ? Math.min(h * 0.96, Math.max(h * 0.5, hd.y * h + 130 * s)) : base0, 0.2);
    const cx = this.hx;
    const base = this.hy;
    const sp = hd ? Math.min(1, Math.hypot(hd.vx, hd.vy) * 0.6) : 0;

    const fl =
      1 +
      P.flick *
        (Math.sin(t * 0.011) * 0.5 +
          Math.sin(t * 0.027 + 1.3) * 0.3 +
          (Math.random() - 0.5) * 0.4);
    const H = 255 * s * P.H * (1.12 - 0.3 * P.r) * (fl + sp * 0.3 * (Math.random() - 0.3));
    const W = 265 * s * P.W * (0.9 + 0.4 * P.r);

    let n = P.rate * f * 12;
    n = Math.floor(n) + (Math.random() < n % 1 ? 1 : 0);

    for (let i = 0; i < n; i++) {
      const a = Math.random() * 6.283;
      const r = Math.sqrt(Math.random());
      const d = 0.011 + Math.random() * 0.012;
      this.p.push({
        x: cx + Math.cos(a) * r * W * 0.3 * (0.6 + 0.4 * P.r),
        y:
          base -
          H * 0.1 * P.r -
          Math.random() * H * 0.14 +
          Math.sin(a) * r * W * 0.25 * P.r,
        vx: (Math.random() - 0.5) * 0.8 + Math.cos(a) * P.r * W * d * 0.45,
        vy:
          -(H * d * (1 - P.r * 0.3)) * (0.85 + Math.random() * 0.45) +
          Math.sin(a) * P.r * W * d * 0.45,
        l: 1,
        d,
        s: W * (0.07 + Math.random() * 0.09),
        ph: Math.random() * 6.283,
        e: 0,
      });
    }

    if (P.emb > 0.05 && Math.random() < 0.07 * P.emb * f) {
      const sz = 1.3 * s;
      this.p.push({
        x: cx + (Math.random() - 0.5) * W * 0.5,
        y: base - H * (0.3 + Math.random() * 0.4),
        vx: (Math.random() - 0.5) * (0.5 + P.r * 1.5),
        vy: -(0.5 + Math.random() * 1.6) * (1 - P.r * 0.7) * s,
        l: 1.2,
        d: 0.009,
        s: sz,
        ph: 0,
        e: 1,
      });
    }

    x.clearRect(0, 0, w, h);
    x.globalCompositeOperation = 'lighter';

    if (P.a * P.H > 0.06) {
      const gy = base - H * 0.45 * (1 - 0.5 * P.r);
      const g = x.createRadialGradient(cx, gy, 0, cx, gy, H * 1.3);
      g.addColorStop(0, `rgba(${P.m.join(',')},${0.11 * P.a})`);
      g.addColorStop(1, `rgba(${P.m.join(',')},0)`);
      x.fillStyle = g;
      x.fillRect(0, 0, w, h);
    }

    const out = [];
    for (const p of this.p) {
      p.x += (p.vx + P.sway * Math.sin(t * 0.005 + p.y * 0.03 + p.ph) * 0.9) * f;
      p.y += p.vy * f;
      p.vx *= Math.pow(0.985, f);
      if (!p.e) {
        p.x += (cx - p.x) * 0.03 * (1 - P.r * 0.6) * f;
        p.s *= Math.pow(0.989, f);
      }
      p.l -= p.d * f;
      if (p.l <= 0) continue;
      out.push(p);

      const l = Math.min(1, p.l);
      let col;
      let al;
      if (p.e) {
        col = P.c;
        al = Math.min(1, p.l) * P.a * 0.9;
      } else {
        col = l > 0.55 ? mix(P.c, P.m, (1 - l) / 0.45) : mix(P.m, P.e, (0.55 - l) / 0.55);
        al = P.a * Math.min(1, l * 1.5) * 0.068;
      }
      const g = x.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.s);
      g.addColorStop(0, `rgba(${col.join(',')},${al})`);
      g.addColorStop(0.3, `rgba(${col.join(',')},${al * 0.85})`);
      g.addColorStop(1, `rgba(${col.join(',')},0)`);
      x.fillStyle = g;
      x.fillRect(p.x - p.s, p.y - p.s, p.s * 2, p.s * 2);
    }
    this.p = out;
    x.globalCompositeOperation = 'source-over';
  }
}