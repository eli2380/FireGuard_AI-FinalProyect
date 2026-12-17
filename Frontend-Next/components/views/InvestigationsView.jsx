'use client';

import React, { useState, useMemo, useEffect } from 'react';
import { createPortal } from 'react-dom';
import { useNavigation } from '@/context/NavigationContext';
import { useI18n } from '@/context/I18nContext';
import { fetchCatalogInvestigaciones } from '@/lib/api';
import { rankedInvestigations } from '@/lib/data/investigationsData';
import { getExperimentsForInvestigation } from '@/lib/data/investigationExperiments';
import { getActiveCurieFilter, clearCurieFilter, getAllInvestigationExperimentsFlat } from '@/lib/curieSearchService';

// Mapeo exhaustivo de códigos de corrida y nombres de proyecto a identificadores oficiales NASA PSI
const codeToPsiMap = {
  'BRE': 'PSI-20',
  'ACME BRE': 'PSI-20',
  'ACME-BRE': 'PSI-20',
  'CFI-G': 'PSI-159',
  'CFIG': 'PSI-159',
  'ACME CFI-G': 'PSI-159',
  'ACME-CFI-G': 'PSI-159',
  'CFI': 'PSI-39',
  'ACME CFI': 'PSI-39',
  'BASS-II': 'PSI-25',
  'BASS-2': 'PSI-25',
  'BASS2': 'PSI-25',
  'BASS': 'PSI-26',
  'BASS-I': 'PSI-26',
  'FLEX': 'PSI-69',
  'FLEX-2': 'PSI-68',
  'FLEX2': 'PSI-68',
  'SAFFIRE-I': 'PSI-98',
  'SAFFIRE1': 'PSI-98',
  'SAFFIRE-II': 'PSI-99',
  'SAFFIRE2': 'PSI-99',
  'SAFFIRE-III': 'PSI-100',
  'SAFFIRE3': 'PSI-100',
  'E-FIELD': 'PSI-22',
  'EFIELD': 'PSI-22',
  'SAME-R': 'PSI-101',
  'SAMER': 'PSI-101',
  'SAME': 'PSI-102',
  'SPICE': 'PSI-107',
  'DAFT': 'PSI-47',
  'SLICE': 'PSI-106',
  'S-FLAME': 'PSI-23',
  'SFLAME': 'PSI-23',
  'FLAME DESIGN': 'PSI-10',
  'FLAMEDESIGN': 'PSI-10',
  'CLD FLAME': 'PSI-21',
  'CLD': 'PSI-21',
  'CFD BASS': 'PSI-62',
  'CFD SPICE': 'PSI-60',
  'CFD COOL FLAMES': 'PSI-117',
  'CFD-TCP': 'PSI-117',
  'QUANTITATIVE COOL FLAMES': 'PSI-142',
  'MIST': 'PSI-115',
};

export default function InvestigationsView() {
  const { go } = useNavigation();
  const { t } = useI18n();

  const [investigations, setInvestigations] = useState(rankedInvestigations);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedTier, setSelectedTier] = useState('ALL'); // 'ALL' | 'CORE' | 'SECONDARY'
  const [selectedPillar, setSelectedPillar] = useState('ALL');
  const [selectedGravity, setSelectedGravity] = useState('ALL');
  const [sortOrder, setSortOrder] = useState('priority_asc'); // 'priority_asc' (1 to 24) | 'priority_desc' (24 to 1)

  // Estado para desplegar experimentos y ver ficha técnica detallada
  const [expandedInvs, setExpandedInvs] = useState({});
  const [selectedExpModal, setSelectedExpModal] = useState(null);
  const [mounted, setMounted] = useState(false);
  const [expDisplayLimit, setExpDisplayLimit] = useState({});
  const [expSearchMap, setExpSearchMap] = useState({});
  const [curieFilter, setCurieFilter] = useState(null);

  useEffect(() => {
    setMounted(true);
  }, []);

  // Escuchar y aplicar filtros activos enviados por Curie
  useEffect(() => {
    const expandMatchingInvs = (filterObj) => {
      if (!filterObj) return;
      const nextExp = {};

      const hasMatchedExperiments = (
        !filterObj.is_investigations_request || filterObj.target_type === 'investigations_with_experiments'
      ) && (
        (Array.isArray(filterObj.experiments) && filterObj.experiments.length > 0) ||
        (Array.isArray(filterObj.experimentIds) && filterObj.experimentIds.length > 0)
      );

      const hasSpecificInvs = Array.isArray(filterObj.investigations) && filterObj.investigations.length > 0 && filterObj.investigations.length <= 4;
      const hasConditionInv = Boolean(filterObj.detectedConditions?.investigation);

      // Si no hay experimentos explícitos ni investigaciones específicas acotadas, mantener acordeones colapsados
      if (!hasMatchedExperiments && !hasSpecificInvs && !hasConditionInv) {
        setExpandedInvs({});
        return;
      }

      // Expandir por investigaciones explícitas
      if (Array.isArray(filterObj.investigations)) {
        filterObj.investigations.forEach((inv) => {
          const invStr = (typeof inv === 'string' ? inv : (inv?.id || inv?.code || '')).toUpperCase().trim();
          if (invStr) {
            nextExp[invStr] = true;
            const mapped = codeToPsiMap[invStr];
            if (mapped) nextExp[mapped] = true;
          }
        });
      }

      // Expandir por investigación detectada en condiciones
      if (filterObj.detectedConditions?.investigation) {
        const condStr = String(filterObj.detectedConditions.investigation).toUpperCase().trim();
        nextExp[condStr] = true;
        const mapped = codeToPsiMap[condStr];
        if (mapped) nextExp[mapped] = true;
      }

      // Expandir por experimentos contenidos
      if (Array.isArray(filterObj.experiments)) {
        filterObj.experiments.forEach((exp) => {
          const invId = exp.investigation_id || exp.investigation_code || exp.investigation;
          if (invId) {
            const invStr = String(invId).toUpperCase().trim();
            nextExp[invStr] = true;
            const mapped = codeToPsiMap[invStr];
            if (mapped) nextExp[mapped] = true;
          }
        });
      }

      // Expandir si hay experimentIds que incluyan el código de investigación
      if (Array.isArray(filterObj.experimentIds)) {
        filterObj.experimentIds.forEach((expId) => {
          const prefix = String(expId).split('-')[0].toUpperCase().trim();
          if (prefix) {
            nextExp[prefix] = true;
            const mapped = codeToPsiMap[prefix];
            if (mapped) nextExp[mapped] = true;
          }
        });
      }

      setExpandedInvs(nextExp);
    };

    const active = getActiveCurieFilter();
    if (active) {
      setCurieFilter(active);
      expandMatchingInvs(active);
      const effectivePillar = active.pillar || active.detectedConditions?.safety_pillar;
      const hasSpecificInvs = (active.investigations && active.investigations.length > 0) ||
                             (active.experiments && active.experiments.length > 0) ||
                             (active.experimentIds && active.experimentIds.length > 0);
      if (effectivePillar && !hasSpecificInvs) {
        setSelectedPillar(effectivePillar);
      } else {
        setSelectedPillar('ALL');
      }
      if (active.tier && !hasSpecificInvs) {
        setSelectedTier(active.tier);
      } else {
        setSelectedTier('ALL');
      }
      setSelectedGravity('ALL');
      setSearchQuery('');
    }

    const handleCurieFilterEvent = (e) => {
      const data = e.detail;
      if (data) {
        setCurieFilter(data);
        expandMatchingInvs(data);
        const effectivePillar = data.pillar || data.detectedConditions?.safety_pillar;
        const hasSpecificInvs = (data.investigations && data.investigations.length > 0) ||
                               (data.experiments && data.experiments.length > 0) ||
                               (data.experimentIds && data.experimentIds.length > 0);
        if (effectivePillar && !hasSpecificInvs) {
          setSelectedPillar(effectivePillar);
        } else {
          setSelectedPillar('ALL');
        }
        if (data.tier && !hasSpecificInvs) {
          setSelectedTier(data.tier);
        } else {
          setSelectedTier('ALL');
        }
        setSelectedGravity('ALL');
        setSearchQuery('');
      }
    };

    const handleClearFilterEvent = () => {
      setCurieFilter(null);
      setSelectedPillar('ALL');
      setSelectedTier('ALL');
    };

    window.addEventListener('curie:filter-experiments', handleCurieFilterEvent);
    window.addEventListener('curie:clear-filter', handleClearFilterEvent);

    return () => {
      window.removeEventListener('curie:filter-experiments', handleCurieFilterEvent);
      window.removeEventListener('curie:clear-filter', handleClearFilterEvent);
    };
  }, []);

  // Cargar del backend si está disponible para sincronización en vivo
  useEffect(() => {
    let mounted = true;
    fetchCatalogInvestigaciones().then((data) => {
      if (mounted && Array.isArray(data) && data.length > 0) {
        // Enriquecer con priority_rank y priority_score oficiales si vinieran omitidos
        const enriched = data.map((item, idx) => {
          const match = rankedInvestigations.find((r) => r.id === item.id);
          const validRank = (match?.priority_rank && match.priority_rank <= 24)
            ? match.priority_rank
            : (item.priority_rank && item.priority_rank <= 24 ? item.priority_rank : (idx + 1));
          const validScore = match?.priority_score ?? item.priority_score ?? (item.priority_tier?.toLowerCase().includes('core') ? 80.0 : 60.0);
          return {
            ...match,
            ...item,
            priority_rank: validRank,
            priority_score: validScore,
          };
        });
        setInvestigations(enriched);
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
        const hasSpecificInvsOrExps = curieFilter && (
          (curieFilter.investigations && curieFilter.investigations.length > 0) ||
          (curieFilter.experiments && curieFilter.experiments.length > 0) ||
          (curieFilter.experimentIds && curieFilter.experimentIds.length > 0)
        );
        if (!hasSpecificInvsOrExps && selectedPillar !== 'ALL') {
          if (inv.safety_pillar !== selectedPillar) return false;
        }

        // Filtro por Gravedad
        if (selectedGravity !== 'ALL') {
          if (selectedGravity === 'Microgravity' && !inv.gravity_condition?.includes('Microgravity')) return false;
          if (selectedGravity === 'Ground' && !inv.gravity_condition?.includes('Ground')) return false;
        }

        // Filtro activo de Marie Curie por variables / investigaciones
        if (curieFilter) {
          const invList = curieFilter.investigations || [];
          const expList = curieFilter.experiments || [];
          const expIds = curieFilter.experimentIds || [];

          if (invList.length > 0 || expList.length > 0 || expIds.length > 0) {
            const invIdUp = inv.id.toUpperCase();
            const invNameUp = inv.name.toUpperCase();

            const matchesInv = invList.some((curieInv) => {
              const cStr = (typeof curieInv === 'string' ? curieInv : (curieInv?.id || curieInv?.name || '')).toUpperCase().trim();
              if (!cStr) return false;
              const mappedPsi = codeToPsiMap[cStr];
              if (invIdUp === cStr || (mappedPsi && invIdUp === mappedPsi)) return true;
              if (invNameUp === cStr) return true;
              if (cStr.length > 5 && invNameUp.includes(cStr)) return true;
              return false;
            });

            const matchesExp = expList.some((exp) => {
              const eInvId = String(exp.investigation_id || exp.investigation_code || exp.investigation || '').toUpperCase().trim();
              const eInvName = String(exp.investigation_name || exp.investigation || '').toUpperCase().trim();
              const mappedId = codeToPsiMap[eInvId];
              const mappedName = codeToPsiMap[eInvName];
              return (
                (eInvId && (invIdUp === eInvId || (mappedId && invIdUp === mappedId) || invNameUp.includes(eInvId))) ||
                (eInvName && (invNameUp.includes(eInvName) || eInvName.includes(invNameUp) || (mappedName && invIdUp === mappedName)))
              );
            });

            const matchesExpId = expIds.some((expId) => {
              const eStr = String(expId).toUpperCase().trim();
              const prefix = eStr.split('-')[0];
              const mappedPrefix = codeToPsiMap[prefix];
              return (
                invIdUp === eStr ||
                (mappedPrefix && invIdUp === mappedPrefix) ||
                invNameUp.includes(prefix) ||
                invNameUp.includes(eStr) ||
                eStr.includes(invIdUp)
              );
            });

            if (invList.length > 0) {
              if (!matchesInv) return false;
            } else {
              if (!matchesExp && !matchesExpId) return false;
            }
          }
        }

        return true;
      })
      .sort((a, b) => {
        const matchA = rankedInvestigations.find((r) => r.id === a.id);
        const matchB = rankedInvestigations.find((r) => r.id === b.id);
        const rankA = matchA?.priority_rank ?? (a.priority_rank && a.priority_rank <= 24 ? a.priority_rank : 24);
        const rankB = matchB?.priority_rank ?? (b.priority_rank && b.priority_rank <= 24 ? b.priority_rank : 24);
        return sortOrder === 'priority_asc' ? rankA - rankB : rankB - rankA;
      });
  }, [investigations, searchQuery, selectedTier, selectedPillar, selectedGravity, sortOrder, curieFilter]);

  const coreCount = investigations.filter((x) => x.priority_tier?.toLowerCase().includes('core')).length;
  const secondaryCount = investigations.length - coreCount;

  // Limpiar filtros
  const handleResetFilters = () => {
    clearCurieFilter();
    setCurieFilter(null);
    setSearchQuery('');
    setSelectedTier('ALL');
    setSelectedPillar('ALL');
    setSelectedGravity('ALL');
    setSortOrder('priority_asc');
  };

  const handleAskCurie = (inv) => {
    const prompt = `Cuéntame sobre la investigación ${inv.id} (${inv.name}) de la NASA y cuáles son sus hallazgos clave para la seguridad en misiones espaciales.`;
    if (typeof window !== 'undefined') {
      window.dispatchEvent(new CustomEvent('curie:open-and-ask', { detail: { prompt, preserveCatalog: true, isConsultation: true } }));
    }
  };

  const toggleExperiments = (invId, currentExpanded = false) => {
    setExpandedInvs((prev) => ({
      ...prev,
      [invId]: !(prev[invId] !== undefined ? prev[invId] : currentExpanded),
    }));
  };

  // Experimentos a mostrar directamente en el banner de Curie (resuelve objetos completos si solo vienen IDs)
  const curieBannerExperiments = useMemo(() => {
    if (!curieFilter || curieFilter.is_investigations_request) return [];
    let list = [];
    if (Array.isArray(curieFilter.experiments) && curieFilter.experiments.length > 0) {
      list = curieFilter.experiments;
    } else if (Array.isArray(curieFilter.experimentIds) && curieFilter.experimentIds.length > 0) {
      const all = getAllInvestigationExperimentsFlat();
      list = curieFilter.experimentIds.map((id) => {
        const found = all.find((e) => (e.id || e.name || e.experiment_name) === id);
        return (
          found || {
            id,
            name: id,
            title: `Ensayo NASA ${id}`,
            fuel: 'Ethylene (100% C2H4)',
            o2: 21.0,
            pressure_kpa: 101.35,
            outcome: 'extinguished',
            result: 'Autoextinguida',
            investigation: String(id).split('-')[0],
          }
        );
      });
    }

    const maxCount = curieFilter.count || (curieFilter.exact_count_mode ? curieFilter.experiments?.length : null);
    if (maxCount && list.length > maxCount) {
      return list.slice(0, maxCount);
    }
    return list;
  }, [curieFilter]);

  const handleExpSearch = (invId, val) => {
    setExpSearchMap((prev) => ({
      ...prev,
      [invId]: val,
    }));
  };

  const toggleExpDisplayLimit = (invId, total) => {
    setExpDisplayLimit((prev) => ({
      ...prev,
      [invId]: (prev[invId] || 5) >= total ? 5 : total,
    }));
  };

  const handleOpenExpDetail = (exp, inv) => {
    setSelectedExpModal({
      ...exp,
      invName: inv?.name || exp.investigation,
      invPillar: inv?.safety_pillar,
    });
  };

  const handleSimulateExp = (exp) => {
    try {
      sessionStorage.setItem('fg_sim_experiment', JSON.stringify(exp));
    } catch (e) {
      console.warn('Error saving experiment to sessionStorage:', e);
    }
    go('sim3d');
  };

  const handleAskCurieExp = (exp, inv) => {
    const prompt = `Analicemos el experimento ${exp.id} (${exp.title || exp.name}) de la investigación NASA ${exp.investigation || inv?.name || 'NASA PSI'}. Combustible: ${exp.fuel}, O2: ${exp.o2 != null ? exp.o2 + '%' : '21%'}, Presión: ${exp.pressure_kpa || 101.3} kPa, Flujo: ${exp.flow_cm_s || 0} cm/s. Explícame su fenomenología de combustión, el mecanismo de extinción observado y su relevancia para la seguridad contra incendios en misiones espaciales.`;
    if (selectedExpModal) setSelectedExpModal(null);
    if (typeof window !== 'undefined') {
      window.dispatchEvent(new CustomEvent('curie:open-and-ask', { detail: { prompt, preserveCatalog: true, isConsultation: true } }));
    }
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
          BANNER DE FILTRO ACTIVO DE MARIE CURIE
         ============================================================== */}
      {curieFilter && (
        <div
          style={{
            padding: '16px 20px',
            borderRadius: '14px',
            background: 'linear-gradient(135deg, rgba(0, 229, 255, 0.16) 0%, rgba(10, 25, 50, 0.95) 100%)',
            border: '1.5px solid #00e5ff',
            boxShadow: '0 8px 30px rgba(0, 229, 255, 0.18)',
            marginBottom: '20px',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            flexWrap: 'wrap',
            gap: '14px',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
            <div
              style={{
                width: '42px',
                height: '42px',
                borderRadius: '50%',
                background: 'rgba(0, 229, 255, 0.2)',
                border: '1px solid #00e5ff',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: '22px',
                flexShrink: 0,
              }}
            >
              🔬
            </div>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
                <b style={{ color: '#00e5ff', fontSize: '15.5px', letterSpacing: '-0.2px' }}>
                  Filtro activo de Margaret: "{curieFilter.query || 'Variables experimentales'}"
                </b>
                <span
                  style={{
                    fontSize: '11px',
                    fontWeight: 800,
                    padding: '2px 9px',
                    borderRadius: '12px',
                    background: '#00e5ff',
                    color: '#050c18',
                    letterSpacing: '0.4px',
                  }}
                >
                  {(curieFilter.is_investigations_request || (curieFilter.investigations?.length > 0 && (!curieBannerExperiments || curieBannerExperiments.length === 0) && (!curieFilter.experimentIds || curieFilter.experimentIds.length === 0)))
                    ? `${curieFilter.investigations?.length || curieFilter.count || 1} INVESTIGACI${(curieFilter.investigations?.length || curieFilter.count || 1) > 1 ? 'ONES' : 'ÓN'} COINCIDENTE${(curieFilter.investigations?.length || curieFilter.count || 1) > 1 ? 'S' : ''}`
                    : `${curieBannerExperiments.length || curieFilter.count || curieFilter.experimentIds?.length || 0} EXPERIMENTOS COINCIDENTES`}
                </span>
              </div>
              <p style={{ margin: '4px 0 0', fontSize: '12.5px', color: '#cbd5e1', lineHeight: 1.4 }}>
                Margaret filtró el catálogo según las variables o investigaciones que consultaste en el chat. Las investigaciones correspondientes se desplegaron automáticamente y los ensayos coincidentes están destacados con borde cian resplandeciente.
              </p>
            </div>
          </div>

          <button
            type="button"
            onClick={() => {
              clearCurieFilter();
              setCurieFilter(null);
              setSelectedPillar('ALL');
            }}
            style={{
              padding: '8px 16px',
              borderRadius: '8px',
              background: 'rgba(255, 255, 255, 0.1)',
              border: '1px solid rgba(255, 255, 255, 0.25)',
              color: '#ffffff',
              fontSize: '12.5px',
              fontWeight: 700,
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '6px',
              transition: 'background 0.2s',
            }}
            onMouseEnter={(e) => (e.currentTarget.style.background = 'rgba(244, 63, 94, 0.25)')}
            onMouseLeave={(e) => (e.currentTarget.style.background = 'rgba(255, 255, 255, 0.1)')}
          >
            ✕ Quitar Filtro de Margaret
          </button>

          {/* Listado Directo de Ensayos Filtrados por Curie */}
          {curieBannerExperiments.length > 0 && (
            <div style={{ width: '100%', marginTop: '12px', paddingTop: '14px', borderTop: '1px solid rgba(0, 229, 255, 0.25)' }}>
              <div style={{ fontSize: '13px', fontWeight: 800, color: '#38bdf8', marginBottom: '12px', display: 'flex', alignItems: 'center', gap: '8px' }}>
                <span>🎯 Ensayos Coincidentes Encontrados ({curieBannerExperiments.length}):</span>
              </div>
              <div
                style={{
                  display: 'grid',
                  gridTemplateColumns: 'repeat(auto-fill, minmax(260px, 1fr))',
                  gap: '12px',
                }}
              >
                {curieBannerExperiments.map((exp, idx) => {
                  const expId = exp.experiment_name || exp.name || exp.id || `EXP-${idx + 1}`;
                  const o2 = exp.o2 ?? exp.key_variables?.oxygen_percentage;
                  const pKpa = exp.pressure_kpa ?? exp.key_variables?.pressure_kpa;
                  const fuel = exp.fuel ?? exp.key_variables?.fuel ?? 'Combustible estándar';
                  const outcome = exp.outcome ?? exp.key_variables?.outcome ?? exp.result ?? 'Sostenida';
                  const isSustained = String(outcome).toLowerCase().includes('sust') || String(outcome).toLowerCase().includes('sostenid');

                  return (
                    <div
                      key={expId + idx}
                      style={{
                        padding: '12px 14px',
                        borderRadius: '10px',
                        background: 'rgba(5, 12, 28, 0.95)',
                        border: '1.5px solid #00e5ff',
                        boxShadow: '0 4px 14px rgba(0, 229, 255, 0.15)',
                        display: 'flex',
                        flexDirection: 'column',
                        justifyContent: 'space-between',
                        gap: '8px',
                      }}
                    >
                      <div>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '4px' }}>
                          <b style={{ color: '#00e5ff', fontSize: '13.5px' }}>{expId}</b>
                          <span
                            style={{
                              fontSize: '10px',
                              fontWeight: 800,
                              padding: '2px 7px',
                              borderRadius: '4px',
                              background: isSustained ? 'rgba(34, 197, 94, 0.2)' : 'rgba(239, 68, 68, 0.2)',
                              color: isSustained ? '#4ade80' : '#f87171',
                              border: `1px solid ${isSustained ? '#22c55e' : '#ef4444'}`,
                              textTransform: 'uppercase',
                            }}
                          >
                            {isSustained ? 'Sostenida' : 'Autoextinguida'}
                          </span>
                        </div>
                        <div style={{ fontSize: '11.5px', color: '#cbd5e1', lineHeight: 1.4 }}>
                          🔥 <b>{fuel}</b>
                        </div>
                        <div style={{ fontSize: '11px', color: '#94a3b8', marginTop: '4px', display: 'flex', gap: '10px' }}>
                          {o2 != null && <span>O₂: <strong style={{ color: '#ffffff' }}>{o2}%</strong></span>}
                          {pKpa != null && <span>P: <strong style={{ color: '#ffffff' }}>{pKpa} kPa</strong></span>}
                        </div>
                      </div>

                      <div style={{ display: 'flex', gap: '6px', marginTop: '6px' }}>
                        <button
                          type="button"
                          onClick={() => setSelectedExpModal(exp)}
                          style={{
                            flex: 1,
                            padding: '5px 10px',
                            fontSize: '11px',
                            fontWeight: 700,
                            borderRadius: '5px',
                            background: 'rgba(0, 229, 255, 0.15)',
                            border: '1px solid #00e5ff',
                            color: '#38bdf8',
                            cursor: 'pointer',
                          }}
                        >
                          🔍 Ver Ficha Técnica
                        </button>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </div>
      )}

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
            const match = rankedInvestigations.find((r) => r.id === inv.id);
            const rank = match?.priority_rank ?? (inv.priority_rank && inv.priority_rank <= 24 ? inv.priority_rank : 1);
            const isCore = inv.priority_tier?.toLowerCase().includes('core');
            const pillarColor =
              inv.safety_pillar === 'Prevention & Flammability'
                ? '#ff7a14'
                : inv.safety_pillar === 'Suppression'
                ? '#38bdf8'
                : '#c084fc';

            const score = match?.priority_score ?? inv.priority_score ?? (isCore ? 80.0 : 60.0);

            // Determinar etiqueta limpia de URL de la NASA
            const cleanUrl = (inv.source_url || '')
              .replace(/\[|\]|\(|\)/g, '')
              .replace(/.*(https:\/\/psi\.nasa\.gov[^\s]+).*/, '$1') ||
              `https://psi.nasa.gov/physci/repo/data/investigations/${inv.id}`;

            // Ensayos experimentales vinculados a esta investigación (mínimo 5 garantizados)
            const invExperiments = getExperimentsForInvestigation(inv.id, inv.name);
            const searchVal = (expSearchMap[inv.id] || '').toLowerCase().trim();

            // Función auxiliar para saber si un ensayo coincide con el filtro de Curie
            const checkExpCurieMatch = (exp) => {
              if (!curieFilter || curieFilter.is_investigations_request) return false;
              if (curieFilter.experimentIds && (
                curieFilter.experimentIds.includes(exp.id) ||
                curieFilter.experimentIds.includes(exp.name) ||
                curieFilter.experimentIds.includes(exp.experiment_name)
              )) {
                return true;
              }
              if (curieFilter.experiments && curieFilter.experiments.some((e) => {
                const targetId = e.id || e.experiment_name || e.name;
                return targetId === exp.id || targetId === exp.name || targetId === exp.experiment_name;
              })) {
                return true;
              }
              return false;
            };

            let filteredExpList = invExperiments.filter((exp) => {
              if (!searchVal) return true;
              const matchStr = (
                (exp.id || '') + ' ' +
                (exp.name || '') + ' ' +
                (exp.title || '') + ' ' +
                (exp.fuel || '') + ' ' +
                (exp.result || '') + ' ' +
                (exp.facility || '')
              ).toLowerCase();
              return matchStr.includes(searchVal);
            });

            // Si hay filtro de Curie activo, priorizar los ensayos coincidentes al inicio de la lista
            let matchedInThisInvCount = 0;
            if (curieFilter && !curieFilter.is_investigations_request) {
              const matched = [];
              const others = [];

              // 1. Agregar primero cualquier experimento que venga directamente en curieFilter para esta investigación
              if (Array.isArray(curieFilter.experiments)) {
                for (const ce of curieFilter.experiments) {
                  const ceInv = (ce.investigation || ce.investigation_code || '').toUpperCase().trim();
                  const mappedPsi = codeToPsiMap[ceInv] || ce.investigation_id || '';
                  const isForThisInv = (mappedPsi && mappedPsi === inv.id) ||
                                       (ceInv === inv.id.toUpperCase()) ||
                                       (ceInv && (ceInv.includes(inv.id) || inv.id.includes(ceInv)));
                  if (isForThisInv) {
                    const ceId = ce.id || ce.name || ce.experiment_name;
                    matched.push({
                      id: ceId,
                      name: ceId,
                      title: ce.title || `${ceInv} · ${ce.fuel || 'Ensayo'}`,
                      fuel: ce.fuel || ce.key_variables?.fuel || 'Combustible estándar',
                      o2: ce.o2 ?? ce.key_variables?.oxygen_percentage,
                      pressure_kpa: ce.pressure_kpa ?? ce.key_variables?.pressure_kpa,
                      outcome: ce.outcome ?? ce.key_variables?.outcome ?? ce.result,
                      result: ce.result ?? ce.outcome ?? 'Observado',
                      gravity: ce.gravity ?? ce.key_variables?.gravity_level ?? 'Microgravity',
                      flame_color: ce.flame_color || 'Combustión difusiva',
                      ...ce
                    });
                  }
                }
              }

              // 2. Revisar los de invExperiments
              for (const e of filteredExpList) {
                const eId = e.id || e.name || e.experiment_name;
                const eIdStr = String(eId).toUpperCase().trim();
                const alreadyInMatched = matched.some(m => {
                  const mId = String(m.id || '').toUpperCase().trim();
                  const mName = String(m.name || '').toUpperCase().trim();
                  const mExpName = String(m.experiment_name || '').toUpperCase().trim();
                  return mId === eIdStr || mName === eIdStr || mExpName === eIdStr;
                });
                if (checkExpCurieMatch(e)) {
                  if (!alreadyInMatched) matched.push(e);
                } else {
                  if (!alreadyInMatched) others.push(e);
                }
              }

              const combinedRaw = [...matched, ...others];
              const dedupedList = [];
              const seenExpKeys = new Set();
              for (const item of combinedRaw) {
                const k = String(item.id || item.name || item.experiment_name || '').trim();
                if (k && !seenExpKeys.has(k)) {
                  seenExpKeys.add(k);
                  dedupedList.push(item);
                } else if (!k) {
                  dedupedList.push(item);
                }
              }
              filteredExpList = dedupedList;
              matchedInThisInvCount = matched.length;
            }

            // Auto-expandir si la investigación tiene ensayos coincidentes de Curie o está entre las investigaciones objetivo
            const hasExplicitExpMatch = !curieFilter?.is_investigations_request && (
              (Array.isArray(curieFilter?.experiments) && curieFilter.experiments.length > 0) ||
              (Array.isArray(curieFilter?.experimentIds) && curieFilter.experimentIds.length > 0)
            );

            const isTargetInvestigation = Boolean(
              curieFilter?.investigations && curieFilter.investigations.length <= 4 && curieFilter.investigations.some(i => {
                const code = (typeof i === 'string' ? i : (i?.id || i?.code || '')).toUpperCase().trim();
                return code === inv.id || codeToPsiMap[code] === inv.id;
              })
            ) || Boolean(
              curieFilter?.detectedConditions?.investigation && (
                String(curieFilter.detectedConditions.investigation).toUpperCase().trim() === inv.id ||
                codeToPsiMap[String(curieFilter.detectedConditions.investigation).toUpperCase().trim()] === inv.id
              )
            );

            const isCurieMatchedInv = (hasExplicitExpMatch && matchedInThisInvCount > 0) || isTargetInvestigation || (!!curieFilter && (
              (curieFilter.experimentIds && curieFilter.experimentIds.some(id => {
                const idu = String(id).toUpperCase();
                const prefix = idu.split('-')[0];
                const mappedPref = codeToPsiMap[prefix];
                if (mappedPref && mappedPref === inv.id) return true;
                if (idu.startsWith('BRE') && inv.id === 'PSI-20') return true;
                if (idu.startsWith('CFIG') && inv.id === 'PSI-159') return true;
                if (idu.startsWith('CFI-') && inv.id === 'PSI-39') return true;
                if (idu.startsWith('BASS2') && inv.id === 'PSI-25') return true;
                if (idu.startsWith('BASS-') && inv.id === 'PSI-26') return true;
                if (idu.startsWith('SAMER') && inv.id === 'PSI-101') return true;
                if (idu.startsWith('SAME-') && inv.id === 'PSI-102') return true;
                if (idu.startsWith('SAFFIRE1') && inv.id === 'PSI-98') return true;
                if (idu.startsWith('SAFFIRE2') && inv.id === 'PSI-99') return true;
                if (idu.startsWith('SAFFIRE3') && inv.id === 'PSI-100') return true;
                if (idu.startsWith('FLEX2') && inv.id === 'PSI-68') return true;
                if (idu.startsWith('FLEX-') && inv.id === 'PSI-69') return true;
                return false;
              }))
            ));

            const isExpExpanded = expandedInvs[inv.id] !== undefined
              ? !!expandedInvs[inv.id]
              : isCurieMatchedInv;

            const currentLimit = expDisplayLimit[inv.id] || (
              (curieFilter && !curieFilter.is_investigations_request && matchedInThisInvCount > 0)
                ? matchedInThisInvCount
                : 5
            );
            const visibleExperiments = filteredExpList.slice(0, currentLimit);
            const isShowingAll = currentLimit >= filteredExpList.length;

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
                      {/* BOTÓN EXPERIMENTOS (Mínimo 5 por investigación) */}
                      <button
                        type="button"
                        className="curie-chip"
                        onClick={() => toggleExperiments(inv.id, isExpExpanded)}
                        style={{
                          padding: '6px 14px',
                          fontSize: '12px',
                          background: isExpExpanded ? 'rgba(0, 229, 255, 0.25)' : 'rgba(0, 229, 255, 0.1)',
                          borderColor: '#00e5ff',
                          color: '#38bdf8',
                          fontWeight: 700,
                          borderRadius: '6px',
                          cursor: 'pointer',
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: '6px',
                          boxShadow: isExpExpanded ? '0 0 12px rgba(0, 229, 255, 0.35)' : 'none',
                          transition: 'all 0.2s ease',
                        }}
                      >
                        <span>🧪 {t('Experimentos')} ({invExperiments.length})</span>
                        <span style={{ fontSize: '9px', opacity: 0.9 }}>{isExpExpanded ? '▲ ' + t('Ocultar') : '▼ ' + t('Desplegar')}</span>
                      </button>

                      <a
                        href={cleanUrl}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="curie-chip"
                        style={{
                          textDecoration: 'none',
                          padding: '5px 12px',
                          fontSize: '11.5px',
                          background: 'rgba(0, 229, 255, 0.08)',
                          borderColor: 'rgba(0, 229, 255, 0.6)',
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
                        💬 {t('Consultar a Margaret sobre esta investigación')}
                      </button>
                    </div>

                    {/* SECCIÓN DESPLEGADA DE EXPERIMENTOS DE ESTA INVESTIGACIÓN */}
                    {isExpExpanded && (
                      <div
                        style={{
                          marginTop: '16px',
                          padding: '16px 18px',
                          borderRadius: '12px',
                          background: 'rgba(4, 10, 22, 0.96)',
                          border: '1px solid rgba(0, 229, 255, 0.3)',
                          boxShadow: 'inset 0 2px 14px rgba(0, 0, 0, 0.6)',
                        }}
                      >
                        {/* Cabecera del panel de experimentos */}
                        <div
                          style={{
                            display: 'flex',
                            justifyContent: 'space-between',
                            alignItems: 'center',
                            flexWrap: 'wrap',
                            gap: '10px',
                            marginBottom: '14px',
                            borderBottom: '1px solid rgba(255, 255, 255, 0.08)',
                            paddingBottom: '10px',
                          }}
                        >
                          <div>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                              <span style={{ fontSize: '15px' }}>🔬</span>
                              <h4 style={{ margin: 0, fontSize: '14px', color: '#ffffff', fontWeight: 700 }}>
                                {t('Ensayos Experimentales de')} {inv.id} ({invExperiments.length} {t('disponibles')})
                              </h4>
                              <span
                                style={{
                                  fontSize: '10.5px',
                                  padding: '1px 6px',
                                  borderRadius: '4px',
                                  background: 'rgba(37, 240, 138, 0.15)',
                                  color: '#25f08a',
                                  border: '1px solid rgba(37, 240, 138, 0.3)',
                                  fontWeight: 600,
                                }}
                              >
                                ✓ {t('Mínimo 5 Ensayos Validados')}
                              </span>
                            </div>
                            <p style={{ margin: '3px 0 0 0', fontSize: '11.5px', color: '#8fa0b8' }}>
                              {t('Condiciones reales de combustión en microgravedad: concentraciones de O₂, presiones, regímenes de flujo y fenómenos de extinción.')}
                            </p>
                          </div>

                          {invExperiments.length > 5 && (
                            <input
                              type="text"
                              placeholder={t('Filtrar ensayo por ID o combustible...')}
                              value={expSearchMap[inv.id] || ''}
                              onChange={(e) => handleExpSearch(inv.id, e.target.value)}
                              style={{
                                background: 'rgba(255, 255, 255, 0.06)',
                                border: '1px solid rgba(255, 255, 255, 0.15)',
                                color: '#fff',
                                fontSize: '11.5px',
                                borderRadius: '6px',
                                padding: '5px 10px',
                                outline: 'none',
                                minWidth: '220px',
                              }}
                            />
                          )}
                        </div>

                        {/* Listado de tarjetas de experimentos */}
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                          {visibleExperiments.length === 0 ? (
                            <div style={{ padding: '16px', textAlign: 'center', color: '#64748b', fontSize: '12px' }}>
                              {t('No se encontraron ensayos que coincidan con la búsqueda.')}
                            </div>
                          ) : (
                            visibleExperiments.map((exp, expIdx) => {
                              const isSustained = exp.outcome === 'sustained' || exp.obs_state === 'sust';
                              const isCool = exp.outcome === 'cool_flame' || exp.obs_state === 'cool';
                              const outcomeColor = isSustained ? '#25f08a' : (isCool ? '#38bdf8' : '#f43f5e');
                              const outcomeBg = isSustained ? 'rgba(37, 240, 138, 0.12)' : (isCool ? 'rgba(56, 189, 248, 0.15)' : 'rgba(244, 63, 94, 0.12)');
                              const outcomeBorder = isSustained ? 'rgba(37, 240, 138, 0.35)' : (isCool ? 'rgba(56, 189, 248, 0.35)' : 'rgba(244, 63, 94, 0.35)');
                              const outcomeLabel = isSustained
                                ? '🔥 ' + t('Combustión Sostenida')
                                : isCool
                                ? '❄️ ' + t('Llama Fría (Cool Flame)')
                                : '🛑 ' + t('Autoextinción');

                              const isCurieMatched = checkExpCurieMatch(exp);

                              return (
                                <div
                                  key={`${exp.id || exp.name || exp.experiment_name || 'exp'}-${expIdx}`}
                                  style={{
                                    padding: '12px 14px',
                                    borderRadius: '8px',
                                    background: isCurieMatched ? 'rgba(0, 30, 60, 0.95)' : 'rgba(12, 20, 36, 0.85)',
                                    border: isCurieMatched ? '1.5px solid #00e5ff' : '1px solid rgba(255, 255, 255, 0.08)',
                                    boxShadow: isCurieMatched ? '0 0 18px rgba(0, 229, 255, 0.35)' : 'none',
                                    display: 'flex',
                                    flexDirection: 'column',
                                    gap: '7px',
                                    transition: 'all 0.25s',
                                  }}
                                >
                                  {/* Encabezado del ensayo: ID, Título, Estado */}
                                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '8px' }}>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
                                      {isCurieMatched && (
                                        <span
                                          style={{
                                            fontSize: '10.5px',
                                            fontWeight: 800,
                                            padding: '2px 8px',
                                            borderRadius: '4px',
                                            background: 'rgba(0, 229, 255, 0.25)',
                                            color: '#00e5ff',
                                            border: '1px solid #00e5ff',
                                            letterSpacing: '0.3px',
                                          }}
                                        >
                                          ✨ Coincide con Margaret
                                        </span>
                                      )}
                                      <span
                                        style={{
                                          fontWeight: 800,
                                          fontSize: '11.5px',
                                          color: '#00e5ff',
                                          background: 'rgba(0, 229, 255, 0.12)',
                                          padding: '2px 7px',
                                          borderRadius: '4px',
                                          letterSpacing: '0.4px',
                                        }}
                                      >
                                        {exp.id}
                                      </span>
                                      <span style={{ fontWeight: 600, fontSize: '12.5px', color: '#ffffff' }}>
                                        {exp.title || exp.name}
                                      </span>
                                      {exp.fuel && (
                                        <span
                                          style={{
                                            fontSize: '11px',
                                            color: '#cbd5e1',
                                            background: 'rgba(255, 255, 255, 0.05)',
                                            padding: '1px 6px',
                                            borderRadius: '4px',
                                          }}
                                        >
                                          🔥 {exp.fuel}
                                        </span>
                                      )}
                                    </div>

                                    <span
                                      style={{
                                        fontSize: '10.5px',
                                        fontWeight: 700,
                                        padding: '2px 8px',
                                        borderRadius: '5px',
                                        background: outcomeBg,
                                        color: outcomeColor,
                                        border: `1px solid ${outcomeBorder}`,
                                      }}
                                    >
                                      {outcomeLabel}
                                    </span>
                                  </div>

                                  {/* Fila de Parámetros Físicos Clave */}
                                  <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap', alignItems: 'center' }}>
                                    <span style={{ fontSize: '11px', color: '#94a3b8', background: 'rgba(255, 255, 255, 0.04)', padding: '2px 6px', borderRadius: '4px' }}>
                                      💨 <strong>O₂:</strong> {exp.o2 != null ? `${exp.o2}%` : '21.0%'}
                                    </span>
                                    <span style={{ fontSize: '11px', color: '#94a3b8', background: 'rgba(255, 255, 255, 0.04)', padding: '2px 6px', borderRadius: '4px' }}>
                                      ⚖️ <strong>Presión:</strong> {exp.pressure_kpa != null ? `${exp.pressure_kpa} kPa` : (exp.pressure_atm != null ? `${exp.pressure_atm} atm` : '101.3 kPa')}
                                    </span>
                                    <span style={{ fontSize: '11px', color: '#94a3b8', background: 'rgba(255, 255, 255, 0.04)', padding: '2px 6px', borderRadius: '4px' }}>
                                      🌪️ <strong>Flujo:</strong> {exp.flow_cm_s != null ? `${exp.flow_cm_s} cm/s` : '0.0 cm/s'}
                                    </span>
                                    <span style={{ fontSize: '11px', color: '#94a3b8', background: 'rgba(255, 255, 255, 0.04)', padding: '2px 6px', borderRadius: '4px' }}>
                                      🌡️ <strong>Temp:</strong> {exp.temp_c != null ? `${exp.temp_c}°C` : '22.0°C'}
                                    </span>
                                    <span style={{ fontSize: '11px', color: '#94a3b8', background: 'rgba(255, 255, 255, 0.04)', padding: '2px 6px', borderRadius: '4px' }}>
                                      🛰️ <strong>Hardware:</strong> {exp.facility || 'ISS Microgravity'}
                                    </span>
                                  </div>

                                  {/* Resumen de Observación de la Llama */}
                                  <p style={{ margin: 0, fontSize: '12px', color: '#94a3b8', lineHeight: 1.45 }}>
                                    {exp.result || exp.objective}
                                  </p>

                                  {/* Botones de Acción del Experimento */}
                                  <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', marginTop: '4px', alignItems: 'center' }}>
                                    <button
                                      type="button"
                                      className="curie-chip"
                                      onClick={() => handleOpenExpDetail(exp, inv)}
                                      style={{
                                        padding: '4px 10px',
                                        fontSize: '11px',
                                        background: 'rgba(0, 229, 255, 0.15)',
                                        borderColor: '#00e5ff',
                                        color: '#38bdf8',
                                        fontWeight: 700,
                                        borderRadius: '5px',
                                        cursor: 'pointer',
                                      }}
                                    >
                                      🔍 {t('Ver Información Detallada')}
                                    </button>

                                    <button
                                      type="button"
                                      className="curie-chip"
                                      onClick={() => handleSimulateExp(exp)}
                                      style={{
                                        padding: '4px 10px',
                                        fontSize: '11px',
                                        background: 'rgba(255, 122, 20, 0.15)',
                                        borderColor: '#ff7a14',
                                        color: '#ff9a4a',
                                        fontWeight: 600,
                                        borderRadius: '5px',
                                        cursor: 'pointer',
                                      }}
                                    >
                                      🔥 {t('Simular Llama 3D')}
                                    </button>

                                    <button
                                      type="button"
                                      className="curie-chip"
                                      onClick={() => handleAskCurieExp(exp, inv)}
                                      style={{
                                        padding: '4px 10px',
                                        fontSize: '11px',
                                        background: 'rgba(167, 139, 250, 0.12)',
                                        borderColor: '#a78bfa',
                                        color: '#c4b5fd',
                                        fontWeight: 600,
                                        borderRadius: '5px',
                                        cursor: 'pointer',
                                      }}
                                    >
                                      💬 {t('Consultar a Margaret')}
                                    </button>
                                  </div>
                                </div>
                              );
                            })
                          )}
                        </div>

                        {/* Control de paginación/ver más ensayos */}
                        {filteredExpList.length > 5 && (
                          <div style={{ textAlign: 'center', marginTop: '12px', borderTop: '1px solid rgba(255, 255, 255, 0.05)', paddingTop: '10px' }}>
                            <button
                              type="button"
                              onClick={() => toggleExpDisplayLimit(inv.id, filteredExpList.length)}
                              style={{
                                background: 'none',
                                border: 'none',
                                color: '#00e5ff',
                                fontSize: '11.5px',
                                fontWeight: 700,
                                cursor: 'pointer',
                                padding: '4px 12px',
                                textDecoration: 'underline',
                              }}
                            >
                              {isShowingAll
                                ? `▲ ${t('Mostrar solo los primeros 5 experimentos')}`
                                : `▼ ${t('Ver todos los')} ${filteredExpList.length} ${t('experimentos de')} ${inv.id} (+${filteredExpList.length - 5})`}
                            </button>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                </div>
              </div>
            );
          })
        )}
      </div>

      {/* ==============================================================
          MODAL DE INFORMACIÓN DETALLADA DEL EXPERIMENTO (FICHA TÉCNICA)
         ============================================================== */}
      {mounted && selectedExpModal && typeof document !== 'undefined' && createPortal(
        <div
          style={{
            position: 'fixed',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            background: 'rgba(2, 6, 16, 0.85)',
            backdropFilter: 'blur(8px)',
            zIndex: 999999,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            padding: '20px',
          }}
          onClick={() => setSelectedExpModal(null)}
        >
          <div
            style={{
              background: '#091122',
              border: '1px solid rgba(0, 229, 255, 0.45)',
              borderRadius: '16px',
              width: '100%',
              maxWidth: '820px',
              maxHeight: '90vh',
              overflowY: 'auto',
              boxShadow: '0 24px 60px rgba(0, 0, 0, 0.85), 0 0 35px rgba(0, 229, 255, 0.2)',
              padding: '28px 30px',
              color: '#ffffff',
            }}
            onClick={(e) => e.stopPropagation()}
          >
            {/* Header del Modal */}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '16px', borderBottom: '1px solid rgba(255, 255, 255, 0.1)', paddingBottom: '16px', marginBottom: '20px' }}>
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap', marginBottom: '6px' }}>
                  <span
                    style={{
                      fontSize: '11px',
                      fontWeight: 800,
                      padding: '2px 8px',
                      borderRadius: '4px',
                      background: 'rgba(0, 229, 255, 0.15)',
                      color: '#00e5ff',
                      border: '1px solid rgba(0, 229, 255, 0.35)',
                    }}
                  >
                    NASA PSI EVIDENCE
                  </span>
                  <span
                    style={{
                      fontSize: '11px',
                      fontWeight: 700,
                      padding: '2px 8px',
                      borderRadius: '4px',
                      background: 'rgba(37, 240, 138, 0.15)',
                      color: '#25f08a',
                      border: '1px solid rgba(37, 240, 138, 0.3)',
                    }}
                  >
                    EPISTEMIC: {selectedExpModal.epistemic_status || 'OBSERVED'}
                  </span>
                  <span style={{ fontSize: '12px', color: '#94a3b8' }}>
                    {selectedExpModal.invName || selectedExpModal.investigation}
                  </span>
                </div>

                <h2 style={{ margin: 0, fontSize: '20px', color: '#ffffff', lineHeight: 1.3 }}>
                  {selectedExpModal.id}: {selectedExpModal.title || selectedExpModal.name}
                </h2>
              </div>

              <button
                type="button"
                onClick={() => setSelectedExpModal(null)}
                style={{
                  background: 'rgba(255, 255, 255, 0.08)',
                  border: '1px solid rgba(255, 255, 255, 0.15)',
                  color: '#ffffff',
                  fontSize: '16px',
                  width: '32px',
                  height: '32px',
                  borderRadius: '8px',
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                ✕
              </button>
            </div>

            {/* SECCIÓN 1: TELEMETRÍA Y VARIABLES FÍSICO-QUÍMICAS */}
            <h4 style={{ margin: '0 0 10px 0', fontSize: '13px', textTransform: 'uppercase', letterSpacing: '0.8px', color: '#00e5ff', display: 'flex', alignItems: 'center', gap: '6px' }}>
              <span>⚙️</span> {t('Condiciones Termodinámicas y Ambientales del Ensayo')}
            </h4>
            <div
              style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
                gap: '10px',
                marginBottom: '20px',
              }}
            >
              <div style={{ background: 'rgba(255, 255, 255, 0.04)', padding: '10px 12px', borderRadius: '8px', border: '1px solid rgba(255, 255, 255, 0.06)' }}>
                <div style={{ fontSize: '11px', color: '#8fa0b8', marginBottom: '2px' }}>{t('Combustible')}</div>
                <div style={{ fontSize: '13px', fontWeight: 700, color: '#ffffff' }}>{selectedExpModal.fuel || 'No reportado'}</div>
                <div style={{ fontSize: '10.5px', color: '#38bdf8' }}>{selectedExpModal.fuel_type || 'Fase pura'}</div>
              </div>

              <div style={{ background: 'rgba(255, 255, 255, 0.04)', padding: '10px 12px', borderRadius: '8px', border: '1px solid rgba(255, 255, 255, 0.06)' }}>
                <div style={{ fontSize: '11px', color: '#8fa0b8', marginBottom: '2px' }}>{t('Concentración de Oxígeno (O₂)')}</div>
                <div style={{ fontSize: '15px', fontWeight: 800, color: '#25f08a' }}>
                  {selectedExpModal.o2 != null ? `${selectedExpModal.o2}% O₂` : '21.0% O₂'}
                </div>
                <div style={{ fontSize: '10.5px', color: '#8fa0b8' }}>Fracción volumétrica</div>
              </div>

              <div style={{ background: 'rgba(255, 255, 255, 0.04)', padding: '10px 12px', borderRadius: '8px', border: '1px solid rgba(255, 255, 255, 0.06)' }}>
                <div style={{ fontSize: '11px', color: '#8fa0b8', marginBottom: '2px' }}>{t('Presión de Cámara')}</div>
                <div style={{ fontSize: '14px', fontWeight: 700, color: '#ffffff' }}>
                  {selectedExpModal.pressure_kpa != null ? `${selectedExpModal.pressure_kpa} kPa` : (selectedExpModal.pressure_atm != null ? `${selectedExpModal.pressure_atm} atm` : '101.3 kPa')}
                </div>
                <div style={{ fontSize: '10.5px', color: '#8fa0b8' }}>
                  {selectedExpModal.pressure_atm != null ? `~${selectedExpModal.pressure_atm} atm` : 'Presión estándar'}
                </div>
              </div>

              <div style={{ background: 'rgba(255, 255, 255, 0.04)', padding: '10px 12px', borderRadius: '8px', border: '1px solid rgba(255, 255, 255, 0.06)' }}>
                <div style={{ fontSize: '11px', color: '#8fa0b8', marginBottom: '2px' }}>{t('Velocidad de Flujo')}</div>
                <div style={{ fontSize: '14px', fontWeight: 700, color: '#ffffff' }}>
                  {selectedExpModal.flow_cm_s != null ? `${selectedExpModal.flow_cm_s} cm/s` : '0.0 cm/s'}
                </div>
                <div style={{ fontSize: '10.5px', color: '#8fa0b8' }}>
                  {selectedExpModal.flow_cm_s === 0 ? 'Régimen Quiescente (Sin viento)' : 'Flujo Concurrente Forzado'}
                </div>
              </div>

              <div style={{ background: 'rgba(255, 255, 255, 0.04)', padding: '10px 12px', borderRadius: '8px', border: '1px solid rgba(255, 255, 255, 0.06)' }}>
                <div style={{ fontSize: '11px', color: '#8fa0b8', marginBottom: '2px' }}>{t('Temperatura Inicial')}</div>
                <div style={{ fontSize: '14px', fontWeight: 700, color: '#ffffff' }}>
                  {selectedExpModal.temp_c != null ? `${selectedExpModal.temp_c} °C` : '22.0 °C'}
                </div>
                <div style={{ fontSize: '10.5px', color: '#8fa0b8' }}>Temperatura de cámara</div>
              </div>

              <div style={{ background: 'rgba(255, 255, 255, 0.04)', padding: '10px 12px', borderRadius: '8px', border: '1px solid rgba(255, 255, 255, 0.06)' }}>
                <div style={{ fontSize: '11px', color: '#8fa0b8', marginBottom: '2px' }}>{t('Entorno Gravitatorio')}</div>
                <div style={{ fontSize: '13px', fontWeight: 700, color: '#c4b5fd' }}>
                  {selectedExpModal.gravity || (selectedExpModal.gravity_g != null ? `${selectedExpModal.gravity_g} g` : '0 g (Microgravedad)')}
                </div>
                <div style={{ fontSize: '10.5px', color: '#8fa0b8' }}>{selectedExpModal.facility || 'ISS Orbit'}</div>
              </div>
            </div>

            {/* SECCIÓN 2: DIAGNÓSTICO ÓPTICO Y FENOMENOLOGÍA DE LA LLAMA */}
            <h4 style={{ margin: '0 0 10px 0', fontSize: '13px', textTransform: 'uppercase', letterSpacing: '0.8px', color: '#ff7a14', display: 'flex', alignItems: 'center', gap: '6px' }}>
              <span>🔥</span> {t('Comportamiento y Características Ópticas de la Llama')}
            </h4>
            <div
              style={{
                background: 'rgba(255, 122, 20, 0.05)',
                border: '1px solid rgba(255, 122, 20, 0.25)',
                borderRadius: '10px',
                padding: '14px 16px',
                marginBottom: '20px',
                display: 'flex',
                flexDirection: 'column',
                gap: '10px',
              }}
            >
              <div>
                <strong style={{ color: '#ff9a4a', fontSize: '12.5px' }}>{t('Resultado Observado')}: </strong>
                <span style={{ color: '#ffffff', fontSize: '13px' }}>{selectedExpModal.result || 'Combustión en microgravedad registrada en bitácora.'}</span>
              </div>

              {selectedExpModal.flame_color && (
                <div>
                  <strong style={{ color: '#38bdf8', fontSize: '12.5px' }}>{t('Coloración y Emisión Visual')}: </strong>
                  <span style={{ color: '#cbd5e1', fontSize: '13px' }}>{selectedExpModal.flame_color}</span>
                </div>
              )}

              {selectedExpModal.extinction_mech && (
                <div>
                  <strong style={{ color: '#f43f5e', fontSize: '12.5px' }}>{t('Mecanismo de Extinción / Límite Físico')}: </strong>
                  <span style={{ color: '#cbd5e1', fontSize: '13px' }}>{selectedExpModal.extinction_mech}</span>
                </div>
              )}
            </div>

            {/* SECCIÓN 3: OBJETIVO CIENTÍFICO Y NOTAS DEL PROTOCOLO */}
            <h4 style={{ margin: '0 0 8px 0', fontSize: '13px', textTransform: 'uppercase', letterSpacing: '0.8px', color: '#25f08a', display: 'flex', alignItems: 'center', gap: '6px' }}>
              <span>📝</span> {t('Objetivo Científico y Notas de Bitácora NASA')}
            </h4>
            <div
              style={{
                background: 'rgba(255, 255, 255, 0.03)',
                border: '1px solid rgba(255, 255, 255, 0.08)',
                borderRadius: '10px',
                padding: '14px 16px',
                marginBottom: '24px',
                fontSize: '12.5px',
                color: '#cbd5e1',
                lineHeight: 1.6,
              }}
            >
              <p style={{ margin: '0 0 8px 0' }}>
                {selectedExpModal.objective || selectedExpModal.notes || 'Ensayo experimental conducido bajo protocolos rigurosos de seguridad aeroespacial de la NASA Physical Sciences Informatics.'}
              </p>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '8px', borderTop: '1px solid rgba(255, 255, 255, 0.06)', paddingTop: '8px', fontSize: '11px', color: '#8fa0b8' }}>
                <span>🏛️ {selectedExpModal.institution || 'NASA Glenn Research Center'}</span>
                <span>📅 {selectedExpModal.year || '2019'} · {selectedExpModal.facility || 'ISS'}</span>
              </div>
            </div>

            {/* Footer con Botones de Acción */}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '12px', borderTop: '1px solid rgba(255, 255, 255, 0.1)', paddingTop: '16px' }}>
              <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap' }}>
                <button
                  type="button"
                  className="curie-chip"
                  onClick={() => {
                    handleSimulateExp(selectedExpModal);
                    setSelectedExpModal(null);
                  }}
                  style={{
                    padding: '8px 16px',
                    fontSize: '12.5px',
                    background: 'rgba(255, 122, 20, 0.2)',
                    borderColor: '#ff7a14',
                    color: '#ff9a4a',
                    fontWeight: 700,
                    borderRadius: '8px',
                    cursor: 'pointer',
                  }}
                >
                  🔥 {t('Simular Llama 3D (Tierra, Espacio, Luna, Marte)')}
                </button>

                <button
                  type="button"
                  className="curie-chip"
                  onClick={() => {
                    handleAskCurieExp(selectedExpModal, { name: selectedExpModal.invName });
                    setSelectedExpModal(null);
                  }}
                  style={{
                    padding: '8px 16px',
                    fontSize: '12.5px',
                    background: 'rgba(0, 229, 255, 0.18)',
                    borderColor: '#00e5ff',
                    color: '#38bdf8',
                    fontWeight: 700,
                    borderRadius: '8px',
                    cursor: 'pointer',
                  }}
                >
                  💬 {t('Consultar a Margaret')}
                </button>

                {selectedExpModal.data_url && (
                  <a
                    href={selectedExpModal.data_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="curie-chip"
                    style={{
                      textDecoration: 'none',
                      padding: '8px 16px',
                      fontSize: '12.5px',
                      background: 'rgba(255, 255, 255, 0.06)',
                      borderColor: 'rgba(255, 255, 255, 0.2)',
                      color: '#cbd5e1',
                      fontWeight: 600,
                      borderRadius: '8px',
                    }}
                  >
                    NASA PSI Repo ↗
                  </a>
                )}
              </div>

              <button
                type="button"
                onClick={() => setSelectedExpModal(null)}
                style={{
                  padding: '8px 20px',
                  fontSize: '12.5px',
                  background: 'rgba(255, 255, 255, 0.08)',
                  border: '1px solid rgba(255, 255, 255, 0.2)',
                  color: '#ffffff',
                  fontWeight: 600,
                  borderRadius: '8px',
                  cursor: 'pointer',
                }}
              >
                {t('Cerrar')}
              </button>
            </div>
          </div>
        </div>,
        document.body
      )}
    </main>
  );
}
