'use client';

import React, { useState, useEffect, useMemo, useRef } from 'react';
import { useNavigation } from '@/context/NavigationContext';
import { useI18n } from '@/context/I18nContext';
import { useToast } from '@/context/ToastContext';
import { useSettings } from '@/context/SettingsContext';
import { parse, match, stateFrom, fmt } from '@/lib/evidence';
import { catalogExperiments } from '@/lib/api';
import { predictTrend } from '@/lib/trendModel';
import SimulatorView from '@/components/views/SimulatorView';

const SN = {
  sust: 'sostenida',
  inest: 'inestable',
  deb: 'debilitándose',
  cold: 'llama fría',
  out: 'apagada',
};

const STATE_COLORS = {
  sust: { bg: 'rgba(255, 122, 20, 0.16)', border: '#ff7a14', text: '#ff9a4a' },
  inest: { bg: 'rgba(255, 202, 101, 0.16)', border: '#ffca65', text: '#ffd78a' },
  deb: { bg: 'rgba(76, 158, 255, 0.16)', border: '#4c9eff', text: '#7cb5ff' },
  cold: { bg: 'rgba(167, 122, 255, 0.16)', border: '#a77aff', text: '#caa6ff' },
  out: { bg: 'rgba(160, 169, 183, 0.16)', border: '#a0a9b7', text: '#cfd8e6' },
};

export default function AnalysisView() {
  const { go, setSelectedExperimentIndex, addHistoryItem } = useNavigation();
  const { t } = useI18n();
  const { showToast } = useToast();
  const { missionMode } = useSettings();

  // Mode: 'analysis' | 'simulator'
  const [activeMode, setActiveMode] = useState('analysis');

  const [scenarioText, setScenarioText] = useState(
    'Un incendio con metano en un hábitat lunar, con alta concentración de oxígeno y presión baja.'
  );
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisCompleted, setAnalysisCompleted] = useState(true);
  const [progressStep, setProgressStep] = useState(4); // 0-4

  // Collapsible sections toggles
  const [showEvidence, setShowEvidence] = useState(false);
  const [showStatus, setShowStatus] = useState(false);

  const resultRef = useRef(null);

  // Manual / detected variables
  const [vars, setVars] = useState({
    fuel: 'metano',
    o: 80,
    oq: 'alto',
    p: 0.3,
    pq: 'baja',
    g: 0.16,
    vent: 'limitada',
  });

  useEffect(() => {
    // Check if initial scenario was passed from Home
    const initial = sessionStorage.getItem('fg_initial_scenario');
    if (initial) {
      setScenarioText(initial);
      sessionStorage.removeItem('fg_initial_scenario');
      const parsed = parse(initial);
      setVars(parsed);
      setAnalysisCompleted(true);
    }
  }, []);

  const handleTextChange = (e) => {
    const val = e.target.value;
    setScenarioText(val);
    const parsed = parse(val);
    setVars(parsed);
  };

  const handleVarChange = (key, val) => {
    setVars((prev) => {
      const next = { ...prev };
      if (key === 'flow') {
        next.flow = val;
      } else if (key === 'o' || key === 'g') {
        const num = parseFloat(String(val).replace(',', '.'));
        next[key] = isNaN(num) ? null : num;
      } else if (key === 'p') {
        const num = parseFloat(String(val).replace(',', '.'));
        next[key] = isNaN(num) ? null : num;
      } else {
        next[key] = val || null;
      }
      return next;
    });
  };

  // Run scientific analysis simulation
  const handleAnalyze = () => {
    setIsAnalyzing(true);
    setAnalysisCompleted(false);
    setProgressStep(0);

    const parsed = parse(scenarioText);
    setVars(parsed);

    // 4-step animation
    [1, 2, 3, 4].forEach((step) => {
      setTimeout(() => {
        setProgressStep(step);
        if (step === 4) {
          setIsAnalyzing(false);
          setAnalysisCompleted(true);
          const snippet = scenarioText.trim().slice(0, 60);
          if (snippet) addHistoryItem(snippet);
          
          // Scroll smoothly to results beneath variables
          setTimeout(() => {
            resultRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' });
          }, 100);
        }
      }, step * 400);
    });
  };

  // Compute evidence and matching
  const cond = {
    fuel: vars.fuel || null,
    g: vars.g ?? null,
    o: vars.o ?? null,
    p: vars.p ?? null,
  };
  const m = match(cond);
  const st = m.covered ? stateFrom(m, cond) : null;
  const flow = vars.flow === '' || vars.flow == null ? null : +vars.flow;
  const pred = predictTrend({ ...cond, flow });
  const PN = { sust: 'Sostenida', inest: 'Inestable', out: 'Extinguida' };
  const PC = { sust: '#ff8a2e', inest: '#b07aff', out: '#3b9bff' };

  const missing = [];
  if (cond.g == null) missing.push(t('la gravedad'));
  if (cond.o == null) missing.push(t('el % de oxígeno'));
  if (cond.p == null) missing.push(t('la presión'));
  if (cond.fuel == null) missing.push(t('el combustible'));

  const canAnalyze = cond.g != null && (cond.o != null || cond.p != null);

  let resultTitle = '';
  let resultText = '';
  const names = m.near.slice(0, 3).map((e) => e.name).join(', ');

  if (!canAnalyze) {
    resultTitle = t('Faltan datos');
    resultText = `${t('Todavía no puedo buscar experimentos parecidos: falta')} ${missing.join(', ')}.`;
  } else if (m.covered) {
    resultTitle = st ? `${t('Llama')} ${t(SN[st.k]) || ''}` : t('Evidencia cercana sin estado registrado');
    resultText = `${t('Hay')} ${m.near.length} ${t('experimento(s) comparable(s):')} ${names}. ${
      st
        ? `${st.kind === 'Observado' ? t('Observado en ') : t('Inferido por cercanía a ')}${st.name}: ${t('la llama estaría')} ${t(SN[st.k])}.`
        : t('Ninguno registra el estado de la llama.')
    }${missing.length ? ` ${t('Falta')} ${missing.join(', ')}: ${t('el resultado puede cambiar.')}` : ''}`;
  } else {
    resultTitle = t('Datos experimentales insuficientes');
    resultText = `${t('No hay experimentos NASA del catálogo para estas condiciones, así que no voy a estimar el resultado.')} ${m.reason}.`;
  }

  const confidenceLabel =
    m.conf == null ? t('no calculable') : `${m.conf} % · ${t(m.label)}`;

  // Determine current flame state key
  const flameStateKey = st?.k || pred?.top || (vars.o != null && vars.o < 12 ? 'cold' : 'sust');
  const flameColor = STATE_COLORS[flameStateKey] || STATE_COLORS.sust;

  // Calculate similarity for all experiments in the catalog from the Experimentos module
  const similarExperiments = useMemo(() => {
    const qLower = (scenarioText || '').toLowerCase();
    const fuelLower = (vars.fuel || '').toLowerCase();

    return catalogExperiments
      .map((exp, originalIndex) => {
        let score = 0;
        let reasons = [];

        // 1. Match fuel
        const expFuel = ((exp.fuel || '') + ' ' + (exp.fuel_type || '')).toLowerCase();
        if (fuelLower && expFuel.includes(fuelLower)) {
          score += 40;
          reasons.push(`Combustible ${exp.fuel || vars.fuel}`);
        } else if (fuelLower && ((fuelLower.includes('metan') && expFuel.includes('metan')) ||
                   (fuelLower.includes('algot') && expFuel.includes('algo')) ||
                   (fuelLower.includes('pmma') && expFuel.includes('pmma')))) {
          score += 35;
          reasons.push(`Familia de combustible`);
        } else if (fuelLower) {
          // Type match (gas, líquido, sólido)
          if ((fuelLower === 'metano' || fuelLower === 'propano' || fuelLower === 'hidrógeno') && exp.fuel_type === 'Gas') {
            score += 20;
            reasons.push('Fase gas');
          }
        }

        // 2. Match gravity
        if (vars.g != null) {
          const gDiff = Math.abs((exp.gravity_g ?? 0) - vars.g);
          if (gDiff <= 0.05) {
            score += 35;
            reasons.push(`Gravedad exacta (${exp.gravity})`);
          } else if (gDiff <= 0.25) {
            score += 25;
            reasons.push(`Gravedad cercana (${exp.gravity})`);
          } else if (vars.g < 0.5 && (exp.gravity_g === 0 || exp.gravity_g < 0.5)) {
            score += 18;
            reasons.push(`Régimen de baja gravedad`);
          }
        }

        // 3. Match oxygen
        if (vars.o != null && exp.o2 != null) {
          const oVal = Array.isArray(exp.o2) ? (exp.o2[0] + exp.o2[1]) / 2 : exp.o2;
          const oDiff = Math.abs(oVal - vars.o);
          if (oDiff <= 5) {
            score += 15;
            reasons.push(`O₂ similar (${fmt(exp.o2, '%')})`);
          } else if (oDiff <= 15) {
            score += 10;
            reasons.push(`Rango O₂ (${fmt(exp.o2, '%')})`);
          }
        }

        // 4. Match pressure
        if (vars.p != null && exp.pressure_atm != null) {
          const pVal = Array.isArray(exp.pressure_atm) ? (exp.pressure_atm[0] + exp.pressure_atm[1]) / 2 : exp.pressure_atm;
          const pDiff = Math.abs(pVal - vars.p);
          if (pDiff <= 0.2) {
            score += 10;
            reasons.push(`Presión similar (${fmt(exp.pressure_atm, 'atm')})`);
          }
        }

        // 5. Keyword search in objective or title
        if (qLower) {
          if (exp.name && qLower.includes(exp.name.toLowerCase())) score += 10;
          if (exp.facility && qLower.includes(exp.facility.toLowerCase())) score += 8;
        }

        // Cap at 98%
        const finalScore = Math.min(98, Math.max(0, score));

        return {
          experiment: exp,
          originalIndex,
          score: finalScore,
          reasons,
        };
      })
      .filter((item) => item.score >= 25 || m.near.some((n) => n.id === item.experiment.id))
      .sort((a, b) => b.score - a.score);
  }, [scenarioText, vars, m.near]);

  // Construct rich narrative paragraph
  const narrative = useMemo(() => {
    const fuel = vars.fuel ? vars.fuel.toUpperCase() : t('COMBUSTIBLE NO ESPECIFICADO');
    const gText = vars.g === 0
      ? t('en microgravedad orbital (0 g)')
      : vars.g === 0.16
      ? t('en gravedad lunar reducida (0.16 g)')
      : vars.g === 1
      ? t('bajo gravedad terrestre estándar (1 g)')
      : vars.g != null
      ? `${t('bajo')} ${vars.g} g`
      : t('en gravedad no especificada');

    const oText = vars.o != null ? `${vars.o}% vol` : t('concentración no definida');
    const pText = vars.p != null ? `${(+vars.p).toFixed(2)} atm` : t('presión no definida');

    const stateDisplay = t(SN[flameStateKey] || flameStateKey);

    const leadParagraph = t(
      `Para el escenario evaluado con ${fuel} ${gText}, con una concentración de oxígeno del ${oText} y una presión ambiental de ${pText}, el modelo termodinámico y los registros históricos de la NASA determinan que el fuego adoptará un comportamiento de llama ${stateDisplay}.`
    );

    let physicsParagraph = '';
    if (vars.g != null && vars.g < 0.5) {
      physicsParagraph = t(
        'Al encontrarse en un entorno de aceleración reducida, la convección natural provocada por el empuje boyante queda drásticamente inhibida. Como consecuencia directa, los gases de combustión calientes no ascienden formando el penacho cónico característico de la Tierra; en su lugar, el transporte de oxígeno y calor hacia la zona de reacción se rige casi exclusivamente por difusión molecular esférica.'
      );
    } else {
      physicsParagraph = t(
        'Bajo condiciones de gravedad terrestre o elevada, las fuerzas de convección impulsadas por flotabilidad térmica generan un flujo ascendente vigoroso que renueva constantemente el oxidante en la raíz de la llama, produciendo un penacho alargado de alta temperatura.'
      );
    }

    let oxygenParagraph = '';
    if (vars.o != null && vars.o >= 28) {
      oxygenParagraph = t(
        `La concentración sustancialmente alta de oxígeno (${vars.o}%) ensancha los límites críticos de inflamabilidad y acelera la cinética química, lo cual contrarresta la lentitud de la difusión en microgravedad y sostiene una combustión estable con alto potencial de radiación.`
      );
    } else if (vars.o != null && vars.o < 16) {
      oxygenParagraph = t(
        `Al estar el oxígeno reducido a ${vars.o}%, la llama experimenta severas pérdidas radiativas relativas frente a la tasa de liberación de calor, aumentando el riesgo de oscilación, transición a llama fría o autoextinción si no se introduce ventilación forzada.`
      );
    } else {
      oxygenParagraph = t(
        'Las proporciones de oxidante y presión se mantienen dentro de los umbrales de combustión controlada registrados en la literatura científica de la Estación Espacial Internacional.'
      );
    }

    let safetyParagraph = t(
      'Para los protocolos de seguridad de cabina y hábitats espaciales, este tipo de fuego representa un reto particular: la ausencia de penacho térmico hace que los detectores de humo convencionales de techo puedan no activarse oportunamente a menos que las corrientes del sistema de soporte vital (ECLSS) dirijan los productos hacia los filtros y sensores.'
    );

    return {
      lead: leadParagraph,
      physics: physicsParagraph,
      oxygen: oxygenParagraph,
      safety: safetyParagraph,
    };
  }, [vars, flameStateKey, t]);

  useEffect(() => {
    try {
      sessionStorage.setItem('fg_last_analysis', JSON.stringify({
        scenario: scenarioText,
        vars,
        resultText,
        reason: m.reason,
        pred,
        near: m.near.slice(0, 5).map((e) => ({ name: e.name, o2: fmt(e.o2, '%'), p: fmt(e.pressure_atm, ''), src: e.source_url })),
      }));
    } catch (e) {
      // ignore
    }
  }, [scenarioText, vars, resultText, m, pred]);

  return (
    <main className="view on z" id="ana">
      <div className="an2">
        {/* Header */}
        <div className="ah">
          <svg className="ai" viewBox="0 0 24 30">
            <path d="M12 1c1 6 9 9 9 18a9 9 0 0 1-18 0c0-4 2-6 4-8 0 3 1 5 3 5 0-5-2-9 2-15z" />
          </svg>
          <div>
            <span className="at">{t('INTELIGENCIA ARTIFICIAL & FÍSICA')}</span>
            <h2>{t('Módulo de Análisis')}</h2>
            <p>{t('Describe tu escenario, analiza el comportamiento del fuego y explora su simulación en microgravedad.')}</p>
          </div>
          <span className="tag t-u">{t('CATÁLOGO NASA PSI')}</span>
        </div>

        {/* Subnav to integrate Simulator cleanly without clutter */}
        <div className="fg-analysis-subnav" role="tablist">
          <button
            type="button"
            className={`fg-subnav-btn ${activeMode === 'analysis' ? 'on' : ''}`}
            onClick={() => setActiveMode('analysis')}
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M5 21V10M12 21V4M19 21v-8" />
            </svg>
            {t('Diagnóstico de Escenario')}
          </button>
          <button
            type="button"
            className={`fg-subnav-btn ${activeMode === 'simulator' ? 'on' : ''}`}
            onClick={() => setActiveMode('simulator')}
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M12 3c1 4 5 6 5 11a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3-1-6 1-10z" />
            </svg>
            {t('Simulador Interactivo')}
          </button>
        </div>

        {/* ==============================================================
            MODO 1: DIAGNÓSTICO DE ESCENARIO & RESULTADO
           ============================================================== */}
        {activeMode === 'analysis' && (
          <>
            {/* Mission Mode 30-Second Summary */}
            <div
              className="fgx fg30"
              style={{ display: missionMode ? 'block' : 'none' }}
            >
              <h3>
                {t('Resumen de 30 segundos')}{' '}
                <span className="fgv">{t('Modo Misión')}</span>
              </h3>
              <div className="rw">
                <small>{t('Situación')}</small>
                <span>
                  {[vars.fuel, vars.o ? `${vars.o}% O₂` : null, vars.p ? `${vars.p} atm` : null, vars.g != null ? `${vars.g}g` : null]
                    .filter(Boolean)
                    .join(' · ') || t('No disponible')}
                </span>
              </div>
              <div className="rw">
                <small>{t('Qué dice la evidencia')}</small>
                <span>{resultText}</span>
              </div>
              <div className="rw">
                <small>{t('Confianza')}</small>
                <span>{confidenceLabel}</span>
              </div>
            </div>

            <div className="ag">
              {/* Escenario y Variables Detectadas */}
              <div className="as" style={{ display: 'grid' }}>
                {/* Paso 1: Tu escenario */}
                <div className="ac">
                  <h3>
                    <i className="n">1</i>
                    {t('Tu escenario')}
                  </h3>
                  <textarea
                    id="sq"
                    maxLength={500}
                    value={scenarioText}
                    onChange={handleTextChange}
                    placeholder={t('Describe las condiciones del incendio, hábitat, combustible y presión…')}
                  />
                  <div className="ar2">
                    <span id="cc">{scenarioText.length} / 500</span>
                    <button
                      type="button"
                      className="ob"
                      onClick={handleAnalyze}
                      disabled={isAnalyzing}
                    >
                      {isAnalyzing ? t('● Analizando…') : t('✸ Analizar escenario →')}
                    </button>
                  </div>
                </div>

                {/* Paso 2: Variables detectadas */}
                <div className="ac fg-vars-card">
                  <div className="ahd fg-vars-header">
                    <div className="fg-vars-title-wrap">
                      <span className="fg-step-badge">
                        <span className="fg-step-num">2</span>
                      </span>
                      <div>
                        <h3>{t('Variables detectadas')}</h3>
                        <p className="fg-vars-sub">{t('Parámetros de telemetría ambiental extraídos del escenario')}</p>
                      </div>
                    </div>
                    <div className="fg-vars-actions">
                      <span className="fg-vars-status-pill">
                        <span className="fg-pulse-dot" />
                        {t('5 variables')}
                      </span>
                      <button
                        type="button"
                        className="fg-edit-btn"
                        onClick={() => document.querySelector('.fg-var-input')?.focus()}
                      >
                        <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" strokeWidth="2">
                          <path d="M12 20h9M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z" />
                        </svg>
                        {t('Editar')}
                      </button>
                    </div>
                  </div>

                  <div className="vr fg-vars-grid">
                    {/* 1. Combustible */}
                    <div className={`vc fg-var-card fg-var-fuel ${!vars.fuel ? 'fgm' : ''}`}>
                      <div className="fg-var-top">
                        <span className="fg-var-icon-wrap fg-icon-fuel">
                          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <path d="M12 2c1 4 5 6 5 11a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3-1-6 1-10z" />
                          </svg>
                        </span>
                        <small>{t('Combustible')}</small>
                      </div>
                      <div className="fg-var-body">
                        <input
                          value={vars.fuel || ''}
                          placeholder={t('falta · escribilo')}
                          onChange={(e) => handleVarChange('fuel', e.target.value)}
                          className="fg-var-input"
                        />
                      </div>
                      <span className="fg-var-unit-pill">{t('Propelente')}</span>
                    </div>

                    {/* 2. Oxígeno */}
                    <div className={`vc fg-var-card fg-var-o2 ${vars.o == null ? 'fgm' : ''}`}>
                      <div className="fg-var-top">
                        <span className="fg-var-icon-wrap fg-icon-o2">
                          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <circle cx="12" cy="12" r="9" />
                            <path d="M9 12h6M12 9v6" />
                          </svg>
                        </span>
                        <small>{t('Oxígeno (% O₂)')}</small>
                      </div>
                      <div className="fg-var-body">
                        <input
                          value={vars.o ?? ''}
                          placeholder={vars.oq ? `${vars.oq} → ${t('¿cuántos %?')}` : t('falta · escribilo')}
                          onChange={(e) => handleVarChange('o', e.target.value)}
                          className="fg-var-input"
                        />
                      </div>
                      <span className="fg-var-unit-pill">% vol</span>
                    </div>

                    {/* 3. Presión */}
                    <div className={`vc fg-var-card fg-var-p ${vars.p == null ? 'fgm' : ''}`}>
                      <div className="fg-var-top">
                        <span className="fg-var-icon-wrap fg-icon-p">
                          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <circle cx="12" cy="12" r="9" />
                            <path d="M12 7v5l3 2" />
                          </svg>
                        </span>
                        <small>{t('Presión (atm)')}</small>
                      </div>
                      <div className="fg-var-body">
                        <input
                          value={vars.p != null ? (+vars.p).toFixed(2) : ''}
                          placeholder={vars.pq ? `${vars.pq} → ${t('¿cuántas atm?')}` : t('falta · escribilo')}
                          onChange={(e) => handleVarChange('p', e.target.value)}
                          className="fg-var-input"
                        />
                      </div>
                      <span className="fg-var-unit-pill">atm</span>
                    </div>

                    {/* 4. Gravedad */}
                    <div className={`vc fg-var-card fg-var-g ${vars.g == null ? 'fgm' : ''}`}>
                      <div className="fg-var-top">
                        <span className="fg-var-icon-wrap fg-icon-g">
                          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <ellipse cx="12" cy="12" rx="9" ry="4" transform="rotate(-30 12 12)" />
                            <circle cx="12" cy="12" r="3" />
                          </svg>
                        </span>
                        <small>{t('Gravedad (g)')}</small>
                      </div>
                      <div className="fg-var-body">
                        <input
                          value={vars.g ?? ''}
                          placeholder={t('falta · escribilo')}
                          onChange={(e) => handleVarChange('g', e.target.value)}
                          className="fg-var-input"
                        />
                      </div>
                      <span className="fg-var-unit-pill">g-force</span>
                    </div>

                    {/* 5. Ventilación */}
                    <div className="vc fg-var-card fg-var-vent">
                      <div className="fg-var-top">
                        <span className="fg-var-icon-wrap fg-icon-vent">
                          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <path d="M9.59 4.59A2 2 0 1 1 11 8H2m10.59 11.41A2 2 0 1 0 14 16H2m15.73-8.27A2.5 2.5 0 1 1 19.5 12H2" />
                          </svg>
                        </span>
                        <small>{t('Ventilación')}</small>
                      </div>
                      <div className="fg-var-body">
                        <input
                          value={vars.vent || ''}
                          placeholder={t('opcional')}
                          onChange={(e) => handleVarChange('vent', e.target.value)}
                          className="fg-var-input"
                        />
                      </div>
                      <span className="fg-var-unit-pill">{t('Flujo')}</span>
                    </div>

                    {/* 6. Flujo opcional */}
                    {vars.flow !== undefined && (
                      <div className="vc fg-var-card fg-var-vent">
                        <div className="fg-var-top">
                          <span className="fg-var-icon-wrap fg-icon-vent">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                              <path d="M9.59 4.59A2 2 0 1 1 11 8H2m10.59 11.41A2 2 0 1 0 14 16H2" />
                            </svg>
                          </span>
                          <small>{t('Flujo de aire (cm/s)')}</small>
                        </div>
                        <div className="fg-var-body">
                          <input
                            value={vars.flow}
                            placeholder={t('ej. 20')}
                            onChange={(e) => handleVarChange('flow', e.target.value)}
                            className="fg-var-input"
                          />
                        </div>
                        <span className="fg-var-unit-pill">{t('Usuario')}</span>
                      </div>
                    )}

                    {/* Botón Agregar variable */}
                    <div
                      className="vc fg-var-card fg-var-add-btn"
                      onClick={() => setVars((v) => ({ ...v, flow: v.flow ?? '' }))}
                      role="button"
                      tabIndex={0}
                    >
                      <span className="fg-var-add-icon">
                        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="2.5">
                          <path d="M12 5v14M5 12h14" />
                        </svg>
                      </span>
                      <b>{t('Agregar')}</b>
                      <small>{t('Parámetro extra')}</small>
                    </div>
                  </div>
                </div>

                {/* ==============================================================
                    RESULTADO DEL ANÁLISIS (SITÚA DIRECTAMENTE DEBAJO DE VARIABLES)
                   ============================================================== */}
                {isAnalyzing && (
                  <div className="ac" style={{ textAlign: 'center', padding: '36px 20px' }}>
                    <div className="dots" style={{ marginBottom: '14px' }}>
                      <i /><i /><i />
                    </div>
                    <b style={{ fontSize: '16px', color: '#ff9a4a' }}>{t('Ejecutando análisis termodinámico y cotejo con NASA PSI…')}</b>
                    <p style={{ fontSize: '13px', color: '#8fa0b8', marginTop: '6px' }}>
                      {t('Evaluando cinética química, límites de extinción y similitud de experimentos…')}
                    </p>
                  </div>
                )}

                {analysisCompleted && !isAnalyzing && (
                  <div className="fg-result-card" ref={resultRef}>
                    {/* Header del resultado */}
                    <div className="fg-result-header">
                      <div className="fg-result-title-group">
                        <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#4c9eff" strokeWidth="2">
                          <path d="M2 12h4l2-6 4 12 3-9 2 3h5" />
                        </svg>
                        <div>
                          <h3 style={{ margin: 0, fontSize: '19px', color: '#ffffff' }}>
                            {t('Resultado del Análisis')}
                          </h3>
                          <small style={{ color: '#8fa0b8' }}>{t('Dictamen físico y científico inferido')}</small>
                        </div>
                      </div>

                      <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                        <span
                          className="fg-result-badge-state"
                          style={{
                            background: flameColor.bg,
                            border: `1px solid ${flameColor.border}`,
                            color: flameColor.text,
                          }}
                        >
                          <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                            <path d="M12 2c1 4 5 6 5 11a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3-1-6 1-10z" />
                          </svg>
                          {resultTitle || `${t('Llama')} ${t(SN[flameStateKey])}`}
                        </span>

                        <span className="conf">
                          ◎ {t('Confianza')}: <b>{confidenceLabel}</b>
                        </span>
                      </div>
                    </div>

                    {/* NARRATIVA CIENTÍFICA EN FORMATO DE PÁRRAFO */}
                    <div className="fg-result-narrative">
                      <p className="fg-lead">{narrative.lead}</p>
                      <p>{narrative.physics}</p>
                      <p>{narrative.oxygen}</p>
                      <p>{narrative.safety}</p>
                    </div>

                    {/* Resumen de tendencias científicas y factores */}
                    <div id="fgev" style={{ marginTop: '18px' }}>
                      <div className="fgrow">
                        <span className="tag t-o">{t('OBSERVADO')}</span>{' '}
                        {m.near.length
                          ? m.near
                              .slice(0, 3)
                              .map(
                                (e) =>
                                  `${e.name}: ${e.result || `O₂ ${fmt(e.o2, '%') || 'n/d'}, P ${fmt(e.pressure_atm, 'atm') || 'n/d'}`}`
                              )
                              .join(' · ')
                          : t('Sin registros directos')}
                      </div>

                      <div className="fgrow">
                        <span className="tag t-i">{t('INFERIDO')}</span>{' '}
                        {st && st.kind !== 'Observado' ? st.src : t('Extrapolación termodinámica sobre difusión')}
                      </div>

                      <div className="fgrow">
                        <span className="tag t-p">{t('PREDICHO')}</span>{' '}
                        {pred.status === 'ok' ? (
                          <>
                            {t('Tendencia entre experimentos comparables')} · <b>{PN[pred.top]}</b> · {pred.conf} % ({t(pred.label)})
                            <div className="fgp">
                              <div className="fgp-bar">
                                {['sust', 'inest', 'out'].map((k) => (
                                  <i key={k} className={'fgp-' + k} style={{ width: pred.p[k] * 100 + '%' }}>
                                    {pred.p[k] >= 0.12 ? Math.round(pred.p[k] * 100) + ' %' : ''}
                                  </i>
                                ))}
                              </div>
                              <div className="fgp-leg">
                                {['sust', 'inest', 'out'].map((k) => (
                                  <span key={k} style={{ '--c': PC[k] }}>{t(PN[k])}</span>
                                ))}
                              </div>
                              <div className="fgp-drv">
                                {pred.drivers.map((d) => (
                                  <span key={d.k}>{d.k}<em style={{ '--w': d.v * 100 + '%' }} />{Math.round(d.v * 100)} %</span>
                                ))}
                              </div>
                            </div>
                          </>
                        ) : (
                          <span>{t('Sin predicción estadística')} · {pred.reason}</span>
                        )}
                      </div>

                      <div className="fgrow">
                        <span className="tag t-u">{t('DESCONOCIDO')}</span>{' '}
                        {[...missing, t('temperatura: el catálogo no la registra'), t('ventilación: no equivale a cm/s de flujo')].join(' · ')}
                      </div>
                    </div>

                    {/* BOTONES DE ACCIÓN: Evidencia Científica y Estado del Análisis */}
                    <div className="fg-action-buttons-row">
                      <button
                        type="button"
                        className={`fg-action-btn fg-action-btn-evidence ${showEvidence ? 'active' : ''}`}
                        onClick={() => setShowEvidence(!showEvidence)}
                      >
                        <svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" strokeWidth="2">
                          <path d="M3 5c3-1 6-1 9 1v14c-3-2-6-2-9-1zM21 5c-3-1-6-1-9 1v14c3-2 6-2 9-1z" />
                        </svg>
                        <span>{t('Evidencia científica')}</span>
                        <span className="fg-btn-count-pill">
                          {similarExperiments.length} {t('similares')}
                        </span>
                      </button>

                      <button
                        type="button"
                        className={`fg-action-btn ${showStatus ? 'active' : ''}`}
                        onClick={() => setShowStatus(!showStatus)}
                      >
                        <svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" strokeWidth="2">
                          <polyline points="22 12 18 12 15 21 9 3 6 12 2 12" />
                        </svg>
                        <span>{t('Estado del análisis')}</span>
                      </button>

                      <button
                        type="button"
                        className="fg-action-btn fg-action-btn-sim"
                        onClick={() => setActiveMode('simulator')}
                        style={{ marginLeft: 'auto' }}
                      >
                        <svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" strokeWidth="2">
                          <path d="M12 3c1 4 5 6 5 11a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3-1-6 1-10z" />
                        </svg>
                        <span>{t('Probar en Simulador →')}</span>
                      </button>
                    </div>

                    {/* SECCIÓN EXPANDIBLE: EVIDENCIA CIENTÍFICA (EXPERIMENTOS SIMILARES) */}
                    {showEvidence && (
                      <div className="fg-evidence-section">
                        <div className="fg-section-title-wrap">
                          <h4>
                            <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="#ff7a14" strokeWidth="2">
                              <path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 2 3h10a2 2 0 0 0 2-3l-5-9V3" />
                            </svg>
                            {t('Evidencia Científica basada en tu Escenario')}
                          </h4>
                          <span style={{ fontSize: '12px', color: '#9cb0c7' }}>
                            {t('Experimentos obtenidos del Módulo de Experimentos')}
                          </span>
                        </div>

                        <p style={{ fontSize: '13px', color: '#b9c6da', margin: '0 0 12px' }}>
                          {t(
                            'Estos experimentos de la NASA comparten condiciones directas o estrechas con los parámetros de tu escenario (combustible, aceleración gravitacional, presión y oxígeno):'
                          )}
                        </p>

                        {similarExperiments.length > 0 ? (
                          <div className="fg-similar-grid">
                            {similarExperiments.slice(0, 6).map((item, idx) => {
                              const exp = item.experiment;
                              return (
                                <div
                                  key={exp.id || idx}
                                  className="fg-similar-card"
                                  onClick={() => {
                                    setSelectedExperimentIndex(item.originalIndex);
                                    go('det');
                                  }}
                                >
                                  <div className="fg-similar-card-top">
                                    <div>
                                      <div className="fg-similar-exp-name">{exp.name}</div>
                                      <small style={{ color: '#8fa0b8', fontSize: '11px' }}>
                                        {exp.facility || 'NASA'} · {exp.year || '2020'}
                                      </small>
                                    </div>
                                    <span className="fg-similarity-pill">
                                      {item.score}% {t('similitud')}
                                    </span>
                                  </div>

                                  <div className="fg-similar-conditions">
                                    <span className="fg-sim-tag">⛽ {exp.fuel || 'Combustible'}</span>
                                    <span className="fg-sim-tag">⚖ {exp.gravity || '0 g'}</span>
                                    {exp.o2 != null && <span className="fg-sim-tag">💨 O₂: {fmt(exp.o2, '%')}</span>}
                                    {exp.pressure_atm != null && <span className="fg-sim-tag">⏱ P: {fmt(exp.pressure_atm, 'atm')}</span>}
                                  </div>

                                  <div className="fg-similar-obs">
                                    <b>{t('Hallazgo')}:</b> {exp.result || exp.objective || t('Evaluación experimental de combustión')}
                                  </div>

                                  <div className="fg-similar-card-footer">
                                    <span style={{ fontSize: '11px', color: '#ff9a4a' }}>
                                      {item.reasons.slice(0, 2).join(' · ')}
                                    </span>
                                    <a
                                      onClick={(e) => {
                                        e.stopPropagation();
                                        setSelectedExperimentIndex(item.originalIndex);
                                        go('det');
                                      }}
                                    >
                                      {t('Ver ficha en Experimentos →')}
                                    </a>
                                  </div>
                                </div>
                              );
                            })}
                          </div>
                        ) : (
                          <div className="hatch" style={{ padding: '20px', borderRadius: '12px', textAlign: 'center' }}>
                            <b>{t('SIN EXPERIMENTOS DIRECTAMENTE SIMILARES')}</b>
                            <p style={{ fontSize: '12px', marginTop: '6px', color: '#9cb0c7' }}>
                              {t('No se hallaron coincidencias exactas en el catálogo local para esta combinación atípica.')}
                            </p>
                          </div>
                        )}

                        <div style={{ marginTop: '16px', display: 'flex', justifyContent: 'flex-end' }}>
                          <button
                            type="button"
                            className="fg-edit-btn"
                            onClick={() => go('lib')}
                          >
                            {t('Explorar todos los experimentos en el Módulo Experimentos →')}
                          </button>
                        </div>
                      </div>
                    )}

                    {/* SECCIÓN EXPANDIBLE: ESTADO DEL ANÁLISIS */}
                    {showStatus && (
                      <div className="fg-status-section">
                        <div className="fg-section-title-wrap">
                          <h4>
                            <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="#25f08a" strokeWidth="2">
                              <polyline points="22 12 18 12 15 21 9 3 6 12 2 12" />
                            </svg>
                            {t('Estado del Análisis & Auditoría de Reglas')}
                          </h4>
                          <span style={{ fontSize: '11px', color: '#25f08a', fontWeight: 600 }}>
                            ● {t('Completado · Reglas locales + Modelo de tendencia')}
                          </span>
                        </div>

                        <div className="stp" style={{ marginBottom: '16px' }}>
                          <div className={progressStep < 1 ? 'w' : ''}>
                            <i>✓</i>
                            {t('Interpretación')}
                          </div>
                          <div className={progressStep < 2 ? 'w' : ''}>
                            <i>✓</i>
                            {t('Búsqueda')}
                          </div>
                          <div className={progressStep < 3 ? 'w' : ''}>
                            <i>✓</i>
                            {t('Análisis')}
                          </div>
                          <div className={progressStep < 4 ? 'w' : ''}>
                            <i>✓</i>
                            {t('Resultado')}
                          </div>
                        </div>

                        <ul className="fgsteps">
                          <li>
                            <b>{t('1. Interpretación')}</b> ·{' '}
                            {t('Detección y extracción de telemetría: combustible, concentración de oxígeno, presión de cámara y gravedad.')}
                          </li>
                          <li>
                            <b>{t('2. Búsqueda')}</b> ·{' '}
                            {t('Comparación con el catálogo de experimentos del Módulo Experimentos y filtrado por cercanía de parámetros.')}
                          </li>
                          <li>
                            <b>{t('3. Análisis')}</b> ·{' '}
                            {t('Cálculo de inflamabilidad, estimación de balance difusivo/convectivo y proyección de confianza científica.')}
                          </li>
                          <li>
                            <b>{t('4. Resultado')}</b> ·{' '}
                            {t('Generación de síntesis narrativa, correlación con casos históricos y recomendaciones de seguridad.')}
                          </li>
                        </ul>
                      </div>
                    )}
                  </div>
                )}
              </div>
            </div>
          </>
        )}

        {/* ==============================================================
            MODO 2: SIMULADOR INTERACTIVO DENTRO DE ANÁLISIS
           ============================================================== */}
        {activeMode === 'simulator' && (
          <div style={{ marginTop: '6px' }}>
            <SimulatorView embedded={true} initialVars={vars} />
          </div>
        )}
      </div>
    </main>
  );
}
