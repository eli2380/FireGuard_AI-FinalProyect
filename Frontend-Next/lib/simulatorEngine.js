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
    this.spParticles = [];
    this.k = 'sust';
    this.P = null;
    this.lt = 0;
    this.hand = null; // {x,y,vx,vy,active} desde HandControl
    this.hx = null;
    this.hy = null;
  }

  /**
   * Renderizado de la Llama Azul Esférica / Domo de Microgravedad (NASA PSI-22 / ISS 0g)
   * Reproduce con fidelidad física las imágenes experimentales de NASA PSI-22 (ACME E-FIELD):
   * - Geometría de domo hemisférico / casquete esférico anclado a la base o centrado en la palma
   * - Limb-brightening: borde tangente hiperbrillante en azul cian eléctrico (#00f0ff)
   * - Interior semi-transparente que conserva la intensa tonalidad azul cobalto sin lavar el fondo
   * - Adaptación dinámica al tamaño de la combustión: al bajar O2 o presión, disminuye el radio y la capa azul
   * - Tobera de quemador metálico con resplandor reflejado de combustión
   */
  drawSpaceFlame(x, cx, base, s, t, P, w, h, k, f) {
    // 1. ADAPTACIÓN DINÁMICA AL TAMAÑO Y EXTINCIÓN DE LA LLAMA (NASA PSI-22)
    const targetScale = k === 'out'
      ? 0.0
      : Math.max(0.18, ((P.W || 1) * 0.55 + (P.H || 1) * 0.45));

    this.spScale = lerp(this.spScale ?? targetScale, targetScale, 0.14);
    if (this.spScale <= 0.015) return;

    // Radio del domo de llama que se adapta dinámicamente a la combustión
    const baseR = 86 * s * this.spScale;
    // Respiración laminar isotrópica molecular sutil (quiescente 0g)
    const breath = 1.0 + Math.sin(t * 0.0024) * 0.02 + Math.cos(t * 0.0038) * 0.012;
    const R = baseR * breath;
    const cy = base - R * 0.72; // Centro de curvatura del domo

    // Opacidad modulada: semi-transparente en el núcleo para ver la mano/fondo, pero conservando la viva tonalidad azul de NASA
    const alphaNorm = Math.max(0.15, Math.min(1.0, (P.a ?? 1.0) * Math.min(1.0, this.spScale * 1.15)));

    // Selección de paleta según estado químico
    const isCold = k === 'cold';
    const isDeb = k === 'deb';
    const cRimGlow = isCold ? '#a77aff' : isDeb ? '#38bdf8' : '#00f0ff';

    x.save();

    // 1. Halo atmosférico exterior difuso (quimioluminiscencia tenue emitida al espacio)
    x.globalCompositeOperation = 'lighter';
    const auraR = R * 1.68;
    const auraGrad = x.createRadialGradient(cx, cy, R * 0.35, cx, cy, auraR);
    if (isCold) {
      auraGrad.addColorStop(0.0, `rgba(167, 122, 255, ${0.24 * alphaNorm})`);
      auraGrad.addColorStop(0.5, `rgba(120, 70, 220, ${0.10 * alphaNorm})`);
      auraGrad.addColorStop(1.0, 'rgba(20, 5, 50, 0)');
    } else {
      auraGrad.addColorStop(0.0, `rgba(0, 195, 255, ${0.28 * alphaNorm})`);
      auraGrad.addColorStop(0.4, `rgba(0, 135, 255, ${0.15 * alphaNorm})`);
      auraGrad.addColorStop(0.75, `rgba(0, 75, 220, ${0.06 * alphaNorm})`);
      auraGrad.addColorStop(1.0, 'rgba(0, 10, 50, 0)');
    }
    x.fillStyle = auraGrad;
    x.beginPath();
    x.arc(cx, cy, auraR, 0, Math.PI * 2);
    x.fill();

    // 2. Manto esférico con Limb-Brightening (NASA PSI-22):
    // Translúcido en el interior para permitir visibilidad de la mano/fondo sin lavar el color azul real
    x.globalCompositeOperation = 'source-over';
    const shellGrad = x.createRadialGradient(cx, cy, 0, cx, cy, R);
    if (isCold) {
      shellGrad.addColorStop(0.00, `rgba(32, 14, 65, ${0.12 * alphaNorm})`);
      shellGrad.addColorStop(0.40, `rgba(65, 26, 120, ${0.26 * alphaNorm})`);
      shellGrad.addColorStop(0.70, `rgba(125, 65, 220, ${0.48 * alphaNorm})`);
      shellGrad.addColorStop(0.86, `rgba(185, 135, 255, ${0.80 * alphaNorm})`);
      shellGrad.addColorStop(0.96, `rgba(240, 220, 255, ${0.94 * alphaNorm})`);
      shellGrad.addColorStop(1.00, `rgba(145, 95, 245, ${0.22 * alphaNorm})`);
    } else {
      // Centro semi-transparente azul profundo NASA, borde exterior luminoso cian CH*/C2*
      shellGrad.addColorStop(0.00, `rgba(2, 28, 85, ${0.15 * alphaNorm})`);
      shellGrad.addColorStop(0.40, `rgba(4, 58, 155, ${0.30 * alphaNorm})`);
      shellGrad.addColorStop(0.68, `rgba(0, 120, 245, ${0.56 * alphaNorm})`);
      shellGrad.addColorStop(0.85, `rgba(0, 215, 255, ${0.84 * alphaNorm})`);
      shellGrad.addColorStop(0.96, `rgba(195, 252, 255, ${0.96 * alphaNorm})`);
      shellGrad.addColorStop(1.00, `rgba(0, 155, 255, ${0.25 * alphaNorm})`);
    }

    // Dibujo del domo / hemisferio superior con base suave
    x.fillStyle = shellGrad;
    x.beginPath();
    // Arco superior del domo
    x.arc(cx, cy, R, 0, Math.PI * 2);
    x.fill();

    // 3. Anillo de borde luminiscente tangente (Limb Brightening cian de alta intensidad)
    x.save();
    x.globalCompositeOperation = 'lighter';
    x.lineWidth = Math.max(2.8, 5.8 * s * this.spScale);
    x.strokeStyle = isCold
      ? `rgba(220, 185, 255, ${0.92 * alphaNorm})`
      : `rgba(0, 245, 255, ${0.95 * alphaNorm})`;
    x.shadowColor = cRimGlow;
    x.shadowBlur = 20 * s * this.spScale;
    x.beginPath();
    x.arc(cx, cy, R * 0.94, 0, Math.PI * 2);
    x.stroke();
    x.restore();

    // 4. Anillo de anclaje de reacción química en la base
    const baseRw = R * 0.48;
    const baseRh = R * 0.14;
    const ringGrad = x.createRadialGradient(cx, base, 0, cx, base, baseRw);
    ringGrad.addColorStop(0.0, isCold ? `rgba(240, 225, 255, ${0.92 * alphaNorm})` : `rgba(220, 255, 255, ${0.96 * alphaNorm})`);
    ringGrad.addColorStop(0.45, isCold ? `rgba(185, 125, 255, ${0.78 * alphaNorm})` : `rgba(0, 240, 255, ${0.84 * alphaNorm})`);
    ringGrad.addColorStop(1.0, isCold ? 'rgba(110, 50, 200, 0)' : 'rgba(0, 130, 255, 0)');
    x.fillStyle = ringGrad;
    x.beginPath();
    x.ellipse(cx, base, baseRw, baseRh, 0, 0, Math.PI * 2);
    x.fill();

    // 5. Quemador / Inyector en la base metálica (idéntico a la foto NASA PSI-22)
    if (!this.hand || !this.hand.active) {
      const bw = 32 * s;
      const bh = 18 * s;
      x.fillStyle = '#0b1322';
      x.strokeStyle = '#1d3354';
      x.lineWidth = 1.8;
      x.beginPath();
      x.rect(cx - bw / 2, base + 1, bw, bh);
      x.fill();
      x.stroke();

      // Bisel y luz de reacción reflejada sobre la tobera del quemador
      const nozGrad = x.createRadialGradient(cx, base + 2, 0, cx, base + 4, bw * 0.75);
      nozGrad.addColorStop(0.0, 'rgba(0, 240, 255, 0.72)');
      nozGrad.addColorStop(0.7, 'rgba(0, 160, 255, 0.25)');
      nozGrad.addColorStop(1.0, 'rgba(0, 220, 255, 0)');
      x.fillStyle = nozGrad;
      x.fillRect(cx - bw / 2 + 1, base + 1, bw - 2, 6);
    }

    // 6. Micro-gotas de gas radical difusivo (CH* y C2*)
    if (!this.spParticles) this.spParticles = [];
    if (Math.random() < 0.65 * f) {
      const angle = Math.random() * Math.PI * 2;
      const dist = R * (0.8 + Math.random() * 0.22);
      const spd = 0.32 + Math.random() * 0.52;
      this.spParticles.push({
        x: cx + Math.cos(angle) * dist,
        y: cy + Math.sin(angle) * dist,
        vx: Math.cos(angle) * spd,
        vy: Math.sin(angle) * spd,
        life: 1.0,
        decay: 0.012 + Math.random() * 0.016,
        size: (5 + Math.random() * 9) * s,
      });
    }

    const alive = [];
    for (const p of this.spParticles) {
      p.x += p.vx * f;
      p.y += p.vy * f;
      p.life -= p.decay * f;
      if (p.life <= 0) continue;
      alive.push(p);

      const alpha = Math.sin(p.life * Math.PI) * 0.34 * alphaNorm;
      const pGrad = x.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.size);
      if (isCold) {
        pGrad.addColorStop(0, `rgba(180, 130, 255, ${alpha})`);
        pGrad.addColorStop(0.5, `rgba(120, 60, 220, ${alpha * 0.6})`);
        pGrad.addColorStop(1, 'rgba(40, 10, 100, 0)');
      } else {
        pGrad.addColorStop(0, `rgba(0, 240, 255, ${alpha})`);
        pGrad.addColorStop(0.5, `rgba(0, 140, 255, ${alpha * 0.6})`);
        pGrad.addColorStop(1, 'rgba(0, 50, 180, 0)');
      }
      x.fillStyle = pGrad;
      x.beginPath();
      x.arc(p.x, p.y, p.size, 0, Math.PI * 2);
      x.fill();
    }
    this.spParticles = alive;

    x.restore();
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

    // Microgravedad pura (0g Espacio): NASA PSI-22 Llama azul esférica con limb-brightening
    if (gv === 0) {
      x.clearRect(0, 0, w, h);
      if (k === 'out') {
        return;
      }
      const s = Math.max(w / IW, h / IH);
      const ox = (w - IW * s) / 2;
      const oy = (h - IH * s) / 2;
      const hd = this.hand && this.hand.active ? this.hand : null;
      const cx0 = ox + FX * s;
      const base0 = oy + (FB + 14) * s;
      this.hx = lerp(this.hx ?? cx0, hd && !hd.lockX ? hd.x * w : cx0, 0.22);
      this.hy = lerp(
        this.hy ?? base0,
        hd && !hd.lockY
          ? Math.min(h * 0.96, Math.max(h * 0.35, hd.y * h + 25 * s))
          : base0,
        0.22
      );
      const cx = this.hx;
      const base = this.hy;
      const T = PAL[k] || PAL.sust;
      if (!this.P) {
        this.P = { c: T.c.slice(), m: T.m.slice(), e: T.e.slice(), r: 0.45 };
        NUM.forEach((n) => (this.P[n] = T[n]));
      } else {
        const kk = 1 - Math.exp(-dt / 320);
        NUM.forEach((n) => (this.P[n] = lerp(this.P[n] ?? T[n], T[n], kk)));
      }
      this.drawSpaceFlame(x, cx, base, s, t, this.P, w, h, k, f);
      return;
    }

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