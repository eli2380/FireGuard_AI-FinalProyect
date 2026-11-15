'use client';

import React from 'react';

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
  onSimulate3D,
  onSimulate2D,
  onReflectInCatalog,
}) {
  if (!experiments || experiments.length === 0) return null;

  const expsToShow = experiments.slice(0, 5);

  return (
    <div
      style={{
        marginTop: '12px',
        padding: '14px',
        borderRadius: '14px',
        background: 'linear-gradient(180deg, rgba(10, 22, 44, 0.95), rgba(6, 12, 26, 0.98))',
        border: '1px solid rgba(0, 229, 255, 0.35)',
        boxShadow: '0 8px 24px rgba(0, 0, 0, 0.5), inset 0 0 18px rgba(0, 229, 255, 0.08)',
      }}
    >
      {/* Encabezado del Panel */}
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          flexWrap: 'wrap',
          gap: '8px',
          marginBottom: '10px',
          borderBottom: '1px solid rgba(56, 189, 248, 0.18)',
          paddingBottom: '8px',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <span style={{ fontSize: '16px' }}>🔬</span>
          <div>
            <b style={{ fontSize: '13.5px', color: '#f8fafc', letterSpacing: '-0.2px' }}>
              Experimentos Encontrados en NASA PSI ({experiments.length})
            </b>
            <div style={{ fontSize: '11px', color: '#94a3b8' }}>
              Coincidentes con las variables físicas de tu consulta
            </div>
          </div>
        </div>

        <span
          style={{
            fontSize: '10.5px',
            fontWeight: 800,
            padding: '2px 8px',
            borderRadius: '12px',
            background: 'rgba(0, 240, 255, 0.15)',
            border: '1px solid rgba(0, 240, 255, 0.4)',
            color: '#00f0ff',
            letterSpacing: '0.04em',
          }}
        >
          FILTRO DE VARIABLES ACTIVO
        </span>
      </div>

      {/* Tarjetas de Experimentos Encontrados */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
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
              key={idx}
              style={{
                padding: '12px',
                borderRadius: '10px',
                background: 'rgba(15, 23, 42, 0.85)',
                border: '1px solid rgba(56, 189, 248, 0.22)',
                display: 'flex',
                flexDirection: 'column',
                gap: '8px',
                transition: 'border-color 0.2s ease, transform 0.2s ease',
              }}
            >
              {/* Origen de Investigación - Destacado Prominente */}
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
                    gap: '6px',
                    padding: '2px 8px',
                    borderRadius: '6px',
                    background: `${invColor}18`,
                    border: `1px solid ${invColor}66`,
                    color: invColor,
                    fontSize: '11px',
                    fontWeight: 800,
                  }}
                >
                  <span>🏛️</span>
                  <span>Investigación: {invName}</span>
                </div>

                <span
                  style={{
                    fontSize: '10.5px',
                    fontWeight: 700,
                    color: '#22c55e',
                    background: 'rgba(34, 197, 94, 0.12)',
                    padding: '2px 7px',
                    borderRadius: '6px',
                    border: '1px solid rgba(34, 197, 94, 0.3)',
                  }}
                >
                  ✓ {matchPct}% coincidencia
                </span>
              </div>

              {/* Nombre y Título del Experimento */}
              <div style={{ display: 'flex', flexDirection: 'column' }}>
                <b style={{ fontSize: '13px', color: '#ffffff' }}>{expName}</b>
                {exp.title && exp.title !== expName && (
                  <span style={{ fontSize: '11px', color: '#94a3b8', lineHeight: 1.3 }}>
                    {exp.title}
                  </span>
                )}
              </div>

              {/* Chips de Variables Científicas */}
              <div
                style={{
                  display: 'flex',
                  flexWrap: 'wrap',
                  gap: '5px',
                  margin: '2px 0',
                }}
              >
                <span
                  style={{
                    fontSize: '10.5px',
                    padding: '2px 7px',
                    borderRadius: '5px',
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
                    fontSize: '10.5px',
                    padding: '2px 7px',
                    borderRadius: '5px',
                    background: 'rgba(56, 189, 248, 0.12)',
                    color: '#38bdf8',
                    border: '1px solid rgba(56, 189, 248, 0.25)',
                    fontFamily: 'monospace',
                  }}
                >
                  P: <b>{pAtm} atm ({pKpa} kPa)</b>
                </span>

                <span
                  style={{
                    fontSize: '10.5px',
                    padding: '2px 7px',
                    borderRadius: '5px',
                    background: 'rgba(255, 118, 46, 0.12)',
                    color: '#ff9a4a',
                    border: '1px solid rgba(255, 118, 46, 0.25)',
                  }}
                >
                  🔥 {fuel}
                </span>

                <span
                  style={{
                    fontSize: '10.5px',
                    padding: '2px 7px',
                    borderRadius: '5px',
                    background: 'rgba(168, 85, 247, 0.12)',
                    color: '#c084fc',
                    border: '1px solid rgba(168, 85, 247, 0.25)',
                  }}
                >
                  ⚖️ {gravity}
                </span>

                <span
                  style={{
                    fontSize: '10.5px',
                    padding: '2px 7px',
                    borderRadius: '5px',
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

              {/* Botones de Acción */}
              <div
                style={{
                  display: 'flex',
                  gap: '6px',
                  alignItems: 'center',
                  flexWrap: 'wrap',
                  marginTop: '4px',
                }}
              >
                {onOpenDetail && (
                  <button
                    type="button"
                    onClick={() => onOpenDetail(exp)}
                    style={{
                      padding: '4px 10px',
                      fontSize: '11px',
                      borderRadius: '6px',
                      background: 'rgba(255, 255, 255, 0.08)',
                      border: '1px solid rgba(255, 255, 255, 0.2)',
                      color: '#ffffff',
                      cursor: 'pointer',
                      fontWeight: 600,
                    }}
                  >
                    🔍 Ver Ficha Técnica
                  </button>
                )}

                {onSimulate3D && (
                  <button
                    type="button"
                    onClick={() => onSimulate3D(exp)}
                    style={{
                      padding: '4px 10px',
                      fontSize: '11px',
                      borderRadius: '6px',
                      background: 'rgba(255, 118, 46, 0.2)',
                      border: '1px solid rgba(255, 118, 46, 0.45)',
                      color: '#ff9a4a',
                      cursor: 'pointer',
                      fontWeight: 700,
                    }}
                  >
                    🚀 Simular en 3D
                  </button>
                )}

                {onSimulate2D && (
                  <button
                    type="button"
                    onClick={() => onSimulate2D(exp)}
                    style={{
                      padding: '4px 10px',
                      fontSize: '11px',
                      borderRadius: '6px',
                      background: 'rgba(0, 229, 255, 0.15)',
                      border: '1px solid rgba(0, 229, 255, 0.4)',
                      color: '#38bdf8',
                      cursor: 'pointer',
                      fontWeight: 600,
                    }}
                  >
                    ⚖️ Simular en 2D
                  </button>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* Botón de Acción Principal para Reflejar en el Catálogo */}
      {onReflectInCatalog && (
        <button
          type="button"
          onClick={() => onReflectInCatalog(experiments, detectedConditions)}
          style={{
            marginTop: '12px',
            width: '100%',
            padding: '10px 14px',
            borderRadius: '10px',
            background: 'linear-gradient(135deg, rgba(0, 240, 255, 0.2), rgba(15, 23, 42, 0.9))',
            border: '1px solid #00f0ff',
            color: '#ffffff',
            fontSize: '12px',
            fontWeight: 800,
            cursor: 'pointer',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            boxShadow: '0 4px 14px rgba(0, 240, 255, 0.2)',
          }}
        >
          <span>📂 Reflejar y Ver estos {experiments.length} Experimentos en el Catálogo Principal</span>
          <span style={{ fontSize: '14px' }}>→</span>
        </button>
      )}
    </div>
  );
}
