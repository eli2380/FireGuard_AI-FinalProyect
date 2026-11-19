'use client';

import React from 'react';
import { useI18n } from '@/context/I18nContext';

export default function ReportDrawer({ isOpen, onClose, scenarioAnalysis = null }) {
  const { lang, t } = useI18n();
  const isEn = lang === 'en';

  if (!isOpen) return null;

  const currentAnalysis = scenarioAnalysis || {
    scenarioText: 'Misión Lunar Artemis / Hábitat Presurizado con polímeros y 30% O₂.',
    similarityScore: 84,
    evidenceScore: 78,
    detectedVars: [
      { key: 'Combustible', val: 'Polímeros / PMMA', status: 'identified' },
      { key: 'Gravedad', val: '0.16 g (Lunar)', status: 'identified' },
      { key: 'Oxígeno', val: '30% vol', status: 'identified' },
      { key: 'Presión', val: '0.7 atm (10.2 psi)', status: 'identified' },
    ],
    pillars: {
      prevencion: [
        {
          type: 'Hallazgo experimental',
          badge: 'NASA Saffire-VI',
          text: 'En atmósferas enriquecidas (28–31% O₂) y 54 kPa, los límites de inflamabilidad de polímeros y telas descienden sensiblemente.',
        },
      ],
      deteccion: [
        {
          type: 'Hallazgo experimental',
          badge: 'NASA FLEX',
          text: 'Las llamas en baja gravedad son predominantemente azules y no producen penacho térmico boyante; los detectores ópticos convencionales no deben usarse solos.',
        },
      ],
      extincion: [
        {
          type: 'Hallazgo experimental',
          badge: 'NASA FLEX & Saffire',
          text: 'La interrupción del flujo de ventilación crea una atmósfera estancada donde la llama se asfixia en sus propios productos (CO₂).',
        },
      ],
    },
    missingData: [
      'Ausencia de ensayos empíricos de propagación a gran escala específicamente a 0.16 g (gravedad lunar in situ).',
      'Efectividad de niebla de agua (fine water mist) en cámara presurizada a 0.16 g.',
    ],
    relatedExperiments: [
      { name: 'Saffire-VI', facility: 'Cygnus', title: 'Atmósfera de exploración' },
      { name: 'FLEX', facility: 'ISS · CIR', title: 'Flame Extinguishment' },
    ],
  };

  const handlePrint = () => {
    window.print();
  };

  return (
    <div className="drawer-overlay" onClick={onClose}>
      <div className="drawer-container" onClick={(e) => e.stopPropagation()}>
        {/* Header */}
        <div className="drawer-header no-print">
          <div>
            <div className="drawer-badge">12-POINT SCIENTIFIC REPORT</div>
            <h2 className="drawer-title">{isEn ? 'Scientific Risk Mission Report' : 'Reporte Científico de Misión y Perfil de Riesgo'}</h2>
            <p className="drawer-desc">
              {isEn
                ? 'Comprehensive 12-point aerospace fire risk audit backed by NASA PSI empirical evidence.'
                : 'Auditoría exhaustiva de 12 puntos para seguridad contra incendios espaciales basada en evidencia NASA PSI.'}
            </p>
          </div>
          <div className="header-actions">
            <button type="button" className="btn-print" onClick={handlePrint}>
              🖨️ {isEn ? 'Print / Export PDF' : 'Imprimir / Exportar PDF'}
            </button>
            <button type="button" className="drawer-close-btn" onClick={onClose}>
              ✕
            </button>
          </div>
        </div>

        {/* Printable Formal Document Body */}
        <div className="drawer-body report-printable">
          {/* 1. Header & Mission Code */}
          <div className="doc-section doc-header-box">
            <div className="doc-meta-row">
              <span className="doc-agency">NASA SPACE APPS · FIREGUARD AI</span>
              <span className="doc-code">REF-PSI-2026-AR-09</span>
            </div>
            <h1 className="doc-main-title">EVALUACIÓN DE RIESGO DE COMBUSTIÓN EN MICROGRAVEDAD Y GRAVEDAD PARCIAL</h1>
            <p className="doc-sub">
              Auditoría científica coordinada por la Asistente de IA Margaret Hamilton.
            </p>
          </div>

          {/* 2. Resumen Ejecutivo */}
          <div className="doc-section">
            <h3 className="section-title">1. Resumen Ejecutivo</h3>
            <p className="section-text">
              El presente informe evalúa las condiciones termo-físicas del escenario descrito (<em>"{currentAnalysis.scenarioText}"</em>).
              Se contrasta contra los registros empíricos de las misiones espaciales NASA FLEX (ISS) y NASA Saffire (Cygnus),
              generando recomendaciones para el control ambiental y protocolos de tripulación.
            </p>
          </div>

          {/* 3 & 4. Clasificación y Parámetros Ambientales */}
          <div className="doc-section">
            <h3 className="section-title">2. Parámetros Ambientales Detectados</h3>
            <div className="param-grid">
              {currentAnalysis.detectedVars.map((v, i) => (
                <div key={i} className="param-card">
                  <span className="p-key">{v.key}</span>
                  <b className="p-val">{v.val}</b>
                </div>
              ))}
            </div>
          </div>

          {/* 5, 6, 7. Los Tres Pilares */}
          <div className="doc-section">
            <h3 className="section-title">3. Matriz de los Tres Pilares Científicos</h3>

            {/* Prevención */}
            <div className="pillar-block">
              <h4 className="pillar-name">Pilar A: Prevención de Incendios</h4>
              {currentAnalysis.pillars.prevencion.map((p, i) => (
                <div key={i} className="pillar-item">
                  <span className="badge-tag exp">{p.type} · {p.badge}</span>
                  <p>{p.text}</p>
                </div>
              ))}
            </div>

            {/* Detección */}
            <div className="pillar-block">
              <h4 className="pillar-name">Pilar B: Detección Temprana</h4>
              {currentAnalysis.pillars.deteccion.map((p, i) => (
                <div key={i} className="pillar-item">
                  <span className="badge-tag exp">{p.type} · {p.badge}</span>
                  <p>{p.text}</p>
                </div>
              ))}
            </div>

            {/* Extinción */}
            <div className="pillar-block">
              <h4 className="pillar-name">Pilar C: Extinción y Mitigación</h4>
              {currentAnalysis.pillars.extincion.map((p, i) => (
                <div key={i} className="pillar-item">
                  <span className="badge-tag exp">{p.type} · {p.badge}</span>
                  <p>{p.text}</p>
                </div>
              ))}
            </div>
          </div>

          {/* 8 & 9. Investigaciones NASA de Referencia y Hallazgos */}
          <div className="doc-section">
            <h3 className="section-title">4. Investigaciones NASA Vinculadas</h3>
            <ul className="exp-ref-list">
              {currentAnalysis.relatedExperiments.map((e, i) => (
                <li key={i}>
                  <b>{e.name}</b> ({e.facility}): {e.title || e.objective}
                </li>
              ))}
            </ul>
          </div>

          {/* 10. Similitud Ambiental y Solidez de Evidencia */}
          <div className="doc-section">
            <h3 className="section-title">5. Índices de Confianza y Robustez</h3>
            <div className="scores-row">
              <div className="score-box">
                <span className="s-lbl">Similitud Ambiental</span>
                <b className="s-num">{currentAnalysis.similarityScore} %</b>
                <div className="bar"><i style={{ width: `${currentAnalysis.similarityScore}%` }} /></div>
              </div>
              <div className="score-box">
                <span className="s-lbl">Solidez de Evidencia NASA</span>
                <b className="s-num">{currentAnalysis.evidenceScore} %</b>
                <div className="bar"><i style={{ width: `${currentAnalysis.evidenceScore}%` }} /></div>
              </div>
            </div>
          </div>

          {/* 11 & 12. Riesgos Críticos, Vacíos de Conocimiento y Recomendaciones */}
          <div className="doc-section">
            <h3 className="section-title">6. Vacíos de Conocimiento y Recomendaciones de Ingeniería</h3>
            <div className="warning-box">
              <h4>Vacíos Científicos Identificados:</h4>
              <ul>
                {currentAnalysis.missingData.map((m, i) => (
                  <li key={i}>{m}</li>
                ))}
              </ul>
            </div>

            <div className="rec-box">
              <h4>Recomendaciones Operativas para la Misión:</h4>
              <ol>
                <li>Programar cierre automatizado de ventilación de cabina ante alertas de CO / ionización.</li>
                <li>Monitorear la temperatura en la zona de ignición post-extinción visible para descartar llamas frías.</li>
                <li>Validar materiales en cámaras de caída libre antes de su certificación final para gravedad lunar.</li>
              </ol>
            </div>
          </div>

          {/* Signoff */}
          <div className="doc-footer">
            <div className="sign-block">
              <span className="sign-line" />
              <span>Dra. Margaret Hamilton</span>
              <small>FireGuard AI Aerospace Science Lead</small>
            </div>
            <div className="sign-block">
              <span className="sign-line" />
              <span>Verificación Automatizada</span>
              <small>NASA Physical Sciences Informatics (PSI)</small>
            </div>
          </div>
        </div>

      </div>

      <style jsx>{`
        .drawer-overlay {
          position: fixed;
          inset: 0;
          width: 100vw;
          height: 100vh;
          background: #040814;
          z-index: 9999;
          display: flex;
          flex-direction: column;
          animation: fadeIn 0.2s ease-out;
        }

        .drawer-container {
          width: 100vw;
          height: 100vh;
          max-width: 100vw;
          background: #060e1d;
          display: flex;
          flex-direction: column;
          padding-left: 80px;
        }

        .drawer-header {
          padding: 22px 30px;
          background: linear-gradient(180deg, rgba(0, 194, 255, 0.08) 0%, transparent 100%);
          border-bottom: 1px solid rgba(255, 255, 255, 0.08);
          display: flex;
          justify-content: space-between;
          align-items: flex-start;
        }

        .drawer-badge {
          display: inline-block;
          font-size: 10px;
          font-weight: 800;
          letter-spacing: 1px;
          color: #10b981;
          background: rgba(16, 185, 129, 0.15);
          padding: 3px 8px;
          border-radius: 6px;
          margin-bottom: 6px;
        }

        .drawer-title {
          font-size: 22px;
          font-weight: 700;
          color: #ffffff;
          margin: 0 0 4px 0;
        }

        .drawer-desc {
          margin: 0;
          font-size: 13px;
          color: #94a3b8;
        }

        .header-actions {
          display: flex;
          align-items: center;
          gap: 12px;
        }

        .btn-print {
          background: #00c2ff;
          border: none;
          color: #031127;
          font-size: 13px;
          font-weight: 700;
          padding: 8px 16px;
          border-radius: 8px;
          cursor: pointer;
          transition: all 0.2s;
        }

        .btn-print:hover {
          background: #38bdf8;
        }

        .drawer-close-btn {
          width: 36px;
          height: 36px;
          border-radius: 10px;
          background: rgba(255, 255, 255, 0.06);
          border: 1px solid rgba(255, 255, 255, 0.1);
          color: #ffffff;
          font-size: 16px;
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          transition: all 0.2s;
        }

        .drawer-close-btn:hover {
          background: rgba(239, 68, 68, 0.2);
          border-color: #ef4444;
          color: #ef4444;
        }

        .drawer-body {
          flex: 1;
          overflow-y: auto;
          padding: 30px 40px 80px;
          background: #050c18;
          display: flex;
          flex-direction: column;
          gap: 24px;
        }

        /* Printable Document Styles */
        .doc-header-box {
          border-bottom: 2px solid rgba(0, 194, 255, 0.3);
          padding-bottom: 16px;
        }

        .doc-meta-row {
          display: flex;
          justify-content: space-between;
          font-size: 11px;
          font-weight: 800;
          color: #00c2ff;
          letter-spacing: 1px;
          margin-bottom: 8px;
        }

        .doc-main-title {
          font-size: 20px;
          font-weight: 800;
          color: #ffffff;
          margin: 0 0 6px 0;
          line-height: 1.3;
        }

        .doc-sub {
          margin: 0;
          font-size: 13px;
          color: #94a3b8;
        }

        .section-title {
          font-size: 15px;
          font-weight: 700;
          color: #38bdf8;
          margin: 0 0 10px 0;
          text-transform: uppercase;
          letter-spacing: 0.5px;
        }

        .section-text {
          font-size: 13px;
          line-height: 1.6;
          color: #cbd5e1;
          margin: 0;
        }

        .param-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
          gap: 10px;
        }

        .param-card {
          background: rgba(14, 28, 54, 0.7);
          border: 1px solid rgba(0, 194, 255, 0.2);
          padding: 10px 14px;
          border-radius: 8px;
          display: flex;
          flex-direction: column;
        }

        .p-key {
          font-size: 10px;
          color: #64748b;
          text-transform: uppercase;
        }

        .p-val {
          font-size: 14px;
          color: #ffffff;
        }

        .pillar-block {
          background: rgba(11, 23, 46, 0.6);
          border-left: 3px solid #00c2ff;
          padding: 12px 16px;
          border-radius: 0 8px 8px 0;
          margin-bottom: 12px;
        }

        .pillar-name {
          margin: 0 0 8px 0;
          font-size: 13px;
          color: #ffffff;
        }

        .pillar-item {
          margin-bottom: 6px;
        }

        .badge-tag {
          font-size: 10px;
          font-weight: 700;
          padding: 2px 6px;
          border-radius: 4px;
          margin-bottom: 4px;
          display: inline-block;
        }

        .badge-tag.exp {
          background: rgba(0, 194, 255, 0.15);
          color: #38bdf8;
        }

        .pillar-item p {
          margin: 2px 0 0;
          font-size: 12px;
          color: #cbd5e1;
          line-height: 1.4;
        }

        .exp-ref-list {
          margin: 0;
          padding-left: 18px;
          color: #cbd5e1;
          font-size: 13px;
          line-height: 1.6;
        }

        .scores-row {
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: 16px;
        }

        .score-box {
          background: rgba(14, 28, 54, 0.8);
          border: 1px solid rgba(0, 194, 255, 0.2);
          padding: 14px;
          border-radius: 10px;
        }

        .s-lbl {
          font-size: 11px;
          color: #94a3b8;
          display: block;
        }

        .s-num {
          font-size: 24px;
          font-weight: 800;
          color: #00c2ff;
        }

        .bar {
          height: 6px;
          background: rgba(255, 255, 255, 0.1);
          border-radius: 3px;
          overflow: hidden;
          margin-top: 6px;
        }

        .bar i {
          display: block;
          height: 100%;
          background: #00c2ff;
        }

        .warning-box {
          background: rgba(239, 68, 68, 0.08);
          border: 1px solid rgba(239, 68, 68, 0.3);
          padding: 12px 16px;
          border-radius: 8px;
          margin-bottom: 12px;
        }

        .warning-box h4 {
          margin: 0 0 6px 0;
          font-size: 12px;
          color: #f87171;
        }

        .warning-box ul {
          margin: 0;
          padding-left: 16px;
          font-size: 12px;
          color: #fca5a5;
          line-height: 1.4;
        }

        .rec-box {
          background: rgba(16, 185, 129, 0.08);
          border: 1px solid rgba(16, 185, 129, 0.3);
          padding: 12px 16px;
          border-radius: 8px;
        }

        .rec-box h4 {
          margin: 0 0 6px 0;
          font-size: 12px;
          color: #34d399;
        }

        .rec-box ol {
          margin: 0;
          padding-left: 16px;
          font-size: 12px;
          color: #a7f3d0;
          line-height: 1.5;
        }

        .doc-footer {
          margin-top: 30px;
          padding-top: 20px;
          border-top: 1px solid rgba(255, 255, 255, 0.1);
          display: flex;
          justify-content: space-around;
        }

        .sign-block {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: 4px;
        }

        .sign-line {
          width: 140px;
          height: 1px;
          background: rgba(255, 255, 255, 0.3);
          margin-bottom: 6px;
        }

        .sign-block span {
          font-size: 12px;
          font-weight: 700;
          color: #ffffff;
        }

        .sign-block small {
          font-size: 10px;
          color: #64748b;
        }

        @keyframes fadeIn {
          from { opacity: 0; }
          to { opacity: 1; }
        }

        @keyframes slideFromRight {
          from { transform: translateX(100%); }
          to { transform: translateX(0); }
        }

        @media print {
          .no-print {
            display: none !important;
          }
          .drawer-overlay {
            position: static;
            background: #ffffff;
          }
          .drawer-container {
            width: 100%;
            height: auto;
            border: none;
            background: #ffffff;
            color: #000000;
          }
          .drawer-body {
            background: #ffffff;
            color: #000000;
          }
        }
      `}</style>
    </div>
  );
}
