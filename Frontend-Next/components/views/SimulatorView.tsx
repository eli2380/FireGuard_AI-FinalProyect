'use client';

import React, { useState, useEffect, useRef, useCallback } from 'react';
import { ViewId } from '@/types/navigation';
import { FlameState, SimulatorConditions, GravityLevel, FlameParticle } from '@/types/simulator';
import {
  FLAME_STATES,
  FLAME_FILTERS,
  stateOf,
  drawFlameCanvas,
} from '@/utils/simulatorLogic';

interface SimulatorViewProps {
  onNavigate: (view: ViewId) => void;
}

export const SimulatorView: React.FC<SimulatorViewProps> = ({ onNavigate }) => {
  const [conditions, setConditions] = useState<SimulatorConditions>({
    o: 21,
    p: 1.0,
    t: 25,
    v: 40,
    pu: false,
  });

  const [activeTab, setActiveTab] = useState<number>(0); // 0: Simulación, 1: Tierra vs Espacio, 2: Modo Comparativo
  const [gravity, setGravity] = useState<GravityLevel>(0.16);
  const [isPaused, setIsPaused] = useState<boolean>(false);

  const canvas1Ref = useRef<HTMLCanvasElement | null>(null);
  const canvas2Ref = useRef<HTMLCanvasElement | null>(null);
  const chambersRef = useRef<HTMLDivElement | null>(null);

  const particles1Ref = useRef<FlameParticle[]>([]);
  const particles2Ref = useRef<FlameParticle[]>([]);
  const animFrameIdRef = useRef<number | null>(null);

  const [currentState, whyExplanation] = stateOf(conditions);
  const isComparativeTwo = activeTab === 1;

  // Handle gravity toggle button in chamber overlay
  const handleCycleGravity = () => {
    setGravity((prev) => {
      if (prev === 0) return 1;
      if (prev === 1) return 0.16;
      return 0;
    });
  };

  const gravityLabelMap: Record<GravityLevel, string> = {
    0: '0g',
    1: '1g',
    0.16: 'Lunar',
  };

  const cap1Text = isComparativeTwo
    ? 'CÁMARA · 1g TIERRA'
    : `CÁMARA · ${{ 1: '1g TIERRA', 0.16: '0.16g LUNAR', 0: '0g MICROGRAVEDAD' }[gravity]}`;

  // Fullscreen helper
  const handleFullscreen = () => {
    try {
      if (chambersRef.current) {
        if (!document.fullscreenElement) {
          chambersRef.current.requestFullscreen();
        } else {
          document.exitFullscreen();
        }
      }
    } catch {
      // ignore
    }
  };

  // Canvas resize helper
  const resizeCanvases = useCallback(() => {
    [canvas1Ref.current, canvas2Ref.current].forEach((c) => {
      if (c && c.parentElement) {
        c.width = c.clientWidth || 300;
        c.height = c.clientHeight || 260;
      }
    });
  }, []);

  useEffect(() => {
    resizeCanvases();
    window.addEventListener('resize', resizeCanvases);
    return () => window.removeEventListener('resize', resizeCanvases);
  }, [resizeCanvases, isComparativeTwo]);

  // Main rendering loop
  useEffect(() => {
    let t = 0;

    const renderLoop = () => {
      if (!isPaused) {
        t += 1;
        const [k] = stateOf(conditions);

        if (canvas1Ref.current) {
          const gv1 = isComparativeTwo ? 1 : gravity;
          particles1Ref.current = drawFlameCanvas(
            canvas1Ref.current,
            t,
            k,
            gv1,
            particles1Ref.current
          );
        }

        if (isComparativeTwo && canvas2Ref.current) {
          particles2Ref.current = drawFlameCanvas(
            canvas2Ref.current,
            t,
            k,
            0,
            particles2Ref.current
          );
        }
      }

      animFrameIdRef.current = requestAnimationFrame(renderLoop);
    };

    animFrameIdRef.current = requestAnimationFrame(renderLoop);

    return () => {
      if (animFrameIdRef.current) {
        cancelAnimationFrame(animFrameIdRef.current);
      }
    };
  }, [conditions, gravity, isComparativeTwo, isPaused]);

  const handleFlameModeClick = (key: FlameState, oxygenValue: number) => {
    setConditions((prev) => ({
      ...prev,
      o: oxygenValue,
      pu: false,
    }));
  };

  return (
    <main className="view on z" id="sim">
      <div className="sm2">
        <div className="bn"></div>

        <div className="tbr" id="sm2t">
          <button
            type="button"
            className={activeTab === 0 ? 'on' : ''}
            onClick={() => setActiveTab(0)}
          >
            <svg viewBox="0 0 24 24">
              <path d="M12 3l8 4.5v9L12 21l-8-4.5v-9zM12 12l8-4.5M12 12L4 7.5M12 12v9" />
            </svg>
            Simulación
          </button>
          <button
            type="button"
            className={activeTab === 1 ? 'on' : ''}
            onClick={() => setActiveTab(1)}
          >
            <svg viewBox="0 0 24 24">
              <circle cx="12" cy="12" r="9" />
              <path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18" />
            </svg>
            Tierra vs Espacio
          </button>
          <button
            type="button"
            className={activeTab === 2 ? 'on' : ''}
            onClick={() => onNavigate('cmpv')}
          >
            <svg viewBox="0 0 24 24">
              <path d="M12 3v18M6 21h12M5 7h14M5 7l-3 7a3 3 0 0 0 6 0zM19 7l-3 7a3 3 0 0 0 6 0z" />
            </svg>
            Modo Comparativo
          </button>
          <span className="tag t-u" style={{ marginLeft: 'auto' }}>
            DATOS DE MUESTRA
          </span>
        </div>

        <div className="sg">
          <div
            className={`chambers ${isComparativeTwo ? 'two' : ''}`}
            id="chambers"
            ref={chambersRef}
          >
            {/* Chamber 1 */}
            <div className="ch">
              <div className="ph1"></div>
              <div
                className="ph2"
                id="ph2"
                style={{ filter: FLAME_FILTERS[currentState] }}
              ></div>
              <div
                className="unh"
                id="unh"
                style={{ display: currentState === 'unk' ? 'block' : 'none' }}
              ></div>
              <span className="cap" id="cap1">
                {cap1Text}
              </span>
              <canvas id="c1" ref={canvas1Ref}></canvas>
              <div className="msg" id="m1">
                {currentState === 'unk' ? 'DATOS EXPERIMENTALES INSUFICIENTES' : ''}
              </div>

              <div className="ov lv">
                <i></i>Simulación en Vivo
              </div>
              <div className="ov gbd" id="gbd" onClick={handleCycleGravity} style={{ cursor: 'pointer' }}>
                ⚖ <span id="gbt">{gravityLabelMap[gravity]}</span>
              </div>
              <div
                className="ov pz"
                id="pz"
                onClick={() => setIsPaused((prev) => !prev)}
                style={{ cursor: 'pointer' }}
              >
                ⏸ <span id="pzt">{isPaused ? 'Reanudar' : 'Pausar'}</span>
              </div>
              <div className="ov xpd" id="xp" onClick={handleFullscreen} style={{ cursor: 'pointer' }}>
                ⤢
              </div>
            </div>

            {/* Chamber 2 (Visible when Tierra vs Espacio is active) */}
            {isComparativeTwo && (
              <div className="ch">
                <span className="cap">CÁMARA · 0g MICROGRAVEDAD</span>
                <canvas id="c2" ref={canvas2Ref}></canvas>
                <div className="msg" id="m2">
                  {currentState === 'unk' ? 'DATOS EXPERIMENTALES INSUFICIENTES' : ''}
                </div>
              </div>
            )}
          </div>

          <div className="cc2">
            <h3>
              <svg viewBox="0 0 24 24">
                <path d="M4 7h10M18 7h2M4 17h2M10 17h10M14 4v6M8 14v6" />
              </svg>
              Controles Ambientales
            </h3>

            <div className="cr">
              <svg viewBox="0 0 34 34">
                <text x="3" y="22" fill="#9fb4d8" stroke="none" fontSize="15">
                  O₂
                </text>
              </svg>
              Oxígeno
              <input
                type="range"
                id="o2"
                min="0"
                max="100"
                value={conditions.o}
                onChange={(e) =>
                  setConditions((prev) => ({ ...prev, o: Number(e.target.value) }))
                }
              />
              <span className="vb" id="vo">
                {conditions.o}%
              </span>
            </div>

            <div className="cr">
              <svg viewBox="0 0 24 24">
                <circle cx="12" cy="13" r="9" />
                <path d="M12 13l4-4M7 17h10" />
              </svg>
              Presión
              <input
                type="range"
                id="pr"
                min="1"
                max="30"
                value={Math.round(conditions.p * 10)}
                onChange={(e) =>
                  setConditions((prev) => ({
                    ...prev,
                    p: Number(e.target.value) / 10,
                  }))
                }
              />
              <span className="vb" id="vp">
                {conditions.p.toFixed(1)} atm
              </span>
            </div>

            <div className="cr">
              <svg viewBox="0 0 24 24">
                <path d="M10 4a2 2 0 0 1 4 0v10a4 4 0 1 1-4 0z" />
              </svg>
              Temperatura
              <input
                type="range"
                id="tp"
                min="-20"
                max="200"
                value={conditions.t}
                onChange={(e) =>
                  setConditions((prev) => ({ ...prev, t: Number(e.target.value) }))
                }
              />
              <span className="vb" id="vt">
                {conditions.t} °C
              </span>
            </div>

            <div className="cr">
              <svg viewBox="0 0 24 24">
                <circle cx="12" cy="12" r="1.6" />
                <path d="M12 10.4c0-6 6-6 6-2.5s-4 2.500-6 2.500zM13.600 12c6 0 6 6 2.500 6s-2.500-4-2.500-6zM12 13.600c0 6-6 6-6 2.500s4-2.500 6-2.500zM10.400 12c-6 0-6-6-2.500-6s2.500 4 2.500 6z" />
              </svg>
              Ventilación
              <input
                type="range"
                id="vn"
                min="0"
                max="100"
                value={conditions.v}
                onChange={(e) =>
                  setConditions((prev) => ({ ...prev, v: Number(e.target.value) }))
                }
              />
              <span className="vb" id="vv">
                {conditions.v}%
              </span>
            </div>

            <label
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                fontSize: '13px',
                color: '#a8b4c8',
                padding: '8px 0',
                borderTop: '1px solid #ffffff14',
                cursor: 'pointer',
              }}
            >
              <span>Presión desconocida (sin evidencia)</span>
              <input
                type="checkbox"
                id="pu"
                checked={conditions.pu}
                onChange={(e) =>
                  setConditions((prev) => ({ ...prev, pu: e.target.checked }))
                }
              />
            </label>

            <h3 style={{ fontSize: '16px', marginTop: '6px' }}>Modo de Llama</h3>
            <div className="fm" id="sts">
              <button
                type="button"
                data-k="sust"
                className={currentState === 'sust' ? 'on' : ''}
                onClick={() => handleFlameModeClick('sust', 21)}
              >
                <svg viewBox="0 0 24 30" fill="none" stroke="#ff7a2e" strokeWidth="1.8">
                  <path d="M12 1c1 6 9 9 9 18a9 9 0 0 1-18 0c0-4 2-6 4-8 0 3 1 5 3 5 0-5-2-9 2-15z" />
                </svg>
                Sostenida
              </button>
              <button
                type="button"
                data-k="inest"
                className={currentState === 'inest' ? 'on' : ''}
                onClick={() => handleFlameModeClick('inest', 19)}
              >
                <svg viewBox="0 0 24 30" fill="#ffca65">
                  <path d="M12 1c1 6 9 9 9 18a9 9 0 0 1-18 0c0-4 2-6 4-8 0 3 1 5 3 5 0-5-2-9 2-15z" />
                </svg>
                Inestable
              </button>
              <button
                type="button"
                data-k="deb"
                className={currentState === 'deb' ? 'on' : ''}
                onClick={() => handleFlameModeClick('deb', 15)}
              >
                <svg viewBox="0 0 24 30" fill="#4c9eff">
                  <path d="M12 1c1 6 9 9 9 18a9 9 0 0 1-18 0c0-4 2-6 4-8 0 3 1 5 3 5 0-5-2-9 2-15z" />
                </svg>
                Debilitándose
              </button>
              <button
                type="button"
                data-k="cold"
                className={currentState === 'cold' ? 'on' : ''}
                onClick={() => handleFlameModeClick('cold', 10)}
              >
                <svg viewBox="0 0 24 30" fill="#a77aff">
                  <path d="M12 1c1 6 9 9 9 18a9 9 0 0 1-18 0c0-4 2-6 4-8 0 3 1 5 3 5 0-5-2-9 2-15z" />
                </svg>
                Llama Fría
              </button>
              <button
                type="button"
                data-k="out"
                className={currentState === 'out' ? 'on' : ''}
                onClick={() => handleFlameModeClick('out', 4)}
              >
                <svg viewBox="0 0 24 30" fill="none" stroke="#8a94a6" strokeWidth="1.4">
                  <path d="M12 1c1 6 9 9 9 18a9 9 0 0 1-18 0c0-4 2-6 4-8 0 3 1 5 3 5 0-5-2-9 2-15z" />
                </svg>
                Apagada
              </button>
            </div>
          </div>
        </div>

        <div className="bt3">
          <div className="cc2">
            <img
              className="thm"
              id="thm"
              src="/assets/sim-state-thumb.jpg"
              alt="Estado actual"
              style={{ filter: FLAME_FILTERS[currentState] }}
            />
            <div>
              <small>Estado Actual</small>
              <div
                id="st"
                style={{
                  fontSize: '26px',
                  fontWeight: 600,
                  color: FLAME_STATES[currentState].color,
                  margin: '2px 0',
                }}
              >
                {FLAME_STATES[currentState].label}
              </div>
              <small id="why">{whyExplanation}</small>
            </div>
          </div>

          <div className="cc2">
            <svg viewBox="0 0 24 24" width="40" height="44" fill="none" stroke="#25c28a" strokeWidth="1.6">
              <path d="M12 2l8 3v6c0 5-3.500 9-8 11-4.500-2-8-6-8-11V5z" />
              <path d="M8 12l3 3 5-6" />
            </svg>
            <div style={{ flex: 1 }}>
              <small>Confianza del Modelo</small>
              <div id="cfv" style={{ fontSize: '24px', fontWeight: 600 }}>
                {currentState === 'unk' ? '—' : '94.2%'}
              </div>
              <div className="bar2">
                <i
                  id="cfb"
                  style={{ width: currentState === 'unk' ? '0%' : '94.2%' }}
                ></i>
              </div>
            </div>
          </div>

          <div className="cc2">
            <svg viewBox="0 0 24 24" width="36" height="40" fill="none" stroke="#6fa8ff" strokeWidth="1.5">
              <path d="M3 5c3-1 6-1 9 1v14c-3-2-6-2-9-1zM21 5c-3-1-6-1-9 1v14c3-2 6-2 9-1z" />
            </svg>
            <div style={{ flex: 1 }}>
              <small style={{ color: '#e8eef8' }}>Información Científica</small>
              <div style={{ fontSize: '13px', margin: '6px 0' }}>
                Basado en experimentos de la NASA
              </div>
              <a
                style={{ color: '#6fa8ff', fontSize: '13px', cursor: 'pointer' }}
                onClick={() => onNavigate('lib')}
              >
                Ver detalles →
              </a>
            </div>
            <img src="/assets/nasa-logo-small.png" width="52" alt="NASA" />
          </div>
        </div>
      </div>
    </main>
  );
};
