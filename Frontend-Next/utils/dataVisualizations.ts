export function generateSparkline(
  id: string,
  col: string,
  n: number,
  rise: number,
  amp: number,
  seed = 11
): { pathD: string; areaD: string; gradientId: string; col: string } {
  let sd = seed;
  const rnd = () => {
    sd = (sd * 9301 + 49297) % 233280;
    return sd / 233280;
  };

  const p: [number, number][] = [];
  for (let i = 0; i < n; i++) {
    const t = i / (n - 1);
    const y = 34 - (rise * t + amp * Math.sin(t * 9 + rnd() * 2) + rnd() * 3) - 2;
    p.push([t * 240, Math.max(3, Math.min(42, y))]);
  }

  const d = p.map((q, i) => (i ? 'L' : 'M') + q[0].toFixed(1) + ' ' + q[1].toFixed(1)).join('');
  const areaD = `${d}L240 44L0 44Z`;
  return { pathD: d, areaD, gradientId: `g${id}`, col };
}

export function generateSparklineBars(seed = 17): { x: string; y: string; w: string; h: string; fill: string }[] {
  let sd = seed;
  const rnd = () => {
    sd = (sd * 9301 + 49297) % 233280;
    return sd / 233280;
  };

  const bars: { x: string; y: string; w: string; h: string; fill: string }[] = [];
  for (let i = 0; i < 46; i++) {
    const h = 3 + Math.pow(i / 45, 2.2) * 34 * (0.5 + rnd() * 0.7);
    bars.push({
      x: (i * 5.2).toFixed(1),
      y: (44 - h).toFixed(1),
      w: '3.4',
      h: h.toFixed(1),
      fill: i < 26 ? '#ff7a2e' : '#3b5fb0',
    });
  }
  return bars;
}

export interface Scatter3DPoint {
  cx: string;
  cy: string;
  r: string;
  fill: string;
}

export interface Scatter3DLine {
  x1: number;
  y1: number;
  x2: number;
  y2: number;
}

export function generate3DScatter(seed = 19): {
  lines: Scatter3DLine[];
  points: Scatter3DPoint[];
} {
  let sd = seed;
  const rnd = () => {
    sd = (sd * 9301 + 49297) % 233280;
    return sd / 233280;
  };

  const rot = -0.62;
  const tl = 0.5;

  const P = (x: number, y: number, z: number): [number, number] => {
    const X = x - 0.5;
    const Y = y - 0.5;
    const Z = z - 0.5;
    const c = Math.cos(rot);
    const s = Math.sin(rot);
    const x1 = X * c - Z * s;
    const z1 = X * s + Z * c;
    const y1 = Y * Math.cos(tl) - z1 * Math.sin(tl);
    return [250 + x1 * 250, 150 - y1 * 260];
  };

  const cor: [number, number, number][] = [
    [0, 0, 0],
    [1, 0, 0],
    [1, 0, 1],
    [0, 0, 1],
    [0, 1, 0],
    [1, 1, 0],
    [1, 1, 1],
    [0, 1, 1],
  ];

  const E2: [number, number][] = [
    [0, 1],
    [1, 2],
    [2, 3],
    [3, 0],
    [4, 5],
    [5, 6],
    [6, 7],
    [7, 4],
    [0, 4],
    [1, 5],
    [2, 6],
    [3, 7],
  ];

  const lines: Scatter3DLine[] = E2.map(([a, b]) => {
    const A = P(...cor[a]);
    const B = P(...cor[b]);
    return { x1: A[0], y1: A[1], x2: B[0], y2: B[1] };
  });

  const rawPoints: [number, Scatter3DPoint][] = [];
  for (let i = 0; i < 560; i++) {
    const x = Math.pow(rnd(), 1.1);
    const z = rnd();
    const y = Math.max(
      0.02,
      Math.min(0.98, 0.28 + 0.55 * (1 - x * 0.75) * (0.55 + z * 0.45) + (rnd() - 0.5) * 0.28)
    );
    const sv = 0.5 * x + 0.5 * (1 - y) + (rnd() - 0.5) * 0.2;
    const col =
      sv < 0.28
        ? '#ff8a2e'
        : sv < 0.46
        ? '#a77aff'
        : sv < 0.7
        ? '#3b7bff'
        : '#22c7d6';
    const p = P(x, y, z);
    rawPoints.push([
      p[1],
      {
        cx: p[0].toFixed(1),
        cy: p[1].toFixed(1),
        r: (1.7 + rnd() * 1.5).toFixed(1),
        fill: col,
      },
    ]);
  }

  rawPoints.sort((a, b) => a[0] - b[0]);
  const points = rawPoints.map((item) => item[1]);

  return { lines, points };
}

export function generateCorrelationHeatmap(): {
  rowLabels: string[];
  colLabels: string[];
  cells: { x: number; y: number; color: string; val: number }[];
} {
  const M = [
    [1, 0.5, 0.1, 0.15, 0.1, 0.1],
    [0.5, 1, 0.3, 0.12, 0.35, 0.3],
    [0.2, 0.4, 1, 0.5, 0.2, 0.1],
    [0.45, 0.3, 0.5, 1, 0.55, 0.2],
    [0.45, 0.3, 0.6, 0.95, 1, 0.5],
    [0.1, 0.1, 0.9, 0.95, 0.5, 0.9],
  ];

  const rowLabels = ['Temperatura', 'Presión', 'Oxígeno', 'Gravedad', 'Combustible', 'Ventilación'];
  const colLabels = ['Temp.', 'Pres.', 'Oxi.', 'Grav.', 'Comb.', 'Vent.'];

  const cc = (v: number): string => {
    const k = [
      [27, 31, 76],
      [110, 60, 130],
      [200, 90, 60],
      [255, 154, 58],
    ];
    const f = Math.min(0.999, v) * 3;
    const i = Math.floor(f);
    const u = f - i;
    return (
      'rgb(' +
      k[i].map((a, j) => Math.round(a + (k[i + 1][j] - a) * u)).join(',') +
      ')'
    );
  };

  const cells: { x: number; y: number; color: string; val: number }[] = [];
  M.forEach((row, rIdx) => {
    row.forEach((v, cIdx) => {
      cells.push({
        x: 110 + cIdx * 40,
        y: rIdx * 30 + 2,
        color: cc(v),
        val: v,
      });
    });
  });

  return { rowLabels, colLabels, cells };
}
