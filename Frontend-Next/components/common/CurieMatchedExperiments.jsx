'use client';

import React, { useState } from 'react';
import { useI18n } from '@/context/I18nContext';

// Colores de distintivo según la investigación oficial de la NASA
const INV_COLORS = {
  BRE: '#00e5ff',
  'ACME BRE': '#00e5ff',
  'BASS-II': '#22c55e',
  BASS: '#38bdf8',
  'CFI-G': '#a855f7',
  FLEX: '#f43f5e',
  'FLEX-2': '#fb7185',
  'SAFFIRE-I': '#ff762e',
  'SAFFIRE-II': '#ff762e',
  'SAFFIRE-III': '#ff762e',
  'E-FIELD': '#eab308',
  'SAME-R': '#94a3b8',
  SAME: '#94a3b8',
};

export default function CurieMatchedExperiments({
  experiments = [],
  detectedConditions = null,
  onOpenDetail,
  onSimulate,
}) {
  const [isExpanded, setIsExpanded] = useState(false);
  const { t } = useI18n();

  if (!experiments || experiments.length === 0) return null;

  const totalCount = experiments.length;
  const limit = (detectedConditions?.requested_count && detectedConditions.requested_count > 0)
    ? detectedConditions.requested_count
    : (experiments.length > 5 ? 5 : experiments.length);
  const expsToShow = experiments.slice(0, limit);

  return (
    <div
      className="curie-matched-panel curie-natural-enter"
      style={{
        marginTop: '10px',
        borderRadius: '12px',
        background: 'linear-gradient(180deg, rgba(10, 22, 44, 0.95), rgba(6, 12, 26, 0.98))',
        border: '1px solid rgba(0, 229, 255, 0.3)',
        boxShadow: '0 6px 20px rgba(0, 0, 0, 0.45)',
        overflow: 'hidden',
      }}
    >
      {/* Encabezado colapsable del Panel */}
      <button
        type="button"
        onClick={() => setIsExpanded(!isExpanded)}
        style={{
          width: '100%',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          flexWrap: 'wrap',
          gap: '8px',
          padding: '10px 14px',
          background: isExpanded ? 'rgba(0, 229, 255, 0.08)' : 'rgba(255, 255, 255, 0.02)',
          border: 'none',
          borderBottom: isExpanded ? '1px solid rgba(56, 189, 248, 0.2)' : 'none',
          cursor: 'pointer',
          textAlign: 'left',
          userSelect: 'none',
          transition: 'background 0.2s',
        }}
        title={isExpanded ? t('Ocultar') : t('Ver ensayos')}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <span style={{ fontSize: '14px' }}>🔬</span>
          <div>
            <b style={{ fontSize: '12.5px', color: '#f8fafc', letterSpacing: '-0.2px' }}>
              {t('Ensayos NASA PSI Coincidentes')} ({totalCount})
            </b>
            <div style={{ fontSize: '10.5px', color: '#94a3b8' }}>
              {totalCount > expsToShow.length
                ? `${t('Filtrados según las condiciones físicas de tu consulta')} (${totalCount} en catálogo, mostrando ${expsToShow.length})`
                : t('Filtrados según las condiciones físicas de tu consulta')}
            </div>
          </div>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <span
            style={{
              fontSize: '10px',
              fontWeight: 800,
              padding: '2px 7px',
              borderRadius: '6px',
              background: 'rgba(0, 240, 255, 0.12)',
              border: '1px solid rgba(0, 240, 255, 0.35)',
              color: '#00f0ff',
              letterSpacing: '0.04em',
            }}
          >
            {t('FILTRO ACTIVO')}
          </span>
          <span
            style={{
              fontSize: '11px',
              fontWeight: 700,
              color: '#38bdf8',
              background: 'rgba(56, 189, 248, 0.15)',
              border: '1px solid rgba(56, 189, 248, 0.35)',
              padding: '3px 8px',
              borderRadius: '6px',
            }}
          >
            {isExpanded ? `${t('Ocultar')} ▲` : `${t('Ver ensayos')} ▼`}
          </span>
        </div>
      </button>

      {/* Tarjetas de Experimentos Encontrados (solo al expandir) */}
      {isExpanded && (
        <div
          style={{
            padding: '12px 14px',
            display: 'flex',
            flexDirection: 'column',
            gap: '8px',
            background: 'rgba(5, 12, 26, 0.65)',
          }}
        >
          {expsToShow.map((exp, idx) => {
            const invName = exp.investigation || exp.investigation_name || exp.invName || 'NASA PSI';
            const expName = exp.experiment_name || exp.name || exp.id || `EXP-${idx + 1}`;
            const invKey = Object.keys(INV_COLORS).find((k) => invName.toUpperCase().includes(k)) || 'BRE';
            const invColor = INV_COLORS[invKey] || '#38bdf8';

            const o2 = exp.o2 ?? exp.key_variables?.oxygen_percentage ?? 21.0;
            const pKpa = exp.pressure_kpa ?? exp.key_variables?.pressure_kpa ?? 101.3;
            const pAtm = exp.pressure_atm ?? (pKpa ? Number((pKpa / 101.325).toFixed(2)) : 1.0);
            const fuel = exp.fuel ?? exp.key_variables?.fuel ?? 'Combustible estándar';
            const gravity = exp.gravity ?? exp.key_variables?.gravity_level ?? '0g Microgravedad';
            const outcome = exp.outcome ?? exp.key_variables?.outcome ?? exp.result ?? 'Sostenida';
            const matchPct = exp.match_percentage || (100 - idx * 3);

            return (
              <div
                key={`${exp.id || exp.experiment_name || exp.name || 'exp'}-${idx}`}
                className={`curie-exp-card-enter curie-stagger-${Math.min(idx + 1, 5)}`}
                style={{
                  padding: '10px 12px',
                  borderRadius: '9px',
                  background: 'rgba(15, 23, 42, 0.85)',
                  border: '1px solid rgba(56, 189, 248, 0.22)',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '6px',
                }}
              >
                {/* Origen de Investigación */}
                <div
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    flexWrap: 'wrap',
                    gap: '6px',
                  }}
                >
                  <div
                    style={{
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '5px',
                      padding: '2px 7px',
                      borderRadius: '5px',
                      background: `${invColor}18`,
                      border: `1px solid ${invColor}66`,
                      color: invColor,
                      fontSize: '10.5px',
                      fontWeight: 800,
                    }}
                  >
                    <span>🏛️</span>
                    <span>Investigación: {invName}</span>
                  </div>

                  <span
                    style={{
                      fontSize: '10px',
                      fontWeight: 700,
                      color: '#22c55e',
                      background: 'rgba(34, 197, 94, 0.12)',
                      padding: '1px 6px',
                      borderRadius: '5px',
                      border: '1px solid rgba(34, 197, 94, 0.3)',
                    }}
                  >
                    ✓ {matchPct}% coincidencia
                  </span>
                </div>

                {/* Nombre y Título del Experimento */}
                <div style={{ display: 'flex', flexDirection: 'column' }}>
                  <b style={{ fontSize: '12px', color: '#ffffff' }}>{expName}</b>
                  {exp.title && exp.title !== expName && (
                    <span style={{ fontSize: '10.5px', color: '#94a3b8', lineHeight: 1.3 }}>
                      {exp.title}
                    </span>
                  )}
                </div>

                {/* Chips de Variables Científicas */}
                <div
                  style={{
                    display: 'flex',
                    flexWrap: 'wrap',
                    gap: '4px',
                    margin: '2px 0',
                  }}
                >
                  <span
                    style={{
                      fontSize: '10px',
                      padding: '2px 6px',
                      borderRadius: '4px',
                      background: 'rgba(56, 189, 248, 0.12)',
                      color: '#38bdf8',
                      border: '1px solid rgba(56, 189, 248, 0.25)',
                      fontFamily: 'monospace',
                    }}
                  >
                    O₂: <b>{o2}%</b>
                  </span>

                  <span
                    style={{
                      fontSize: '10px',
                      padding: '2px 6px',
                      borderRadius: '4px',
                      background: 'rgba(56, 189, 248, 0.12)',
                      color: '#38bdf8',
                      border: '1px solid rgba(56, 189, 248, 0.25)',
                      fontFamily: 'monospace',
                    }}
                  >
                    P: <b>{pAtm} atm</b>
                  </span>

                  <span
                    style={{
                      fontSize: '10px',
                      padding: '2px 6px',
                      borderRadius: '4px',
                      background: 'rgba(255, 118, 46, 0.12)',
                      color: '#ff9a4a',
                      border: '1px solid rgba(255, 118, 46, 0.25)',
                    }}
                  >
                    🔥 {fuel}
                  </span>

                  <span
                    style={{
                      fontSize: '10px',
                      padding: '2px 6px',
                      borderRadius: '4px',
                      background: 'rgba(168, 85, 247, 0.12)',
                      color: '#c084fc',
                      border: '1px solid rgba(168, 85, 247, 0.25)',
                    }}
                  >
                    ⚖️ {gravity}
                  </span>

                  <span
                    style={{
                      fontSize: '10px',
                      padding: '2px 6px',
                      borderRadius: '4px',
                      background: outcome.toLowerCase().includes('extin')
                        ? 'rgba(244, 63, 94, 0.12)'
                        : 'rgba(34, 197, 94, 0.12)',
                      color: outcome.toLowerCase().includes('extin') ? '#fb7185' : '#4ade80',
                      border: outcome.toLowerCase().includes('extin')
                        ? '1px solid rgba(244, 63, 94, 0.25)'
                        : '1px solid rgba(34, 197, 94, 0.25)',
                      fontWeight: 700,
                    }}
                  >
                    {outcome}
                  </span>
                </div>

                {/* Acciones del Ensayo: Simular 3D y Ficha Técnica */}
                <div style={{ marginTop: '4px', display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                  <button
                    type="button"
                    onClick={() => {
                      if (onSimulate) {
                        onSimulate(exp);
                      } else {
                        const rawData = exp.raw_data || exp;
                        const expPayload = {
                          id: exp.experiment_name || exp.id || 'EXP-NASA',
                          name: exp.experiment_name || exp.name || exp.id,
                          title: exp.title || exp.experiment_name || exp.name,
                          fuel: rawData.fuel || exp.key_variables?.fuel || exp.fuel || 'Combustible NASA',
                          fuel_type: rawData.fuel_type || exp.fuel_type || 'Gas',
                          o2: rawData.o2 ?? exp.key_variables?.o2 ?? exp.key_variables?.oxygen_percentage ?? exp.o2 ?? 21.0,
                          pressure_kpa: rawData.pressure_kpa ?? exp.key_variables?.pressure_kpa ?? exp.pressure_kpa ?? 101.3,
                          flow_cm_s: rawData.flow_cm_s ?? exp.key_variables?.flow_cm_s ?? exp.flow_cm_s ?? 0.0,
                          outcome: rawData.outcome || exp.outcome || 'sustained',
                        };
                        try {
                          sessionStorage.setItem('fg_sim_experiment', JSON.stringify(expPayload));
                        } catch (e) {}
                        if (typeof window !== 'undefined') {
                          window.dispatchEvent(new CustomEvent('fg:simulate-experiment', { detail: expPayload }));
                          if (!window.location.pathname.includes('/sim3d') && !window.location.pathname.includes('/llama3d')) {
                            window.location.href = '/sim3d';
                          }
                        }
                      }
                    }}
                    style={{
                      padding: '4px 10px',
                      fontSize: '10.5px',
                      borderRadius: '5px',
                      background: 'linear-gradient(135deg, rgba(255, 118, 46, 0.22) 0%, rgba(249, 115, 22, 0.35) 100%)',
                      border: '1px solid rgba(255, 118, 46, 0.55)',
                      color: '#ff9a4a',
                      cursor: 'pointer',
                      fontWeight: 700,
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '5px',
                      boxShadow: '0 0 10px rgba(255, 118, 46, 0.25)',
                    }}
                  >
                    <span>🔥</span>
                    <span>{t('Simular Llama 3D')}</span>
                  </button>

                  {onOpenDetail && (
                    <button
                      type="button"
                      onClick={() => onOpenDetail(exp)}
                      style={{
                        padding: '4px 10px',
                        fontSize: '10.5px',
                        borderRadius: '5px',
                        background: 'rgba(255, 255, 255, 0.08)',
                        border: '1px solid rgba(255, 255, 255, 0.2)',
                        color: '#ffffff',
                        cursor: 'pointer',
                        fontWeight: 600,
                      }}
                    >
                      🔍 {t('Ver Ficha Técnica')}
                    </button>
                  )}
                </div>
              </div>
            );
          })}

          {totalCount > expsToShow.length && (
            <div
              style={{
                padding: '8px 12px',
                textAlign: 'center',
                fontSize: '11px',
                color: '#38bdf8',
                background: 'rgba(56, 189, 248, 0.08)',
                borderRadius: '7px',
                border: '1px solid rgba(56, 189, 248, 0.25)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: '6px',
              }}
            >
              <span>✨</span>
              <span>
                {t('Mostrando')} <b>{expsToShow.length}</b> {t('de')} <b>{totalCount}</b> {t('ensayos coincidentes.')} {t('Los restantes')} {totalCount - expsToShow.length} {t('están destacados con borde resplandeciente en el catálogo.')}
              </span>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
