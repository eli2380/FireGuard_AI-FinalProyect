'use client';

import React, { useMemo } from 'react';
import { ViewId } from '@/types/navigation';
import {
  generateSparkline,
  generateSparklineBars,
  generate3DScatter,
  generateCorrelationHeatmap,
} from '@/utils/dataVisualizations';

interface DataIntelligenceViewProps {
  onNavigate: (view: ViewId) => void;
  onToast: (msg: string) => void;
}

export const DataIntelligenceView: React.FC<DataIntelligenceViewProps> = ({
  onNavigate,
  onToast,
}) => {
  const sparkline1 = useMemo(() => generateSparkline('s1', '#ff7a2e', 60, 14, 1.2, 11), []);
  const sparkline2 = useMemo(() => generateSparkline('s2', '#22c7d6', 60, 16, 1.4, 23), []);
  const sparkline4 = useMemo(() => generateSparkline('s4', '#22c7d6', 60, 12, 1, 47), []);
  const sparkline3Bars = useMemo(() => generateSparklineBars(31), []);

  const scatter3D = useMemo(() => generate3DScatter(59), []);
  const heatmap = useMemo(() => generateCorrelationHeatmap(), []);

  return (
    <main className="view on z" id="data">
      <div className="dx">
        <div className="dbn"></div>

        <div className="dh">
          <svg viewBox="0 0 24 24">
            <path d="M4 20V12M9 20V5M14 20V9M19 20V14" />
          </svg>
          <div>
            <h2>Inteligencia de Datos</h2>
            <p>Descubre patrones. Obtén información clave. Avanza en la ciencia de la combustión.</p>
          </div>
          <div className="dtb" id="dtb">
            <button type="button" className="on">
              <svg viewBox="0 0 24 24">
                <path d="M4 20V12M9 20V5M14 20V9M19 20V14" />
              </svg>
              Resumen
            </button>
            <button type="button" onClick={() => onNavigate('cmpv')}>
              <svg viewBox="0 0 24 24">
                <circle cx="11" cy="11" r="7" />
                <path d="M20 20l-4-4" />
              </svg>
              Exploración
            </button>
            <button type="button" onClick={() => onNavigate('rep')}>
              <svg viewBox="0 0 24 24">
                <path d="M6 3h9l4 4v14H6zM14 3v5h5" />
              </svg>
              Reportes
            </button>
          </div>
        </div>

        {/* 4 KPI cards */}
        <div className="dk">
          <div className="dc kp">
            <div className="ki" style={{ color: '#ff7a2e', borderColor: '#ff7a2e66' }}>
              <svg viewBox="0 0 24 24">
                <path d="M9 3h6M10 3v7l-5 9a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2l-5-9V3" />
              </svg>
            </div>
            <div className="kt">
              <small>Experimentos Analizados</small>
              <b>
                1,248 <em>↑ +12%</em>
              </b>
            </div>
            <svg className="sp" id="s1" viewBox="0 0 240 44" preserveAspectRatio="none">
              <defs>
                <linearGradient id={sparkline1.gradientId} x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0" stopColor={sparkline1.col} stopOpacity=".35" />
                  <stop offset="1" stopColor={sparkline1.col} stopOpacity="0" />
                </linearGradient>
              </defs>
              <path d={sparkline1.areaD} fill={`url(#${sparkline1.gradientId})`} />
              <path
                d={sparkline1.pathD}
                fill="none"
                stroke={sparkline1.col}
                strokeWidth="1.6"
                vectorEffect="non-scaling-stroke"
              />
            </svg>
          </div>

          <div className="dc kp">
            <div className="ki" style={{ color: '#4c9eff', borderColor: '#4c9eff66' }}>
              <svg viewBox="0 0 24 24">
                <ellipse cx="12" cy="6" rx="7" ry="3" />
                <path d="M5 6v6c0 1.700 3 3 7 3s7-1.300 7-3V6M5 12v6c0 1.700 3 3 7 3s7-1.300 7-3v-6" />
              </svg>
            </div>
            <div className="kt">
              <small>Conjunto de Datos Total</small>
              <b>
                12.6 <span style={{ fontSize: '18px', fontWeight: 400 }}>GB</span> <em>↑ +8%</em>
              </b>
            </div>
            <svg className="sp" id="s2" viewBox="0 0 240 44" preserveAspectRatio="none">
              <defs>
                <linearGradient id={sparkline2.gradientId} x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0" stopColor={sparkline2.col} stopOpacity=".35" />
                  <stop offset="1" stopColor={sparkline2.col} stopOpacity="0" />
                </linearGradient>
              </defs>
              <path d={sparkline2.areaD} fill={`url(#${sparkline2.gradientId})`} />
              <path
                d={sparkline2.pathD}
                fill="none"
                stroke={sparkline2.col}
                strokeWidth="1.6"
                vectorEffect="non-scaling-stroke"
              />
            </svg>
          </div>

          <div className="dc kp">
            <div className="ki" style={{ color: '#ff7a2e', borderColor: '#ff7a2e66' }}>
              <svg viewBox="0 0 24 24">
                <path d="M12 3c1 4 5 6 5 11a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3-1-6 1-10z" />
              </svg>
            </div>
            <div className="kt">
              <small>Variables Relevantes</small>
              <b>
                18 <em style={{ color: '#9fb4d8' }}>ⓘ</em>
              </b>
            </div>
            <svg className="sp" id="s3" viewBox="0 0 240 44" preserveAspectRatio="none">
              {sparkline3Bars.map((b, i) => (
                <rect
                  key={i}
                  x={b.x}
                  y={b.y}
                  width={b.w}
                  height={b.h}
                  fill={b.fill}
                  opacity=".85"
                />
              ))}
            </svg>
          </div>

          <div className="dc kp">
            <div className="ki" style={{ color: '#25c28a', borderColor: '#25c28a66' }}>
              <svg viewBox="0 0 24 24">
                <path d="M12 2l8 3v6c0 5-3.500 9-8 11-4.500-2-8-6-8-11V5z" />
                <path d="M8 12l3 3 5-6" />
              </svg>
            </div>
            <div className="kt">
              <small>Precisión del Modelo</small>
              <b>
                96.3% <em>↑ +0.7%</em>
              </b>
            </div>
            <svg className="sp" id="s4" viewBox="0 0 240 44" preserveAspectRatio="none">
              <defs>
                <linearGradient id={sparkline4.gradientId} x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0" stopColor={sparkline4.col} stopOpacity=".35" />
                  <stop offset="1" stopColor={sparkline4.col} stopOpacity="0" />
                </linearGradient>
              </defs>
              <path d={sparkline4.areaD} fill={`url(#${sparkline4.gradientId})`} />
              <path
                d={sparkline4.pathD}
                fill="none"
                stroke={sparkline4.col}
                strokeWidth="1.6"
                vectorEffect="non-scaling-stroke"
              />
            </svg>
          </div>
        </div>

        {/* 2 large cards */}
        <div className="dg2">
          <div className="dc">
            <div className="dhd">
              <h3>
                <svg viewBox="0 0 24 24">
                  <path d="M12 3l8 4.500v9L12 21l-8-4.500v-9zM12 12l8-4.500M12 12L4 7.500M12 12v9" />
                </svg>
                Distribución de Experimentos
              </h3>
              <select
                className="dsel"
                onChange={() => onToast('Vista disponible con el backend')}
              >
                <option>Por Combustible</option>
                <option>Por Gravedad</option>
              </select>
            </div>

            <div className="sc3">
              <svg id="d3" viewBox="0 0 470 320">
                {scatter3D.lines.map((l, idx) => (
                  <line
                    key={idx}
                    x1={l.x1}
                    y1={l.y1}
                    x2={l.x2}
                    y2={l.y2}
                    stroke="#7f96c0"
                    strokeOpacity=".45"
                  />
                ))}
                {scatter3D.points.map((p, idx) => (
                  <circle
                    key={idx}
                    cx={p.cx}
                    cy={p.cy}
                    r={p.r}
                    fill={p.fill}
                    opacity=".9"
                  />
                ))}
                <text x="242" y="154" fill="#cfd8e6" fontSize="12" textAnchor="end">
                  500
                </text>
                <text x="242" y="115" fill="#cfd8e6" fontSize="12" textAnchor="end">
                  1,000
                </text>
                <text x="242" y="76" fill="#cfd8e6" fontSize="12" textAnchor="end">
                  1,500
                </text>
                <text x="242" y="37" fill="#cfd8e6" fontSize="12" textAnchor="end">
                  2,000
                </text>
                <text transform="translate(18 150) rotate(-90)" fill="#cfd8e6" fontSize="12" textAnchor="middle">
                  Temperatura (K)
                </text>
                <text
                  x="130"
                  y="306"
                  fill="#cfd8e6"
                  fontSize="12"
                  textAnchor="middle"
                  transform="rotate(6 130 306)"
                >
                  Presión (atm)
                </text>
                <text
                  x="350"
                  y="306"
                  fill="#cfd8e6"
                  fontSize="12"
                  textAnchor="middle"
                  transform="rotate(-8 350 306)"
                >
                  Oxígeno (%)
                </text>
              </svg>

              <div className="lg">
                <div>
                  <i style={{ background: '#ff8a2e' }}></i>
                  <span>
                    Metano
                    <br />
                    (34.2%)
                  </span>
                </div>
                <div>
                  <i style={{ background: '#3b7bff' }}></i>
                  <span>
                    Propano
                    <br />
                    (32.7%)
                  </span>
                </div>
                <div>
                  <i style={{ background: '#a77aff' }}></i>
                  <span>
                    Hidrógeno
                    <br />
                    (21.5%)
                  </span>
                </div>
                <div>
                  <i style={{ background: '#22c7d6' }}></i>
                  <span>
                    Otros
                    <br />
                    (11.6%)
                  </span>
                </div>
              </div>
            </div>
          </div>

          <div className="dc">
            <div className="dhd">
              <h3>
                <svg viewBox="0 0 24 24">
                  <path d="M3 17l6-6 4 4 8-9M15 6h6v6" />
                </svg>
                Tendencias de Combustión
              </h3>
              <select
                className="dsel"
                onChange={() => onToast('Vista disponible con el backend')}
              >
                <option>Últimos 6 meses</option>
              </select>
            </div>

            <div className="tr">
              <svg id="dt" viewBox="0 0 700 250">
                <line x1="70" x2="650" y1="215" y2="215" stroke="#ffffff14" />
                <text x="48" y="219" fill="#cfd8e6" fontSize="12" textAnchor="end">
                  0.0
                </text>
                <line x1="70" x2="650" y1="176.0" y2="176.0" stroke="#ffffff14" />
                <text x="48" y="180.0" fill="#cfd8e6" fontSize="12" textAnchor="end">
                  0.2
                </text>
                <line x1="70" x2="650" y1="137.0" y2="137.0" stroke="#ffffff14" />
                <text x="48" y="141.0" fill="#cfd8e6" fontSize="12" textAnchor="end">
                  0.4
                </text>
                <line x1="70" x2="650" y1="98.0" y2="98.0" stroke="#ffffff14" />
                <text x="48" y="102.0" fill="#cfd8e6" fontSize="12" textAnchor="end">
                  0.6
                </text>
                <line x1="70" x2="650" y1="59.0" y2="59.0" stroke="#ffffff14" />
                <text x="48" y="63.0" fill="#cfd8e6" fontSize="12" textAnchor="end">
                  0.8
                </text>
                <line x1="70" x2="650" y1="20.0" y2="20.0" stroke="#ffffff14" />
                <text x="48" y="24.0" fill="#cfd8e6" fontSize="12" textAnchor="end">
                  1.0
                </text>
                <line x1="70" x2="70" y1="20" y2="215" stroke="#ffffff0d" />
                <text x="70" y="238" fill="#cfd8e6" fontSize="12" textAnchor="middle">
                  Abr
                </text>
                <line x1="188" x2="188" y1="20" y2="215" stroke="#ffffff0d" />
                <text x="188" y="238" fill="#cfd8e6" fontSize="12" textAnchor="middle">
                  May
                </text>
                <line x1="306" x2="306" y1="20" y2="215" stroke="#ffffff0d" />
                <text x="306" y="238" fill="#cfd8e6" fontSize="12" textAnchor="middle">
                  Jun
                </text>
                <line x1="424" x2="424" y1="20" y2="215" stroke="#ffffff0d" />
                <text x="424" y="238" fill="#cfd8e6" fontSize="12" textAnchor="middle">
                  Jul
                </text>
                <line x1="542" x2="542" y1="20" y2="215" stroke="#ffffff0d" />
                <text x="542" y="238" fill="#cfd8e6" fontSize="12" textAnchor="middle">
                  Ago
                </text>
                <line x1="660" x2="660" y1="20" y2="215" stroke="#ffffff0d" />
                <text x="660" y="238" fill="#cfd8e6" fontSize="12" textAnchor="middle">
                  Sep
                </text>
                <line x1="424" x2="424" y1="20" y2="215" stroke="#ffffff66" strokeDasharray="3 4" />
                <path
                  d="M70 131.15C129.0 131.15 129.0 84.35 188 84.35C247.0 84.35 247.0 45.35 306 45.35C365.0 45.35 365.0 6.35 424 6.35C483.0 6.35 483.0 29.75 542 29.75C601.0 29.75 601.0 72.65 660 72.65L660 99.95C601.0 99.95 601.0 57.05 542 57.05C483.0 57.05 483.0 33.65 424 33.65C365.0 33.65 365.0 72.65 306 72.65C247.0 72.65 247.0 111.65 188 111.65C129.0 111.65 129.0 158.45 70 158.45Z"
                  fill="#ff8a2e"
                  opacity=".16"
                />
                <path
                  d="M70 144.8C129.0 144.8 129.0 98.0 188 98.0C247.0 98.0 247.0 59.0 306 59.0C365.0 59.0 365.0 20.0 424 20.0C483.0 20.0 483.0 43.4 542 43.4C601.0 43.4 601.0 86.3 660 86.3"
                  fill="none"
                  stroke="#ff8a2e"
                  strokeWidth="2"
                />
                <circle cx="70" cy="144.8" r="3" fill="#ff8a2e" />
                <circle cx="188" cy="98.0" r="3" fill="#ff8a2e" />
                <circle cx="306" cy="59.0" r="3" fill="#ff8a2e" />
                <circle cx="424" cy="20.0" r="3" fill="#ff8a2e" />
                <circle cx="542" cy="43.4" r="3" fill="#ff8a2e" />
                <circle cx="660" cy="86.3" r="3" fill="#ff8a2e" />
                <path
                  d="M70 162.35C129.0 162.35 129.0 117.5 188 117.5C247.0 117.5 247.0 70.7 306 70.7C365.0 70.7 365.0 29.75 424 29.75C483.0 29.75 483.0 57.05 542 57.05C601.0 57.05 601.0 84.35 660 84.35L660 111.65C601.0 111.65 601.0 84.35 542 84.35C483.0 84.35 483.0 57.05 424 57.05C365.0 57.05 365.0 98.0 306 98.0C247.0 98.0 247.0 144.8 188 144.8C129.0 144.8 129.0 189.65 70 189.65Z"
                  fill="#3b9bff"
                  opacity=".16"
                />
                <path
                  d="M70 176.0C129.0 176.0 129.0 131.15 188 131.15C247.0 131.15 247.0 84.35 306 84.35C365.0 84.35 365.0 43.4 424 43.4C483.0 43.4 483.0 70.7 542 70.7C601.0 70.7 601.0 98.0 660 98.0"
                  fill="none"
                  stroke="#3b9bff"
                  strokeWidth="2"
                />
                <circle cx="70" cy="176.0" r="3" fill="#3b9bff" />
                <circle cx="188" cy="131.15" r="3" fill="#3b9bff" />
                <circle cx="306" cy="84.35" r="3" fill="#3b9bff" />
                <circle cx="424" cy="43.4" r="3" fill="#3b9bff" />
                <circle cx="542" cy="70.7" r="3" fill="#3b9bff" />
                <circle cx="660" cy="98.0" r="3" fill="#3b9bff" />
                <path
                  d="M70 181.85C129.0 181.85 129.0 181.85 188 181.85C247.0 181.85 247.0 138.95 306 138.95C365.0 138.95 365.0 78.5 424 78.5C483.0 78.5 483.0 94.1 542 94.1C601.0 94.1 601.0 127.25 660 127.25L660 154.55C601.0 154.55 601.0 121.4 542 121.4C483.0 121.4 483.0 105.8 424 105.8C365.0 105.8 365.0 166.25 306 166.25C247.0 166.25 247.0 209.15 188 209.15C129.0 209.15 129.0 209.15 70 209.15Z"
                  fill="#b07aff"
                  opacity=".16"
                />
                <path
                  d="M70 195.5C129.0 195.5 129.0 195.5 188 195.5C247.0 195.5 247.0 152.6 306 152.6C365.0 152.6 365.0 92.15 424 92.15C483.0 92.15 483.0 107.75 542 107.75C601.0 107.75 601.0 140.9 660 140.9"
                  fill="none"
                  stroke="#b07aff"
                  strokeWidth="2"
                />
                <circle cx="70" cy="195.5" r="3" fill="#b07aff" />
                <circle cx="188" cy="195.5" r="3" fill="#b07aff" />
                <circle cx="306" cy="152.6" r="3" fill="#b07aff" />
                <circle cx="424" cy="92.15" r="3" fill="#b07aff" />
                <circle cx="542" cy="107.75" r="3" fill="#b07aff" />
                <circle cx="660" cy="140.9" r="3" fill="#b07aff" />
              </svg>
              <div className="tl2">
                <div>
                  <i style={{ background: '#ff8a2e' }}></i>Temperatura
                </div>
                <div>
                  <i style={{ background: '#3b9bff' }}></i>Presión
                </div>
                <div>
                  <i style={{ background: '#b07aff' }}></i>Oxígeno
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* 3 bottom cards */}
        <div className="dg3">
          <div className="dc">
            <h3>
              <svg viewBox="0 0 24 24">
                <circle cx="6" cy="6" r="2.500" />
                <circle cx="18" cy="7" r="2.500" />
                <circle cx="8" cy="18" r="2.500" />
                <circle cx="17" cy="17" r="2.500" />
                <path d="M8 7l8 0M7 8l1 8M10 17l5 0M17 9v6" />
              </svg>
              Mapa de Conocimiento Experimental{' '}
              <span style={{ color: '#9fb4d8', fontSize: '13px' }}>ⓘ</span>
            </h3>
            <div className="mp">
              <img src="/assets/data-world-map.jpg" alt="Mapa de cobertura experimental" />
              <div className="mb">
                <i></i>
                <span>
                  <b style={{ fontWeight: 400 }}>
                    Alta
                    <br />
                    Cobertura
                  </b>
                  <b style={{ fontWeight: 400 }}>0</b>
                  <b style={{ fontWeight: 400 }}>
                    Baja
                    <br />
                    Cobertura
                  </b>
                </span>
              </div>
            </div>
          </div>

          <div className="dc">
            <h3>
              <svg viewBox="0 0 24 24">
                <path d="M10 14a4 4 0 0 0 6 0l3-3a4 4 0 0 0-6-6l-1 1M14 10a4 4 0 0 0-6 0l-3 3a4 4 0 0 0 6 6l1-1" />
              </svg>
              Correlaciones entre Variables
            </h3>
            <div className="hm2">
              <svg id="dh2" viewBox="0 0 360 236">
                {heatmap.rowLabels.map((lbl, idx) => (
                  <text
                    key={lbl}
                    x="100"
                    y={idx * 30 + 19}
                    fill="#dbe3ef"
                    fontSize="12"
                    textAnchor="end"
                  >
                    {lbl}
                  </text>
                ))}
                {heatmap.cells.map((c, idx) => (
                  <rect
                    key={idx}
                    x={c.x}
                    y={c.y}
                    width="38"
                    height="28"
                    fill={c.color}
                    opacity=".95"
                  />
                ))}
                {heatmap.colLabels.map((lbl, idx) => (
                  <text
                    key={lbl}
                    transform={`translate(${134 + idx * 40} 206) rotate(-40)`}
                    fill="#dbe3ef"
                    fontSize="11"
                    textAnchor="end"
                  >
                    {lbl}
                  </text>
                ))}
              </svg>
              <div className="hb2"></div>
              <div className="hb2l">
                <span>1.0</span>
                <span>0.5</span>
                <span>0.0</span>
              </div>
            </div>
          </div>

          <div className="dc">
            <h3>
              <svg viewBox="0 0 24 24">
                <path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10c1 1 1 2 1 3h6c0-1 0-2 1-3a6 6 0 0 0-4-10z" />
              </svg>
              Conclusiones Clave
            </h3>
            <div className="ins">
              <img src="/assets/data-insight-thumb.jpg" alt="Conclusiones" />
              <p>
                Se observa una correlación fuerte entre la temperatura y el tipo de combustible,
                especialmente en condiciones de baja presión.
              </p>
            </div>
            <button type="button" className="dbtn" onClick={() => onNavigate('exp')}>
              → Ver análisis detallado
            </button>
          </div>
        </div>

        <div style={{ textAlign: 'right', marginTop: '10px' }}>
          <span className="tag t-u">DATOS DE MUESTRA</span>
        </div>
      </div>
    </main>
  );
};
