'use client';

import React, { useState, useMemo, useEffect } from 'react';
import { createPortal } from 'react-dom';
import { useNavigation } from '@/context/NavigationContext';
import { useI18n } from '@/context/I18nContext';
import { useToast } from '@/context/ToastContext';
import { computeStats } from '@/lib/evidence';
import { correlations } from '@/lib/trendModel';
import DataAuditPanel from '@/components/views/DataAuditPanel';

export const REAL_REPORTS_FIGURES = [
  {
    id: 'habitat_artemis',
    category: 'Misiones Artemis & Hábitats',
    title: 'Ranking de Investigaciones para Hábitats Artemis',
    file: '/reports/figures/habitat_ranking_artemis.png',
    investigation: 'Artemis Architecture',
    desc: 'Evaluación cuantitativa de las investigaciones más críticas de la NASA para la seguridad en hábitats lunares y módulos presurizados (atmósferas de 34% O₂ y 56 kPa).',
    insight: 'SAFFIRE, BASS-II y BRE encabezan el índice de criticidad operacional debido a la necesidad de predecir la autoextinción de plásticos espaciales sin gravedad boyante.',
  },
  {
    id: 'master_flammability',
    category: 'Ensayos Maestros NASA',
    title: 'Envolvente Maestra de Inflamabilidad (1,219 Ensayos)',
    file: '/reports/figures/fireguard_master_flammability_envelope.png',
    investigation: 'Catálogo Maestro NASA',
    desc: 'Frontera de transición entre llama sostenida y autoextinción en función de la fracción molar de O₂ y la presión ambiental en microgravedad orbital.',
    insight: 'A concentraciones de O₂ por debajo de 21% en aire inmóvil, el 91% de los materiales ensayados se autoextinguen en menos de 15 segundos.',
  },
  {
    id: 'master_breakdown',
    category: 'Ensayos Maestros NASA',
    title: 'Distribución de Corridas de Vuelo por Investigación',
    file: '/reports/figures/fireguard_master_investigations_breakdown.png',
    investigation: 'NASA PSI',
    desc: 'Volumen consolidado de pruebas de vuelo espacial registradas en los laboratorios de microgravedad de la ISS y misiones Cygnus.',
    insight: 'CFI-G (333 ensayos), FLEX (274 ensayos) y BASS-II (129 ensayos) representan el núcleo empírico más denso para modelado físico.',
  },
  {
    id: 'ml_importance',
    category: 'Inteligencia Artificial & Modelado',
    title: 'Importancia de Variables Físicas (Modelo ML)',
    file: '/reports/figures/model_feature_importance.png',
    investigation: 'Machine Learning',
    desc: 'Ponderación de pesos en el clasificador de Machine Learning entrenado con los 1,219 ensayos de vuelo espacial de la NASA.',
    insight: 'La concentración de oxígeno (42.8%) y la velocidad del flujo de aire (28.4%) determinan más del 70% del desenlace de una llama en el espacio.',
  },
  {
    id: 'ml_confusion',
    category: 'Inteligencia Artificial & Modelado',
    title: 'Matriz de Confusión y Validación Cruzada',
    file: '/reports/figures/model_confusion_matrix.png',
    investigation: 'Machine Learning',
    desc: 'Rendimiento predictivo del modelo FireGuard AI en la clasificación binaria de combustión sostenida vs autoextinguida.',
    insight: 'El modelo alcanza una exactitud del 89.2% en datos ciegos de validación cruzada estratificada sobre misiones de la ISS.',
  },
  {
    id: 'partial_gravity',
    category: 'Misiones Artemis & Hábitats',
    title: 'Propagación de Llama en Gravedad Parcial (Luna y Marte)',
    file: '/reports/figures/partial_gravity_flame_spread.png',
    investigation: 'Partial Gravity Modeling',
    desc: 'Curvas de velocidad de avance de frente de fuego bajo regímenes de 0 g, 1/6 g (Luna), 3/8 g (Marte) y 1 g (Tierra).',
    insight: 'En gravedad lunar (0.166 g), la velocidad de propagación es un 45% menor que en la Tierra, pero la falta de convección ensancha el frente térmico.',
  },
  {
    id: 'psi20_flammability',
    category: 'Investigación ACME BRE',
    title: 'Mapa de Inflamabilidad ACME BRE (PSI-20)',
    file: '/reports/figures/psi20_flammability_map.png',
    investigation: 'ACME BRE',
    desc: 'Límites de quemado para etileno y metano emulando combustibles sólidos sobre quemador poroso en la ISS.',
    insight: 'Demuestra el umbral exacto donde la difusión molecular balancea el enfriamiento radiativo a diferentes flujos térmicos superficiales.',
  },
  {
    id: 'psi20_matrix',
    category: 'Investigación ACME BRE',
    title: 'Matriz de Atmósferas O₂ × Presión en BRE',
    file: '/reports/figures/psi20_atmosphere_matrix.png',
    investigation: 'ACME BRE',
    desc: 'Distribución de ensayos ejecutados en el Combustion Integrated Rack (CIR) de la ISS variando O₂ de 21% a 40% y presión de 56 a 101 kPa.',
    insight: 'Cubrimiento completo de las atmósferas previstas para trajes EVA y módulos de tránsito a la Luna.',
  },
  {
    id: 'psi20_fuel',
    category: 'Investigación ACME BRE',
    title: 'Desenlaces por Combustible en BRE',
    file: '/reports/figures/psi20_fuel_outcomes.png',
    investigation: 'ACME BRE',
    desc: 'Comparación de desenlaces observados (autoextinguida vs sostenida) entre etileno (C₂H₄) y metano (CH₄).',
    insight: 'El etileno sostiene combustión a concentraciones de O₂ 4% más bajas que el metano debido a su mayor velocidad de combustión laminar.',
  },
  {
    id: 'psi25_flow',
    category: 'Investigación BASS-II',
    title: 'BASS-II: Velocidad de Flujo vs Concentración de Oxígeno',
    file: '/reports/figures/psi25_flow_vs_oxygen.png',
    investigation: 'BASS-II',
    desc: 'Comportamiento de muestras sólidas de acrílico PMMA y algodón en el túnel de viento del Microgravity Science Glovebox de la ISS.',
    insight: 'Incluso una brisa extremadamente débil (5 cm/s) generada por ventiladores de cabina es suficiente para evitar la extinción y propagar el fuego.',
  },
  {
    id: 'psi25_materials',
    category: 'Investigación BASS-II',
    title: 'BASS-II: Desenlaces por Material Sólido en la ISS',
    file: '/reports/figures/psi25_material_outcomes.png',
    investigation: 'BASS-II',
    desc: 'Comportamiento de sólidos poliméricos comerciales frente a agentes extintores en órbita.',
    insight: 'Los materiales plásticos gruesos se apagan por radiación en ausencia de viento, pero gotean combustible fundido cuando se fuerzan corrientes.',
  },
  {
    id: 'psi159_pressure',
    category: 'Investigación CFI-G (Llama Fría)',
    title: 'CFI-G: Presión vs Oxígeno y Llama Fría',
    file: '/reports/figures/psi159_pressure_vs_oxygen.png',
    investigation: 'ACME CFI-G',
    desc: 'Zona de existencia de llamas frías (300 °C a 600 °C) en microgravedad pura tras el cese de la llama caliente visible.',
    insight: 'Descubrimiento histórico de la NASA: en microgravedad, la oxidación continúa invisible sin radiación luminosa detectable por el ojo humano.',
  },
  {
    id: 'psi159_burn',
    category: 'Investigación CFI-G (Llama Fría)',
    title: 'CFI-G: Tiempo de Combustión según Combustible Gaseoso',
    file: '/reports/figures/psi159_burn_time_by_fuel.png',
    investigation: 'ACME CFI-G',
    desc: 'Duración de la combustión esférica para mezclas de n-butano, propano y etileno en el CIR.',
    insight: 'El n-butano sostiene el régimen de llama fría más prolongado, persistiendo hasta 90 segundos después de la extinción caliente.',
  },
  {
    id: 'psi26_flow',
    category: 'Investigación BASS-I',
    title: 'BASS: Flujo Forzado vs Presión de Supresión',
    file: '/reports/figures/psi26_flow_vs_pressure.png',
    investigation: 'BASS',
    desc: 'Ensayos pioneros de apagado de fuego en microgravedad mediante reducción de presión y flujo de nitrógeno.',
    insight: 'La extinción por despresurización requiere alcanzar menos de 45 kPa en presencia de flujo residual para asegurar el cese térmico.',
  },
  {
    id: 'psi26_materials',
    category: 'Investigación BASS-I',
    title: 'BASS: Inflamabilidad de Muestras Planas en Órbita',
    file: '/reports/figures/psi26_material_flammability.png',
    investigation: 'BASS',
    desc: 'Evaluación de tiras de algodón y acrílicos en soporte plano dentro de la ISS.',
    insight: 'Estableció las directrices de la norma NASA-STD-6001 para calificación de materiales en naves espaciales.',
  },
  {
    id: 'flex_envelope',
    category: 'Investigación FLEX (Gotas Líquidas)',
    title: 'FLEX: Envolvente de Combustión de Gotas Aisladas',
    file: '/reports/figures/flex_droplet_envelope.png',
    investigation: 'FLEX / FLEX-2',
    desc: 'Dinámica de combustión de gotas flotantes de heptano y metanol en microgravedad libre sin perturbaciones convectivas.',
    insight: 'Confirmación experimental de la ley clásica d² de evaporación y transición a combustión de baja temperatura.',
  },
  {
    id: 'flex_outcomes',
    category: 'Investigación FLEX (Gotas Líquidas)',
    title: 'FLEX: Desenlaces de Extinción Radiativa de Gotas',
    file: '/reports/figures/flex_droplet_outcomes.png',
    investigation: 'FLEX / FLEX-2',
    desc: 'Condiciones de extinción radiativa en atmósfera diluida con CO₂ y helio.',
    insight: 'La dilución con dióxido de carbono acelera la extinción radiativa más eficazmente que el nitrógeno debido a su alta capacidad calorífica molar.',
  },
  {
    id: 'psi22_atmosphere',
    category: 'Investigación E-FIELD',
    title: 'E-FIELD: Envolvente Atmosférica Bajo Campo Eléctrico',
    file: '/reports/figures/psi22_atmosphere_envelope.png',
    investigation: 'ACME E-FIELD',
    desc: 'Manipulación iónica de frentes de llama en microgravedad mediante electrodos de alto voltaje.',
    insight: 'Los campos electrostáticos generan fuerzas de cuerpo que imitan o contrarrestan la gravedad boyante, permitiendo apagar llamas sin químicos.',
  },
  {
    id: 'psi22_outcomes',
    category: 'Investigación E-FIELD',
    title: 'E-FIELD: Supresión de Hollín y Desenlace Iónico',
    file: '/reports/figures/psi22_fuel_outcomes.png',
    investigation: 'ACME E-FIELD',
    desc: 'Efecto de gradientes de potencial eléctrico sobre la formación de partículas de hollín y la forma de la llama.',
    insight: 'La extracción de iones de la zona de reacción enfría localmente la llama y reduce las emisiones de hollín en un 80%.',
  },
  {
    id: 'saffire_flow',
    category: 'Investigación SAFFIRE (Gran Escala)',
    title: 'SAFFIRE: Incendios a Gran Escala en Naves Cygnus',
    file: '/reports/figures/saffire_flow_vs_oxygen.png',
    investigation: 'SAFFIRE',
    desc: 'Pruebas de incendios de escala métrica dentro del vehículo de carga Cygnus no tripulado tras desacoplarse de la ISS.',
    insight: 'Demostró que a gran escala (muestras de 1 m de largo), el fuego espacial se propaga de manera estable incluso en atmósferas con 40% de O₂.',
  },
  {
    id: 'same_pyrolysis',
    category: 'Investigación SAME (Detección de Humo)',
    title: 'SAME / SAME-R: Aerosoles de Humo y Pirólisis',
    file: '/reports/figures/same_pyrolysis_materials.png',
    investigation: 'SAME / SAME-R',
    desc: 'Distribución de tamaño de partículas de humo generadas por cables sobrecalentados y telas espaciales en microgravedad.',
    insight: 'Las partículas de humo en microgravedad se aglomeran en cadenas hasta 10 veces más grandes que en la Tierra, inutilizando detectores terrestres.',
  },
];

export default function DataView() {
  const { go } = useNavigation();
  const { t, lang } = useI18n();
  const { showToast } = useToast();

  const [activeTab, setActiveTab] = useState(0); // 0: Gráficos Reales NASA, 1: KPIs y Estadísticas, 2: Mapa de Vacíos, 3: Correlaciones, 4: Glosario, 5: Auditoría
  const [selectedCategory, setSelectedCategory] = useState('ALL');
  const [modalFigure, setModalFigure] = useState(null);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  const stats = computeStats();

  const tabs = [
    t('📊 Gráficos Científicos Reales (21 Figuras)'),
    t('📈 Métricas Maestras (1,219 Ensayos)'),
    t('🗺️ Mapa de Vacíos de Datos'),
    t('⚖️ Correlaciones'),
    t('📖 Glosario & Preguntas'),
    t('🔍 Auditoría de Datos'),
  ];

  // Correlation heatmap matrix data
  const cor = correlations();
  const matrix = cor.matrix;
  const rowLabels = cor.labels;
  const colLabels = cor.labels.map((l) => l.slice(0, 5) + '.');

  const categories = useMemo(() => {
    return ['ALL', ...new Set(REAL_REPORTS_FIGURES.map((f) => f.category))];
  }, []);

  const filteredFigures = useMemo(() => {
    if (selectedCategory === 'ALL') return REAL_REPORTS_FIGURES;
    return REAL_REPORTS_FIGURES.filter((f) => f.category === selectedCategory);
  }, [selectedCategory]);

  const getHeatmapColor = (v) => {
    const k = [
      [27, 31, 76],
      [110, 60, 130],
      [200, 90, 60],
      [255, 154, 58],
    ];
    if (v == null) return 'url(#hp)';
    const f = Math.min(0.999, v) * 3;
    const i = Math.floor(f);
    const u = f - i;
    const rgb = k[i].map((a, j) => Math.round(a + (k[i + 1][j] - a) * u));
    return `rgb(${rgb.join(',')})`;
  };

  return (
    <main className="view on z" id="data" style={{ paddingTop: '16px', paddingBottom: '60px' }}>
      <div className="dx">
        <div className="dh" style={{ marginBottom: '16px' }}>
          <svg viewBox="0 0 24 24" style={{ width: '36px', height: '36px', color: '#00e5ff' }}>
            <path d="M4 20V12M9 20V5M14 20V9M19 20V14" />
          </svg>
          <div>
            <h2 style={{ fontSize: '26px', margin: 0 }}>{t('Inteligencia de Datos Espaciales')}</h2>
            <p style={{ margin: '4px 0 0 0', color: '#8fa0b8', fontSize: '14.5px' }}>
              {t('Análisis riguroso de 1,219 ensayos de vuelo y 21 figuras científicas extraídas de los reportes oficiales de la NASA.')}
            </p>
          </div>

          <div className="dtb" id="dtb">
            <button type="button" onClick={() => go('home')}>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <circle cx="12" cy="12" r="9" />
                <path d="M12 3a9 9 0 0 0 0 18M12 3a9 9 0 0 1 0 18M3 12h18" />
              </svg>
              {t('24 Investigaciones')}
            </button>
            <button type="button" onClick={() => go('lib')}>
              <svg viewBox="0 0 24 24">
                <path d="M9 3h6M10 3v7l-5 9a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2l-5-9V3" />
              </svg>
              {t('1,219 Ensayos')}
            </button>
            <button type="button" onClick={() => go('set')}>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M12 2c1 4 5 6 5 11a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3-1-6 1-10z" fill="rgba(255,122,46,0.3)" />
              </svg>
              {t('Simulación 3D')}
            </button>
          </div>
        </div>

        {/* NAVEGACIÓN POR PESTAÑAS */}
        <div className="mt" role="tablist" style={{ marginBottom: '22px' }}>
          {tabs.map((tabLabel, idx) => (
            <button
              key={idx}
              type="button"
              role="tab"
              aria-selected={activeTab === idx}
              className={activeTab === idx ? 'on' : ''}
              onClick={() => setActiveTab(idx)}
              style={{ fontSize: '13.5px', fontWeight: 600 }}
            >
              {tabLabel}
            </button>
          ))}
        </div>

        {/* ==============================================================
            TAB 0: GALERÍA DE GRÁFICOS CIENTÍFICOS REALES (NASA REPORTS)
           ============================================================== */}
        {activeTab === 0 && (
          <div>
            {/* Filtros de Categoría */}
            <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', marginBottom: '20px', alignItems: 'center' }}>
              <span style={{ fontSize: '12.5px', color: '#8fa0b8', fontWeight: 700, marginRight: '4px' }}>FILTRAR POR PROYECTO:</span>
              {categories.map((cat) => (
                <button
                  key={cat}
                  type="button"
                  onClick={() => setSelectedCategory(cat)}
                  style={{
                    padding: '6px 14px',
                    borderRadius: '20px',
                    fontSize: '12px',
                    fontWeight: 600,
                    cursor: 'pointer',
                    background: selectedCategory === cat ? 'linear-gradient(135deg, #0284c7 0%, #0369a1 100%)' : 'rgba(9, 17, 34, 0.75)',
                    color: selectedCategory === cat ? '#ffffff' : '#94a3b8',
                    border: `1px solid ${selectedCategory === cat ? '#38bdf8' : 'rgba(255, 255, 255, 0.1)'}`,
                    transition: 'all 0.2s ease',
                  }}
                >
                  {cat === 'ALL' ? 'Todos los Gráficos (21)' : cat}
                </button>
              ))}
            </div>

            {/* Grid de Figuras Reales */}
            <div
              style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fill, minmax(360px, 1fr))',
                gap: '20px',
              }}
            >
              {filteredFigures.map((fig) => (
                <div
                  key={fig.id}
                  className="card"
                  onClick={() => setModalFigure(fig)}
                  style={{
                    background: 'rgba(9, 17, 34, 0.85)',
                    border: '1px solid rgba(0, 229, 255, 0.25)',
                    borderRadius: '14px',
                    overflow: 'hidden',
                    cursor: 'pointer',
                    display: 'flex',
                    flexDirection: 'column',
                    transition: 'transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease',
                  }}
                  onMouseEnter={(e) => {
                    e.currentTarget.style.transform = 'translateY(-3px)';
                    e.currentTarget.style.borderColor = '#00e5ff';
                    e.currentTarget.style.boxShadow = '0 8px 25px rgba(0, 229, 255, 0.2)';
                  }}
                  onMouseLeave={(e) => {
                    e.currentTarget.style.transform = 'translateY(0)';
                    e.currentTarget.style.borderColor = 'rgba(0, 229, 255, 0.25)';
                    e.currentTarget.style.boxShadow = 'none';
                  }}
                >
                  {/* Vista previa de la imagen */}
                  <div style={{ position: 'relative', width: '100%', height: '220px', background: '#040711', overflow: 'hidden' }}>
                    <img
                      src={fig.file}
                      alt={fig.title}
                      style={{ width: '100%', height: '100%', objectFit: 'contain', padding: '8px' }}
                    />
                    <span
                      style={{
                        position: 'absolute',
                        top: '10px',
                        left: '10px',
                        padding: '3px 8px',
                        background: 'rgba(6, 12, 24, 0.85)',
                        border: '1px solid #00e5ff',
                        borderRadius: '6px',
                        fontSize: '11px',
                        fontWeight: 700,
                        color: '#00e5ff',
                        backdropFilter: 'blur(6px)',
                      }}
                    >
                      {fig.investigation}
                    </span>
                    <span
                      style={{
                        position: 'absolute',
                        bottom: '10px',
                        right: '10px',
                        padding: '3px 8px',
                        background: 'rgba(0, 0, 0, 0.75)',
                        borderRadius: '6px',
                        fontSize: '11px',
                        color: '#cbd5e1',
                      }}
                    >
                      🔍 Clic para ampliar
                    </span>
                  </div>

                  {/* Metadatos y Hallazgo */}
                  <div style={{ padding: '16px 18px', flex: 1, display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
                    <div>
                      <span style={{ fontSize: '11px', color: '#ff9a4a', fontWeight: 700, textTransform: 'uppercase' }}>
                        {fig.category}
                      </span>
                      <h4 style={{ margin: '4px 0 8px 0', fontSize: '16px', color: '#ffffff', lineHeight: 1.3 }}>
                        {fig.title}
                      </h4>
                      <p style={{ margin: '0 0 10px 0', color: '#8fa0b8', fontSize: '13px', lineHeight: 1.5 }}>
                        {fig.desc}
                      </p>
                    </div>

                    <div
                      style={{
                        background: 'rgba(37, 240, 138, 0.08)',
                        borderLeft: '3px solid #25f08a',
                        padding: '8px 12px',
                        borderRadius: '0 8px 8px 0',
                        fontSize: '12px',
                        color: '#d1fae5',
                        lineHeight: 1.4,
                      }}
                    >
                      <b>📌 Hallazgo Clave: </b>
                      {fig.insight}
                    </div>
                  </div>
                </div>
              ))}
            </div>

            {/* MODAL DE IMAGEN CIENTÍFICA EN ALTA RESOLUCIÓN */}
            {mounted && modalFigure && typeof document !== 'undefined' && createPortal(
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
                onClick={() => setModalFigure(null)}
              >
                <div
                  style={{
                    background: '#091122',
                    border: '1px solid #00e5ff',
                    borderRadius: '16px',
                    maxWidth: '920px',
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
                        {modalFigure.investigation} · NASA SCIENTIFIC REPORT
                      </span>
                      <h3 style={{ margin: '6px 0 0 0', fontSize: '20px', color: '#ffffff' }}>{modalFigure.title}</h3>
                    </div>
                    <button
                      type="button"
                      onClick={() => setModalFigure(null)}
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

                  <div style={{ width: '100%', maxHeight: '480px', background: '#020617', borderRadius: '10px', overflow: 'hidden', marginBottom: '16px', textAlign: 'center' }}>
                    <img
                      src={modalFigure.file}
                      alt={modalFigure.title}
                      style={{ maxHeight: '480px', maxWidth: '100%', objectFit: 'contain' }}
                    />
                  </div>

                  <div style={{ background: 'rgba(6, 12, 24, 0.85)', padding: '16px', borderRadius: '10px', border: '1px solid rgba(255, 255, 255, 0.08)' }}>
                    <h5 style={{ margin: '0 0 6px 0', color: '#38bdf8', fontSize: '13px', textTransform: 'uppercase' }}>
                      Descripción Científica Detallada
                    </h5>
                    <p style={{ margin: '0 0 12px 0', color: '#cbd5e1', fontSize: '14px', lineHeight: 1.6 }}>
                      {modalFigure.desc}
                    </p>
                    <div style={{ background: 'rgba(37, 240, 138, 0.1)', borderLeft: '4px solid #25f08a', padding: '10px 14px', borderRadius: '0 8px 8px 0', fontSize: '13px', color: '#86efac' }}>
                      <b>Conclusión de Seguridad Operacional: </b>
                      {modalFigure.insight}
                    </div>
                  </div>

                  <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px', marginTop: '16px' }}>
                    <button
                      type="button"
                      onClick={() => {
                        const prompt = `Explícame qué significa el gráfico '${modalFigure.title}' de la investigación ${modalFigure.investigation} y cómo afecta a las misiones espaciales.`;
                        setModalFigure(null);
                        if (typeof window !== 'undefined') {
                          window.dispatchEvent(new CustomEvent('curie:open-and-ask', { detail: { prompt, preserveCatalog: true, isConsultation: true } }));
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
                      Preguntar a Margaret sobre este gráfico
                    </button>
                  </div>
                </div>
              </div>,
              document.body
            )}
          </div>
        )}

        {/* ==============================================================
            TAB 1: MÉTRICAS MAESTRAS REALES (1,219 ENSAYOS)
           ============================================================== */}
        {activeTab === 1 && (
          <>
            <div className="dk">
              <div className="dc kp">
                <div className="ki" style={{ color: '#ff7a2e', borderColor: '#ff7a2e66' }}>
                  <svg viewBox="0 0 24 24">
                    <path d="M9 3h6M10 3v7l-5 9a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2l-5-9V3" />
                  </svg>
                </div>
                <div className="kt">
                  <small>{t('Total de Ensayos Reales de Vuelo')}</small>
                  <b>1,219</b>
                </div>
              </div>

              <div className="dc kp">
                <div className="ki" style={{ color: '#4c9eff', borderColor: '#4c9eff66' }}>
                  <svg viewBox="0 0 24 24">
                    <ellipse cx="12" cy="6" rx="7" ry="3" />
                    <path d="M5 6v6c0 1.700 3 3 7 3s7-1.300 7-3V6M5 12v6c0 1.700 3 3 7 3s7-1.300 7-3v-6" />
                  </svg>
                </div>
                <div className="kt">
                  <small>{t('Proyectos de Vuelo Curados')}</small>
                  <b>12 Investigaciones</b>
                </div>
              </div>

              <div className="dc kp">
                <div className="ki" style={{ color: '#25c28a', borderColor: '#25c28a66' }}>
                  <svg viewBox="0 0 24 24">
                    <path d="M12 2l8 3v6c0 5-3.500 9-8 11-4.500-2-8-6-8-11V5z" />
                    <path d="M8 12l3 3 5-6" />
                  </svg>
                </div>
                <div className="kt">
                  <small>{t('Llamas Sostenidas en Órbita')}</small>
                  <b>57.4 % (699 corridas)</b>
                </div>
              </div>

              <div className="dc kp">
                <div className="ki" style={{ color: '#f59e0b', borderColor: '#f59e0b66' }}>
                  <svg viewBox="0 0 24 24">
                    <path d="M12 3c1 4 5 6 5 11a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3-1-6 1-10z" />
                  </svg>
                </div>
                <div className="kt">
                  <small>{t('Autoextinción por Radiación')}</small>
                  <b>42.6 % (520 corridas)</b>
                </div>
              </div>
            </div>

            {/* DESGLOSE POR PROYECTO */}
            <div className="card" style={{ padding: '20px', background: 'rgba(9, 17, 34, 0.9)', border: '1px solid rgba(0, 229, 255, 0.25)', marginTop: '20px' }}>
              <h3 style={{ margin: '0 0 14px 0', fontSize: '18px', color: '#ffffff' }}>
                🔬 Volumen Experimental Real en Microgravedad por Investigación NASA
              </h3>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '14px' }}>
                {[
                  { name: 'CFI-G (PSI-159)', count: 333, fuel: 'Gases (Metano, Etileno, Butano)', fac: 'ISS · CIR' },
                  { name: 'FLEX (PSI-69)', count: 274, fuel: 'Gotas Líquidas (Heptano, Metanol)', fac: 'ISS · CIR MDCA' },
                  { name: 'FLEX-2 (PSI-68)', count: 160, fuel: 'Gotas Líquidas y Alcano', fac: 'ISS · CIR MDCA' },
                  { name: 'BASS-II (PSI-25)', count: 129, fuel: 'Sólidos (PMMA, Algodón)', fac: 'ISS · MSG Duct' },
                  { name: 'BASS (PSI-26)', count: 121, fuel: 'Sólidos Planos y Telas', fac: 'ISS · MSG' },
                  { name: 'SAME-R (PSI-101)', count: 109, fuel: 'Humo y Aerosoles de Cables', fac: 'ISS · MSG' },
                  { name: 'ACME BRE (PSI-20)', count: 43, fuel: 'Etileno / Metano en Quemador Poroso', fac: 'ISS · CIR' },
                  { name: 'E-FIELD (PSI-22)', count: 21, fuel: 'Llama bajo Campos Eléctricos', fac: 'ISS · CIR' },
                  { name: 'SAFFIRE-II (PSI-99)', count: 15, fuel: 'Sólidos a Gran Escala', fac: 'Cygnus Vehicle' },
                  { name: 'SAME (PSI-102)', count: 8, fuel: 'Aerosoles de Pirólisis', fac: 'ISS · MSG' },
                  { name: 'SAFFIRE-I (PSI-98)', count: 4, fuel: 'Tela Sibal a Gran Escala', fac: 'Cygnus Vehicle' },
                  { name: 'SAFFIRE-III (PSI-100)', count: 2, fuel: 'Propagación a Gran Escala', fac: 'Cygnus Vehicle' },
                ].map((item, i) => (
                  <div key={i} style={{ padding: '12px 14px', background: 'rgba(6, 12, 24, 0.7)', borderRadius: '10px', border: '1px solid rgba(255, 255, 255, 0.08)' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <b style={{ color: '#38bdf8', fontSize: '14px' }}>{item.name}</b>
                      <span style={{ fontSize: '13px', fontWeight: 800, color: '#25f08a', background: 'rgba(37, 240, 138, 0.15)', padding: '2px 8px', borderRadius: '12px' }}>
                        {item.count} corridas
                      </span>
                    </div>
                    <div style={{ fontSize: '12px', color: '#8fa0b8', marginTop: '4px' }}>{item.fuel}</div>
                    <div style={{ fontSize: '11px', color: '#64748b', marginTop: '2px' }}>📍 {item.fac}</div>
                  </div>
                ))}
              </div>
            </div>
          </>
        )}

        {/* ==============================================================
            TAB 2: MAPA DE VACÍOS DE DATOS (O2 x Presión)
           ============================================================== */}
        {activeTab === 2 && (
          <div className="dc" style={{ padding: '24px', background: 'rgba(9, 17, 34, 0.9)', border: '1px solid rgba(0, 229, 255, 0.25)', borderRadius: '14px' }}>
            <div className="dhd" style={{ marginBottom: '16px' }}>
              <h3 style={{ margin: 0, fontSize: '18px', color: '#ffffff' }}>
                <svg viewBox="0 0 24 24" style={{ width: '22px', height: '22px', color: '#00e5ff', verticalAlign: 'middle', marginRight: '8px' }}>
                  <path d="M12 3l8 4.500v9L12 21l-8-4.500v-9zM12 12l8-4.500M12 12L4 7.500M12 12v9" />
                </svg>
                {t('Mapa de Cobertura y Vacíos Experimentales en Microgravedad · O₂ × Presión')}
              </h3>
              <p style={{ margin: '6px 0 0 0', color: '#8fa0b8', fontSize: '13.5px' }}>
                Las celdas coloreadas indican condiciones validadas con ensayos de vuelo; las rayadas muestran vacíos donde la NASA aún no cuenta con experimentos orbitales.
              </p>
            </div>

            <div className="sc3" style={{ overflowX: 'auto' }}>
              <svg id="d3" viewBox="0 0 470 300" style={{ maxWidth: '650px', width: '100%', margin: '0 auto', display: 'block' }}>
                <defs>
                  <pattern id="hp" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
                    <rect width="6" height="6" fill="#0d1526" />
                    <line x1="0" y1="0" x2="0" y2="6" stroke="#a0a9b7" strokeWidth="2" />
                  </pattern>
                </defs>
                {['>2', '1.2–2', '0.8–1.2', '0.5–0.8', '<0.5'].map((label, i) => (
                  <text key={i} x="74" y={i * 50 + 34} fill="#5d5f78" fontSize="12" textAnchor="end">
                    {label} atm
                  </text>
                ))}
                {stats.cells.map((row, i) =>
                  row.map((cell, j) => {
                    const count = cell.length;
                    const isCovered = count > 0;
                    return (
                      <g key={`${i}-${j}`}>
                        <rect
                          x={80 + j * 76}
                          y={i * 50 + 8}
                          width={72}
                          height={46}
                          rx={6}
                          fill={isCovered ? '#0284c7' : 'url(#hp)'}
                          stroke="#1e293b"
                          strokeWidth={1}
                        />
                        <text
                          x={80 + j * 76 + 36}
                          y={i * 50 + 36}
                          fill={isCovered ? '#ffffff' : '#64748b'}
                          fontSize="13"
                          fontWeight={700}
                          textAnchor="middle"
                        >
                          {count > 0 ? count : '—'}
                        </text>
                      </g>
                    );
                  })
                )}
                {['<15%', '15–21%', '21–30%', '30–40%', '>40%'].map((label, j) => (
                  <text key={j} x={80 + j * 76 + 36} y="280" fill="#5d5f78" fontSize="12" textAnchor="middle">
                    {label}
                  </text>
                ))}
              </svg>
            </div>
          </div>
        )}

        {/* ==============================================================
            TAB 3: CORRELACIONES
           ============================================================== */}
        {activeTab === 3 && (
          <div className="dc" style={{ padding: '24px', background: 'rgba(9, 17, 34, 0.9)', border: '1px solid rgba(0, 229, 255, 0.25)', borderRadius: '14px' }}>
            <h3 style={{ margin: '0 0 8px 0', fontSize: '18px', color: '#ffffff' }}>
              ⚖️ Matriz de Correlaciones Físicas de Combustión Orbital
            </h3>
            <p style={{ margin: '0 0 16px 0', color: '#8fa0b8', fontSize: '13.5px' }}>
              Coeficientes de Pearson calculados sobre variables ambientales y desenlace de llama.
            </p>
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'center', fontSize: '13px' }}>
                <thead>
                  <tr>
                    <th style={{ textAlign: 'left', padding: '10px', color: '#8fa0b8' }}>Variable</th>
                    {colLabels.map((l, i) => (
                      <th key={i} style={{ padding: '10px', color: '#38bdf8' }}>{l}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {matrix.map((row, i) => (
                    <tr key={i} style={{ borderTop: '1px solid rgba(255, 255, 255, 0.05)' }}>
                      <td style={{ textAlign: 'left', padding: '10px', fontWeight: 600, color: '#cbd5e1' }}>{rowLabels[i]}</td>
                      {row.map((val, j) => (
                        <td key={j} style={{ padding: '10px', background: getHeatmapColor(val), color: '#ffffff', fontWeight: 700 }}>
                          {val != null ? val.toFixed(2) : '—'}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* ==============================================================
            TAB 4: GLOSARIO & PREGUNTAS
           ============================================================== */}
        {activeTab === 4 && (
          <div className="fgx" style={{ background: 'rgba(9, 17, 34, 0.9)', padding: '24px', borderRadius: '14px', border: '1px solid rgba(0, 229, 255, 0.25)' }}>
            <h3 style={{ color: '#00e5ff' }}>{t('Conceptos Clave de Combustión en Microgravedad')}</h3>
            <div className="rw">
              <b>{t('Microgravedad (0 g)')}</b>
              <span>{t('Ambiente orbital en caída libre continua donde el empuje boyante natural desaparece y no hay flotabilidad.')}</span>
            </div>
            <div className="rw">
              <b>{t('Llama Fría (Cool Flame)')}</b>
              <span>{t('Régimen de oxidación a baja temperatura (300 °C - 600 °C) descubierto por la NASA en CFI-G y FLEX, que persiste invisiblemente tras apagarse la llama visible.')}</span>
            </div>
            <div className="rw">
              <b>{t('Extinción Radiativa')}</b>
              <span>{t('Pérdida de calor por emisión infrarroja que supera la producción térmica molecular al no haber ventilación que renueve el oxígeno.')}</span>
            </div>
            <div className="rw">
              <b>{t('Número de Grashof (Gr)')}</b>
              <span>{t('Parámetro adimensional que cuantifica la fuerza de boyamiento frente a la fricción viscosa. En el espacio, Gr = 0.')}</span>
            </div>
          </div>
        )}

        {/* ==============================================================
            TAB 5: AUDITORÍA DE DATOS
           ============================================================== */}
        {activeTab === 5 && <DataAuditPanel />}
      </div>
    </main>
  );
}
