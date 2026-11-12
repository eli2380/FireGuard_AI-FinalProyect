'use client';

import React, { useState, useMemo } from 'react';

export const ExpertView: React.FC = () => {
  const [btnText, setBtnText] = useState<string>('EXPORTAR INFORME');
  const [activeTab, setActiveTab] = useState<'a' | 'b' | 'c'>('a');

  // Compute validation plot SVG paths
  const validationPlot = useMemo(() => {
    let sd = 7;
    const rnd = () => {
      sd = (sd * 9301 + 49297) % 233280;
      return sd / 233280;
    };

    let P = '';
    let Q = '';
    let U = '';
    const points: [number, number][] = [];

    for (let t = 0; t <= 40; t += 1) {
      const y = 1000 * (1 - Math.exp(-t / 12)) * (1 - 0.15 * Math.sin(t / 6) * 0.3);
      const X = 40 + t * 10;
      P += (t ? 'L' : 'M') + X + ' ' + (200 - y * 0.17);
      Q += (t ? 'L' : 'M') + X + ' ' + (200 - (y + 30) * 0.17);
      U = `L${X} ${200 - (y - 45) * 0.17}` + U;
      points.push([X, 200 - (y + (rnd() - 0.5) * 60) * 0.17]);
    }

    const bandPath = `${Q}${U}Z`;
    return { P, bandPath, points };
  }, []);

  // Compute mini heatmap
  const miniHeatmap = useMemo(() => {
    const R = 5;
    const C = 16;
    const rects: { x: number; y: number; fill: string }[] = [];
    for (let i = 0; i < R; i++) {
      for (let j = 0; j < C; j++) {
        const v = Math.abs(Math.sin(i * 3.1 + j * 1.7)) * (j % 4 === 0 ? 1 : 0.35);
        rects.push({
          x: j * 26,
          y: i * 20,
          fill: `rgba(255,90,60,${v.toFixed(2)})`,
        });
      }
    }
    return rects;
  }, []);

  return (
    <main className="view on z" id="exp">
      <div className="vh">
        <h2>Modo experto</h2>
        <button
          type="button"
          className="btn"
          onClick={() => setBtnText('REQUIERE BACKEND')}
        >
          {btnText}
        </button>
      </div>

      <div className="g4">
        <div className="card">
          <div className="tb" data-g="b">
            <button
              type="button"
              className={activeTab === 'a' ? 'on' : ''}
              onClick={() => setActiveTab('a')}
            >
              Resumen
            </button>
            <button
              type="button"
              className={activeTab === 'b' ? 'on' : ''}
              onClick={() => setActiveTab('b')}
            >
              Técnico
            </button>
            <button
              type="button"
              className={activeTab === 'c' ? 'on' : ''}
              onClick={() => setActiveTab('c')}
            >
              Fuentes
            </button>
          </div>

          <h3>Validation plot · medido vs modelo</h3>

          <div id="vp">
            <svg viewBox="0 0 460 220" width="100%">
              <path d={validationPlot.bandPath} fill="#ff5b5b33" />
              <path d={validationPlot.P} fill="none" stroke="#ff6b6b" strokeWidth="2" />
              {validationPlot.points.map(([cx, cy], i) => (
                <circle key={i} cx={cx} cy={cy} r="2.4" fill="#fff" />
              ))}
              <path d="M40 10V200H450" stroke="#ffffff30" fill="none" />
              <text x="250" y="216" fill="#8FA0B8" fontSize="11" textAnchor="middle">
                Tiempo (s)
              </text>
            </svg>
          </div>

          <p className="mut mono">● Medido — Predicción ░ Incertidumbre</p>

          <div id="eh" style={{ marginTop: '16px' }}>
            <svg viewBox="0 0 416 100" width="100%">
              {miniHeatmap.map((r, i) => (
                <rect key={i} x={r.x} y={r.y} width="25" height="19" fill={r.fill} />
              ))}
            </svg>
          </div>
        </div>

        <div className="card">
          <h3>Variables del modelo</h3>
          <div className="rw">
            <small>Combustible</small>
            <span>Metano</span>
          </div>
          <div className="rw">
            <small>Gravedad</small>
            <span>0.16 g</span>
          </div>
          <div className="rw">
            <small>Presión</small>
            <span>desconocida</span>
          </div>
          <div className="rw">
            <small>Oxígeno</small>
            <span>78 %</span>
          </div>
          <div className="rw">
            <small>Ventilación</small>
            <span>limitada</span>
          </div>
          <div className="rw">
            <small>Incertidumbre</small>
            <span>± banda</span>
          </div>
          <div className="rw">
            <small>Modelo</small>
            <span>similitud kNN (ej.)</span>
          </div>
        </div>
      </div>
    </main>
  );
};
