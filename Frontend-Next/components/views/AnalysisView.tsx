'use client';

import React, { useState } from 'react';
import { ViewId } from '@/types/navigation';
import { FlameState } from '@/types/simulator';
import { ANALYSIS_SIM_FILTERS, FLAME_STATES } from '@/utils/simulatorLogic';

interface AnalysisViewProps {
  onNavigate: (view: ViewId) => void;
  onSelectExperiment: (index: number) => void;
  onToast: (msg: string) => void;
  onAddHistoryItem: (text: string) => void;
}

export const AnalysisView: React.FC<AnalysisViewProps> = ({
  onNavigate,
  onSelectExperiment,
  onToast,
  onAddHistoryItem,
}) => {
  const [scenarioText, setScenarioText] = useState<string>(
    'Un incendio con metano en un hábitat lunar, con alta concentración de oxígeno y presión baja.'
  );

  // Analysis pipeline simulation
  const [analyzing, setAnalyzing] = useState<boolean>(false);
  const [activeStepIndex, setActiveStepIndex] = useState<number>(3); // 0-3 completed
  const [statusText, setStatusText] = useState<string>('● Completado · 2.3s');

  // Condition simulator in analysis
  const [gravityMode, setGravityMode] = useState<'1g' | '0g' | 'Lunar'>('0g');
  const [ao, setAo] = useState<number>(82);
  const [ap2, setAp2] = useState<number>(0.3);
  const [at2, setAt2] = useState<number>(850);
  const [simFlameState, setSimFlameState] = useState<FlameState>('sust');
  const [simStatusVisible, setSimStatusVisible] = useState<boolean>(false);

  const handleAnalyze = () => {
    setAnalyzing(true);
    setStatusText('● Analizando…');
    setActiveStepIndex(-1);

    const steps = [0, 1, 2, 3];
    steps.forEach((stepIdx) => {
      setTimeout(() => {
        setActiveStepIndex(stepIdx);
        if (stepIdx === 3) {
          setAnalyzing(false);
          setStatusText('● Completado · demo');
          const clean = scenarioText.trim().slice(0, 60);
          if (clean) {
            onAddHistoryItem(clean);
          }
        }
      }, (stepIdx + 1) * 650);
    });
  };

  const handleUpdateSim = () => {
    let k: FlameState = 'sust';
    if (ao < 8) k = 'out';
    else if (ao < 13) k = 'cold';
    else if (ao < 18) k = 'deb';
    else if (ao < 21) k = 'inest';

    setSimFlameState(k);
    setSimStatusVisible(true);
  };

  return (
    <main className="view on z" id="ana">
      <div className="an2">
        <div className="ah">
          <svg className="ai" viewBox="0 0 24 30">
            <path d="M12 1c1 6 9 9 9 18a9 9 0 0 1-18 0c0-4 2-6 4-8 0 3 1 5 3 5 0-5-2-9 2-15z" />
          </svg>
          <div>
            <span className="at">INTELIGENCIA ARTIFICIAL</span>
            <h2>Análisis con IA</h2>
            <p>Describe tu escenario y descubre qué dice la ciencia.</p>
          </div>
          <span className="tag t-u">DATOS DE MUESTRA</span>
        </div>

        <div className="ag">
          <div className="as">
            <div className="ac">
              <h3>
                <i className="n">1</i>Tu escenario
              </h3>
              <textarea
                id="sq"
                maxLength={500}
                value={scenarioText}
                onChange={(e) => setScenarioText(e.target.value)}
              />
              <div className="ar2">
                <span id="cc">{scenarioText.length} / 500</span>
                <button
                  type="button"
                  className="ob"
                  disabled={analyzing}
                  onClick={handleAnalyze}
                >
                  ✸ Analizar escenario →
                </button>
              </div>
            </div>

            <div className="ac">
              <div className="ahd">
                <h3>
                  <i className="n">2</i>Variables detectadas
                </h3>
                <button
                  type="button"
                  className="gb2"
                  onClick={() => onToast('Edición de variables: disponible con el backend')}
                >
                  Editar
                </button>
              </div>
              <div className="vr">
                <div className="vc">
                  <svg viewBox="0 0 24 24" style={{ stroke: '#ff7a2e' }}>
                    <path d="M12 3c1 4 5 6 5 11a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3-1-6 1-10z" />
                  </svg>
                  <div>
                    <small>Combustible</small>
                    <b>Metano</b>
                  </div>
                </div>
                <div className="vc">
                  <svg viewBox="0 0 24 24">
                    <path d="M7 18a4 4 0 0 1 0-8 5 5 0 0 1 9.5-1A4.5 4.5 0 0 1 17 18z" />
                  </svg>
                  <div>
                    <small>Oxígeno</small>
                    <b>Alto (≈ 70-90%)</b>
                  </div>
                </div>
                <div className="vc">
                  <svg viewBox="0 0 24 24">
                    <circle cx="12" cy="13" r="9" />
                    <path d="M12 13l4-4M7 17h10" />
                  </svg>
                  <div>
                    <small>Presión</small>
                    <b>Baja</b>
                  </div>
                </div>
                <div
                  className="vc"
                  style={{ cursor: 'pointer' }}
                  onClick={() => onToast('Agregar variable: disponible con el backend')}
                >
                  ＋ Agregar
                </div>
              </div>
            </div>
          </div>

          <div className="ac res">
            <div className="rh">
              <h3>
                <svg viewBox="0 0 24 24">
                  <path d="M2 12h4l2-6 4 12 3-9 2 3h5" />
                </svg>
                Resultado del análisis
              </h3>
              <span className="conf">◎ Confianza: 94%</span>
            </div>
            <div className="rt2">
              <svg viewBox="0 0 24 24">
                <circle cx="12" cy="12" r="10" />
                <path d="M7 12.5l3.2 3.2L17 9" />
              </svg>
              <b id="rs2">
                {simFlameState === 'cold'
                  ? 'Llama fría'
                  : `Llama ${FLAME_STATES[simFlameState].label.toLowerCase()}`}
              </b>
            </div>
            <p>
              Según los experimentos de la NASA, la combustión de metano se mantendría estable
              bajo estas condiciones.
            </p>
            <button type="button" className="bb" onClick={() => onNavigate('exp')}>
              ✸ Ver detalle científico →
            </button>
          </div>

          <div className="ac">
            <div className="evh">
              <h3>
                <svg viewBox="0 0 24 24">
                  <path d="M3 5c3-1 6-1 9 1v14c-3-2-6-2-9-1zM21 5c-3-1-6-1-9 1v14c3-2 6-2 9-1z" />
                </svg>
                <span>
                  Evidencia científica<small>3 experimentos utilizados</small>
                </span>
              </h3>
              <a onClick={() => onNavigate('lib')} style={{ cursor: 'pointer' }}>
                Ver todos →
              </a>
            </div>
            <div className="evg">
              <div
                className="evc"
                onClick={() => {
                  onSelectExperiment(4);
                  onNavigate('det');
                }}
              >
                <img src="/assets/analysis-evidence-1.jpg" alt="DTC" />
                <b>Drop Tower Combustion (DTC)</b>
                <small>Microgravedad · Metano</small>
                <em>ISS</em>
              </div>
              <div
                className="evc"
                onClick={() => {
                  onSelectExperiment(2);
                  onNavigate('det');
                }}
              >
                <img src="/assets/analysis-evidence-2.jpg" alt="FIRE in SPACE-2" />
                <b>FIRE in SPACE-2</b>
                <small>Microgravedad · Propano</small>
                <em>JPL</em>
              </div>
              <div
                className="evc"
                onClick={() => {
                  onSelectExperiment(5);
                  onNavigate('det');
                }}
              >
                <img src="/assets/analysis-evidence-3.jpg" alt="ISS Study" />
                <b>ISS Combustion Study</b>
                <small>Microgravedad · Hidrógeno</small>
                <em>NASA</em>
              </div>
            </div>
          </div>

          <div className="ac">
            <div className="smh">
              <h3>
                <svg viewBox="0 0 24 24">
                  <path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 2 3h10a2 2 0 0 0 2-3l-5-9V3" />
                </svg>
                Simulación de condiciones
              </h3>
              <div className="tgl" id="tgl">
                <button
                  type="button"
                  className={gravityMode === '1g' ? 'on' : ''}
                  onClick={() => setGravityMode('1g')}
                >
                  1g
                </button>
                <button
                  type="button"
                  className={gravityMode === '0g' ? 'on' : ''}
                  onClick={() => setGravityMode('0g')}
                >
                  0g
                </button>
                <button
                  type="button"
                  className={gravityMode === 'Lunar' ? 'on' : ''}
                  onClick={() => setGravityMode('Lunar')}
                >
                  Lunar
                </button>
              </div>
            </div>

            <div className="smb">
              <div className="smw">
                <img
                  id="simimg"
                  src="/assets/analysis-sim-flame.jpg"
                  alt="Simulación de llama"
                  style={{ filter: ANALYSIS_SIM_FILTERS[simFlameState] }}
                />
                <span
                  id="sst"
                  hidden={!simStatusVisible}
                  style={{ color: FLAME_STATES[simFlameState].color }}
                >
                  Estado: {FLAME_STATES[simFlameState].label}
                </span>
              </div>
              <div className="sl2">
                <label>
                  Oxígeno <b id="aov">{ao}%</b>
                </label>
                <input
                  type="range"
                  id="ao"
                  min="0"
                  max="100"
                  value={ao}
                  onChange={(e) => setAo(Number(e.target.value))}
                />

                <label>
                  Presión <b id="apv">{ap2.toFixed(1)} atm</b>
                </label>
                <input
                  type="range"
                  id="ap2"
                  min="0"
                  max="0.6"
                  step="0.01"
                  value={ap2}
                  onChange={(e) => setAp2(Number(e.target.value))}
                />

                <label>
                  Temperatura <b id="atv">{at2} °C</b>
                </label>
                <input
                  type="range"
                  id="at2"
                  min="0"
                  max="2000"
                  value={at2}
                  onChange={(e) => setAt2(Number(e.target.value))}
                />

                <button type="button" className="up" id="aup" onClick={handleUpdateSim}>
                  ▷ Actualizar
                </button>
              </div>
            </div>
          </div>

          <div className="ac inf">
            <svg viewBox="0 0 24 24">
              <circle cx="12" cy="12" r="10" />
              <path d="M12 11v6M12 7.5v.5" />
            </svg>
            <div>
              <b style={{ fontWeight: 600 }}>¿Qué significa esto?</b>
              <p>
                En microgravedad, el fuego tiende a ser más esférico y puede mantenerse con menos
                oxígeno.
              </p>
            </div>
            <a onClick={() => onNavigate('cmpv')} style={{ cursor: 'pointer' }}>
              Saber más →
            </a>
          </div>

          <div className="ac sts">
            <div className="sh">
              <b style={{ fontWeight: 600 }}>∿ Estado del análisis</b>
              <span id="stt">{statusText}</span>
            </div>
            <div className="stp">
              {['Interpretación', 'Búsqueda', 'Análisis', 'Resultado'].map((step, idx) => {
                const isWorking = analyzing && activeStepIndex < idx;
                return (
                  <div key={step} className={isWorking ? 'w' : ''}>
                    <i>✓</i>
                    {step}
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      </div>
    </main>
  );
};
