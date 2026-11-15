'use client';

import React, { useRef, useState, useEffect } from 'react';
import { useI18n } from '@/context/I18nContext';

const WASM = 'https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/wasm';
const MODEL = 'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task';
const HOLD_MS = 2000;
const d = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const c01 = (v) => Math.max(0, Math.min(1, v));

const MODES = [
  { k: 'move', ic: '✋', l: 'Mover', h: 'La llama sigue tu palma · puño = suprimir' },
  { k: 'o2', ic: '🤏', l: 'O₂', h: 'Pellizca: más separados = más oxígeno' },
  { k: 'pres', ic: '↕', l: 'Presión', h: 'Sube o baja la mano para cambiar la presión' },
  { k: 'two', ic: '🙌', l: '2 manos', h: 'Izquierda mueve la llama · derecha controla O₂' },
  { k: 'gest', ic: '⚡', l: 'Gestos', h: 'Mano abierta quieta 2 s = pausa · desliza = gravedad' },
];

/** Medidas de una mano (coordenadas espejadas 0..1 + proporciones independientes de la distancia a la cámara). */
const feat = (p) => {
  const size = d(p[0], p[9]) || 1;
  const c = [0, 5, 9, 13, 17].reduce((a, i) => ({ x: a.x + p[i].x / 5, y: a.y + p[i].y / 5 }), { x: 0, y: 0 });
  return { p, x: 1 - c.x, y: c.y, open: [8, 12, 16, 20].reduce((a, i) => a + d(p[i], p[0]), 0) / 4 / size, pinch: d(p[4], p[8]) / size };
};

/**
 * Cámara + gestos. Una sola cámara controla las dos cámaras de combustión.
 * Escribe handRef.current = {x,y,vx,vy,fist,active,lockX,lockY} y llama a los callbacks de la vista.
 */
export default function HandControl({ handRef, o2 = 21, pressure = 1, onO2, onPressure, onPause, onSwipe, onStreamChange }) {
  const { t } = useI18n();
  const [st, setSt] = useState('off'); // off | loading | on
  const [err, setErr] = useState('');
  const [seen, setSeen] = useState(false);
  const [fist, setFist] = useState(false);
  const [mode, setModeState] = useState('move');
  const [hold, setHold] = useState(0);
  const [flash, setFlash] = useState('');
  const vid = useRef(null);
  const cv = useRef(null);
  const stopRef = useRef(() => {});
  const modeRef = useRef('move');
  const cb = useRef({});
  const ft = useRef(null);
  cb.current = { onO2, onPressure, onPause, onSwipe, onStreamChange };

  const setMode = (k) => { modeRef.current = k; setModeState(k); setHold(0); };
  const stop = () => { stopRef.current(); setSt('off'); setSeen(false); setFist(false); setHold(0); cb.current.onStreamChange?.(null); };
  useEffect(() => () => stopRef.current(), []);
  const say = (m) => { if (!m) return; setFlash(m); clearTimeout(ft.current); ft.current = setTimeout(() => setFlash(''), 1500); };

  const start = async () => {
    setSt('loading'); setErr('');
    let raf, lm, stream, step = 'librería';
    try {
      const { HandLandmarker, FilesetResolver } = await import('@mediapipe/tasks-vision');
      step = 'modelo';
      const files = await FilesetResolver.forVisionTasks(WASM);
      const mk = (delegate) => HandLandmarker.createFromOptions(files, { baseOptions: { modelAssetPath: MODEL, delegate }, runningMode: 'VIDEO', numHands: 2 });
      try { lm = await mk('GPU'); } catch (g) { console.warn('GPU no disponible, uso CPU', g); lm = await mk('CPU'); }
      step = 'cámara';
      stream = await navigator.mediaDevices.getUserMedia({ video: true });
      const v = vid.current; v.srcObject = stream; await v.play();
      const ctx = cv.current.getContext('2d');
      cb.current.onStreamChange?.(stream);
      stopRef.current = () => {
        cancelAnimationFrame(raf);
        stream?.getTracks().forEach((k) => k.stop());
        lm?.close();
        if (handRef) handRef.current = null;
        cb.current.onStreamChange?.(null);
      };
      setSt('on');

      let last = -1, prev = null, vx = 0, vy = 0, isFist = false;
      let sO2 = null, sPr = null, lastO2 = null, lastPr = null;
      let t0 = 0, armed = true, hist = [], cool = 0, lastHold = 0, flags = { s: false, f: false };

      const loop = () => {
        raf = requestAnimationFrame(loop);
        if (v.currentTime === last) return;
        last = v.currentTime;
        const now = performance.now();
        const m = modeRef.current;
        const hs = lm.detectForVideo(v, now).landmarks.map(feat);

        // Roles: en "2 manos" la de la izquierda (en pantalla) mueve, la de la derecha controla O₂
        let mover = hs[0] || null, ctrl = mover;
        if (m === 'two') {
          const s = [...hs].sort((a, b) => a.x - b.x);
          mover = s.length > 1 ? s[0] : s[0] && s[0].x < 0.5 ? s[0] : null;
          ctrl = s.length > 1 ? s[s.length - 1] : s[0] && s[0].x >= 0.5 ? s[0] : null;
        }

        // Posición de la llama
        if (mover) {
          if (prev) { const dt = Math.max(0.016, (now - prev.t) / 1000); vx = vx * 0.6 + ((mover.x - prev.x) / dt) * 0.4; vy = vy * 0.6 + ((mover.y - prev.y) / dt) * 0.4; }
          prev = { x: mover.x, y: mover.y, t: now };
          isFist = m === 'move' || m === 'two' ? (isFist ? mover.open < 1.2 : mover.open < 0.95) : false;
          handRef.current = { x: mover.x, y: mover.y, vx, vy, fist: isFist, active: true, lockX: m === 'gest', lockY: m === 'pres' || m === 'gest', landmarks: hs };
        } else { prev = null; vx = vy = 0; isFist = false; if (handRef.current) handRef.current.active = false; }

        // ① Pellizco → oxígeno (0–40 %)
        if (ctrl && (m === 'o2' || m === 'two')) {
          const k = c01((ctrl.pinch - 0.18) / 1.07);
          sO2 = sO2 == null ? k : sO2 + (k - sO2) * 0.35;
          const val = Math.round(sO2 * 40);
          if (val !== lastO2) { lastO2 = val; cb.current.onO2?.(val); }
        } else sO2 = null;

        // ② Altura de la mano → presión (0.1–3.0 atm)
        if (mover && m === 'pres') {
          const k = c01(1 - (mover.y - 0.15) / 0.7);
          sPr = sPr == null ? k : sPr + (k - sPr) * 0.3;
          const val = 1 + Math.round(sPr * 29);
          if (val !== lastPr) { lastPr = val; cb.current.onPressure?.(val); }
        } else sPr = null;

        // ④ Gestos: mano abierta quieta 2 s = pausa · deslizar = cambiar gravedad
        let pct = 0;
        if (m === 'gest' && mover) {
          const open = mover.open > 1.45, still = Math.hypot(vx, vy) < 0.35;
          if (open && still) {
            if (!armed) t0 = 0;
            else { if (!t0) t0 = now; pct = Math.min(1, (now - t0) / HOLD_MS); if (pct >= 1) { say(cb.current.onPause?.() || '⏯ PAUSA'); armed = false; t0 = 0; pct = 0; } }
          } else { t0 = 0; armed = true; }
          hist = hist.filter((h) => now - h.t < 450); hist.push({ t: now, x: mover.x });
          const dx = mover.x - hist[0].x;
          if (mover.open > 1.3 && Math.abs(dx) > 0.38 && now > cool) { say(cb.current.onSwipe?.(dx > 0 ? 1 : -1)); cool = now + 1000; hist = []; }
        } else { t0 = 0; armed = true; hist = []; }
        const hp = Math.round(pct * 20) / 20;
        if (hp !== lastHold) { lastHold = hp; setHold(hp); }

        // Dibujo del esqueleto (cian = mano de control en "2 manos")
        ctx.clearRect(0, 0, 640, 480);
        hs.forEach((h) => {
          ctx.strokeStyle = m === 'two' && h === ctrl && h !== mover ? '#00c2ff' : '#ff7a2e'; ctx.lineWidth = 3;
          HandLandmarker.HAND_CONNECTIONS.forEach(({ start: a, end: b }) => { ctx.beginPath(); ctx.moveTo(h.p[a].x * 640, h.p[a].y * 480); ctx.lineTo(h.p[b].x * 640, h.p[b].y * 480); ctx.stroke(); });
          ctx.fillStyle = '#fff'; h.p.forEach((q) => { ctx.beginPath(); ctx.arc(q.x * 640, q.y * 480, 4, 0, 6.283); ctx.fill(); });
        });
        const found = hs.length > 0;
        if (flags.s !== found) { flags.s = found; setSeen(found); }
        if (flags.f !== isFist) { flags.f = isFist; setFist(isFist); }
      };
      loop();
    } catch (e) {
      cancelAnimationFrame(raf); stream?.getTracks().forEach((k) => k.stop()); lm?.close();
      console.error('HandControl:', step, e);
      setErr(e.name === 'NotAllowedError' ? 'Permiso de cámara denegado' : e.name === 'NotFoundError' ? 'No se encontró cámara' : `Falló en: ${step} · ${e.message || e}`);
      setSt('off');
    }
  };

  const cur = MODES.find((x) => x.k === mode);
  const gauge = mode === 'o2' || mode === 'two'
    ? { l: 'O₂', v: `${o2} %`, w: c01(o2 / 40) }
    : mode === 'pres' ? { l: t('PRESIÓN'), v: `${(+pressure).toFixed(1)} atm`, w: c01(pressure / 3) }
    : mode === 'gest' ? { l: t('PAUSA'), v: hold ? `${Math.round(hold * 2 * 10) / 10} s` : '2 s', w: hold }
    : null;

  return (
    <div className="hcam">
      {st !== 'on' && (
        <button type="button" className="hcb" onClick={start} disabled={st === 'loading'}>
          <span className="hci">✋</span>
          {st === 'loading' ? t('Cargando modelo…') : t('Controlar con la mano')}
        </button>
      )}
      {err && st === 'off' && <small className="hce">{t(err)}</small>}
      <div className="hcp" style={{ display: st === 'on' ? 'block' : 'none' }}>
        <div className={`hcv ${seen ? 'on' : ''} ${fist ? 'fist' : ''}`}>
          <video ref={vid} muted playsInline />
          <canvas ref={cv} width="640" height="480" />
          <i className="hsc" />
          <b className="hk a" /><b className="hk b" /><b className="hk c" /><b className="hk d" />
          {flash && <div className="hcf">{flash}</div>}
        </div>
        <div className="hcs">
          <span className={`hcd ${seen ? 'ok' : ''}`} />
          <b>{!seen ? t('BUSCANDO MANO…') : fist ? t('✊ PUÑO · SUPRESIÓN') : t('🖐 MANO DETECTADA')}</b>
          <button type="button" onClick={stop} aria-label="Apagar cámara">✕</button>
        </div>
        <div className="hcm">
          {MODES.map((x) => (
            <button type="button" key={x.k} className={mode === x.k ? 'on' : ''} onClick={() => setMode(x.k)} title={t(x.h)}>
              <span>{x.ic}</span>{t(x.l)}
            </button>
          ))}
        </div>
        <div className="hch">{t(cur.h)}</div>
        {gauge && (
          <div className="hcg">
            <small>{gauge.l}</small>
            <div><i style={{ width: gauge.w * 100 + '%' }} /></div>
            <b>{gauge.v}</b>
          </div>
        )}
      </div>
    </div>
  );
}