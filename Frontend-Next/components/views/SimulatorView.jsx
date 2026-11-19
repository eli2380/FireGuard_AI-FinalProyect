'use client';

import React, { useState, useEffect, useRef } from 'react';
import { useNavigation } from '@/context/NavigationContext';
import { useI18n } from '@/context/I18nContext';
import FlameCanvas from '@/components/common/FlameCanvas';
import HandControl from '@/components/common/HandControl';
import { FLAME_STATES, FLAME_MESSAGES, FLAME_FILTERS } from '@/lib/simulatorEngine';
import { match, stateFrom } from '@/lib/evidence';
import { checkCoverage } from '@/lib/api';

function Chamber2Video({ stream }) {
  const videoRef = useRef(null);

  useEffect(() => {
    const el = videoRef.current;
    if (!el) return;
    el.muted = true;
    el.playsInline = true;
    if (!stream) {
      el.srcObject = null;
      return;
    }
    el.srcObject = stream;
    const playVideo = () => {
      el.muted = true;
      el.play().catch((err) => {
        console.warn('Playback on Chamber 2:', err);
      });
    };
    if (el.readyState >= 2) {
      playVideo();
    } else {
      el.addEventListener('loadedmetadata', playVideo);
    }
    return () => {
      el.removeEventListener('loadedmetadata', playVideo);
    };
  }, [stream]);

  return (
    <div style={{ position: 'absolute', inset: 0, overflow: 'hidden', background: '#05080f' }}>
      {/* Fondo de Cámara de Combustión ISS espacial auténtico (nunca pantalla negra vacía) */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: 'radial-gradient(circle at 50% 55%, #081d3d 0%, #050b18 55%, #020409 100%)',
          zIndex: 0,
        }}
      >
        <div
          style={{
            position: 'absolute',
            inset: 0,
            opacity: 0.15,
            backgroundImage: 'radial-gradient(#00f0ff 1px, transparent 1px)',
            backgroundSize: '24px 24px',
          }}
        />
      </div>

      {stream && (
        <video
          ref={videoRef}
          autoPlay
          muted
          playsInline
          style={{
            position: 'absolute',
            inset: 0,
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            transform: 'scaleX(-1)',
            zIndex: 1,
            opacity: 0.88,
          }}
        />
      )}
    </div>
  );
}

function SpaceHandOverlay({ handRef, active }) {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    let raf;

    const HAND_CONNECTIONS = [
      [0, 1], [1, 2], [2, 3], [3, 4],
      [0, 5], [5, 6], [6, 7], [7, 8],
      [5, 9], [9, 10], [10, 11], [11, 12],
      [9, 13], [13, 14], [14, 15], [15, 16],
      [13, 17], [17, 18], [18, 19], [19, 20],
      [0, 17]
    ];

    const render = () => {
      raf = requestAnimationFrame(render);
      if (!canvas) return;
      if (canvas.width !== canvas.clientWidth || canvas.height !== canvas.clientHeight) {
        canvas.width = canvas.clientWidth || 640;
        canvas.height = canvas.clientHeight || 480;
      }
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const hd = handRef?.current;
      if (!hd || !hd.active || !hd.landmarks) return;

      const w = canvas.width;
      const h = canvas.height;

      hd.landmarks.forEach((hand) => {
        if (!hand.p) return;
        ctx.save();
        ctx.strokeStyle = '#00f0ff';
        ctx.shadowColor = '#00f0ff';
        ctx.shadowBlur = 10;
        ctx.lineWidth = 2.5;

        HAND_CONNECTIONS.forEach(([a, b]) => {
          if (hand.p[a] && hand.p[b]) {
            ctx.beginPath();
            ctx.moveTo(hand.p[a].x * w, hand.p[a].y * h);
            ctx.lineTo(hand.p[b].x * w, hand.p[b].y * h);
            ctx.stroke();
          }
        });

        ctx.fillStyle = '#ffffff';
        hand.p.forEach((pt) => {
          ctx.beginPath();
          ctx.arc(pt.x * w, pt.y * h, 3.5, 0, Math.PI * 2);
          ctx.fill();
        });
        ctx.restore();
      });
    };

    raf = requestAnimationFrame(render);
    return () => cancelAnimationFrame(raf);
  }, [handRef]);

  return (
    <canvas
      ref={canvasRef}
      style={{
        position: 'absolute',
        inset: 0,
        width: '100%',
        height: '100%',
        zIndex: 1,
        pointerEvents: 'none',
        transform: 'scaleX(-1)',
      }}
    />
  );
}

export default function SimulatorView({ embedded = false, initialVars = null } = {}) {
  const { go } = useNavigation();
  const { t } = useI18n();

  // View modes: 0 = Simulación, 1 = Tierra vs Espacio, 2 = Modo Comparativo
  const [viewMode, setViewMode] = useState(0);

  // Gravity: 0, 1, or 0.16
  const [gravity, setGravity] = useState(0);

  // Environmental sliders
  const [o2, setO2] = useState(21);
  const [pr, setPr] = useState(10); // 1.0 atm
  const [tp, setTp] = useState(25);
  const [vn, setVn] = useState(40);
  const [pu, setPu] = useState(false); // Unknown pressure checkbox

  // Sync with initial scenario variables if provided
  useEffect(() => {
    if (initialVars) {
      if (initialVars.g != null) {
        const gVal = initialVars.g >= 0.5 ? 1 : initialVars.g > 0.05 ? 0.16 : 0;
        setGravity(gVal);
      }
      if (initialVars.o != null) {
        const oVal = Math.round(Math.max(0, Math.min(100, +initialVars.o)));
        if (!isNaN(oVal)) setO2(oVal);
      }
      if (initialVars.p != null) {
        const pVal = Math.round(Math.max(1, Math.min(30, +initialVars.p * 10)));
        if (!isNaN(pVal)) setPr(pVal);
      }
    }
  }, [initialVars]);

  // Flame mode manual override (null = auto calculated from evidence)
  const [manualMode, setManualMode] = useState(null);
  const [isPaused, setIsPaused] = useState(false);

  // Coverage section
  const [covMsg, setCovMsg] = useState('');
  const [camStream, setCamStream] = useState(null);
  const chambersRef = useRef(null);
  const handRef = useRef(null);

  // Calculate flame state based on logic from modes.js, evidence.js, and main.js
  const pressureAtm = pr / 10;
  const cond = { g: gravity, o: o2, p: pressureAtm, pu };
  const matchResult = match(cond);

  let flameKey = 'sust';
  let flameWhy = '';

  if (pu) {
    flameKey = 'unk';
    flameWhy = 'Falta la presión: no hay evidencia suficiente para esta combinación.';
  } else if (manualMode) {
    flameKey = manualMode;
    flameWhy = FLAME_MESSAGES[manualMode] || '';
  } else {
    // Evidence-based evaluation
    const st = matchResult.covered ? stateFrom(matchResult, cond) : null;
    if (st) {
      flameKey = st.k;
      flameWhy = st.src + ': la llama se mantiene.';
    } else {
      // Heuristic fallback
      if (o2 < 8) {
        flameKey = 'out';
        flameWhy = 'Oxígeno por debajo de lo necesario para sostener la reacción.';
      } else if (o2 < 13) {
        flameKey = 'cold';
        flameWhy = 'Con oxígeno bajo puede persistir reacción sin llama visible convencional.';
      } else if (o2 < 18) {
        flameKey = 'deb';
        flameWhy = 'Menor oxígeno reduce intensidad y tamaño de la llama.';
      } else if (o2 < 21 || vn > 70) {
        flameKey = 'inest';
        flameWhy = 'Condiciones cercanas al límite: la llama oscila.';
      } else {
        flameKey = 'sust';
        flameWhy = 'Oxígeno suficiente: la llama se mantiene.';
      }
    }
  }

  const flameInfo = FLAME_STATES[flameKey] || FLAME_STATES.sust;
  const isUnknown = flameKey === 'unk';
  const confidencePercent = isUnknown || matchResult.conf == null ? null : matchResult.conf;

  const handleGravityToggle = () => {
    if (gravity === 0) setGravity(1);
    else if (gravity === 1) setGravity(0.16);
    else setGravity(0);
  };

  const handleModeClick = (key, defaultO2) => {
    setManualMode(key);
    if (defaultO2 != null) setO2(defaultO2);
    setPu(false);
  };

  const handleSliderChange = (setter, val) => {
    setter(val);
    setManualMode(null);
  };

  const handleCheckCoverage = async () => {
    setCovMsg('…');
    try {
      const res = await checkCoverage({ o2, pressure: pr / 10, temp: tp });
      if (!res.covered) {
        setPu(true);
        setCovMsg(
          '⚠ ' +
            t('Sin datos para estas condiciones: la llama se muestra gris rayada. ') +
            (res.reason || '')
        );
      } else {
        setCovMsg(`✔ ${res.similar.length} ${t('experimentos parecidos')}`);
      }
    } catch (e) {
      setCovMsg('⚠ ' + e.message);
    }
  };

  const handleFullscreen = () => {
    if (chambersRef.current) {
      try {
        if (document.fullscreenElement) {
          document.exitFullscreen();
        } else {
          chambersRef.current.requestFullscreen();
        }
      } catch (e) {
        // ignore
      }
    }
  };

  const isDualChamber = viewMode === 1;
  const Container = embedded ? 'div' : 'main';

  return (
    <Container className={`view on z ${embedded ? 'fg-embedded-sim' : ''}`} id="sim" style={embedded ? { padding: 0 } : undefined}>
      <div className="sm2">
        <div className="bn" />

        {/* Top mode bar */}
        <div className="tbr" id="sm2t">
          <button
            type="button"
            className={viewMode === 0 ? 'on' : ''}
            onClick={() => setViewMode(0)}
          >
            <svg viewBox="0 0 24 24">
              <path d="M12 3l8 4.5v9L12 21l-8-4.5v-9zM12 12l8-4.5M12 12L4 7.5M12 12v9" />
            </svg>
            {t('Simulación')}
          </button>
          <button
            type="button"
            className={viewMode === 1 ? 'on' : ''}
            onClick={() => setViewMode(1)}
          >
            <svg viewBox="0 0 24 24">
              <circle cx="12" cy="12" r="9" />
              <path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18" />
            </svg>
            {t('Tierra vs Espacio')}
          </button>
          <button type="button" onClick={() => go('cmpv')}>
            <svg viewBox="0 0 24 24">
              <path d="M12 3v18M6 21h12M5 7h14M5 7l-3 7a3 3 0 0 0 6 0zM19 7l-3 7a3 3 0 0 0 6 0z" />
            </svg>
            {t('Modo Comparativo')}
          </button>
          <span className="tag t-u" style={{ marginLeft: 'auto' }}>
            {t('DATOS REALES · NASA PSI')}
          </span>
        </div>

        {/* Heuristic model notice */}
        <div className="fgn fgx">
          <b>{t('Simulación Basada en Evidencia')}</b> ·{' '}
          {t(
            'Visualización física calibrada con los límites empíricos del catálogo NASA PSI (FLEX, BRE, Saffire, BASS-II).'
          )}
          <details>
            <summary>{t('Límites y calibración del modelo')}</summary>
            <p className="fgn0">
              El estado de la llama responde a la cinética de microgravedad y difusión molecular observada en la ISS.
              En ausencia de flotabilidad boyante (0 g), la flama adopta simetría esférica y entra en autoextinción por asfixia radiativa o llama fría según la concentración de O₂ y presión ambiental.
            </p>
          </details>
        </div>

        {/* Chamber & controls container */}
        <div className="sg">
          {/* Chamber area */}
          <div
            ref={chambersRef}
            className={`chambers ${isDualChamber ? 'two' : ''}`}
            id="chambers"
            data-k={flameKey}
          >
            {/* Chamber 1 */}
            <div className="ch">
              <div
                className="ph1"
                style={{
                  filter: FLAME_FILTERS[flameKey],
                  maskImage:
                    'radial-gradient(ellipse 260px 340px at 52% 42%, transparent 48%, #000 100%)',
                  WebkitMaskImage:
                    'radial-gradient(ellipse 260px 340px at 52% 42%, transparent 48%, #000 100%)',
                }}
              />
              <div className="ph2" id="ph2" style={{ display: 'none' }} />
              <div
                className="unh"
                id="unh"
                style={{ display: isUnknown ? 'block' : 'none' }}
              />
              <span className="cap" id="cap1">
                {isDualChamber
                  ? 'CÁMARA · 1g TIERRA'
                  : `CÁMARA · ${gravity === 1 ? '1g TIERRA' : gravity === 0.16 ? '0.16g LUNAR' : '0g MICROGRAVEDAD'}`}
              </span>

              <FlameCanvas
                canvasId="c1"
                flameState={flameKey}
                gravity={isDualChamber ? 1 : gravity}
                isPaused={isPaused}
                handRef={handRef}
              />

              <div className="msg" id="m1">
                {isUnknown ? 'DATOS EXPERIMENTALES INSUFICIENTES' : ''}
              </div>
              <div className="ov lv">
                <i />
                {t('Simulación en Vivo')}
              </div>
              <div className="ov gbd" id="gbd" onClick={handleGravityToggle}>
                ⚖ <span id="gbt">{gravity === 0 ? '0g' : gravity === 1 ? '1g' : 'Lunar'}</span>
              </div>
              <div className="ov pz" id="pz" onClick={() => setIsPaused(!isPaused)}>
                ⏸ <span id="pzt">{isPaused ? t('Reanudar') : t('Pausar')}</span>
              </div>
              <div className="ov xpd" id="xp" onClick={handleFullscreen}>
                ⤢
              </div>
              {/* Dentro de la imagen; una sola cámara mueve las llamas de ambas cámaras */}
                <HandControl
                  handRef={handRef}
                  o2={o2}
                  pressure={pr / 10}
                  onO2={(v) => handleSliderChange(setO2, v)}
                  onPressure={(v) => handleSliderChange(setPr, v)}
                  onStreamChange={setCamStream}
                  onPause={() => {
                    setIsPaused((p) => !p);
                    return isPaused ? '▶ REANUDAR' : '⏸ PAUSA';
                  }}
                  onSwipe={(dir) => {
                    if (isDualChamber) return 'SIN EFECTO EN DOBLE CÁMARA';
                    const order = [0, 0.16, 1];
                    const n = order[(order.indexOf(gravity) + (dir > 0 ? 1 : order.length - 1)) % order.length];
                    setGravity(n);
                    return n === 0 ? '0 g · MICROGRAVEDAD' : n === 1 ? '1 g · TIERRA' : '0.16 g · LUNAR';
                  }}
                />
                </div>

            {/* Chamber 2 (for dual chamber mode Tierra vs Espacio) */}
            {isDualChamber && (
              <div className="ch" style={{ position: 'relative', overflow: 'hidden' }}>
                <Chamber2Video stream={camStream} />
                <SpaceHandOverlay handRef={handRef} />
                <span className="cap" style={{ zIndex: 3 }}>CÁMARA · 0g MICROGRAVEDAD</span>
                <FlameCanvas
                  canvasId="c2"
                  flameState={flameKey}
                  gravity={0}
                  isPaused={isPaused}
                  handRef={handRef}
                />
                <div className="msg" id="m2" style={{ zIndex: 3 }}>
                  {isUnknown ? 'DATOS EXPERIMENTALES INSUFICIENTES' : ''}
                </div>
              </div>
            )}

          </div>

          {/* Environmental Controls */}
          <div className="cc2">
            <h3>
              <svg viewBox="0 0 24 24">
                <path d="M4 7h10M18 7h2M4 17h2M10 17h10M14 4v6M8 14v6" />
              </svg>
              {t('Controles Ambientales')}
            </h3>

            <div className="cr">
              <svg viewBox="0 0 34 34">
                <text x="3" y="22" fill="#9fb4d8" stroke="none" fontSize="15">
                  O₂
                </text>
              </svg>
              {t('Oxígeno')}
              <input
                type="range"
                id="o2"
                min="0"
                max="100"
                value={o2}
                onChange={(e) => handleSliderChange(setO2, +e.target.value)}
              />
              <span className="vb" id="vo">
                {o2}%
              </span>
            </div>

            <div className="cr">
              <svg viewBox="0 0 24 24">
                <circle cx="12" cy="13" r="9" />
                <path d="M12 13l4-4M7 17h10" />
              </svg>
              {t('Presión')}
              <input
                type="range"
                id="pr"
                min="1"
                max="30"
                value={pr}
                onChange={(e) => handleSliderChange(setPr, +e.target.value)}
              />
              <span className="vb" id="vp">
                {(pr / 10).toFixed(1)} atm
              </span>
            </div>

            <div className="cr">
              <svg viewBox="0 0 24 24">
                <path d="M10 4a2 2 0 0 1 4 0v10a4 4 0 1 1-4 0z" />
              </svg>
              {t('Temperatura')}
              <input
                type="range"
                id="tp"
                min="-20"
                max="200"
                value={tp}
                onChange={(e) => handleSliderChange(setTp, +e.target.value)}
              />
              <span className="vb" id="vt">
                {tp} °C
              </span>
            </div>

            <div className="cr">
              <svg viewBox="0 0 24 24">
                <circle cx="12" cy="12" r="1.6" />
                <path d="M12 10.4c0-6 6-6 6-2.5s-4 2.500-6 2.500zM13.600 12c6 0 6 6 2.500 6s-2.500-4-2.500-6zM12 13.600c0 6-6 6-6 2.500s4-2.500 6-2.500zM10.400 12c-6 0-6-6-2.500-6s2.500 4 2.500 6z" />
              </svg>
              {t('Ventilación')}
              <input
                type="range"
                id="vn"
                min="0"
                max="100"
                value={vn}
                onChange={(e) => handleSliderChange(setVn, +e.target.value)}
              />
              <span className="vb" id="vv">
                {vn}%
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
              }}
            >
              <span>{t('Presión desconocida (sin evidencia)')}</span>
              <input
                type="checkbox"
                id="pu"
                checked={pu}
                onChange={(e) => {
                  setPu(e.target.checked);
                  setManualMode(null);
                }}
              />
            </label>

            <h3 style={{ fontSize: '16px', marginTop: '6px' }}>{t('Modo de Llama')}</h3>
            <div className="fm" id="sts">
              <button
                type="button"
                data-k="sust"
                className={flameKey === 'sust' ? 'on' : ''}
                onClick={() => handleModeClick('sust', 21)}
              >
                <svg viewBox="0 0 24 30" fill="none" stroke="#ff7a2e" strokeWidth="1.8">
                  <path d="M12 1c1 6 9 9 9 18a9 9 0 0 1-18 0c0-4 2-6 4-8 0 3 1 5 3 5 0-5-2-9 2-15z" />
                </svg>
                {t('Sostenida')}
              </button>

              <button
                type="button"
                data-k="inest"
                className={flameKey === 'inest' ? 'on' : ''}
                onClick={() => handleModeClick('inest', 19)}
              >
                <svg viewBox="0 0 24 30" fill="#ffca65">
                  <path d="M12 1c1 6 9 9 9 18a9 9 0 0 1-18 0c0-4 2-6 4-8 0 3 1 5 3 5 0-5-2-9 2-15z" />
                </svg>
                {t('Inestable')}
              </button>

              <button
                type="button"
                data-k="deb"
                className={flameKey === 'deb' ? 'on' : ''}
                onClick={() => handleModeClick('deb', 15)}
              >
                <svg viewBox="0 0 24 30" fill="#4c9eff">
                  <path d="M12 1c1 6 9 9 9 18a9 9 0 0 1-18 0c0-4 2-6 4-8 0 3 1 5 3 5 0-5-2-9 2-15z" />
                </svg>
                {t('Debilitándose')}
              </button>

              <button
                type="button"
                data-k="cold"
                className={flameKey === 'cold' ? 'on' : ''}
                onClick={() => handleModeClick('cold', 10)}
              >
                <svg viewBox="0 0 24 30" fill="#a77aff">
                  <path d="M12 1c1 6 9 9 9 18a9 9 0 0 1-18 0c0-4 2-6 4-8 0 3 1 5 3 5 0-5-2-9 2-15z" />
                </svg>
                {t('Llama Fría')}
              </button>

              <button
                type="button"
                data-k="out"
                className={flameKey === 'out' ? 'on' : ''}
                onClick={() => handleModeClick('out', 4)}
              >
                <svg viewBox="0 0 24 30" fill="none" stroke="#8a94a6" strokeWidth="1.4">
                  <path d="M12 1c1 6 9 9 9 18a9 9 0 0 1-18 0c0-4 2-6 4-8 0 3 1 5 3 5 0-5-2-9 2-15z" />
                </svg>
                {t('Apagada')}
              </button>
            </div>
          </div>
        </div>

        {/* Bottom cards */}
        <div className="bt3">
          <div className="cc2">
            <img
              className="thm"
              id="thm"
              src="/assets/sim-state-thumb.jpg"
              alt=""
              style={{ filter: FLAME_FILTERS[flameKey] }}
            />
            <div>
              <small>{t('Estado Actual')}</small>
              <div
                id="st"
                style={{
                  fontSize: '26px',
                  fontWeight: 600,
                  color: flameInfo.color,
                  margin: '2px 0',
                }}
              >
                {t(flameInfo.label)}
              </div>
              <small id="why">{flameWhy}</small>
            </div>
          </div>

          <div className="cc2">
            <svg
              viewBox="0 0 24 24"
              width="40"
              height="44"
              fill="none"
              stroke="#25c28a"
              strokeWidth="1.6"
            >
              <path d="M12 2l8 3v6c0 5-3.500 9-8 11-4.500-2-8-6-8-11V5z" />
              <path d="M8 12l3 3 5-6" />
            </svg>
            <div style={{ flex: 1 }}>
              <small>{t('Confianza del Modelo')}</small>
              <div id="cfv" style={{ fontSize: '24px', fontWeight: 600 }}>
                {confidencePercent != null
                  ? `${confidencePercent} % · ${t(matchResult.label)}`
                  : '—'}
              </div>
              <div className="bar2">
                <i
                  id="cfb"
                  style={{ width: confidencePercent != null ? `${confidencePercent}%` : '0' }}
                />
              </div>
            </div>
          </div>

          <div className="cc2">
            <svg
              viewBox="0 0 24 24"
              width="36"
              height="40"
              fill="none"
              stroke="#6fa8ff"
              strokeWidth="1.5"
            >
              <path d="M3 5c3-1 6-1 9 1v14c-3-2-6-2-9-1zM21 5c-3-1-6-1-9 1v14c3-2 6-2 9-1z" />
            </svg>
            <div style={{ flex: 1 }}>
              <small style={{ color: '#e8eef8' }}>{t('Información Científica')}</small>
              <div style={{ fontSize: '13px', margin: '6px 0' }}>
                {t('Basado en experimentos de la NASA')}
              </div>
              <a
                style={{ color: '#6fa8ff', fontSize: '13px', cursor: 'pointer' }}
                onClick={() => go('lib')}
              >
                {t('Ver detalles →')}
              </a>
            </div>
            <img src="/assets/nasa-logo-small.png" width="52" alt="NASA" />
          </div>

          {/* Coverage slot */}
          <div className="fgx" style={{ gridColumn: '1 / -1' }}>
            <h3>{t('Cobertura y confianza de estas condiciones')}</h3>
            <p className="fgn0">
              {t(
                'Consulta si existen experimentos para las condiciones actuales. Si no hay datos, la llama se muestra gris rayada: preferimos decir «no sabemos» a adivinar.'
              )}
            </p>
            <button type="button" className="btn" id="cvb" onClick={handleCheckCoverage}>
              {t('Consultar cobertura')}
            </button>
            {covMsg && <p id="cvm">{covMsg}</p>}
            <div className="rw">
              <small>{t('Nivel de confianza')}</small>
              <span>{t('No calculado (campo confidence del backend)')}</span>
            </div>
          </div>
        </div>
      </div>
    </Container>
  );
}