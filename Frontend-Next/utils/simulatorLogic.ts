import { FlameState, FlameParticle, SimulatorConditions } from '@/types/simulator';

export const FLAME_STATES: Record<FlameState, { label: string; color: string; description: string }> = {
  sust: {
    label: 'Sostenida',
    color: '#FF762E',
    description: 'La llama se mantiene estable bajo estas condiciones.',
  },
  inest: {
    label: 'Inestable',
    color: '#FFCA65',
    description: 'Condiciones cercanas al límite: la llama oscila.',
  },
  deb: {
    label: 'Debilitándose',
    color: '#4C9EFF',
    description: 'Menor oxígeno reduce intensidad y tamaño de la llama.',
  },
  cold: {
    label: 'Llama fría',
    color: '#A77AFF',
    description: 'Con oxígeno bajo puede persistir reacción sin llama visible convencional.',
  },
  out: {
    label: 'Apagada',
    color: '#A0A9B7',
    description: 'Oxígeno por debajo de lo necesario para sostener la reacción.',
  },
  unk: {
    label: 'Datos insuficientes',
    color: '#A0A9B7',
    description: 'Falta la presión: no hay evidencia suficiente para esta combinación.',
  },
};

export const FLAME_FILTERS: Record<FlameState, string> = {
  sust: 'none',
  inest: 'hue-rotate(28deg) saturate(1.4) brightness(1.15)',
  deb: 'hue-rotate(195deg) saturate(1.3) brightness(.9)',
  cold: 'hue-rotate(245deg) saturate(1.2)',
  out: 'grayscale(1) brightness(.2)',
  unk: 'grayscale(1) brightness(.6)',
};

export const ANALYSIS_SIM_FILTERS: Record<FlameState, string> = {
  sust: 'hue-rotate(190deg) saturate(1.3)',
  inest: 'hue-rotate(215deg) saturate(1.4) brightness(1.1)',
  deb: 'none',
  cold: 'hue-rotate(60deg)',
  out: 'grayscale(1) brightness(.45)',
  unk: 'grayscale(1) brightness(.5)',
};

export function stateOf(c: SimulatorConditions): [FlameState, string] {
  if (c.pu) {
    return ['unk', 'Falta la presión: no hay evidencia suficiente para esta combinación.'];
  }
  if (c.o < 8) {
    return ['out', 'Oxígeno por debajo de lo necesario para sostener la reacción.'];
  }
  if (c.o < 13) {
    return ['cold', 'Con oxígeno bajo puede persistir reacción sin llama visible convencional.'];
  }
  if (c.o < 18) {
    return ['deb', 'Menor oxígeno reduce intensidad y tamaño de la llama.'];
  }
  if (c.o < 21 || c.v > 70) {
    return ['inest', 'Condiciones cercanas al límite: la llama oscila.'];
  }
  return ['sust', 'Oxígeno suficiente: la llama se mantiene.'];
}

export function drawFlameCanvas(
  canvas: HTMLCanvasElement,
  t: number,
  k: FlameState,
  gv: number,
  particles: FlameParticle[]
): FlameParticle[] {
  const x = canvas.getContext('2d');
  if (!x) return particles;

  const w = canvas.width;
  const h = canvas.height;
  x.clearRect(0, 0, w, h);

  const col = FLAME_STATES[k].color;
  const cx = w / 2;
  const base = h * 0.78;

  const scMap: Record<FlameState, number> = {
    sust: 1,
    inest: 0.9,
    deb: 0.5,
    cold: 0.65,
    out: 0,
    unk: 0.8,
  };
  const sc = scMap[k];

  const fl =
    k === 'inest'
      ? 1 + Math.sin(t * 0.02) * 0.2 + Math.random() * 0.15
      : 1 + Math.sin(t * 0.006) * 0.05;

  const hh = h * 0.34 * sc * fl * (gv >= 0.5 ? 1.2 : gv > 0 ? 1 : 0.62);
  const ww = h * 0.1 * sc * (gv === 0 ? 1.5 : 1);

  // Radial glow
  const g2 = x.createRadialGradient(cx, base - hh / 2, 5, cx, base - hh / 2, hh * 1.5);
  g2.addColorStop(0, col + (k === 'cold' ? '33' : '55'));
  g2.addColorStop(1, '#0000');
  x.fillStyle = g2;
  x.fillRect(0, 0, w, h);

  let updatedParticles = [...particles];

  if (k === 'unk') {
    x.save();
    x.beginPath();
    x.ellipse(cx, base - hh / 2, ww, hh / 2, 0, 0, Math.PI * 2);
    x.clip();
    x.fillStyle = '#a0a9b733';
    x.fillRect(0, 0, w, h);
    x.strokeStyle = '#a0a9b7';
    for (let i = -h; i < w; i += 9) {
      x.beginPath();
      x.moveTo(i, h);
      x.lineTo(i + h, 0);
      x.stroke();
    }
    x.restore();
  } else if (k === 'out') {
    x.fillStyle = '#a0a9b755';
    for (let i = 0; i < 12; i++) {
      x.beginPath();
      x.arc(cx + Math.sin(i * 5) * 40, base - 6 - (i % 3) * 4, 2 + (i % 3), 0, Math.PI * 2);
      x.fill();
    }
  } else {
    const gr = x.createLinearGradient(0, base, 0, base - hh);
    gr.addColorStop(0, k === 'cold' ? '#c9a8ff66' : '#fff');
    gr.addColorStop(0.35, col);
    gr.addColorStop(1, col + '00');
    x.fillStyle = gr;
    x.beginPath();

    const top = gv >= 0.5 ? hh : gv > 0 ? hh * 0.85 : hh * 0.9;
    if (gv === 0) {
      x.ellipse(cx, base - hh / 2, ww, hh / 2, 0, 0, Math.PI * 2);
    } else {
      x.moveTo(cx - ww, base);
      x.bezierCurveTo(
        cx - ww * 1.4,
        base - hh * 0.4,
        cx - ww * 0.4 + Math.sin(t * 0.01) * 8,
        base - hh * 0.7,
        cx + Math.sin(t * 0.008) * 10,
        base - top
      );
      x.bezierCurveTo(
        cx + ww * 0.4,
        base - hh * 0.7,
        cx + ww * 1.4,
        base - hh * 0.4,
        cx + ww,
        base
      );
    }
    x.closePath();
    x.globalAlpha = k === 'cold' ? 0.5 : 0.92;
    x.fill();
    x.globalAlpha = 1;

    // Sparks / particles
    if (Math.random() < 0.5 * sc) {
      updatedParticles.push({
        x: cx + (Math.random() - 0.5) * ww * 1.4,
        y: base - hh * 0.3,
        vx: (Math.random() - 0.5) * (gv === 0 ? 1.2 : 0.4),
        vy: -(gv === 0 ? (Math.random() - 0.5) * 1.2 : 0.6 + Math.random() * 1.4),
        l: 1,
      });
    }

    updatedParticles = updatedParticles.filter((q) => q.l > 0);
    updatedParticles.forEach((q) => {
      q.x += q.vx;
      q.y += q.vy;
      q.l -= 0.014;
      x.fillStyle = col;
      x.globalAlpha = Math.max(0, q.l) * 0.8;
      x.fillRect(q.x, q.y, 2, 2);
    });
    x.globalAlpha = 1;
  }

  return updatedParticles;
}
