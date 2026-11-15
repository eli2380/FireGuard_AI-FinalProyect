'use client';

import React, { useState, useMemo, useEffect } from 'react';
import { useNavigation } from '@/context/NavigationContext';
import { useI18n } from '@/context/I18nContext';
import { fetchCatalogInvestigaciones } from '@/lib/api';
import { rankedInvestigations } from '@/lib/data/investigationsData';

export default function InvestigationsView() {
  const { go } = useNavigation();
  const { t } = useI18n();

  const [investigations, setInvestigations] = useState(rankedInvestigations);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedTier, setSelectedTier] = useState('ALL'); // 'ALL' | 'CORE' | 'SECONDARY'
  const [selectedPillar, setSelectedPillar] = useState('ALL');
  const [selectedGravity, setSelectedGravity] = useState('ALL');
  const [sortOrder, setSortOrder] = useState('priority_asc'); // 'priority_asc' (1 to 24) | 'priority_desc' (24 to 1)

  // Cargar del backend si está disponible para sincronización en vivo
  useEffect(() => {
    let mounted = true;
    fetchCatalogInvestigaciones().then((data) => {
      if (mounted && Array.isArray(data) && data.length > 0) {
        setInvestigations(data);
      }
    });
    return () => {
      mounted = false;
    };
  }, []);

  // Filtros combinados
  const filteredInvestigations = useMemo(() => {
    const q = searchQuery.toLowerCase().trim();

    return investigations
      .filter((inv) => {
        // Búsqueda libre
        if (q) {
          const matchText = (
            inv.id +
            ' ' +
            inv.name +
            ' ' +
            (inv.summary_snippet || '') +
            ' ' +
            (inv.safety_pillar || '') +
            ' ' +
            (inv.fuel_category || '')
          ).toLowerCase();
          if (!matchText.includes(q)) return false;
        }

        // Filtro por Tier de Prioridad
        if (selectedTier === 'CORE') {
          if (!inv.priority_tier?.toLowerCase().includes('core')) return false;
        } else if (selectedTier === 'SECONDARY') {
          if (!inv.priority_tier?.toLowerCase().includes('secondary')) return false;
        }

        // Filtro por Pilar de Seguridad
        if (selectedPillar !== 'ALL') {
          if (inv.safety_pillar !== selectedPillar) return false;
        }

        // Filtro por Gravedad
        if (selectedGravity !== 'ALL') {
          if (selectedGravity === 'Microgravity' && !inv.gravity_condition?.includes('Microgravity')) return false;
          if (selectedGravity === 'Ground' && !inv.gravity_condition?.includes('Ground')) return false;
        }

        return true;
      })
      .sort((a, b) => {
        const rankA = a.priority_rank ?? 99;
        const rankB = b.priority_rank ?? 99;
        return sortOrder === 'priority_asc' ? rankA - rankB : rankB - rankA;
      });
  }, [investigations, searchQuery, selectedTier, selectedPillar, selectedGravity, sortOrder]);

  const coreCount = investigations.filter((x) => x.priority_tier?.toLowerCase().includes('core')).length;
  const secondaryCount = investigations.length - coreCount;

  // Limpiar filtros
  const handleResetFilters = () => {
    setSearchQuery('');
    setSelectedTier('ALL');
    setSelectedPillar('ALL');
    setSelectedGravity('ALL');
    setSortOrder('priority_asc');
  };

  const handleAskCurie = (inv) => {
    const prompt = `Cuéntame sobre la investigación ${inv.id} (${inv.name}) de la NASA y cuáles son sus hallazgos clave para la seguridad aeroespacial.`;
    sessionStorage.setItem('fg_initial_scenario', prompt);
    go('chat');
  };

  return (
    <main className="view on z" id="investigations-view" style={{ paddingTop: '20px', paddingBottom: '60px' }}>
      {/* ==============================================================
          HEADER DEL MÓDULO (TÍTULO CIENTÍFICO + ESTADÍSTICAS)
         ============================================================== */}
      <div className="vh" style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: '8px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px', flexWrap: 'wrap', width: '100%', justifyContent: 'space-between' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <span
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                justifyContent: 'center',
                width: '36px',
                height: '36px',
                borderRadius: '10px',
                background: 'rgba(0, 229, 255, 0.15)',
                border: '1px solid #00e5ff',
                color: '#00e5ff',
              }}
            >
              🛰️
            </span>
            <h2 style={{ margin: 0, fontSize: '24px', letterSpacing: '-0.5px' }}>
              {t('24 Investigaciones de Combustión NASA PSI')}
            </h2>
          </div>

          <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
            <span className="tag t-u" style={{ background: 'rgba(37, 240, 138, 0.15)', borderColor: '#25f08a', color: '#25f08a' }}>
              ✓ CLASIFICADAS POR PRIORIDAD CIENTÍFICA
            </span>
            <span className="tag t-u">NASA PHYSICAL SCIENCES INFORMATICS</span>
          </div>
        </div>

        <p style={{ margin: '4px 0 0 0', color: '#8fa0b8', fontSize: '14.5px', maxWidth: '860px', lineHeight: 1.5 }}>
          {t(
            'Catálogo oficial y consolidado de las 24 investigaciones de ciencia de la combustión de la NASA. Están ordenadas jerárquicamente desde la más prioritaria (#1) hasta la de menor prioridad (#24), basándose en la disponibilidad de datos de vuelo orbitales, volumen experimental, pilar de seguridad de astronautas y relevancia en misiones espaciales.'
          )}
        </p>
      </div>

      {/* ==============================================================
          TARJETAS KPI RESUMEN DE PRIORIDAD
         ============================================================== */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))',
          gap: '14px',
          marginTop: '20px',
          marginBottom: '22px',
        }}
      >
        <div className="card" style={{ padding: '16px 20px', background: 'rgba(9, 17, 34, 0.85)', border: '1px solid rgba(0, 229, 255, 0.25)' }}>
          <small style={{ color: '#8fa0b8', fontSize: '11.5px', textTransform: 'uppercase', letterSpacing: '0.8px', fontWeight: 700 }}>
            {t('Total Investigaciones')}
          </small>
          <div style={{ fontSize: '28px', fontWeight: 800, color: '#ffffff', marginTop: '4px' }}>
            24 <span style={{ fontSize: '14px', color: '#00e5ff', fontWeight: 500 }}>NASA PSI</span>
          </div>
          <span style={{ fontSize: '12px', color: '#38bdf8' }}>Catálogo completo consolidado</span>
        </div>

        <div className="card" style={{ padding: '16px 20px', background: 'rgba(9, 17, 34, 0.85)', border: '1px solid rgba(37, 240, 138, 0.3)' }}>
          <small style={{ color: '#8fa0b8', fontSize: '11.5px', textTransform: 'uppercase', letterSpacing: '0.8px', fontWeight: 700 }}>
            {t('Prioridad Alta (Core Flight)')}
          </small>
          <div style={{ fontSize: '28px', fontWeight: 800, color: '#25f08a', marginTop: '4px' }}>
            {coreCount} <span style={{ fontSize: '14px', color: '#25f08a', fontWeight: 500 }}>Ensayos ISS / Cygnus</span>
          </div>
          <span style={{ fontSize: '12px', color: '#86efac' }}>3,798 corridas reales de vuelo</span>
        </div>

        <div className="card" style={{ padding: '16px 20px', background: 'rgba(9, 17, 34, 0.85)', border: '1px solid rgba(167, 139, 250, 0.3)' }}>
          <small style={{ color: '#8fa0b8', fontSize: '11.5px', textTransform: 'uppercase', letterSpacing: '0.8px', fontWeight: 700 }}>
            {t('Prioridad Secundaria (Modelado)')}
          </small>
          <div style={{ fontSize: '28px', fontWeight: 800, color: '#c4b5fd', marginTop: '4px' }}>
            {secondaryCount} <span style={{ fontSize: '14px', color: '#c4b5fd', fontWeight: 500 }}>CFD & Tierra</span>
          </div>
          <span style={{ fontSize: '12px', color: '#ddd6fe' }}>Validación por modelos numéricos</span>
        </div>

        <div className="card" style={{ padding: '16px 20px', background: 'rgba(9, 17, 34, 0.85)', border: '1px solid rgba(255, 122, 20, 0.3)' }}>
          <small style={{ color: '#8fa0b8', fontSize: '11.5px', textTransform: 'uppercase', letterSpacing: '0.8px', fontWeight: 700 }}>
            {t('Pilares de Seguridad')}
          </small>
          <div style={{ fontSize: '28px', fontWeight: 800, color: '#ff9a4a', marginTop: '4px' }}>
            3 <span style={{ fontSize: '14px', color: '#ff9a4a', fontWeight: 500 }}>Ejes Críticos</span>
          </div>
          <span style={{ fontSize: '12px', color: '#fcd34d' }}>Prevención · Supresión · Detección</span>
        </div>
      </div>

      {/* ==============================================================
          BARRA DE BÚSQUEDA Y CONTROLES DE FILTRADO
         ============================================================== */}
      <div
        className="card"
        style={{
          padding: '18px 22px',
          background: 'rgba(6, 12, 24, 0.95)',
          border: '1px solid rgba(0, 229, 255, 0.2)',
          marginBottom: '24px',
        }}
      >
        <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap', alignItems: 'center' }}>
          {/* Input de búsqueda */}
          <div style={{ flex: '1 1 260px', position: 'relative', display: 'flex', alignItems: 'center' }}>
            <svg
              viewBox="0 0 24 24"
              width="18"
              height="18"
              fill="none"
              stroke="#00e5ff"
              strokeWidth="2"
              style={{ position: 'absolute', left: '12px' }}
            >
              <circle cx="11" cy="11" r="7" />
              <path d="M20 20l-4-4" />
            </svg>
            <input
              type="text"
              placeholder={t('Buscar por ID (ej. PSI-159), nombre, combustible o pilar…')}
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              style={{
                width: '100%',
                padding: '9px 12px 9px 38px',
                background: 'rgba(15, 23, 42, 0.8)',
                border: '1px solid rgba(0, 229, 255, 0.25)',
                borderRadius: '8px',
                color: '#ffffff',
                fontSize: '13.5px',
                outline: 'none',
              }}
            />
          </div>

          {/* Selector de ordenamiento */}
          <select
            value={sortOrder}
            onChange={(e) => setSortOrder(e.target.value)}
            style={{
              padding: '9px 14px',
              background: 'rgba(15, 23, 42, 0.9)',
              border: '1px solid rgba(0, 229, 255, 0.3)',
              borderRadius: '8px',
              color: '#38bdf8',
              fontSize: '13px',
              fontWeight: 600,
              cursor: 'pointer',
            }}
          >
            <option value="priority_asc">{t('⬆ Mayor a menor prioridad (#1 → #24)')}</option>
            <option value="priority_desc">{t('⬇ Menor a mayor prioridad (#24 → #1)')}</option>
          </select>

          {/* Botón de reset */}
          {(searchQuery || selectedTier !== 'ALL' || selectedPillar !== 'ALL' || selectedGravity !== 'ALL') && (
            <button
              type="button"
              onClick={handleResetFilters}
              style={{
                padding: '8px 14px',
                background: 'rgba(239, 68, 68, 0.15)',
                border: '1px solid #ef4444',
                borderRadius: '8px',
                color: '#fca5a5',
                fontSize: '12.5px',
                fontWeight: 600,
                cursor: 'pointer',
              }}
            >
              ✕ {t('Limpiar filtros')}
            </button>
          )}
        </div>

        {/* Chips de filtrado rápido */}
        <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', marginTop: '16px', paddingTop: '14px', borderTop: '1px solid rgba(255, 255, 255, 0.08)' }}>
          <span style={{ fontSize: '12px', color: '#8fa0b8', alignSelf: 'center', fontWeight: 600, marginRight: '4px' }}>
            {t('Nivel de Prioridad')}:
          </span>

          <button
            type="button"
            className={`curie-chip ${selectedTier === 'ALL' ? 'on' : ''}`}
            onClick={() => setSelectedTier('ALL')}
            style={{
              background: selectedTier === 'ALL' ? 'rgba(0, 229, 255, 0.2)' : 'transparent',
              borderColor: selectedTier === 'ALL' ? '#00e5ff' : 'rgba(255, 255, 255, 0.15)',
              color: selectedTier === 'ALL' ? '#00e5ff' : '#94a3b8',
              fontWeight: selectedTier === 'ALL' ? 700 : 500,
            }}
          >
            {t('Todas')} (24)
          </button>

          <button
            type="button"
            className={`curie-chip ${selectedTier === 'CORE' ? 'on' : ''}`}
            onClick={() => setSelectedTier('CORE')}
            style={{
              background: selectedTier === 'CORE' ? 'rgba(37, 240, 138, 0.2)' : 'transparent',
              borderColor: selectedTier === 'CORE' ? '#25f08a' : 'rgba(255, 255, 255, 0.15)',
              color: selectedTier === 'CORE' ? '#25f08a' : '#94a3b8',
              fontWeight: selectedTier === 'CORE' ? 700 : 500,
            }}
          >
            ★ {t('Prioridad 1: Core Flight')} ({coreCount})
          </button>

          <button
            type="button"
            className={`curie-chip ${selectedTier === 'SECONDARY' ? 'on' : ''}`}
            onClick={() => setSelectedTier('SECONDARY')}
            style={{
              background: selectedTier === 'SECONDARY' ? 'rgba(167, 139, 250, 0.2)' : 'transparent',
              borderColor: selectedTier === 'SECONDARY' ? '#a78bfa' : 'rgba(255, 255, 255, 0.15)',
              color: selectedTier === 'SECONDARY' ? '#c4b5fd' : '#94a3b8',
              fontWeight: selectedTier === 'SECONDARY' ? 700 : 500,
            }}
          >
            ✦ {t('Prioridad 2: Modelado & Catálogo')} ({secondaryCount})
          </button>

          {/* Separador */}
          <span style={{ fontSize: '12px', color: '#8fa0b8', alignSelf: 'center', fontWeight: 600, marginLeft: '8px', marginRight: '4px' }}>
            {t('Pilar')}:
          </span>

          {['Prevention & Flammability', 'Suppression', 'Detection'].map((p) => {
            const isSel = selectedPillar === p;
            const count = investigations.filter((x) => x.safety_pillar === p).length;
            const label = p === 'Prevention & Flammability' ? 'Prevención' : p === 'Suppression' ? 'Supresión' : 'Detección';
            return (
              <button
                key={p}
                type="button"
                className={`curie-chip ${isSel ? 'on' : ''}`}
                onClick={() => setSelectedPillar(isSel ? 'ALL' : p)}
                style={{
                  background: isSel ? 'rgba(255, 122, 20, 0.2)' : 'transparent',
                  borderColor: isSel ? '#ff7a14' : 'rgba(255, 255, 255, 0.15)',
                  color: isSel ? '#ff9a4a' : '#94a3b8',
                }}
              >
                {label} ({count})
              </button>
            );
          })}
        </div>
      </div>

      {/* ==============================================================
          LISTA DE LAS 24 INVESTIGACIONES ORDENADAS POR PRIORIDAD
         ============================================================== */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
        {filteredInvestigations.length === 0 ? (
          <div className="card" style={{ textAlign: 'center', padding: '40px 20px' }}>
            <p style={{ color: '#8fa0b8', fontSize: '16px' }}>{t('No se encontraron investigaciones con los filtros seleccionados.')}</p>
            <button type="button" className="btn" onClick={handleResetFilters} style={{ marginTop: '10px' }}>
              {t('Ver las 24 investigaciones')}
            </button>
          </div>
        ) : (
          filteredInvestigations.map((inv) => {
            const rank = inv.priority_rank ?? 99;
            const isCore = inv.priority_tier?.toLowerCase().includes('core');
            const pillarColor =
              inv.safety_pillar === 'Prevention & Flammability'
                ? '#ff7a14'
                : inv.safety_pillar === 'Suppression'
                ? '#38bdf8'
                : '#c084fc';

            const score = inv.priority_score ?? (isCore ? 80 : 60);

            // Determinar etiqueta limpia de URL de la NASA
            const cleanUrl = (inv.source_url || '')
              .replace(/\[|\]|\(|\)/g, '')
              .replace(/.*(https:\/\/psi\.nasa\.gov[^\s]+).*/, '$1') ||
              `https://psi.nasa.gov/physci/repo/data/investigations/${inv.id}`;

            return (
              <div
                key={inv.id}
                className="card"
                style={{
                  padding: '20px 24px',
                  background: isCore ? 'rgba(9, 18, 38, 0.95)' : 'rgba(7, 13, 26, 0.85)',
                  border: isCore ? '1px solid rgba(0, 229, 255, 0.35)' : '1px solid rgba(255, 255, 255, 0.1)',
                  borderRadius: '14px',
                  transition: 'all 0.2s ease',
                  boxShadow: isCore ? '0 4px 20px rgba(0, 229, 255, 0.06)' : 'none',
                }}
              >
                <div style={{ display: 'flex', gap: '18px', alignItems: 'flex-start', flexWrap: 'wrap' }}>
                  {/* Badge de Ranking de Prioridad */}
                  <div
                    style={{
                      display: 'flex',
                      flexDirection: 'column',
                      alignItems: 'center',
                      justifyContent: 'center',
                      minWidth: '70px',
                      padding: '10px 8px',
                      borderRadius: '10px',
                      background: isCore ? 'rgba(0, 229, 255, 0.12)' : 'rgba(167, 139, 250, 0.12)',
                      border: isCore ? '1px solid #00e5ff' : '1px solid #a78bfa',
                      textAlign: 'center',
                    }}
                  >
                    <span style={{ fontSize: '10px', fontWeight: 800, textTransform: 'uppercase', color: isCore ? '#00e5ff' : '#c4b5fd' }}>
                      {t('PRIORIDAD')}
                    </span>
                    <span style={{ fontSize: '24px', fontWeight: 900, color: '#ffffff', lineHeight: 1.1 }}>
                      #{rank}
                    </span>
                    <span style={{ fontSize: '10.5px', color: '#8fa0b8', marginTop: '2px' }}>
                      {score.toFixed(1)}/100
                    </span>
                  </div>

                  {/* Contenido Principal de la Investigación */}
                  <div style={{ flex: '1 1 500px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap', marginBottom: '6px' }}>
                      <span
                        style={{
                          fontSize: '12px',
                          fontWeight: 800,
                          padding: '2px 8px',
                          borderRadius: '6px',
                          background: 'rgba(255, 255, 255, 0.08)',
                          color: '#38bdf8',
                          letterSpacing: '0.5px',
                        }}
                      >
                        {inv.id}
                      </span>

                      <span
                        style={{
                          fontSize: '11px',
                          fontWeight: 700,
                          padding: '2px 8px',
                          borderRadius: '6px',
                          background: isCore ? 'rgba(37, 240, 138, 0.15)' : 'rgba(167, 139, 250, 0.15)',
                          color: isCore ? '#25f08a' : '#c4b5fd',
                          border: isCore ? '1px solid rgba(37, 240, 138, 0.3)' : '1px solid rgba(167, 139, 250, 0.3)',
                        }}
                      >
                        {isCore ? '★ ' + t('CORE FLIGHT') : '✦ ' + t('SECONDARY')}
                      </span>

                      <span
                        style={{
                          fontSize: '11px',
                          fontWeight: 600,
                          padding: '2px 8px',
                          borderRadius: '6px',
                          background: `${pillarColor}20`,
                          color: pillarColor,
                          border: `1px solid ${pillarColor}40`,
                        }}
                      >
                        {inv.safety_pillar}
                      </span>

                      <span
                        style={{
                          fontSize: '11px',
                          fontWeight: 500,
                          padding: '2px 8px',
                          borderRadius: '6px',
                          background: 'rgba(255, 255, 255, 0.06)',
                          color: '#94a3b8',
                        }}
                      >
                        {inv.gravity_condition || 'Microgravedad'}
                      </span>

                      {inv.fuel_category && inv.fuel_category !== 'Not reported' && (
                        <span
                          style={{
                            fontSize: '11px',
                            fontWeight: 500,
                            padding: '2px 8px',
                            borderRadius: '6px',
                            background: 'rgba(255, 255, 255, 0.06)',
                            color: '#cbd5e1',
                          }}
                        >
                          🔥 {inv.fuel_category}
                        </span>
                      )}
                    </div>

                    <h3 style={{ margin: '4px 0 8px 0', fontSize: '17px', color: '#ffffff', lineHeight: 1.35 }}>
                      {inv.name}
                    </h3>

                    <p style={{ margin: '0 0 12px 0', fontSize: '13px', color: '#94a3b8', lineHeight: 1.55 }}>
                      {inv.summary_snippet}
                    </p>

                    {/* Investigaciones vinculadas */}
                    {Array.isArray(inv.related_investigations) && inv.related_investigations.length > 0 && (
                      <div style={{ display: 'flex', alignItems: 'center', gap: '6px', marginBottom: '12px', flexWrap: 'wrap' }}>
                        <small style={{ color: '#64748b', fontSize: '11px', fontWeight: 600 }}>{t('Relacionadas')}:</small>
                        {inv.related_investigations.map((relId) => (
                          <span
                            key={relId}
                            style={{
                              fontSize: '10.5px',
                              padding: '1px 6px',
                              borderRadius: '4px',
                              background: 'rgba(255, 255, 255, 0.05)',
                              color: '#38bdf8',
                              border: '1px solid rgba(56, 189, 248, 0.2)',
                            }}
                          >
                            {relId}
                          </span>
                        ))}
                      </div>
                    )}

                    {/* Botones de acción */}
                    <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap', alignItems: 'center' }}>
                      <a
                        href={cleanUrl}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="curie-chip"
                        style={{
                          textDecoration: 'none',
                          padding: '5px 12px',
                          fontSize: '11.5px',
                          background: 'rgba(0, 229, 255, 0.1)',
                          borderColor: '#00e5ff',
                          color: '#7dd3fc',
                          fontWeight: 600,
                          borderRadius: '6px',
                        }}
                      >
                        NASA PSI Repo ↗
                      </a>

                      <button
                        type="button"
                        className="curie-chip"
                        onClick={() => handleAskCurie(inv)}
                        style={{
                          padding: '5px 12px',
                          fontSize: '11.5px',
                          background: 'rgba(255, 122, 20, 0.12)',
                          borderColor: '#ff7a14',
                          color: '#ff9a4a',
                          fontWeight: 600,
                          borderRadius: '6px',
                          cursor: 'pointer',
                        }}
                      >
                        💬 {t('Consultar a Curie sobre esta investigación')}
                      </button>

                      {isCore && (
                        <button
                          type="button"
                          className="curie-chip"
                          onClick={() => go('lib')}
                          style={{
                            padding: '5px 12px',
                            fontSize: '11.5px',
                            background: 'rgba(37, 240, 138, 0.1)',
                            borderColor: '#25f08a',
                            color: '#86efac',
                            fontWeight: 600,
                            borderRadius: '6px',
                            cursor: 'pointer',
                          }}
                        >
                          📄 {t('Ver Ensayos en Catálogo')} →
                        </button>
                      )}
                    </div>
                  </div>
                </div>
              </div>
            );
          })
        )}
      </div>
    </main>
  );
}
