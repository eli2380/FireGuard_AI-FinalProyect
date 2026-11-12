'use client';

import React from 'react';
import { ViewId } from '@/types/navigation';

interface SidebarProps {
  currentView: ViewId;
  onNavigate: (view: ViewId) => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ currentView, onNavigate }) => {
  // Map secondary views to active sidebar items
  const activeSidebarMap: Partial<Record<ViewId, ViewId>> = {
    exp: 'data',
    det: 'lib',
    cmpv: 'data',
  };
  const effectiveActive = activeSidebarMap[currentView] || currentView;

  return (
    <aside className="sb">
      <div className="sl">
        <img src="/assets/nasa-logo.png" alt="NASA" />
      </div>
      <div id="sbn">
        <button
          type="button"
          data-v="home"
          className={effectiveActive === 'home' ? 'on' : ''}
          onClick={() => onNavigate('home')}
        >
          <svg viewBox="0 0 24 24">
            <path d="M3 11l9-8 9 8v10h-6v-6H9v6H3z" />
          </svg>
          Inicio
        </button>
        <button
          type="button"
          data-v="ana"
          className={effectiveActive === 'ana' ? 'on' : ''}
          onClick={() => onNavigate('ana')}
        >
          <svg viewBox="0 0 24 24">
            <path d="M5 21V10M12 21V4M19 21v-8" />
          </svg>
          Análisis
        </button>
        <button
          type="button"
          data-v="sim"
          className={effectiveActive === 'sim' ? 'on' : ''}
          onClick={() => onNavigate('sim')}
        >
          <svg viewBox="0 0 24 24">
            <path d="M12 3c1 4 5 6 5 11a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3-1-6 1-10z" />
          </svg>
          Simulador
        </button>
        <button
          type="button"
          data-v="lib"
          className={effectiveActive === 'lib' ? 'on' : ''}
          onClick={() => onNavigate('lib')}
        >
          <svg viewBox="0 0 24 24">
            <path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 2 3h10a2 2 0 0 0 2-3l-5-9V3" />
          </svg>
          Experimentos
        </button>
        <button
          type="button"
          data-v="data"
          className={effectiveActive === 'data' ? 'on' : ''}
          onClick={() => onNavigate('data')}
        >
          <svg viewBox="0 0 24 24">
            <rect x="3" y="3" width="7" height="7" rx="2" />
            <rect x="14" y="3" width="7" height="7" rx="2" />
            <rect x="3" y="14" width="7" height="7" rx="2" />
            <rect x="14" y="14" width="7" height="7" rx="2" />
          </svg>
          Inteligencia de Datos
        </button>
        <button
          type="button"
          data-v="set"
          className={effectiveActive === 'set' ? 'on' : ''}
          onClick={() => onNavigate('set')}
        >
          <svg viewBox="0 0 24 24">
            <circle cx="12" cy="12" r="3" />
            <path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M19 5l-2 2M7 17l-2 2" />
          </svg>
          Configuración
        </button>
      </div>
      <div className="sbe"></div>
      <div className="sbc">
        <svg viewBox="0 0 24 24">
          <path d="M12 2c3 3 4 7 3 12l-3 3-3-3c-1-5 0-9 3-12zM9 17l-3 3v-5M15 17l3 3v-5" />
        </svg>
        NASA Space Apps
        <br />
        Challenge 2026
        <em>Llama en Caída Libre</em>
      </div>
    </aside>
  );
};
