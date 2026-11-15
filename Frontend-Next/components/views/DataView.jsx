'use client';

import React, { useState } from 'react';
import { useNavigation } from '@/context/NavigationContext';
import { useI18n } from '@/context/I18nContext';
import { useToast } from '@/context/ToastContext';
import { computeStats } from '@/lib/evidence';
import { correlations } from '@/lib/trendModel';
import DataAuditPanel from '@/components/views/DataAuditPanel';

export default function DataView() {
  const { go } = useNavigation();
  const { t } = useI18n();
  const { showToast } = useToast();

  const [activeTab, setActiveTab] = useState(0); // 0: Vista general, 1: Estadísticas, 2: Mapa, 3: Correlaciones, 4: Glosario

  const stats = computeStats();

  const tabs = [
    t('Vista general'),
    t('Estadísticas'),
    t('Mapa de conocimiento'),
    t('Correlaciones'),
    t('Glosario y preguntas'),
    t('Auditoría de datos'),
  ];

  // Correlation heatmap matrix data
  const cor = correlations();
  const matrix = cor.matrix;
  const rowLabels = cor.labels;
  const colLabels = cor.labels.map((l) => l.slice(0, 5) + '.');

  const getHeatmapColor = (v) => {
    const k = [
      [27, 31, 76],
      [110, 60, 130],
      [200, 90, 60],
      [255, 154, 58],
    ];
    if (v == null) return 'url(#hp)';
    const f = Math.min(0.999, v) * 3;
    const i = Math.floor(f);
    const u = f - i;
    const rgb = k[i].map((a, j) => Math.round(a + (k[i + 1][j] - a) * u));
    return `rgb(${rgb.join(',')})`;
  };

  return (
    <main className="view on z" id="data" style={{ paddingTop: 0 }}>
      <div className="dx">
        <div className="dbn" />

        <div className="dh">
          <svg viewBox="0 0 24 24">
            <path d="M4 20V12M9 20V5M14 20V9M19 20V14" />
          </svg>
          <div>
            <h2>{t('Inteligencia de Datos')}</h2>
            <p>{t('Descubre patrones. Obtén información clave. Avanza en la ciencia de la combustión.')}</p>
          </div>

          <div className="dtb" id="dtb">
            <button type="button" className="on" onClick={() => setActiveTab(0)}>
              <svg viewBox="0 0 24 24">
                <path d="M4 20V12M9 20V5M14 20V9M19 20V14" />
              </svg>
              {t('Resumen')}
            </button>
            <button type="button" onClick={() => go('inv')}>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <circle cx="12" cy="12" r="9" />
                <path d="M12 3a9 9 0 0 0 0 18M12 3a9 9 0 0 1 0 18M3 12h18" />
              </svg>
              {t('24 Investigaciones')}
            </button>
            <button type="button" onClick={() => go('cmpv')}>
              <svg viewBox="0 0 24 24">
                <circle cx="11" cy="11" r="7" />
                <path d="M20 20l-4-4" />
              </svg>
              {t('Exploración')}
            </button>
            <button type="button" onClick={() => go('rep')}>
              <svg viewBox="0 0 24 24">
                <path d="M6 3h9l4 4v14H6zM14 3v5h5" />
              </svg>
              {t('Reportes')}
            </button>
          </div>
        </div>

        {/* Module internal tabs */}
        <div className="mt" role="tablist">
          {tabs.map((tabLabel, idx) => (
            <button
              key={idx}
              type="button"
              role="tab"
              aria-selected={activeTab === idx}
              className={activeTab === idx ? 'on' : ''}
              onClick={() => setActiveTab(idx)}
            >
              {tabLabel}
            </button>
          ))}
        </div>

        {/* GLOSSARY & FAQ TAB */}
        {activeTab === 4 && (
          <div className="fgx">
            <h3>{t('Palabras que vas a escuchar')}</h3>
            <div className="rw">
              <b>{t('Microgravedad')}</b>
              <span>{t('Casi sin gravedad, como en la Estación Espacial.')}</span>
            </div>
            <div className="rw">
              <b>{t('Llama fría')}</b>
              <span>{t('Combustión muy débil que sigue sin que se vea llama. La NASA la descubrió en estos experimentos.')}</span>
            </div>
            <div className="rw">
              <b>{t('Evidencia')}</b>
              <span>{t('Los experimentos reales que respaldan cada respuesta.')}</span>
            </div>
            <div className="rw">
              <b>{t('Vacío de datos')}</b>
              <span>{t('Condiciones para las que la NASA aún no tiene experimentos.')}</span>
            </div>

            <h3 style={{ marginTop: '20px' }}>{t('Si alguien pregunta…')}</h3>
            <p>
              <b>{t('¿Es solo un chatbot?')}</b>
              <br />
              {t('No. Solo responde con base en experimentos reales, muestra cuáles usó y se detiene cuando no hay datos.')}
            </p>
            <p>
              <b>{t('¿La simulación predice el fuego?')}</b>
              <br />
              {t('No pretende hacerlo. Muestra el estado que indican los experimentos más parecidos, con su nivel de confianza.')}
            </p>
            <p>
              <b>{t('¿Reemplaza a los expertos?')}</b>
              <br />
              {t('No. Ayuda a encontrar y entender la evidencia más rápido; las decisiones siguen siendo de las personas.')}
            </p>

            <h3 style={{ marginTop: '20px' }}>{t('Lo que nos hace distintos')}</h3>
            <p>• {t('No es solo un buscador: responde y luego muestra la prueba.')}</p>
            <p>• {t('Dice qué fue observado, qué se infiere, qué predice el modelo y qué no se sabe.')}</p>
            <p>• {t('Muestra dónde faltan datos: sirve para planear futuros experimentos.')}</p>
            <p>• {t('Se entiende de un vistazo gracias a la llama animada.')}</p>
            <p>• {t('Sirve a dos públicos: resumen de 30 segundos para la tripulación y vista técnica para ingenieros.')}</p>
          </div>
        )}

        {/* KPIS (visible when tab 0 or 1) */}
        {activeTab === 5 && <DataAuditPanel />}

        {activeTab < 4 && (
          <>
            <div className="dk">
              <div className="dc kp">
                <div className="ki" style={{ color: '#ff7a2e', borderColor: '#ff7a2e66' }}>
                  <svg viewBox="0 0 24 24">
                    <path d="M9 3h6M10 3v7l-5 9a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2l-5-9V3" />
                  </svg>
                </div>
                <div className="kt">
                  <small>{t('Experimentos en el catálogo')}</small>
                  <b>{stats.N}</b>
                </div>
              </div>

              <div className="dc kp">
                <div className="ki" style={{ color: '#4c9eff', borderColor: '#4c9eff66' }}>
                  <svg viewBox="0 0 24 24">
                    <ellipse cx="12" cy="6" rx="7" ry="3" />
                    <path d="M5 6v6c0 1.700 3 3 7 3s7-1.300 7-3V6M5 12v6c0 1.700 3 3 7 3s7-1.300 7-3v-6" />
                  </svg>
                </div>
                <div className="kt">
                  <small>{t('Con O₂ y presión conocidos')}</small>
                  <b>{stats.kn} de {stats.N}</b>
                </div>
              </div>

              <div className="dc kp">
                <div className="ki" style={{ color: '#ff7a2e', borderColor: '#ff7a2e66' }}>
                  <svg viewBox="0 0 24 24">
                    <path d="M12 3c1 4 5 6 5 11a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3-1-6 1-10z" />
                  </svg>
                </div>
                <div className="kt">
                  <small>{t('Celdas O₂×P sin evidencia (0 g)')}</small>
                  <b>{stats.uncoveredCount} de {stats.totalCells}</b>
                </div>
              </div>

              <div className="dc kp">
                <div className="ki" style={{ color: '#25c28a', borderColor: '#25c28a66' }}>
                  <svg viewBox="0 0 24 24">
                    <path d="M12 2l8 3v6c0 5-3.500 9-8 11-4.500-2-8-6-8-11V5z" />
                    <path d="M8 12l3 3 5-6" />
                  </svg>
                </div>
                <div className="kt">
                  <small>{t('Cobertura del mapa O₂×P')}</small>
                  <b>{stats.covPercent} %</b>
                </div>
              </div>
            </div>

            {/* CHARTS ROW 1 */}
            <div className="dg2">
              {/* O2 x Pressure Gap Map */}
              <div className="dc">
                <div className="dhd">
                  <h3>
                    <svg viewBox="0 0 24 24">
                      <path d="M12 3l8 4.500v9L12 21l-8-4.500v-9zM12 12l8-4.500M12 12L4 7.500M12 12v9" />
                    </svg>
                    {t('Mapa de vacíos · O₂ × presión (0 g)')}
                  </h3>
                </div>

                <div className="sc3">
                  <svg id="d3" viewBox="0 0 470 300">
                    <defs>
                      <pattern id="hp" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
                        <rect width="6" height="6" fill="#0d1526" />
                        <line x1="0" y1="0" x2="0" y2="6" stroke="#a0a9b7" strokeWidth="2" />
                      </pattern>
                    </defs>
                    {['>2', '1.2–2', '0.8–1.2', '0.5–0.8', '<0.5'].map((label, i) => (
                      <text key={i} x="74" y={i * 50 + 34} fill="#5d5f78" fontSize="12" textAnchor="end">
                        {label} atm
                      </text>
                    ))}
                    {stats.cells.map((row, i) =>
                      row.map((cell, j) => {
                        const count = cell.length;
                        const isWide = count > 0 && cell.every((e) => (Array.isArray(e.o2) ? e.o2[1] - e.o2[0] > 10 : false));
                        return (
                          <g key={`${i}-${j}`}>
                            <rect
                              x={80 + j * 76}
                              y={i * 50 + 8}
                              width={72}
                              height={46}
                              rx={5}
                              stroke="#1b2440"
                              strokeWidth={isWide ? 2 : 0}
                              strokeDasharray={isWide ? '5 3' : 'none'}
                              fill={count ? `rgba(255,118,46,${Math.min(0.95, 0.35 + count * 0.2)})` : 'url(#hp)'}
                            >
                              <title>
                                {count
                                  ? cell.map((e) => e.name).join(', ') + (isWide ? ' (solo rango amplio)' : '')
                                  : t('Sin experimentos')}
                              </title>
                            </rect>
                            {count > 0 && (
                              <text
                                x={116 + j * 76}
                                y={i * 50 + 36}
                                style={{ fill: '#1b2440', fontWeight: 700 }}
                                fontSize="14"
                                textAnchor="middle"
                              >
                                {count}
                              </text>
                            )}
                          </g>
                        );
                      })
                    )}
                    {['0–10', '10–20', '20–30', '30–40', '>40'].map((label, j) => (
                      <text key={j} x={116 + j * 76} y={274} fill="#5d5f78" fontSize="12" textAnchor="middle">
                        {label}
                      </text>
                    ))}
                    <text x="280" y="294" fill="#8FA0B8" fontSize="11" textAnchor="middle">
                      {t('Oxígeno (%)')}
                    </text>
                  </svg>

                  <div className="lg">
                    <div>
                      <i style={{ background: '#ff8a2e' }} />
                      <span>Con evidencia<br />(n exp.)</span>
                    </div>
                    <div>
                      <i className="hatch" style={{ background: '#a0a9b7' }} />
                      <span>Sin datos<br />(rayado)</span>
                    </div>
                    <div>
                      <span>Borde discontinuo:<br />solo rango amplio</span>
                    </div>
                    <div>
                      <span>0 g: {stats.g0}<br />0.16 g: 0 · 1 g: 0</span>
                    </div>
                  </div>
                </div>
              </div>

              {/* Combustion Trends */}
              <div className="dc">
                <div className="dhd">
                  <h3>
                    <svg viewBox="0 0 24 24">
                      <path d="M3 17l6-6 4 4 8-9M15 6h6v6" />
                    </svg>
                    {t('Tendencias de Combustión')}
                  </h3>
                  <span className="tag t-u">{t('SIN SERIES CARGADAS')}</span>
                </div>

                <div className="tr">
                  <div className="hatch" style={{ padding: '36px 24px', borderRadius: 14, textAlign: 'center', lineHeight: 1.6, color: '#d6def0' }}>
                    <b>SERIES TEMPORALES NO CARGADAS</b>
                    <br />
                    <small>{t('El catálogo local no incluye curvas variable-vs-tiempo; se cargarán desde NASA PSI con el pipeline (backend/pipeline). No se dibujan curvas de ejemplo.')}</small>
                  </div>
                </div>
              </div>
            </div>

            {/* CHARTS ROW 2 */}
            <div className="dg3">
              {/* World Coverage Map */}
              <div className="dc">
                <h3>
                  <svg viewBox="0 0 24 24">
                    <circle cx="6" cy="6" r="2.5" />
                    <circle cx="18" cy="7" r="2.5" />
                    <circle cx="8" cy="18" r="2.5" />
                    <circle cx="17" cy="17" r="2.5" />
                    <path d="M8 7l8 0M7 8l1 8M10 17l5 0M17 9v6" />
                  </svg>
                  {t('Mapa de Conocimiento Experimental')}{' '}
                  <span style={{ color: '#9fb4d8', fontSize: '13px' }}>ⓘ</span>
                </h3>
                <div className="mp">
                  <img src="/assets/data-world-map.jpg" alt={t('Mapa de Conocimiento Experimental')} />
                  <div className="mb">
                    <i />
                    <span>
                      <b style={{ fontWeight: 400 }}>Alta<br />Cobertura</b>
                      <b style={{ fontWeight: 400 }}>0</b>
                      <b style={{ fontWeight: 400 }}>Baja<br />Cobertura</b>
                    </span>
                  </div>
                </div>
              </div>

              {/* Correlation Heatmap */}
              <div className="dc">
                <h3>
                  <svg viewBox="0 0 24 24">
                    <path d="M10 14a4 4 0 0 0 6 0l3-3a4 4 0 0 0-6-6l-1 1M14 10a4 4 0 0 0-6 0l-3 3a4 4 0 0 0 6 6l1-1" />
                  </svg>
                  {t('Correlaciones entre Variables')} <small style={{ color: '#9fb4d8' }}>(|r|, n≥3 · rayado = sin datos)</small>
                </h3>
                <div className="hm2">
                  <svg id="dh2" viewBox="0 0 360 236">
                    {matrix.map((row, i) => (
                      <g key={i}>
                        <text
                          x="100"
                          y={i * 30 + 19}
                          fill="#5d5f78"
                          fontSize="12"
                          textAnchor="end"
                        >
                          {rowLabels[i]}
                        </text>
                        {row.map((val, j) => (
                          <rect
                            key={`${i}-${j}`}
                            x={110 + j * 40}
                            y={i * 30 + 2}
                            width="38"
                            height="28"
                            fill={getHeatmapColor(val)}
                            opacity="0.95"
                          />
                        ))}
                      </g>
                    ))}
                    {colLabels.map((c, j) => (
                      <text
                        key={c}
                        transform={`translate(${134 + j * 40} 206) rotate(-40)`}
                        fill="#5d5f78"
                        fontSize="11"
                        textAnchor="end"
                      >
                        {c}
                      </text>
                    ))}
                  </svg>
                  <div className="hb2" />
                  <div className="hb2l">
                    <span>1.0</span>
                    <span>0.5</span>
                    <span>0.0</span>
                  </div>
                </div>
              </div>

              {/* Insights */}
              <div className="dc">
                <h3>
                  <svg viewBox="0 0 24 24">
                    <path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10c1 1 1 2 1 3h6c0-1 0-2 1-3a6 6 0 0 0-4-10z" />
                  </svg>
                  {t('Conclusiones Clave')}
                </h3>
                <div className="ins">
                  <img src="/assets/data-insight-thumb.jpg" alt="" />
                  <p>
                    {`Hallazgo calculado: ${stats.uncoveredCount} de ${stats.totalCells} celdas O₂×presión (0 g) no tienen ningún experimento; no hay ninguno a 0.16 g ni a 1 g.`}
                  </p>
                </div>
                <button type="button" className="dbtn" onClick={() => go('exp')}>
                  {t('→ Ver análisis detallado')}
                </button>
              </div>
            </div>
          </>
        )}
      </div>
    </main>
  );
}