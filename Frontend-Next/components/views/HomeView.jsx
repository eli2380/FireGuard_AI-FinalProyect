'use client';

import React, { useState } from 'react';
import { useNavigation } from '@/context/NavigationContext';
import { useI18n } from '@/context/I18nContext';
import InvestigationsView from '@/components/views/InvestigationsView';

// Drawers
import ExperimentsDrawer from '@/components/drawers/ExperimentsDrawer';
import SimulatorDrawer from '@/components/drawers/SimulatorDrawer';
import ComparatorDrawer from '@/components/drawers/ComparatorDrawer';
import ChartsDrawer from '@/components/drawers/ChartsDrawer';
import ReportDrawer from '@/components/drawers/ReportDrawer';

export default function HomeView() {
  const {
    go,
    activeDrawer,
    openDrawer,
    closeDrawer,
  } = useNavigation();
  const { t, lang, toggleMenu } = useI18n();
  const [comparisonIds, setComparisonIds] = useState(['flex', 'saffire1', 'saffire6']);

  const handleMobileLangClick = (e) => {
    e.stopPropagation();
    toggleMenu(e.currentTarget);
  };

  const handleCompareFromDrawer = (ids) => {
    setComparisonIds(ids);
    openDrawer('comparator');
  };

  return (
    <main
      className="view on z"
      id="home"
      style={{
        paddingLeft: '36px',
        paddingRight: '36px',
        paddingTop: '16px',
        paddingBottom: '36px',
        minWidth: 0,
        width: '100%',
        boxSizing: 'border-box',
      }}
    >
      {/* Mobile language switcher */}
      <button
        type="button"
        className="lang-m lg-trg"
        aria-label="Idioma / Language"
        aria-haspopup="menu"
        aria-expanded="false"
        onClick={handleMobileLangClick}
      >
        <span>{lang.toUpperCase()}</span>
        <svg viewBox="0 0 30 30" aria-hidden="true">
          <path
            d="M9 12.5 L15 18.5 L21 12.5"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
      </button>

      {/* Pantalla de inicio: 24 Investigaciones de Combustión Rankeadas */}
      <InvestigationsView />

      {/* Drawers accesible en cualquier momento vía Marie Curie o acciones del usuario */}
      <ExperimentsDrawer
        isOpen={activeDrawer === 'experiments'}
        onClose={closeDrawer}
        onCompareExperiments={handleCompareFromDrawer}
      />

      <SimulatorDrawer
        isOpen={activeDrawer === 'simulator'}
        onClose={closeDrawer}
      />

      <ComparatorDrawer
        isOpen={activeDrawer === 'comparator'}
        onClose={closeDrawer}
        initialExpIds={comparisonIds}
      />

      <ChartsDrawer
        isOpen={activeDrawer === 'charts'}
        onClose={closeDrawer}
      />

      <ReportDrawer
        isOpen={activeDrawer === 'report'}
        onClose={closeDrawer}
      />
    </main>
  );
}
