'use client';

import React, { useState, useMemo, useEffect } from 'react';
import { createPortal } from 'react-dom';
import { useNavigation } from '@/context/NavigationContext';
import { useI18n } from '@/context/I18nContext';
import { catalogExperiments } from '@/lib/api';
import { getActiveCurieFilter, clearCurieFilter } from '@/lib/curieSearchService';

// Map real investigation visuals to NASA combustion imagery and flame diagrams
const INVESTIGATION_VISUALS = {
  BRE: {
    badge: 'ACME BRE · PSI-20',
    color: '#00e5ff',
    tag: 'ISS · Combustion Integrated Rack',
    img: '/assets/experiments-card-1.jpg',
    flameType: 'Simulación de Plásticos en Quemador de Gas',
  },
  'BASS-II': {
    badge: 'BASS-II · PSI-25',
    color: '#25f08a',
    tag: 'ISS · Microgravity Science Glovebox',
    img: '/assets/experiments-card-2.jpg',
    flameType: 'Combustión de Sólidos Reales (PMMA / Algodón)',
  },
  BASS: {
    badge: 'BASS · PSI-26',
    color: '#38bdf8',
    tag: 'ISS · Microgravity Science Glovebox',
    img: '/assets/experiments-card-3.jpg',
    flameType: 'Ensayos Fundacionales de Supresión en Sólidos',
  },
  'CFI-G': {
    badge: 'CFI-G · PSI-159',
    color: '#a78bfa',
    tag: 'ISS · CIR MDCA',
    img: '/assets/experiments-card-4.jpg',
    flameType: 'Llamas Frías Esféricas Invisibles (300–600 °C)',
  },
  FLEX: {
    badge: 'FLEX · PSI-69',
    color: '#f43f5e',
    tag: 'ISS · CIR Droplet Chamber',
    img: '/assets/experiments-card-5.jpg',
    flameType: 'Gotas Líquidas Flotantes (Heptano / Metanol)',
  },
  'FLEX-2': {
    badge: 'FLEX-2 · PSI-68',
    color: '#fb7185',
    tag: 'ISS · CIR Droplet Chamber',
    img: '/assets/experiments-card-6.jpg',
    flameType: 'Gotas Esféricas y Combustión Secundaria',
  },
  'SAFFIRE-II': {
    badge: 'SAFFIRE-II · PSI-99',
    color: '#ff7a2e',
    tag: 'Vehículo Cygnus · Vuelo Orbital',
    img: '/assets/experiments-card-1.jpg',
    flameType: 'Incendios a Escala Real en Nave de Carga',
  },
  'SAFFIRE-I': {
    badge: 'SAFFIRE-I · PSI-98',
    color: '#ff7a2e',
    tag: 'Vehículo Cygnus · Vuelo Orbital',
    img: '/assets/experiments-card-1.jpg',
    flameType: 'Incendio a Gran Escala sobre Tela Sibal',
  },
  'SAFFIRE-III': {
    badge: 'SAFFIRE-III · PSI-100',
    color: '#ff7a2e',
    tag: 'Vehículo Cygnus · Vuelo Orbital',
    img: '/assets/experiments-card-1.jpg',
    flameType: 'Propagación a Gran Escala con Flujo Forzado',
  },
  'E-FIELD': {
    badge: 'E-FIELD · PSI-22',
    color: '#eab308',
    tag: 'ISS · CIR Chamber',
    img: '/assets/experiments-card-4.jpg',
    flameType: 'Control y Extinción por Campos Eléctricos',
  },
  'SAME-R': {
    badge: 'SAME-R · PSI-101',
    color: '#94a3b8',
    tag: 'ISS · Sensor Rack',
    img: '/assets/experiments-card-3.jpg',
    flameType: 'Detección de Humo y Aglomeración de Aerosoles',
  },
  SAME: {
    badge: 'SAME · PSI-102',
    color: '#94a3b8',
    tag: 'ISS · Sensor Rack',
    img: '/assets/experiments-card-3.jpg',
    flameType: 'Aerosoles de Pirólisis y Cables Sobrecalentados',
  },
};

export default function ExperimentsView({ embedded = false } = {}) {
  const { go, setSelectedExperimentIndex } = useNavigation();
  const { t, lang } = useI18n();

  // Filters state
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedInv, setSelectedInv] = useState('ALL');
  const [selectedOutcome, setSelectedOutcome] = useState('ALL'); // 'ALL' | 'sustained' | 'extinguished' | 'unstable'
  const [selectedFuelType, setSelectedFuelType] = useState('ALL'); // 'ALL' | 'Gas' | 'Sólido' | 'Líquido'
  const [currentPage, setCurrentPage] = useState(1);
  const PAGE_SIZE = 12;

  // Selected detail modal
  const [detailExp, setDetailExp] = useState(null);
  const [mounted, setMounted] = useState(false);

  // Filtro activo sincronizado de Marie Curie
  const [curieFilter, setCurieFilter] = useState(null);

  useEffect(() => {
    setMounted(true);
  }, []);

  useEffect(() => {
    const active = getActiveCurieFilter();
    if (active) {
      setCurieFilter(active);
    }

    const handleCurieFilterEvent = (e) => {
      const data = e.detail;
      if (data) {
        setCurieFilter(data);
        setCurrentPage(1);
      }
    };

    const handleClearFilterEvent = () => {
      setCurieFilter(null);
    };

    window.addEventListener('curie:filter-experiments', handleCurieFilterEvent);
    window.addEventListener('curie:clear-filter', handleClearFilterEvent);

    return () => {
      window.removeEventListener('curie:filter-experiments', handleCurieFilterEvent);
      window.removeEventListener('curie:clear-filter', handleClearFilterEvent);
    };
  }, []);

  // Filtered experiments list
  const filteredExperiments = useMemo(() => {
    const q = searchQuery.toLowerCase().trim();

    return catalogExperiments.filter((exp) => {
      // Filtro activo de Marie Curie
      if (curieFilter) {
        const expIds = curieFilter.experimentIds || [];
        const expList = curieFilter.experiments || [];
        const invList = curieFilter.investigations || [];

        if (expIds.length > 0 || expList.length > 0) {
          const expNameUp = String(exp.name || exp.id || '').toUpperCase();

          const matchesId = expIds.some((id) => {
            const idUp = String(id).toUpperCase();
            return expNameUp === idUp || expNameUp.includes(idUp) || idUp.includes(expNameUp);
          });

          const matchesExpObj = expList.some((e) => {
            const eName = String(e.experiment_name || e.name || e.id || '').toUpperCase();
            return eName && (expNameUp === eName || expNameUp.includes(eName) || eName.includes(expNameUp));
          });

          if (!matchesId && !matchesExpObj) return false;
        } else if (invList.length > 0) {
          const expInvUp = String(exp.investigation || '').toUpperCase();
          const matchesInv = invList.some((inv) => {
            const invUp = String(typeof inv === 'string' ? inv : (inv?.id || inv?.name || '')).toUpperCase();
            return invUp && (expInvUp.includes(invUp) || invUp.includes(expInvUp));
          });

          if (!matchesInv) return false;
        }
      }

      // Text search
      if (q) {
        const text = (
          exp.name +
          ' ' +
          (exp.title || '') +
          ' ' +
          (exp.investigation || '') +
          ' ' +
          (exp.fuel || '') +
          ' ' +
          (exp.objective || '')
        ).toLowerCase();
        if (!text.includes(q)) return false;
      }

      // Filter by Investigation
      if (selectedInv !== 'ALL') {
        if (exp.investigation !== selectedInv) return false;
      }

      // Filter by Outcome
      if (selectedOutcome !== 'ALL') {
        const out = (exp.outcome || '').toLowerCase();
        if (selectedOutcome === 'sustained' && !out.includes('sustain')) return false;
        if (selectedOutcome === 'extinguished' && !out.includes('extinguish') && !out.includes('quench')) return false;
        if (selectedOutcome === 'unstable' && !out.includes('unstable')) return false;
      }

      // Filter by Fuel Type
      if (selectedFuelType !== 'ALL') {
        if (exp.fuel_type !== selectedFuelType) return false;
      }

      return true;
    });
  }, [searchQuery, selectedInv, selectedOutcome, selectedFuelType, curieFilter]);

  // Pagination calculation
  const totalItems = filteredExperiments.length;
  const totalPages = Math.max(1, Math.ceil(totalItems / PAGE_SIZE));
  const pagedExperiments = useMemo(() => {
    const start = (currentPage - 1) * PAGE_SIZE;
    return filteredExperiments.slice(start, start + PAGE_SIZE);
  }, [filteredExperiments, currentPage]);

  const handlePageChange = (newPage) => {
    if (newPage >= 1 && newPage <= totalPages) {
      setCurrentPage(newPage);
      window.scrollTo({ top: 120, behavior: 'smooth' });
    }
  };

  const handleResetFilters = () => {
    setSearchQuery('');
    setSelectedInv('ALL');
    setSelectedOutcome('ALL');
    setSelectedFuelType('ALL');
    setCurieFilter(null);
    clearCurieFilter();
    setCurrentPage(1);
  };

  const Container = embedded ? 'section' : 'main';

  return (
    <Container
      className={embedded ? 'home-experiments-container on z' : 'view on z'}
      id={embedded ? 'home-experiments' : 'lib'}
      style={{
        paddingLeft: embedded ? 0 : '32px',
        paddingRight: embedded ? 0 : '32px',
        paddingTop: '16px',
        paddingBottom: '60px',
        width: '100%',
        boxSizing: 'border-box',
      }}
    >
      {/* HEADER CIENTÍFICO AEROESPACIAL */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '14px', marginBottom: '20px' }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <span style={{ fontSize: '26px' }}>🔬</span>
            <h2 style={{ margin: 0, fontSize: '26px', letterSpacing: '-0.5px' }}>
              {t('Catálogo Oficial de Ensayos de Combustión')}
            </h2>
            <span className="tag t-u" style={{ background: 'rgba(37, 240, 138, 0.15)', borderColor: '#25f08a', color: '#25f08a' }}>
              ✓ 1,219 CORRIDAS REALES NASA PSI
            </span>
          </div>
          <p style={{ margin: '6px 0 0 0', color: '#8fa0b8', fontSize: '14.5px', maxWidth: '850px', lineHeight: 1.5 }}>
            {t(
              'Explora cada una de las 1,219 pruebas de combustión realizadas en órbita a bordo de la Estación Espacial Internacional y vehículos Cygnus. Examina parámetros de oxígeno, presiones, regímenes de flujo y desenlaces certificados.'
            )}
          </p>
        </div>

        {/* ACCIONES RÁPIDAS */}
        <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
          <button
            type="button"
            onClick={() => go('set')}
            style={{
              padding: '10px 16px',
              background: 'linear-gradient(135deg, #0284c7 0%, #0369a1 100%)',
              color: '#ffffff',
              border: '1px solid #38bdf8',
              borderRadius: '10px',
              fontWeight: 600,
              fontSize: '13.5px',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
            }}
          >
            🔥 {t('Simular en 3D')}
          </button>
          <button
            type="button"
            onClick={() => go('data')}
            style={{
              padding: '10px 16px',
              background: 'rgba(9, 17, 34, 0.85)',
              color: '#38bdf8',
              border: '1px solid rgba(0, 229, 255, 0.3)',
              borderRadius: '10px',
              fontWeight: 600,
              fontSize: '13.5px',
              cursor: 'pointer',
            }}
          >
            📊 {t('Ver 21 Gráficos Reales')}
          </button>
        </div>
      </div>

      {/* BARRA DE FILTRADO Y BÚSQUEDA AVANZADA */}
      <div
        className="card"
        style={{
          padding: '18px 22px',
          background: 'rgba(9, 17, 34, 0.95)',
          border: '1px solid rgba(0, 229, 255, 0.25)',
          borderRadius: '14px',
          marginBottom: '24px',
        }}
      >
        <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap', alignItems: 'center' }}>
          {/* Input de Búsqueda */}
          <div style={{ flex: '1 1 260px', position: 'relative', display: 'flex', alignItems: 'center' }}>
            <span style={{ position: 'absolute', left: '12px', fontSize: '15px', color: '#00e5ff' }}>🔍</span>
            <input
              type="text"
              placeholder={t('Buscar por código (ej: BRE-19039-01, CFI, BASS), combustible o notas...')}
              value={searchQuery}
              onChange={(e) => {
                setSearchQuery(e.target.value);
                setCurrentPage(1);
              }}
              style={{
                width: '100%',
                padding: '10px 14px 10px 38px',
                background: 'rgba(6, 12, 24, 0.85)',
                border: '1px solid rgba(0, 229, 255, 0.3)',
                borderRadius: '10px',
                color: '#ffffff',
                fontSize: '13.5px',
                outline: 'none',
              }}
            />
          </div>

          {/* Filtro: Investigación NASA */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            <span style={{ fontSize: '12.5px', color: '#8fa0b8', fontWeight: 600 }}>Proyecto:</span>
            <select
              value={selectedInv}
              onChange={(e) => {
                setSelectedInv(e.target.value);
                setCurrentPage(1);
              }}
              style={{
                padding: '10px 12px',
                background: 'rgba(6, 12, 24, 0.85)',
                border: '1px solid rgba(255, 255, 255, 0.15)',
                borderRadius: '10px',
                color: '#ffffff',
                fontSize: '13px',
                outline: 'none',
                cursor: 'pointer',
              }}
            >
              <option value="ALL">Todas las Investigaciones (12)</option>
              <option value="BRE">ACME BRE (43 corridas)</option>
              <option value="BASS-II">BASS-II (129 corridas)</option>
              <option value="BASS">BASS-I (121 corridas)</option>
              <option value="CFI-G">CFI-G (333 corridas)</option>
              <option value="FLEX">FLEX (274 corridas)</option>
              <option value="FLEX-2">FLEX-2 (160 corridas)</option>
              <option value="SAFFIRE-II">SAFFIRE-II (15 corridas)</option>
              <option value="SAFFIRE-I">SAFFIRE-I (4 corridas)</option>
              <option value="SAFFIRE-III">SAFFIRE-III (2 corridas)</option>
              <option value="E-FIELD">E-FIELD (21 corridas)</option>
              <option value="SAME-R">SAME-R (109 corridas)</option>
              <option value="SAME">SAME (8 corridas)</option>
            </select>
          </div>

          {/* Filtro: Desenlace */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            <span style={{ fontSize: '12.5px', color: '#8fa0b8', fontWeight: 600 }}>Desenlace:</span>
            <select
              value={selectedOutcome}
              onChange={(e) => {
                setSelectedOutcome(e.target.value);
                setCurrentPage(1);
              }}
              style={{
                padding: '10px 12px',
                background: 'rgba(6, 12, 24, 0.85)',
                border: '1px solid rgba(255, 255, 255, 0.15)',
                borderRadius: '10px',
                color: '#ffffff',
                fontSize: '13px',
                outline: 'none',
                cursor: 'pointer',
              }}
            >
              <option value="ALL">Todos los Desenlaces</option>
              <option value="sustained">🟢 Sostenida (Estable)</option>
              <option value="extinguished">🔴 Autoextinguida (Asfixia)</option>
              <option value="unstable">🟡 Inestable / Oscilante</option>
            </select>
          </div>

          {/* Filtro: Tipo de Combustible */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            <span style={{ fontSize: '12.5px', color: '#8fa0b8', fontWeight: 600 }}>Fase:</span>
            <select
              value={selectedFuelType}
              onChange={(e) => {
                setSelectedFuelType(e.target.value);
                setCurrentPage(1);
              }}
              style={{
                padding: '10px 12px',
                background: 'rgba(6, 12, 24, 0.85)',
                border: '1px solid rgba(255, 255, 255, 0.15)',
                borderRadius: '10px',
                color: '#ffffff',
                fontSize: '13px',
                outline: 'none',
                cursor: 'pointer',
              }}
            >
              <option value="ALL">Todas las Fases</option>
              <option value="Gas">Gas (Etileno, Metano, Butano)</option>
              <option value="Sólido">Sólido (Acrílico PMMA, Telas, Algodón)</option>
              <option value="Líquido">Líquido (Heptano, Metanol en gotas)</option>
            </select>
          </div>

          {/* Reset button */}
          {(searchQuery || selectedInv !== 'ALL' || selectedOutcome !== 'ALL' || selectedFuelType !== 'ALL' || curieFilter) && (
            <button
              type="button"
              onClick={handleResetFilters}
              style={{
                padding: '10px 14px',
                background: 'rgba(239, 68, 68, 0.15)',
                color: '#f87171',
                border: '1px solid #ef4444',
                borderRadius: '10px',
                fontSize: '12.5px',
                fontWeight: 600,
                cursor: 'pointer',
              }}
            >
              Limpiar filtros
            </button>
          )}
        </div>

        {/* Banner de Filtro Activo de Marie Curie */}
        {curieFilter && (
          <div
            style={{
              marginTop: '12px',
              padding: '10px 16px',
              borderRadius: '10px',
              background: 'linear-gradient(90deg, rgba(0, 229, 255, 0.12), rgba(56, 189, 248, 0.08))',
              border: '1px solid rgba(0, 229, 255, 0.35)',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              flexWrap: 'wrap',
              gap: '8px',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <span style={{ fontSize: '16px' }}>🔬</span>
              <div>
                <b style={{ color: '#00e5ff', fontSize: '13px' }}>
                  Filtro activo de Margaret:
                </b>{' '}
                <span style={{ color: '#f8fafc', fontSize: '13px' }}>
                  {curieFilter.query || 'Ensayos coincidentes con tus parámetros de búsqueda'}
                </span>
                <span style={{ color: '#94a3b8', fontSize: '12px', marginLeft: '8px' }}>
                  ({filteredExperiments.length} ensayos coincidentes)
                </span>
              </div>
            </div>
            <button
              type="button"
              onClick={handleResetFilters}
              style={{
                padding: '4px 10px',
                fontSize: '11.5px',
                borderRadius: '6px',
                background: 'rgba(255, 255, 255, 0.08)',
                border: '1px solid rgba(255, 255, 255, 0.2)',
                color: '#ffffff',
                cursor: 'pointer',
                fontWeight: 600,
              }}
            >
              ✕ Quitar filtro
            </button>
          </div>
        )}

        {/* Indicador de Conteo */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '12px', fontSize: '13px', color: '#8fa0b8', borderTop: '1px solid rgba(255,255,255,0.06)', paddingTop: '10px' }}>
          <span>
            Mostrando <b>{Math.min(PAGE_SIZE, pagedExperiments.length)}</b> de <b style={{ color: '#00e5ff' }}>{totalItems.toLocaleString()}</b> ensayos certificados de la NASA
          </span>
          <span>Página {currentPage} de {totalPages}</span>
        </div>
      </div>

      {/* GRID DE TARJETAS DE ENSAYO CIENTÍFICO (DISEÑO AEROESPACIAL PREMIUM) */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fill, minmax(360px, 1fr))',
          gap: '20px',
          marginBottom: '30px',
        }}
      >
        {pagedExperiments.length === 0 ? (
          <div style={{ gridColumn: '1 / -1', padding: '60px 20px', textAlign: 'center', background: 'rgba(9, 17, 34, 0.6)', borderRadius: '16px', border: '1px dashed rgba(255, 255, 255, 0.15)' }}>
            <span style={{ fontSize: '36px', display: 'block', marginBottom: '12px' }}>🛰️</span>
            <h3 style={{ margin: '0 0 6px 0', fontSize: '18px', color: '#ffffff' }}>No se encontraron ensayos con estos filtros</h3>
            <p style={{ margin: 0, color: '#8fa0b8', fontSize: '14px' }}>Intenta cambiar los parámetros de búsqueda o limpiar los filtros.</p>
            <button
              type="button"
              onClick={handleResetFilters}
              style={{
                marginTop: '16px',
                padding: '8px 18px',
                background: '#0284c7',
                color: '#ffffff',
                border: 'none',
                borderRadius: '8px',
                fontSize: '13px',
                fontWeight: 600,
                cursor: 'pointer',
              }}
            >
              Restablecer filtros
            </button>
          </div>
        ) : (
          pagedExperiments.map((exp, idx) => {
            const visual = INVESTIGATION_VISUALS[exp.investigation] || {
              badge: exp.investigation,
              color: '#38bdf8',
              tag: exp.facility || 'ISS Microgravedad',
              img: '/assets/experiments-card-1.jpg',
              flameType: 'Ensayo de Combustión Orbital',
            };

            const isSustained = exp.obs_state === 'sust' || (exp.outcome || '').includes('sustain');
            const isExtinguished = exp.obs_state === 'out' || (exp.outcome || '').includes('extinguish');

            return (
              <div
                key={exp.id || idx}
                className="card"
                onClick={() => setDetailExp(exp)}
                style={{
                  background: 'rgba(9, 17, 34, 0.9)',
                  border: `1px solid rgba(0, 229, 255, 0.2)`,
                  borderRadius: '14px',
                  overflow: 'hidden',
                  cursor: 'pointer',
                  display: 'flex',
                  flexDirection: 'column',
                  transition: 'all 0.22s ease',
                  boxShadow: '0 4px 20px rgba(0, 0, 0, 0.5)',
                }}
                onMouseEnter={(e) => {
                  e.currentTarget.style.transform = 'translateY(-4px)';
                  e.currentTarget.style.borderColor = visual.color;
                  e.currentTarget.style.boxShadow = `0 10px 30px rgba(0, 229, 255, 0.25)`;
                }}
                onMouseLeave={(e) => {
                  e.currentTarget.style.transform = 'translateY(0)';
                  e.currentTarget.style.borderColor = 'rgba(0, 229, 255, 0.2)';
                  e.currentTarget.style.boxShadow = '0 4px 20px rgba(0, 0, 0, 0.5)';
                }}
              >
                {/* Header de la tarjeta */}
                <div
                  style={{
                    padding: '12px 16px',
                    background: 'rgba(6, 12, 24, 0.95)',
                    borderBottom: '1px solid rgba(255, 255, 255, 0.08)',
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                  }}
                >
                  <span
                    style={{
                      padding: '3px 10px',
                      borderRadius: '6px',
                      background: `rgba(0, 229, 255, 0.12)`,
                      border: `1px solid ${visual.color}`,
                      color: visual.color,
                      fontWeight: 700,
                      fontSize: '11.5px',
                      letterSpacing: '0.5px',
                    }}
                  >
                    {visual.badge}
                  </span>

                  {/* Badge de Desenlace Certificado */}
                  <span
                    style={{
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '5px',
                      padding: '3px 10px',
                      borderRadius: '20px',
                      fontSize: '11px',
                      fontWeight: 700,
                      background: isSustained ? 'rgba(37, 240, 138, 0.18)' : (isExtinguished ? 'rgba(239, 68, 68, 0.18)' : 'rgba(245, 158, 11, 0.18)'),
                      color: isSustained ? '#25f08a' : (isExtinguished ? '#f87171' : '#fbbf24'),
                      border: `1px solid ${isSustained ? '#25f08a' : (isExtinguished ? '#ef4444' : '#f59e0b')}`,
                    }}
                  >
                    {isSustained ? '● SOSTENIDA' : (isExtinguished ? '■ AUTOEXTINGUIDA' : '▲ INESTABLE')}
                  </span>
                </div>

                {/* Contenido Principal */}
                <div style={{ padding: '16px 18px', flex: 1, display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
                  <div>
                    {/* Código del Ensayo */}
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '6px' }}>
                      <span style={{ fontSize: '13px', color: '#8fa0b8' }}>Ensayo:</span>
                      <b style={{ fontSize: '16px', color: '#ffffff', letterSpacing: '0.3px' }}>{exp.name}</b>
                      <span style={{ fontSize: '11px', color: '#64748b', marginLeft: 'auto' }}>{visual.tag}</span>
                    </div>

                    <div style={{ fontSize: '13px', color: '#38bdf8', marginBottom: '14px', fontWeight: 600 }}>
                      🧪 {exp.fuel} · <span style={{ color: '#94a3b8' }}>Fase: {exp.fuel_type}</span>
                    </div>

                    {/* Matriz de Parámetros Físicos Cuantitativos */}
                    <div
                      style={{
                        display: 'grid',
                        gridTemplateColumns: 'repeat(3, 1fr)',
                        gap: '8px',
                        background: 'rgba(6, 12, 24, 0.65)',
                        padding: '10px 12px',
                        borderRadius: '10px',
                        border: '1px solid rgba(255, 255, 255, 0.06)',
                        marginBottom: '14px',
                        fontSize: '12px',
                      }}
                    >
                      <div>
                        <span style={{ color: '#8fa0b8', display: 'block' }}>OXÍGENO</span>
                        <b style={{ color: '#00e5ff', fontSize: '13.5px' }}>
                          {exp.o2 != null ? `${exp.o2}% O₂` : '21.0%'}
                        </b>
                      </div>
                      <div>
                        <span style={{ color: '#8fa0b8', display: 'block' }}>PRESIÓN</span>
                        <b style={{ color: '#25f08a', fontSize: '13.5px' }}>
                          {exp.pressure_kpa != null ? `${exp.pressure_kpa} kPa` : '101.3 kPa'}
                        </b>
                      </div>
                      <div>
                        <span style={{ color: '#8fa0b8', display: 'block' }}>FLUJO AIRE</span>
                        <b style={{ color: '#ff9a4a', fontSize: '13.5px' }}>
                          {exp.flow_cm_s != null ? `${exp.flow_cm_s} cm/s` : '0 cm/s'}
                        </b>
                      </div>
                    </div>

                    {/* Breve Resumen Físico */}
                    <p style={{ margin: 0, color: '#94a3b8', fontSize: '12.5px', lineHeight: 1.45, display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical', overflow: 'hidden' }}>
                      {exp.objective || 'Ensayo de combustión orbital para caracterizar límites de extinción y propagación.'}
                    </p>
                  </div>

                  {/* Acciones de la Tarjeta */}
                  <div style={{ display: 'flex', gap: '8px', marginTop: '14px', borderTop: '1px solid rgba(255,255,255,0.06)', paddingTop: '12px' }}>
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        const query = `Explícame el ensayo ${exp.name} de ${exp.investigation} con combustible ${exp.fuel} a ${exp.o2}% de O2 y desenlace ${exp.outcome}.`;
                        sessionStorage.setItem('fg_initial_scenario', query);
                        if (typeof window !== 'undefined') {
                          window.dispatchEvent(new CustomEvent('curie:open-and-ask', { detail: { prompt: query, preserveCatalog: true, isConsultation: true } }));
                        }
                      }}
                      style={{
                        flex: 1,
                        padding: '8px 12px',
                        background: 'rgba(0, 229, 255, 0.12)',
                        border: '1px solid #00e5ff',
                        borderRadius: '8px',
                        color: '#00e5ff',
                        fontWeight: 600,
                        fontSize: '12px',
                        cursor: 'pointer',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        gap: '6px',
                      }}
                    >
                      <img src="/assets/Margaret_Saludando.gif" alt="Margaret" style={{ width: '18px', height: '18px', borderRadius: '50%', objectFit: 'cover', objectPosition: 'top center' }} />
                      Preguntar a Margaret
                    </button>

                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        sessionStorage.setItem('fg_sim_experiment', JSON.stringify(exp));
                        go('sim3d');
                      }}
                      style={{
                        padding: '8px 12px',
                        background: 'linear-gradient(135deg, rgba(255, 122, 46, 0.2) 0%, rgba(255, 77, 0, 0.3) 100%)',
                        border: '1px solid #ff7a2e',
                        borderRadius: '8px',
                        color: '#ff9a4a',
                        fontWeight: 600,
                        fontSize: '12px',
                        cursor: 'pointer',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '4px',
                      }}
                      title="Ver llama 3D de este ensayo con sus variables reales"
                    >
                      🔥 Simular 3D
                    </button>

                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        setDetailExp(exp);
                      }}
                      style={{
                        padding: '8px 12px',
                        background: 'rgba(255, 255, 255, 0.08)',
                        border: '1px solid rgba(255, 255, 255, 0.15)',
                        borderRadius: '8px',
                        color: '#cbd5e1',
                        fontWeight: 600,
                        fontSize: '12px',
                        cursor: 'pointer',
                      }}
                    >
                      Ficha →
                    </button>
                  </div>
                </div>
              </div>
            );
          })
        )}
      </div>

      {/* CONTROLES DE PAGINACIÓN */}
      {totalPages > 1 && (
        <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '8px', marginTop: '20px' }}>
          <button
            type="button"
            onClick={() => handlePageChange(currentPage - 1)}
            disabled={currentPage === 1}
            style={{
              padding: '8px 14px',
              background: 'rgba(9, 17, 34, 0.9)',
              border: '1px solid rgba(0, 229, 255, 0.3)',
              borderRadius: '8px',
              color: currentPage === 1 ? '#475569' : '#ffffff',
              cursor: currentPage === 1 ? 'not-allowed' : 'pointer',
              fontWeight: 700,
            }}
          >
            ← Anterior
          </button>

          <span style={{ fontSize: '13px', color: '#8fa0b8', padding: '0 8px' }}>
            Página <b style={{ color: '#00e5ff' }}>{currentPage}</b> de {totalPages}
          </span>

          <button
            type="button"
            onClick={() => handlePageChange(currentPage + 1)}
            disabled={currentPage === totalPages}
            style={{
              padding: '8px 14px',
              background: 'rgba(9, 17, 34, 0.9)',
              border: '1px solid rgba(0, 229, 255, 0.3)',
              borderRadius: '8px',
              color: currentPage === totalPages ? '#475569' : '#ffffff',
              cursor: currentPage === totalPages ? 'not-allowed' : 'pointer',
              fontWeight: 700,
            }}
          >
            Siguiente →
          </button>
        </div>
      )}

      {/* MODAL DETALLADO DE FICHA TÉCNICA DEL EXPERIMENTO */}
      {mounted && detailExp && typeof document !== 'undefined' && createPortal(
        <div
          style={{
            position: 'fixed',
            inset: 0,
            background: 'rgba(3, 7, 18, 0.88)',
            backdropFilter: 'blur(10px)',
            zIndex: 999999,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            padding: '24px',
          }}
          onClick={() => setDetailExp(null)}
        >
          <div
            style={{
              background: '#091122',
              border: '1px solid #00e5ff',
              borderRadius: '16px',
              maxWidth: '720px',
              width: '100%',
              maxHeight: '90vh',
              overflowY: 'auto',
              padding: '24px',
              boxShadow: '0 20px 50px rgba(0, 0, 0, 0.9)',
            }}
            onClick={(e) => e.stopPropagation()}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
              <div>
                <span className="tag t-u" style={{ background: 'rgba(0, 229, 255, 0.15)', borderColor: '#00e5ff', color: '#00e5ff' }}>
                  {detailExp.investigation} · NASA FLIGHT DATA
                </span>
                <h3 style={{ margin: '6px 0 0 0', fontSize: '22px', color: '#ffffff' }}>{detailExp.name}</h3>
              </div>
              <button
                type="button"
                onClick={() => setDetailExp(null)}
                style={{
                  background: 'rgba(255, 255, 255, 0.1)',
                  border: 'none',
                  color: '#ffffff',
                  fontSize: '18px',
                  width: '36px',
                  height: '36px',
                  borderRadius: '50%',
                  cursor: 'pointer',
                }}
              >
                ✕
              </button>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '12px', background: 'rgba(6, 12, 24, 0.85)', padding: '16px', borderRadius: '12px', border: '1px solid rgba(255, 255, 255, 0.08)', marginBottom: '16px', fontSize: '13.5px' }}>
              <div>
                <span style={{ color: '#8fa0b8', display: 'block' }}>Combustible</span>
                <b style={{ color: '#ffffff' }}>{detailExp.fuel}</b>
              </div>
              <div>
                <span style={{ color: '#8fa0b8', display: 'block' }}>Fase y Tipo</span>
                <b style={{ color: '#38bdf8' }}>{detailExp.fuel_type}</b>
              </div>
              <div>
                <span style={{ color: '#8fa0b8', display: 'block' }}>Concentración de Oxígeno</span>
                <b style={{ color: '#00e5ff' }}>{detailExp.o2 != null ? `${detailExp.o2}% O₂` : '21.0%'}</b>
              </div>
              <div>
                <span style={{ color: '#8fa0b8', display: 'block' }}>Presión Ambiental</span>
                <b style={{ color: '#25f08a' }}>{detailExp.pressure_kpa != null ? `${detailExp.pressure_kpa} kPa` : '101.3 kPa'}</b>
              </div>
              <div>
                <span style={{ color: '#8fa0b8', display: 'block' }}>Velocidad de Flujo Forzado</span>
                <b style={{ color: '#ff9a4a' }}>{detailExp.flow_cm_s != null ? `${detailExp.flow_cm_s} cm/s` : '0 cm/s'}</b>
              </div>
              <div>
                <span style={{ color: '#8fa0b8', display: 'block' }}>Desenlace Oficial</span>
                <b style={{ color: (detailExp.outcome || '').includes('sustain') ? '#25f08a' : '#f87171' }}>
                  {detailExp.result || detailExp.outcome}
                </b>
              </div>
            </div>

            <div style={{ marginBottom: '20px' }}>
              <h5 style={{ margin: '0 0 6px 0', color: '#8fa0b8', fontSize: '13px', textTransform: 'uppercase' }}>Notas y Observaciones de Vuelo</h5>
              <p style={{ margin: 0, color: '#cbd5e1', fontSize: '14px', lineHeight: 1.6, background: 'rgba(6, 12, 24, 0.6)', padding: '12px 14px', borderRadius: '8px' }}>
                {detailExp.objective || 'Sin notas adicionales en el registro de vuelo.'}
              </p>
            </div>

            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px' }}>
              <button
                type="button"
                onClick={() => {
                  sessionStorage.setItem('fg_sim_experiment', JSON.stringify(detailExp));
                  setDetailExp(null);
                  go('sim3d');
                }}
                style={{
                  padding: '10px 18px',
                  background: 'linear-gradient(135deg, #ea580c 0%, #c2410c 100%)',
                  color: '#ffffff',
                  border: '1px solid #fb923c',
                  borderRadius: '10px',
                  fontWeight: 600,
                  fontSize: '13.5px',
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                }}
              >
                🔥 Simular Llama 3D
              </button>
              <button
                type="button"
                onClick={() => {
                  const query = `Explícame en detalle qué se observó en el ensayo ${detailExp.name} de ${detailExp.investigation}.`;
                  setDetailExp(null);
                  if (typeof window !== 'undefined') {
                    window.dispatchEvent(new CustomEvent('curie:open-and-ask', { detail: { prompt: query, preserveCatalog: true, isConsultation: true } }));
                  }
                }}
                style={{
                  padding: '10px 18px',
                  background: 'linear-gradient(135deg, #0284c7 0%, #0369a1 100%)',
                  color: '#ffffff',
                  border: '1px solid #38bdf8',
                  borderRadius: '10px',
                  fontWeight: 600,
                  fontSize: '13.5px',
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                }}
              >
                <img src="/assets/Margaret_Saludando.gif" alt="Margaret" style={{ width: '22px', height: '22px', borderRadius: '50%', objectFit: 'cover', objectPosition: 'top center' }} />
                Consultar con Margaret
              </button>
            </div>
          </div>
        </div>,
        document.body
      )}
    </Container>
  );
}
