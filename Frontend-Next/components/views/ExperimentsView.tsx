'use client';

import React, { useState, useMemo } from 'react';
import { ViewId } from '@/types/navigation';
import { ExperimentFilters, SortOrder, ViewMode, DetailTab } from '@/types/experiments';
import {
  NASA_EXPERIMENTS,
  CARD_IMAGES,
  filterExperiments,
} from '@/utils/experimentsData';

interface ExperimentsViewProps {
  onNavigate: (view: ViewId) => void;
  onSelectExperiment: (index: number) => void;
  selectedIndex: number;
}

export const ExperimentsView: React.FC<ExperimentsViewProps> = ({
  onNavigate,
  onSelectExperiment,
  selectedIndex,
}) => {
  const [query, setQuery] = useState<string>('');
  const [sortOrder, setSortOrder] = useState<SortOrder>('d');
  const [viewMode, setViewMode] = useState<ViewMode>('grid');
  const [filtersVisible, setFiltersVisible] = useState<boolean>(true);
  const [detailTab, setDetailTab] = useState<DetailTab>(0);

  const [filters, setFilters] = useState<ExperimentFilters>({
    f: '',
    g: '',
    t: '',
    a: '',
    y: '',
  });

  const fuels = useMemo(() => Array.from(new Set(NASA_EXPERIMENTS.map((e) => e.f))).sort(), []);
  const gravities = useMemo(() => Array.from(new Set(NASA_EXPERIMENTS.map((e) => e.g))).sort(), []);
  const types = useMemo(() => Array.from(new Set(NASA_EXPERIMENTS.map((e) => e.t))).sort(), []);
  const authors = useMemo(() => Array.from(new Set(NASA_EXPERIMENTS.map((e) => e.a))).sort(), []);
  const years = useMemo(
    () => Array.from(new Set(NASA_EXPERIMENTS.map((e) => e.y.toString()))).sort(),
    []
  );

  const filteredItems = useMemo(
    () => filterExperiments(NASA_EXPERIMENTS, query, filters, sortOrder),
    [query, filters, sortOrder]
  );

  const currentExperiment = NASA_EXPERIMENTS[selectedIndex] || NASA_EXPERIMENTS[0];

  const handleResetFilters = () => {
    setQuery('');
    setFilters({ f: '', g: '', t: '', a: '', y: '' });
  };

  const isAllSelected =
    !query &&
    !filters.f &&
    !filters.g &&
    !filters.t &&
    !filters.a &&
    !filters.y;

  const detailIcons = [
    <svg key="0" viewBox="0 0 24 24"><circle cx="12" cy="8" r="4"/><path d="M4 21c1-5 15-5 16 0"/></svg>,
    <svg key="1" viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/></svg>,
    <svg key="2" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>,
    <svg key="3" viewBox="0 0 24 24"><path d="M12 3c1 4 5 6 5 11a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3-1-6 1-10z"/></svg>,
    <svg key="4" viewBox="0 0 24 24"><path d="M9 18V6l10-2v12M9 18a3 3 0 1 1-3-3M19 16a3 3 0 1 1-3-3"/></svg>,
  ];

  return (
    <main className="view on z" id="lib">
      <div className="xw">
        <div className="xb">
          <div className="xh">
            <svg viewBox="0 0 24 28">
              <path d="M9 2h6M10 2v7l-6 12a2 2 0 0 0 2 3h12a2 2 0 0 0 2-3l-6-12V2" />
            </svg>
            <div>
              <h2>Experimentos</h2>
              <p>Explora los experimentos que hacen avanzar la ciencia de la combustión.</p>
            </div>
            <span className="tag t-u">DATOS DE MUESTRA</span>
          </div>
        </div>

        <div className="xs">
          <div className="xq">
            <svg viewBox="0 0 24 24">
              <circle cx="11" cy="11" r="7" />
              <path d="M20 20l-4-4" />
            </svg>
            <input
              id="xq"
              placeholder="Buscar experimentos…"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
            />
          </div>
          <button
            type="button"
            className="xfb"
            id="xfb"
            onClick={() => setFiltersVisible((prev) => !prev)}
          >
            ⛉ Filtros
          </button>
          <select
            id="xso"
            value={sortOrder}
            onChange={(e) => setSortOrder(e.target.value as SortOrder)}
          >
            <option value="d">Más recientes</option>
            <option value="a">Más antiguos</option>
          </select>
        </div>

        <div className="xr" id="xr" style={{ display: filtersVisible ? 'flex' : 'none' }}>
          <button
            type="button"
            className={`xa ${isAllSelected ? 'on' : ''}`}
            id="xall"
            onClick={handleResetFilters}
          >
            Todos <i id="xn">{filteredItems.length}</i>
          </button>

          <select
            id="x1"
            value={filters.f}
            onChange={(e) => setFilters((prev) => ({ ...prev, f: e.target.value }))}
          >
            <option value="">Combustible</option>
            {fuels.map((f) => (
              <option key={f} value={f}>
                {f}
              </option>
            ))}
          </select>

          <select
            id="x2"
            value={filters.g}
            onChange={(e) => setFilters((prev) => ({ ...prev, g: e.target.value }))}
          >
            <option value="">Gravedad</option>
            {gravities.map((g) => (
              <option key={g} value={g}>
                {g}
              </option>
            ))}
          </select>

          <select
            id="x3"
            value={filters.t}
            onChange={(e) => setFilters((prev) => ({ ...prev, t: e.target.value }))}
          >
            <option value="">Tipo de experimento</option>
            {types.map((t) => (
              <option key={t} value={t}>
                {t}
              </option>
            ))}
          </select>

          <select
            id="x4"
            value={filters.a}
            onChange={(e) => setFilters((prev) => ({ ...prev, a: e.target.value }))}
          >
            <option value="">Autor</option>
            {authors.map((a) => (
              <option key={a} value={a}>
                {a}
              </option>
            ))}
          </select>

          <select
            id="x5"
            value={filters.y}
            onChange={(e) => setFilters((prev) => ({ ...prev, y: e.target.value }))}
          >
            <option value="">Año</option>
            {years.map((y) => (
              <option key={y} value={y}>
                {y}
              </option>
            ))}
          </select>

          <span className="xv">
            <button
              type="button"
              id="xvg"
              className={viewMode === 'grid' ? 'on' : ''}
              onClick={() => setViewMode('grid')}
            >
              ▦
            </button>
            <button
              type="button"
              id="xvl"
              className={viewMode === 'list' ? 'on' : ''}
              onClick={() => setViewMode('list')}
            >
              ☰
            </button>
          </span>
        </div>

        <div className="xm">
          <div>
            <div className={`xg ${viewMode === 'list' ? 'list' : ''}`} id="xg">
              {filteredItems.length > 0 ? (
                filteredItems.map(({ item, index }) => (
                  <div
                    key={item.n}
                    className={`xc ${index === selectedIndex ? 'on' : ''}`}
                    data-i={index}
                    onClick={() => {
                      onSelectExperiment(index);
                      setDetailTab(0);
                    }}
                  >
                    <div className="xi">
                      <img src={CARD_IMAGES[index] || CARD_IMAGES[0]} alt={item.n} />
                      <span className="nb">NASA</span>
                    </div>
                    <div className="xt">
                      <b>{item.n}</b>
                      <p>{item.d}</p>
                      <div className="xf">
                        <span>
                          <svg
                            viewBox="0 0 24 24"
                            width="14"
                            height="14"
                            fill="none"
                            stroke="currentColor"
                            strokeWidth="1.7"
                          >
                            <rect x="3" y="5" width="18" height="16" rx="2" />
                            <path d="M3 10h18M8 3v4M16 3v4" />
                          </svg>{' '}
                          {item.y}
                        </span>
                        <i></i>
                        <span>{item.g}</span>
                        <button
                          type="button"
                          data-o={index}
                          onClick={(e) => {
                            e.stopPropagation();
                            onSelectExperiment(index);
                            onNavigate('det');
                          }}
                        >
                          →
                        </button>
                      </div>
                    </div>
                  </div>
                ))
              ) : (
                <p className="mut" style={{ padding: '20px' }}>
                  Sin resultados para estos filtros.
                </p>
              )}
            </div>

            <div className="xpg" id="xpg">
              <button type="button">←</button>
              <button type="button" className="on">
                1
              </button>
              <button type="button">→</button>
            </div>
          </div>

          <aside className="xp" id="xpn">
            <div className="xi">
              <img
                src={CARD_IMAGES[selectedIndex] || CARD_IMAGES[0]}
                alt={currentExperiment.n}
              />
              <span className="nb">NASA</span>
            </div>
            <h3>{currentExperiment.n}</h3>
            <p>{currentExperiment.l}</p>

            <div className="xk">
              <button
                type="button"
                className={detailTab === 0 ? 'on' : ''}
                onClick={() => setDetailTab(0)}
              >
                ⓘ Detalles
              </button>
              <button
                type="button"
                className={detailTab === 1 ? 'on' : ''}
                onClick={() => setDetailTab(1)}
              >
                Resultados
              </button>
              <button
                type="button"
                className={detailTab === 2 ? 'on' : ''}
                onClick={() => setDetailTab(2)}
              >
                Publicaciones
              </button>
            </div>

            {detailTab === 0 && (
              <div className="xd">
                {[
                  ['Autor', currentExperiment.a],
                  ['Año', currentExperiment.y],
                  ['Condiciones', currentExperiment.g],
                  ['Combustible', currentExperiment.f],
                  ['Tipo', currentExperiment.t],
                ].map(([label, val], idx) => (
                  <React.Fragment key={label}>
                    {detailIcons[idx]}
                    <span>{label}</span>
                    <b>{val}</b>
                  </React.Fragment>
                ))}
              </div>
            )}

            {detailTab === 1 && (
              <p
                style={{
                  padding: '16px 4px',
                  color: '#cfd8e6',
                  fontSize: '14px',
                  lineHeight: 1.6,
                }}
              >
                {currentExperiment.r}
              </p>
            )}

            {detailTab === 2 && (
              <p
                style={{
                  padding: '16px 4px',
                  fontSize: '14px',
                  lineHeight: 1.6,
                  color: '#cfd8e6',
                }}
              >
                Datos y publicaciones originales:{' '}
                <a
                  href="https://psi.nasa.gov"
                  target="_blank"
                  rel="noreferrer"
                  style={{ color: '#6fa8ff' }}
                >
                  NASA Physical Sciences Informatics
                </a>
              </p>
            )}

            <button
              type="button"
              className="xo"
              id="xrep"
              onClick={() => {
                onSelectExperiment(selectedIndex);
                onNavigate('det');
              }}
            >
              ▤ Ver informe completo ↗
            </button>
          </aside>
        </div>
      </div>
    </main>
  );
};
