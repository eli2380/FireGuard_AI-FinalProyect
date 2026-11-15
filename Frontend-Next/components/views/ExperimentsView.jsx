'use client';

import React, { useState, useMemo } from 'react';
import { useNavigation } from '@/context/NavigationContext';
import { useI18n } from '@/context/I18nContext';
import { catalogExperiments } from '@/lib/api';

const CARD_IMAGES = [
  '/assets/experiments-card-1.jpg',
  '/assets/experiments-card-2.jpg',
  '/assets/experiments-card-3.jpg',
  '/assets/experiments-card-4.jpg',
  '/assets/experiments-card-5.jpg',
  '/assets/experiments-card-6.jpg',
];

export default function ExperimentsView({ embedded = false } = {}) {
  const { go, setSelectedExperimentIndex, selectedExperimentIndex } = useNavigation();
  const { t } = useI18n();

  // 0: Biblioteca (lista de experimentos), 1: Ficha del experimento (panel de detalle)
  const [activeTab, setActiveTab] = useState(0);

  const [query, setQuery] = useState('');
  const [sortOrder, setSortOrder] = useState('d'); // 'd' (descending/recent) or 'a' (ascending)
  const [showFilters, setShowFilters] = useState(true);
  const [isListView, setIsListView] = useState(false);

  // Selected filters
  const [filters, setFilters] = useState({
    fuel: '',
    gravity: '',
    type: '',
    institution: '',
    year: '',
  });

  // Panel tab: 0 = Detalles, 1 = Resultados, 2 = Publicaciones
  const [panelTab, setPanelTab] = useState(0);

  // Unique options for dropdowns
  const options = useMemo(() => {
    const fuels = [...new Set(catalogExperiments.map((e) => e.fuel_type).filter(Boolean))].sort();
    const gravities = [...new Set(catalogExperiments.map((e) => e.gravity).filter(Boolean))].sort();
    const types = [...new Set(catalogExperiments.map((e) => e.facility).filter(Boolean))].sort();
    const institutions = [...new Set(catalogExperiments.map((e) => e.institution).filter(Boolean))].sort();
    const years = [...new Set(catalogExperiments.map((e) => e.year).filter(Boolean))].sort((a, b) => b - a);
    return { fuels, gravities, types, institutions, years };
  }, []);

  // Filtered and sorted experiments
  const filteredList = useMemo(() => {
    const q = query.toLowerCase().trim();
    return catalogExperiments
      .map((e, index) => ({ e, index }))
      .filter(({ e }) => {
        if (q && !(e.name + ' ' + (e.title || '') + ' ' + (e.objective || '')).toLowerCase().includes(q)) {
          return false;
        }
        if (filters.fuel && e.fuel_type !== filters.fuel) return false;
        if (filters.gravity && e.gravity !== filters.gravity) return false;
        if (filters.type && e.facility !== filters.type) return false;
        if (filters.institution && e.institution !== filters.institution) return false;
        if (filters.year && String(e.year) !== String(filters.year)) return false;
        return true;
      })
      .sort((a, b) => {
        const yA = a.e.year || 0;
        const yB = b.e.year || 0;
        return sortOrder === 'a' ? yA - yB : yB - yA;
      });
  }, [query, sortOrder, filters]);

  const activeExp = catalogExperiments[selectedExperimentIndex] || catalogExperiments[0];

  const handleResetFilters = () => {
    setQuery('');
    setFilters({ fuel: '', gravity: '', type: '', institution: '', year: '' });
  };

  const handleCardClick = (index) => {
    setSelectedExperimentIndex(index);
    setActiveTab(1); // Switch to Ficha del experimento tab
    window.scrollTo({ top: 120, behavior: 'smooth' });
  };

  const isAllActive =
    !query &&
    !filters.fuel &&
    !filters.gravity &&
    !filters.type &&
    !filters.institution &&
    !filters.year;

  const Container = embedded ? 'section' : 'main';

  return (
    <Container
      className={embedded ? 'home-experiments-container on z' : 'view on z'}
      id={embedded ? 'home-experiments' : 'lib'}
      style={{ paddingTop: 0, paddingLeft: 0, paddingRight: 0 }}
    >
      <div className="xw">
        <div className="xb">
          <div className="xh">
            <svg viewBox="0 0 24 28">
              <path d="M9 2h6M10 2v7l-6 12a2 2 0 0 0 2 3h12a2 2 0 0 0 2-3l-6-12V2" />
            </svg>
            <div>
              <h2>{t('Experimentos')}</h2>
              <p>{t('Explora los experimentos que hacen avanzar la ciencia de la combustión.')}</p>
            </div>
            <span className="tag t-u">{t('DATOS OFICIALES · NASA PSI')}</span>
          </div>
        </div>

        {/* Module tabs: Biblioteca / Ficha del experimento */}
        <div className="mt" role="tablist">
          <button
            type="button"
            role="tab"
            aria-selected={activeTab === 0}
            className={activeTab === 0 ? 'on' : ''}
            onClick={() => setActiveTab(0)}
          >
            {t('Biblioteca')}
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={activeTab === 1}
            className={activeTab === 1 ? 'on' : ''}
            onClick={() => setActiveTab(1)}
          >
            {t('Ficha del experimento')}
          </button>
        </div>

        {/* TAB 0: BIBLIOTECA (Search, filters, cards grid) */}
        {activeTab === 0 && (
          <>
            {/* Search and control bar */}
            <div className="xs">
              <div className="xq">
                <svg viewBox="0 0 24 24">
                  <circle cx="11" cy="11" r="7" />
                  <path d="M20 20l-4-4" />
                </svg>
                <input
                  id="xq"
                  placeholder={t('Buscar experimentos…')}
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                />
              </div>

              <button
                type="button"
                className="xfb"
                id="xfb"
                onClick={() => setShowFilters(!showFilters)}
              >
                {t('⛉ Filtros')}
              </button>

              <select
                id="xso"
                value={sortOrder}
                onChange={(e) => setSortOrder(e.target.value)}
              >
                <option value="d">{t('Más recientes')}</option>
                <option value="a">{t('Más antiguos')}</option>
              </select>
            </div>

            {/* Filter dropdowns */}
            <div className="xr" id="xr" style={{ display: showFilters ? 'flex' : 'none' }}>
              <button
                type="button"
                className={`xa ${isAllActive ? 'on' : ''}`}
                id="xall"
                onClick={handleResetFilters}
              >
                {t('Todos')} <i id="xn">{filteredList.length}</i>
              </button>

              <select
                id="x1"
                value={filters.fuel}
                onChange={(e) => setFilters({ ...filters, fuel: e.target.value })}
              >
                <option value="">{t('Combustible')}</option>
                {options.fuels.map((f) => (
                  <option key={f} value={f}>
                    {f}
                  </option>
                ))}
              </select>

              <select
                id="x2"
                value={filters.gravity}
                onChange={(e) => setFilters({ ...filters, gravity: e.target.value })}
              >
                <option value="">{t('Gravedad')}</option>
                {options.gravities.map((g) => (
                  <option key={g} value={g}>
                    {g}
                  </option>
                ))}
              </select>

              <select
                id="x3"
                value={filters.type}
                onChange={(e) => setFilters({ ...filters, type: e.target.value })}
              >
                <option value="">{t('Instalación')}</option>
                {options.types.map((tp) => (
                  <option key={tp} value={tp}>
                    {tp}
                  </option>
                ))}
              </select>

              <select
                id="x4"
                value={filters.institution}
                onChange={(e) => setFilters({ ...filters, institution: e.target.value })}
              >
                <option value="">{t('Autor')}</option>
                {options.institutions.map((a) => (
                  <option key={a} value={a}>
                    {a}
                  </option>
                ))}
              </select>

              <select
                id="x5"
                value={filters.year}
                onChange={(e) => setFilters({ ...filters, year: e.target.value })}
              >
                <option value="">{t('Año')}</option>
                {options.years.map((y) => (
                  <option key={y} value={y}>
                    {y}
                  </option>
                ))}
              </select>

              <span className="xv">
                <button
                  type="button"
                  id="xvg"
                  className={!isListView ? 'on' : ''}
                  onClick={() => setIsListView(false)}
                >
                  ▦
                </button>
                <button
                  type="button"
                  id="xvl"
                  className={isListView ? 'on' : ''}
                  onClick={() => setIsListView(true)}
                >
                  ☰
                </button>
              </span>
            </div>

            {/* Cards Grid */}
            <div className={`xg ${isListView ? 'list' : ''}`} id="xg">
              {filteredList.length === 0 ? (
                <p className="mut" style={{ padding: '20px' }}>
                  {t('Sin resultados con estos filtros.')}
                </p>
              ) : (
                filteredList.map(({ e, index }) => {
                  const img = CARD_IMAGES[index % CARD_IMAGES.length];
                  const isSelected = index === selectedExperimentIndex;
                  return (
                    <div
                      key={e.id}
                      className={`xc ${isSelected ? 'on' : ''}`}
                      data-i={index}
                      onClick={() => handleCardClick(index)}
                      style={{ cursor: 'pointer' }}
                    >
                      <div className="xi">
                        <img src={img} alt={e.name} />
                        <span className="nb">NASA</span>
                      </div>
                      <div className="xt">
                        <b>{e.name} · {e.title}</b>
                        <p>{e.objective || e.facility}</p>
                        <div className="xf">
                          <span>📅 {e.year || 'n/d'}</span>
                          <i />
                          <span>{e.gravity}</span>
                          <button
                            type="button"
                            title={t('Ver detalles →')}
                            onClick={(ev) => {
                              ev.stopPropagation();
                              setSelectedExperimentIndex(index);
                              go('det');
                            }}
                          >
                            →
                          </button>
                        </div>
                      </div>
                    </div>
                  );
                })
              )}
            </div>

            <div className="xpg" id="xpg">
              <button type="button">←</button>
              <button type="button" className="on">
                1
              </button>
              <button type="button">→</button>
            </div>
          </>
        )}

        {/* TAB 1: FICHA DEL EXPERIMENTO */}
        {activeTab === 1 && (
          <aside className="xp" id="xpn" style={{ position: 'static', maxWidth: '780px', margin: '0 auto' }}>
            <div className="xi" style={{ height: '220px' }}>
              <img
                src={CARD_IMAGES[selectedExperimentIndex % CARD_IMAGES.length]}
                alt=""
                style={{ width: '100%', height: '100%', objectFit: 'cover' }}
              />
              <span className="nb">NASA</span>
            </div>
            <h3 style={{ fontSize: '26px', marginTop: '16px' }}>{activeExp.name} · {activeExp.title}</h3>
            <p style={{ fontSize: '15px', lineHeight: 1.6 }}>{activeExp.objective || 'Experimento diseñado para estudiar la combustión en microgravedad.'}</p>

            <div className="xk">
              <button
                type="button"
                className={panelTab === 0 ? 'on' : ''}
                onClick={() => setPanelTab(0)}
              >
                {t('ⓘ Detalles')}
              </button>
              <button
                type="button"
                className={panelTab === 1 ? 'on' : ''}
                onClick={() => setPanelTab(1)}
              >
                {t('Resultados')}
              </button>
              <button
                type="button"
                className={panelTab === 2 ? 'on' : ''}
                onClick={() => setPanelTab(2)}
              >
                {t('Publicaciones')}
              </button>
            </div>

            {panelTab === 0 && (
              <div className="xd" style={{ fontSize: '14.5px' }}>
                <svg viewBox="0 0 24 24">
                  <circle cx="12" cy="8" r="4" />
                  <path d="M4 21c1-5 15-5 16 0" />
                </svg>
                <span>{t('Autor')}</span>
                <b>{activeExp.institution || 'NASA'}</b>

                <svg viewBox="0 0 24 24">
                  <rect x="3" y="5" width="18" height="16" rx="2" />
                  <path d="M3 10h18M8 3v4M16 3v4" />
                </svg>
                <span>{t('Año')}</span>
                <b>{activeExp.year || 'n/d'}</b>

                <svg viewBox="0 0 24 24">
                  <circle cx="12" cy="12" r="9" />
                  <path d="M12 7v5l3 2" />
                </svg>
                <span>{t('Condiciones')}</span>
                <b>{activeExp.gravity}</b>

                <svg viewBox="0 0 24 24">
                  <path d="M12 3c1 4 5 6 5 11a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3-1-6 1-10z" />
                </svg>
                <span>{t('Combustible')}</span>
                <b>{activeExp.fuel}</b>

                <svg viewBox="0 0 24 24">
                  <path d="M9 18V6l10-2v12M9 18a3 3 0 1 1-3-3M19 16a3 3 0 1 1-3-3" />
                </svg>
                <span>{t('Tipo')}</span>
                <b>{activeExp.fuel_type}</b>
              </div>
            )}

            {panelTab === 1 && (
              <p style={{ padding: '20px 4px', color: '#4a4b63', fontSize: '15px', lineHeight: 1.7 }}>
                {activeExp.result || t('Sin resultado verificado todavía.')}
              </p>
            )}

            {panelTab === 2 && (
              <p style={{ padding: '20px 4px', fontSize: '15px', lineHeight: 1.7, color: '#4a4b63' }}>
                {t('Datos y publicaciones originales:')}{' '}
                <a
                  href={activeExp.data_url || 'https://psi.nasa.gov'}
                  target="_blank"
                  rel="noopener noreferrer"
                  style={{ color: '#6fa8ff', fontWeight: 600 }}
                >
                  Datos NASA PSI
                </a>{' '}
                ·{' '}
                <a
                  href={activeExp.source?.url || '#'}
                  target="_blank"
                  rel="noopener noreferrer"
                  style={{ color: '#6fa8ff', fontWeight: 600 }}
                >
                  {t('Publicación')}
                </a>
              </p>
            )}

            <div style={{ display: 'flex', gap: '12px', marginTop: '20px', flexWrap: 'wrap' }}>
              <button
                type="button"
                className="xo"
                id="xrep"
                style={{ flex: 1, minWidth: '220px' }}
                onClick={() => go('det')}
              >
                {t('▤ Ver informe completo ↗')}
              </button>

              <button
                type="button"
                className="btn"
                style={{ borderRadius: '24px', padding: '12px 24px', height: '46px', boxSizing: 'border-box' }}
                onClick={() => setActiveTab(0)}
              >
                ← {t('Volver al catálogo')}
              </button>
            </div>
          </aside>
        )}
      </div>
    </Container>
  );
}
