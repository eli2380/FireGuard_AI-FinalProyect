'use client';

import React, { useState, useMemo, useEffect } from 'react';
import { createPortal } from 'react-dom';
import { useNavigation } from '@/context/NavigationContext';
import { useI18n } from '@/context/I18nContext';
import { useToast } from '@/context/ToastContext';
import { computeStats } from '@/lib/evidence';
import { correlations } from '@/lib/trendModel';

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

  const [activeTab, setActiveTab] = useState(0); // 0: Gráficos Reales NASA, 1: Métricas Maestras, 2: Mapa de Vacíos, 3: Correlaciones
  const [selectedCategory, setSelectedCategory] = useState('ALL');
  const [modalFigure, setModalFigure] = useState(null);
  const [mounted, setMounted] = useState(false);
  const [selectedGapCell, setSelectedGapCell] = useState({
    row: 3,
    col: 3,
    pLabel: '0.5–0.8 atm',
    pDesc: '50–80 kPa (Presión Reducida Hábitats)',
    o2Label: '30–40% O₂',
    o2Desc: 'Atmósfera Enriquecida Artemis',
    count: 64,
    isArtemis: true,
    title: 'Zona de Hábitats Lunares Artemis (Base Camp & Gateway)',
    desc: 'Atmósfera hipobárica enriquecida en oxígeno seleccionada por la NASA para reducir el tiempo de descompresión en caminatas lunares (EVA). En este régimen, los polímeros sólidos y telas arden con menor energía de ignición.',
  });

  useEffect(() => {
    setMounted(true);
  }, []);

  // Memoizar cómputos pesados de 1,219 ensayos para renderizado y navegación instantánea
  const stats = useMemo(() => computeStats(), []);

  const tabs = useMemo(() => [
    t('📊 Gráficos Científicos Reales (21 Figuras)'),
    t('📈 Métricas Maestras (1,219 Ensayos)'),
    t('🗺️ Mapa de Vacíos de Datos'),
    t('⚖️ Correlaciones Físicas'),
  ], [t]);

  // Correlation heatmap matrix data memoizada
  const cor = useMemo(() => correlations(), []);
  const matrix = useMemo(() => cor.matrix, [cor]);
  const rowLabels = [
    t('Oxígeno (% O₂)'),
    t('Presión (atm)'),
    t('Flujo (cm/s)'),
    t('Año Misión'),
    t('Gravedad (g) [Invariante 0 g]'),
  ];
  const colLabels = [
    t('Oxígeno (% O₂)'),
    t('Presión (atm)'),
    t('Flujo (cm/s)'),
    t('Año Misión'),
    t('Gravedad (g)'),
  ];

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
            {/* 4 CARDS GLASSMORPHIC EN UNA SOLA LÍNEA HORIZONTAL */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, minmax(0, 1fr))', gap: '12px', marginBottom: '20px' }}>
              {/* Card 1: 1,219 Ensayos */}
              <div style={{
                background: 'linear-gradient(135deg, rgba(13, 24, 48, 0.9) 0%, rgba(8, 14, 28, 0.95) 100%)',
                border: '1px solid rgba(255, 122, 46, 0.35)',
                borderRadius: '14px',
                padding: '14px 16px',
                boxShadow: '0 8px 24px rgba(0, 0, 0, 0.35)',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                minHeight: '136px',
              }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <span style={{ fontSize: '11px', fontWeight: 700, color: '#94a3b8', textTransform: 'uppercase', letterSpacing: '0.4px' }}>
                    {t('Total Ensayos Vuelo')}
                  </span>
                  <div style={{ width: '30px', height: '30px', borderRadius: '50%', background: 'rgba(255, 122, 46, 0.15)', border: '1px solid rgba(255, 122, 46, 0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#ff7a2e' }}>
                    <svg viewBox="0 0 24 24" style={{ width: '15px', height: '15px', fill: 'none', stroke: 'currentColor', strokeWidth: '2' }}>
                      <path d="M9 3h6M10 3v7l-5 9a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2l-5-9V3" />
                    </svg>
                  </div>
                </div>
                <div style={{ marginTop: '4px' }}>
                  <div style={{ fontSize: '24px', fontWeight: 800, color: '#ffffff', lineHeight: 1.1 }}>
                    1,219
                  </div>
                  <div style={{ fontSize: '11px', color: '#cbd5e1', marginTop: '3px', lineHeight: 1.3 }}>
                    Corridas orbitales (ISS y Cygnus)
                  </div>
                </div>
                <div style={{ marginTop: '10px', paddingTop: '8px', borderTop: '1px solid rgba(255, 255, 255, 0.08)', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '4px' }}>
                  <span style={{ fontSize: '10px', color: '#ff9856', fontWeight: 700, background: 'rgba(255, 122, 46, 0.12)', padding: '2px 6px', borderRadius: '4px' }}>
                    100% Empírico
                  </span>
                  <span style={{ fontSize: '10px', color: '#64748b' }}>0 g orbital</span>
                </div>
              </div>

              {/* Card 2: 12 Investigaciones */}
              <div style={{
                background: 'linear-gradient(135deg, rgba(13, 24, 48, 0.9) 0%, rgba(8, 14, 28, 0.95) 100%)',
                border: '1px solid rgba(56, 189, 248, 0.35)',
                borderRadius: '14px',
                padding: '14px 16px',
                boxShadow: '0 8px 24px rgba(0, 0, 0, 0.35)',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                minHeight: '136px',
              }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <span style={{ fontSize: '11px', fontWeight: 700, color: '#94a3b8', textTransform: 'uppercase', letterSpacing: '0.4px' }}>
                    {t('Investigaciones')}
                  </span>
                  <div style={{ width: '30px', height: '30px', borderRadius: '50%', background: 'rgba(56, 189, 248, 0.15)', border: '1px solid rgba(56, 189, 248, 0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#38bdf8' }}>
                    <svg viewBox="0 0 24 24" style={{ width: '15px', height: '15px', fill: 'none', stroke: 'currentColor', strokeWidth: '2' }}>
                      <ellipse cx="12" cy="6" rx="7" ry="3" />
                      <path d="M5 6v6c0 1.700 3 3 7 3s7-1.300 7-3V6M5 12v6c0 1.700 3 3 7 3s7-1.300 7-3v-6" />
                    </svg>
                  </div>
                </div>
                <div style={{ marginTop: '4px' }}>
                  <div style={{ fontSize: '24px', fontWeight: 800, color: '#ffffff', lineHeight: 1.1 }}>
                    12 Proyectos
                  </div>
                  <div style={{ fontSize: '11px', color: '#cbd5e1', marginTop: '3px', lineHeight: 1.3 }}>
                    CFI-G, FLEX, BASS, SAFFIRE...
                  </div>
                </div>
                <div style={{ marginTop: '10px', paddingTop: '8px', borderTop: '1px solid rgba(255, 255, 255, 0.08)', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '4px' }}>
                  <span style={{ fontSize: '10px', color: '#38bdf8', fontWeight: 700, background: 'rgba(56, 189, 248, 0.12)', padding: '2px 6px', borderRadius: '4px' }}>
                    NASA PSI
                  </span>
                  <span style={{ fontSize: '10px', color: '#64748b' }}>CIR, MSG, Cygnus</span>
                </div>
              </div>

              {/* Card 3: 57.4 % Llamas Sostenidas */}
              <div style={{
                background: 'linear-gradient(135deg, rgba(13, 24, 48, 0.9) 0%, rgba(8, 14, 28, 0.95) 100%)',
                border: '1px solid rgba(37, 240, 138, 0.35)',
                borderRadius: '14px',
                padding: '14px 16px',
                boxShadow: '0 8px 24px rgba(0, 0, 0, 0.35)',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                minHeight: '136px',
              }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <span style={{ fontSize: '11px', fontWeight: 700, color: '#94a3b8', textTransform: 'uppercase', letterSpacing: '0.4px' }}>
                    {t('Llamas Sostenidas')}
                  </span>
                  <div style={{ width: '30px', height: '30px', borderRadius: '50%', background: 'rgba(37, 240, 138, 0.15)', border: '1px solid rgba(37, 240, 138, 0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#25f08a' }}>
                    <svg viewBox="0 0 24 24" style={{ width: '15px', height: '15px', fill: 'none', stroke: 'currentColor', strokeWidth: '2' }}>
                      <path d="M12 2l8 3v6c0 5-3.500 9-8 11-4.500-2-8-6-8-11V5z" />
                      <path d="M8 12l3 3 5-6" />
                    </svg>
                  </div>
                </div>
                <div style={{ marginTop: '4px' }}>
                  <div style={{ fontSize: '24px', fontWeight: 800, color: '#ffffff', lineHeight: 1.1 }}>
                    57.4 % <span style={{ fontSize: '13px', fontWeight: 500, color: '#25f08a' }}>(699)</span>
                  </div>
                  <div style={{ fontSize: '11px', color: '#cbd5e1', marginTop: '3px', lineHeight: 1.3 }}>
                    Por flujo forzado o &gt;21% O₂
                  </div>
                </div>
                <div style={{ marginTop: '10px', paddingTop: '8px', borderTop: '1px solid rgba(255, 255, 255, 0.08)', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '4px' }}>
                  <span style={{ fontSize: '10px', color: '#25f08a', fontWeight: 700, background: 'rgba(37, 240, 138, 0.12)', padding: '2px 6px', borderRadius: '4px' }}>
                    Riesgo Mayor
                  </span>
                  <span style={{ fontSize: '10px', color: '#64748b' }}>Ventilación cabina</span>
                </div>
              </div>

              {/* Card 4: 42.6 % Autoextinción */}
              <div style={{
                background: 'linear-gradient(135deg, rgba(13, 24, 48, 0.9) 0%, rgba(8, 14, 28, 0.95) 100%)',
                border: '1px solid rgba(245, 158, 11, 0.35)',
                borderRadius: '14px',
                padding: '14px 16px',
                boxShadow: '0 8px 24px rgba(0, 0, 0, 0.35)',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                minHeight: '136px',
              }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <span style={{ fontSize: '11px', fontWeight: 700, color: '#94a3b8', textTransform: 'uppercase', letterSpacing: '0.4px' }}>
                    {t('Autoextinción')}
                  </span>
                  <div style={{ width: '30px', height: '30px', borderRadius: '50%', background: 'rgba(245, 158, 11, 0.15)', border: '1px solid rgba(245, 158, 11, 0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#f59e0b' }}>
                    <svg viewBox="0 0 24 24" style={{ width: '15px', height: '15px', fill: 'none', stroke: 'currentColor', strokeWidth: '2' }}>
                      <path d="M12 3c1 4 5 6 5 11a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3-1-6 1-10z" />
                    </svg>
                  </div>
                </div>
                <div style={{ marginTop: '4px' }}>
                  <div style={{ fontSize: '24px', fontWeight: 800, color: '#ffffff', lineHeight: 1.1 }}>
                    42.6 % <span style={{ fontSize: '13px', fontWeight: 500, color: '#f59e0b' }}>(520)</span>
                  </div>
                  <div style={{ fontSize: '11px', color: '#cbd5e1', marginTop: '3px', lineHeight: 1.3 }}>
                    Asfixia por CO₂ y radiación
                  </div>
                </div>
                <div style={{ marginTop: '10px', paddingTop: '8px', borderTop: '1px solid rgba(255, 255, 255, 0.08)', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '4px' }}>
                  <span style={{ fontSize: '10px', color: '#f59e0b', fontWeight: 700, background: 'rgba(245, 158, 11, 0.12)', padding: '2px 6px', borderRadius: '4px' }}>
                    Puro Espacial
                  </span>
                  <span style={{ fontSize: '10px', color: '#64748b' }}>Sin tiro boyante</span>
                </div>
              </div>
            </div>

            {/* BANNER PREGUNTAR A MARGARET SOBRE MÉTRICAS MAESTRAS */}
            <div style={{
              background: 'linear-gradient(90deg, rgba(2, 132, 199, 0.18) 0%, rgba(13, 24, 48, 0.6) 100%)',
              border: '1px solid rgba(56, 189, 248, 0.4)',
              borderRadius: '14px',
              padding: '16px 20px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              flexWrap: 'wrap',
              gap: '12px',
              marginBottom: '22px',
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
                <img src="/assets/Margaret_Saludando.gif" alt="Margaret" style={{ width: '42px', height: '42px', borderRadius: '50%', objectFit: 'cover', objectPosition: 'top center', border: '2px solid #00e5ff' }} />
                <div>
                  <div style={{ fontWeight: 700, fontSize: '15px', color: '#ffffff' }}>¿Quieres comprender el significado físico de estas métricas?</div>
                  <div style={{ fontSize: '13px', color: '#94a3b8' }}>Margaret Hamilton puede explicarte por qué se autoextinguen el 42.6% de las llamas y cómo afecta a las misiones espaciales.</div>
                </div>
              </div>
              <button
                type="button"
                onClick={() => {
                  const prompt = 'Explícame qué significan las Métricas Maestras de 1,219 ensayos orbitales, el 57.4% de llamas sostenidas y el 42.6% de autoextinción por radiación.';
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
                <span>💬</span> Consultar a Margaret sobre Métricas
              </button>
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
          <div className="dc" style={{ padding: '24px 28px', background: 'rgba(9, 17, 34, 0.9)', border: '1px solid rgba(0, 229, 255, 0.25)', borderRadius: '16px' }}>
            {/* CABECERA DESPEJADA: TÍTULO A LA IZQUIERDA, BOTÓN A LA DERECHA */}
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '16px', marginBottom: '18px' }}>
              <div>
                <h3 style={{ margin: 0, fontSize: '19px', color: '#ffffff', display: 'flex', alignItems: 'center', gap: '10px' }}>
                  <svg viewBox="0 0 24 24" style={{ width: '22px', height: '22px', color: '#00e5ff', flexShrink: 0 }}>
                    <path d="M12 3l8 4.500v9L12 21l-8-4.500v-9zM12 12l8-4.500M12 12L4 7.500M12 12v9" />
                  </svg>
                  {t('Mapa de Cobertura y Vacíos Experimentales (O₂ × Presión)')}
                </h3>
                <p style={{ margin: '5px 0 0 0', color: '#8fa0b8', fontSize: '13.5px' }}>
                  {t('Matriz de 1,219 ensayos de vuelo en microgravedad. Haz clic en cualquier celda para inspeccionar su volumen y criticidad.')}
                </p>
              </div>

              <button
                type="button"
                onClick={() => {
                  const prompt = 'Explícame qué significa el Mapa de Cobertura y Vacíos de datos, por qué hay celdas rayadas y cuál es el riesgo en la Zona de Hábitats Artemis.';
                  if (typeof window !== 'undefined') {
                    window.dispatchEvent(new CustomEvent('curie:open-and-ask', { detail: { prompt, preserveCatalog: true, isConsultation: true } }));
                  }
                }}
                style={{
                  padding: '9px 16px',
                  background: 'rgba(0, 229, 255, 0.12)',
                  border: '1px solid #00e5ff',
                  color: '#00e5ff',
                  borderRadius: '8px',
                  fontSize: '13px',
                  fontWeight: 600,
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                  boxShadow: '0 0 15px rgba(0, 229, 255, 0.15)',
                  transition: 'all 0.2s ease',
                }}
              >
                <img src="/assets/Margaret_Saludando.gif" alt="Margaret" style={{ width: '22px', height: '22px', borderRadius: '50%', objectFit: 'cover' }} />
                Consultar a Margaret sobre el Mapa
              </button>
            </div>

            {/* BARRA DE LEYENDA HORIZONTAL COMPLETA (ESPACIOSA, NO PEGADA) */}
            <div style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '24px',
              flexWrap: 'wrap',
              padding: '10px 18px',
              background: 'rgba(6, 12, 24, 0.65)',
              borderRadius: '10px',
              border: '1px solid rgba(255, 255, 255, 0.08)',
              marginBottom: '20px',
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '12.5px', color: '#cbd5e1' }}>
                <div style={{ width: '18px', height: '18px', background: '#0284c7', borderRadius: '4px' }} />
                <span><b>Ensayos de Vuelo Validados</b> (1 a 418 corridas)</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '12.5px', color: '#cbd5e1' }}>
                <div style={{ width: '18px', height: '18px', background: 'repeating-linear-gradient(45deg, #0d1526, #0d1526 3px, #a0a9b7 3px, #a0a9b7 5px)', borderRadius: '4px', border: '1px solid #475569' }} />
                <span><b>Vacío Crítico de la NASA</b> (0 vuelos · Rango Ciego)</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '12.5px', color: '#cbd5e1' }}>
                <div style={{ width: '18px', height: '18px', background: '#0284c7', borderRadius: '4px', position: 'relative', border: '1px solid #1e293b' }}>
                  <div style={{ position: 'absolute', top: '2px', right: '2px', width: '5px', height: '5px', borderRadius: '50%', background: '#00e5ff' }} />
                </div>
                <span><b>Zona Crítica Artemis</b> (Punto cian · 56 kPa · 34% O₂ · 64 vuelos)</span>
              </div>
            </div>

            {/* CONTENEDOR CENTRADO DE LA MATRIZ: TEXTO DE EJES DIRECTAMENTE ARRIBA DE LAS CELDAS */}
            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', width: '100%', margin: '0 auto', overflowX: 'auto' }}>
              <div style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '14px',
                padding: '5px 16px',
                background: 'rgba(15, 23, 42, 0.7)',
                border: '1px solid rgba(0, 229, 255, 0.2)',
                borderRadius: '20px',
                fontSize: '11.5px',
                color: '#cbd5e1',
                marginBottom: '12px',
              }}>
                <span>↕ <b>Eje Vertical:</b> Presión Ambiental (atm)</span>
                <span style={{ color: '#475569' }}>|</span>
                <span>↔ <b>Eje Horizontal:</b> Fracción de Oxígeno (% O₂)</span>
              </div>

              {/* SVG 5x5 CENTRADO (SIN CONTENEDOR FLEX QUE LO EMPUJE A LA DERECHA) */}
              <svg id="d3" viewBox="0 0 490 280" style={{ maxWidth: '620px', width: '100%', display: 'block' }}>
                <defs>
                  <pattern id="hp" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
                    <rect width="6" height="6" fill="#0d1526" />
                    <line x1="0" y1="0" x2="0" y2="6" stroke="#94a3b8" strokeWidth="1.8" />
                  </pattern>
                </defs>
                {['>2 atm', '1.2–2 atm', '0.8–1.2 atm', '0.5–0.8 atm', '<0.5 atm'].map((label, i) => (
                  <text key={i} x="82" y={i * 50 + 34} fill={i === 3 ? '#00e5ff' : '#94a3b8'} fontSize="11.5" fontWeight={i === 3 ? 700 : 500} textAnchor="end">
                    {label}
                  </text>
                ))}
                {stats.cells.map((row, i) =>
                  row.map((cell, j) => {
                    const count = cell.length;
                    const isCovered = count > 0;
                    const isArtemis = i === 3 && j === 3;
                    const isSelected = selectedGapCell?.row === i && selectedGapCell?.col === j;

                    const pLabels = ['>2 atm (>200 kPa)', '1.2–2 atm (120–200 kPa)', '0.8–1.2 atm (80–120 kPa · Estándar ISS)', '0.5–0.8 atm (50–80 kPa · Hábitat Artemis)', '<0.5 atm (<50 kPa · Vacío/EVA)'];
                    const o2Labels = ['<15% O₂ (Hipoxia)', '15–21% O₂ (Sub-ambiente)', '21–30% O₂ (Cabina ISS)', '30–40% O₂ (Artemis Enriquecido)', '>40% O₂ (Alta Inflamabilidad)'];

                    return (
                      <g
                        key={`${i}-${j}`}
                        style={{ cursor: 'pointer' }}
                        onClick={() => {
                          setSelectedGapCell({
                            row: i,
                            col: j,
                            pLabel: pLabels[i].split(' (')[0],
                            pDesc: pLabels[i],
                            o2Label: o2Labels[j].split(' (')[0],
                            o2Desc: o2Labels[j],
                            count,
                            isArtemis,
                            title: isArtemis
                              ? 'Zona de Hábitats Lunares Artemis (Base Camp & Gateway)'
                              : count === 0
                              ? 'Vacío Crítico de la NASA (0 Vuelos Orbitale)'
                              : `Condición Validada en Vuelo (${count} corridas)`,
                            desc: isArtemis
                              ? 'Atmósfera hipobárica enriquecida en oxígeno seleccionada por la NASA para reducir el tiempo de descompresión en caminatas lunares (EVA). En este régimen, los polímeros sólidos y telas arden con menor energía de ignición.'
                              : count === 0
                              ? 'La NASA no cuenta con ensayos en microgravedad bajo esta combinación. Representa un límite ciego operacional para futuras misiones espaciales.'
                              : `Esta condición cuenta con ${count} ensayos orbitales en las investigaciones de la ISS y Cygnus, proporcionando datos empíricos sobre límites de propagación y enfriamiento radiativo.`,
                          });
                        }}
                      >
                        <rect
                          x={90 + j * 76}
                          y={i * 50 + 8}
                          width={72}
                          height={46}
                          rx={6}
                          fill={isCovered ? (isArtemis ? '#0284c7' : '#0369a1') : 'url(#hp)'}
                          stroke={isSelected ? '#00e5ff' : '#1e293b'}
                          strokeWidth={isSelected ? 2.5 : 1}
                        />
                        <text
                          x={90 + j * 76 + 36}
                          y={i * 50 + 36}
                          fill={isCovered ? '#ffffff' : '#94a3b8'}
                          fontSize={isArtemis ? '14' : '13'}
                          fontWeight={isArtemis ? 800 : 700}
                          textAnchor="middle"
                        >
                          {count > 0 ? count : '—'}
                        </text>
                        {isArtemis && (
                          <circle cx={90 + j * 76 + 62} cy={i * 50 + 16} r={3} fill="#00e5ff" />
                        )}
                      </g>
                    );
                  })
                )}
                {['<15%', '15–21%', '21–30%', '30–40%', '>40%'].map((label, j) => (
                  <text key={j} x={90 + j * 76 + 36} y="270" fill={j === 3 ? '#00e5ff' : '#94a3b8'} fontSize="11.5" fontWeight={j === 3 ? 700 : 500} textAnchor="middle">
                    {label} O₂
                  </text>
                ))}
              </svg>
            </div>

            {/* DETALLE DE LA CELDA SELECCIONADA */}
            {selectedGapCell && (
              <div style={{
                marginTop: '20px',
                padding: '16px 22px',
                background: selectedGapCell.isArtemis ? 'rgba(0, 229, 255, 0.08)' : selectedGapCell.count === 0 ? 'rgba(239, 68, 68, 0.08)' : 'rgba(15, 23, 42, 0.75)',
                border: `1px solid ${selectedGapCell.isArtemis ? 'rgba(0, 229, 255, 0.4)' : selectedGapCell.count === 0 ? 'rgba(239, 68, 68, 0.3)' : 'rgba(56, 189, 248, 0.2)'}`,
                borderRadius: '12px',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                flexWrap: 'wrap',
                gap: '14px',
              }}>
                <div style={{ flex: '1 1 360px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <span style={{ fontSize: '15px', fontWeight: 800, color: selectedGapCell.isArtemis ? '#00e5ff' : selectedGapCell.count === 0 ? '#f87171' : '#38bdf8' }}>
                      {selectedGapCell.title}
                    </span>
                    <span style={{
                      fontSize: '12px',
                      fontWeight: 700,
                      padding: '2px 8px',
                      borderRadius: '12px',
                      background: selectedGapCell.count > 0 ? 'rgba(37, 240, 138, 0.15)' : 'rgba(239, 68, 68, 0.15)',
                      color: selectedGapCell.count > 0 ? '#25f08a' : '#f87171',
                    }}>
                      {selectedGapCell.count > 0 ? `${selectedGapCell.count} Ensayos Orbitales` : '0 Vuelos (Vacío)'}
                    </span>
                  </div>
                  <div style={{ fontSize: '13px', color: '#e2e8f0', marginTop: '6px', lineHeight: 1.5 }}>
                    {selectedGapCell.desc}
                  </div>
                  <div style={{ fontSize: '12px', color: '#94a3b8', marginTop: '6px' }}>
                    <b>Presión:</b> {selectedGapCell.pDesc} &nbsp; | &nbsp; <b>Oxígeno:</b> {selectedGapCell.o2Desc}
                  </div>
                </div>
                <button
                  type="button"
                  onClick={() => {
                    const prompt = `Margaret, explícame la importancia de la condición de presión ${selectedGapCell.pLabel} y concentración de oxígeno ${selectedGapCell.o2Label} en el mapa de vacíos de la NASA (${selectedGapCell.count} ensayos de vuelo).`;
                    if (typeof window !== 'undefined') {
                      window.dispatchEvent(new CustomEvent('curie:open-and-ask', { detail: { prompt, preserveCatalog: true, isConsultation: true } }));
                    }
                  }}
                  style={{
                    padding: '8px 16px',
                    background: 'linear-gradient(135deg, #0284c7 0%, #0369a1 100%)',
                    color: '#ffffff',
                    border: '1px solid #38bdf8',
                    borderRadius: '8px',
                    fontSize: '13px',
                    fontWeight: 600,
                    cursor: 'pointer',
                  }}
                >
                  💬 Preguntar a Margaret sobre esta celda
                </button>
              </div>
            )}

            {/* 3 INSIGHT CARDS CLAVE PARA EL USUARIO (CON AIRE Y BUENA SEPARACIÓN) */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '16px', marginTop: '22px' }}>
              <div style={{ padding: '16px 18px', background: 'rgba(6, 12, 24, 0.7)', borderRadius: '12px', border: '1px solid rgba(255, 255, 255, 0.08)' }}>
                <div style={{ fontSize: '14px', fontWeight: 700, color: '#38bdf8', marginBottom: '6px' }}>
                  🛰️ Sesgo de la ISS (0.8–1.2 atm × 21–30% O₂)
                </div>
                <p style={{ margin: 0, fontSize: '13px', color: '#94a3b8', lineHeight: 1.5 }}>
                  Con <b>418 ensayos</b> (el 34.3% del total), casi toda la historia de la combustión espacial de la NASA se ha probado en la atmósfera estándar de la Estación Espacial Internacional (1 atm, 21% O₂).
                </p>
              </div>

              <div style={{ padding: '16px 18px', background: 'rgba(6, 12, 24, 0.7)', borderRadius: '12px', border: '1px solid rgba(0, 229, 255, 0.25)' }}>
                <div style={{ fontSize: '14px', fontWeight: 700, color: '#00e5ff', marginBottom: '6px' }}>
                  🌕 Zona Hábitat Artemis (0.5–0.8 atm × 30–40% O₂)
                </div>
                <p style={{ margin: 0, fontSize: '13px', color: '#94a3b8', lineHeight: 1.5 }}>
                  Cuenta con <b>64 ensayos orbitales</b>. El hábitat lunar Artemis operará a 56 kPa (~0.55 atm) con 34% de O₂. A menor presión y mayor oxígeno, los plásticos se inflaman con menor energía de ignición.
                </p>
              </div>

              <div style={{ padding: '16px 18px', background: 'rgba(6, 12, 24, 0.7)', borderRadius: '12px', border: '1px solid rgba(255, 255, 255, 0.08)' }}>
                <div style={{ fontSize: '14px', fontWeight: 700, color: '#f59e0b', marginBottom: '6px' }}>
                  ⚠️ El Vacío de Hipoxia (&lt;15% O₂ en cualquier presión)
                </div>
                <p style={{ margin: 0, fontSize: '13px', color: '#94a3b8', lineHeight: 1.5 }}>
                  Registra <b>0 ensayos orbitales</b>. En ausencia de corrientes de aire, el oxígeno molecular no alcanza a difundir hacia la llama, impidiendo la ignición sostenida por debajo del 15% O₂.
                </p>
              </div>
            </div>
          </div>
        )}

        {/* ==============================================================
            TAB 3: CORRELACIONES FÍSICAS DE COMBUSTIÓN ORBITAL
           ============================================================== */}
        {activeTab === 3 && (
          <div className="dc" style={{ padding: '24px', background: 'rgba(9, 17, 34, 0.9)', border: '1px solid rgba(0, 229, 255, 0.25)', borderRadius: '14px' }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '12px', marginBottom: '14px' }}>
              <div>
                <h3 style={{ margin: 0, fontSize: '18px', color: '#ffffff' }}>
                  ⚖️ Matriz de Correlaciones Físicas de Combustión Orbital
                </h3>
                <p style={{ margin: '6px 0 0 0', color: '#8fa0b8', fontSize: '13.5px' }}>
                  Coeficientes de correlación de Pearson (|r|) calculados sobre los 1,219 ensayos de vuelo espacial de la NASA.
                </p>
              </div>
              <button
                type="button"
                onClick={() => {
                  const prompt = 'Explícame la Matriz de Correlaciones Físicas y por qué la gravedad muestra un guión sin correlación en órbita.';
                  if (typeof window !== 'undefined') {
                    window.dispatchEvent(new CustomEvent('curie:open-and-ask', { detail: { prompt, preserveCatalog: true, isConsultation: true } }));
                  }
                }}
                style={{
                  padding: '8px 14px',
                  background: 'rgba(0, 229, 255, 0.12)',
                  border: '1px solid #00e5ff',
                  color: '#00e5ff',
                  borderRadius: '8px',
                  fontSize: '13px',
                  fontWeight: 600,
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                }}
              >
                <img src="/assets/Margaret_Saludando.gif" alt="Margaret" style={{ width: '20px', height: '20px', borderRadius: '50%', objectFit: 'cover' }} />
                Consultar a Margaret sobre Correlaciones
              </button>
            </div>

            {/* LEYENDA DE LA MATRIZ */}
            <div style={{ display: 'flex', gap: '16px', flexWrap: 'wrap', marginBottom: '16px', padding: '10px 14px', background: 'rgba(15, 23, 42, 0.6)', borderRadius: '8px', border: '1px solid rgba(255, 255, 255, 0.08)', fontSize: '12px' }}>
              <span style={{ color: '#ffffff', display: 'flex', alignItems: 'center', gap: '6px' }}>
                <span style={{ width: '14px', height: '14px', background: '#ff9a3a', borderRadius: '3px', display: 'inline-block' }} />
                <b>Correlación Fuerte</b> (r &ge; 0.50)
              </span>
              <span style={{ color: '#cbd5e1', display: 'flex', alignItems: 'center', gap: '6px' }}>
                <span style={{ width: '14px', height: '14px', background: 'rgb(110, 60, 130)', borderRadius: '3px', display: 'inline-block' }} />
                <b>Correlación Moderada / Leve</b> (0.15 &le; r &lt; 0.50)
              </span>
              <span style={{ color: '#94a3b8', display: 'flex', alignItems: 'center', gap: '6px' }}>
                <span style={{ width: '14px', height: '14px', background: 'rgba(15, 23, 42, 0.8)', border: '1px solid #475569', borderRadius: '3px', display: 'inline-block' }} />
                <b>Invariante Orbital (—)</b> (Gravedad g &asymp; 0 constante)
              </span>
            </div>

            {/* TABLA DE CORRELACIONES CON ENCABEZADOS COMPLETOS */}
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'center', fontSize: '13px' }}>
                <thead>
                  <tr style={{ background: 'rgba(15, 23, 42, 0.8)' }}>
                    <th style={{ textAlign: 'left', padding: '12px 14px', color: '#cbd5e1', fontWeight: 700 }}>Variable Física</th>
                    {colLabels.map((l, i) => (
                      <th key={i} style={{ padding: '12px 14px', color: '#38bdf8', fontWeight: 700 }}>{l}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {matrix.map((row, i) => (
                    <tr key={i} style={{ borderTop: '1px solid rgba(255, 255, 255, 0.08)' }}>
                      <td style={{ textAlign: 'left', padding: '12px 14px', fontWeight: 600, color: '#e2e8f0' }}>{rowLabels[i]}</td>
                      {row.map((val, j) => (
                        <td key={j} style={{ padding: '12px 14px', background: getHeatmapColor(val), color: '#ffffff', fontWeight: 800, fontSize: '13.5px' }}>
                          {val != null ? val.toFixed(2) : '—'}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* CALLOUT: POR QUÉ GRAVEDAD TIENE GUION */}
            <div style={{
              marginTop: '18px',
              padding: '14px 18px',
              background: 'rgba(56, 189, 248, 0.08)',
              borderLeft: '4px solid #38bdf8',
              borderRadius: '0 10px 10px 0',
              fontSize: '13px',
              color: '#cbd5e1',
              lineHeight: 1.5,
            }}>
              <b style={{ color: '#38bdf8' }}>💡 ¿Por qué la Gravedad muestra un guión ("—")?</b>
              <br />
              Todos los 1,219 ensayos de vuelo espacial fueron ejecutados bajo <b>microgravedad orbital constante (g &asymp; 0)</b>. Al no existir variación en la gravedad durante las misiones espaciales (&sigma;<sub>g</sub> = 0), la correlación de Pearson resulta matemáticamente indefinida (0/0). Físicamente, esto significa que la gravedad es una condición invariante controlada en este conjunto de datos.
            </div>

            {/* 4 CARDS DE SIGNIFICADO FÍSICO */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: '14px', marginTop: '18px' }}>
              <div style={{ padding: '14px', background: 'rgba(6, 12, 24, 0.7)', borderRadius: '10px', border: '1px solid rgba(255, 255, 255, 0.08)' }}>
                <b style={{ color: '#ff9a3a', fontSize: '13.5px' }}>💨 Oxígeno vs Año (r = +0.60)</b>
                <p style={{ margin: '6px 0 0 0', fontSize: '12.5px', color: '#94a3b8', lineHeight: 1.5 }}>
                  Con la preparación del programa Artemis en la última década, la NASA aumentó deliberadamente los ensayos en atmósferas enriquecidas de hasta 40% O₂.
                </p>
              </div>

              <div style={{ padding: '14px', background: 'rgba(6, 12, 24, 0.7)', borderRadius: '10px', border: '1px solid rgba(255, 255, 255, 0.08)' }}>
                <b style={{ color: '#38bdf8', fontSize: '13.5px' }}>🌬️ Flujo Forzado vs Año (r = +0.37)</b>
                <p style={{ margin: '6px 0 0 0', fontSize: '12.5px', color: '#94a3b8', lineHeight: 1.5 }}>
                  Investigaciones modernas como BASS-II y SAFFIRE introdujeron túneles de viento forzado para estudiar la ventilación de cabinas espaciales.
                </p>
              </div>

              <div style={{ padding: '14px', background: 'rgba(6, 12, 24, 0.7)', borderRadius: '10px', border: '1px solid rgba(255, 255, 255, 0.08)' }}>
                <b style={{ color: '#25f08a', fontSize: '13.5px' }}>🌡️ Oxígeno vs Presión (r = +0.30)</b>
                <p style={{ margin: '6px 0 0 0', fontSize: '12.5px', color: '#94a3b8', lineHeight: 1.5 }}>
                  Refleja los protocolos de prueba en quemadores porosos (ACME BRE) diseñados para compensar menor presión hipobárica con mayor concentración de oxígeno.
                </p>
              </div>

              <div style={{ padding: '14px', background: 'rgba(6, 12, 24, 0.7)', borderRadius: '10px', border: '1px solid rgba(255, 255, 255, 0.08)' }}>
                <b style={{ color: '#a78bfa', fontSize: '13.5px' }}>⚖️ Gravedad Invariante (g = 0)</b>
                <p style={{ margin: '6px 0 0 0', fontSize: '12.5px', color: '#94a3b8', lineHeight: 1.5 }}>
                  Al anularse el número de Grashof (Gr = 0), no existe empuje de flotación térmica; todo el calor y masa se transportan puramente por difusión molecular o ventilación mecánica.
                </p>
              </div>
            </div>
          </div>
        )}
      </div>
    </main>
  );
}
