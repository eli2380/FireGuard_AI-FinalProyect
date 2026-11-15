'use client';

import React from 'react';
import { useNavigation } from '@/context/NavigationContext';
import { useI18n } from '@/context/I18nContext';

export default function Sidebar() {
  const { activeView, go } = useNavigation();
  const { t } = useI18n();

  // Sidebar mapping: activeView can be subpages (exp->data, det->lib, cmpv->data)
  const menuMap = {
    exp: 'data',
    det: 'lib',
    cmpv: 'data',
    inv: 'inv',
  };
  const currentMenu = menuMap[activeView] || activeView;

  return (
    <aside className="sb">
      <div className="sl" onClick={() => go('home')} style={{ cursor: 'pointer' }}>
        <img src="/assets/nasa-logo.png" alt="NASA" />
      </div>

      <div id="sbn">
        <button
          type="button"
          data-v="home"
          className={currentMenu === 'home' ? 'on' : ''}
          onClick={() => go('home')}
        >
          <svg viewBox="0 0 24 24">
            <path d="M3 11l9-8 9 8v10h-6v-6H9v6H3z" />
          </svg>
          {t('Inicio')}
        </button>

        <button
          type="button"
          data-v="ana"
          className={currentMenu === 'ana' ? 'on' : ''}
          onClick={() => go('ana')}
        >
          <svg viewBox="0 0 24 24">
            <path d="M5 21V10M12 21V4M19 21v-8" />
          </svg>
          {t('Análisis')}
        </button>

        <button
          type="button"
          data-v="inv"
          className={currentMenu === 'inv' ? 'on' : ''}
          onClick={() => go('inv')}
        >
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <circle cx="12" cy="12" r="9" />
            <path d="M12 3a9 9 0 0 0 0 18M12 3a9 9 0 0 1 0 18M3 12h18" />
          </svg>
          {t('Investigaciones NASA')}
        </button>

        <button
          type="button"
          data-v="data"
          className={currentMenu === 'data' ? 'on' : ''}
          onClick={() => go('data')}
        >
          <svg viewBox="0 0 24 24">
            <rect x="3" y="3" width="7" height="7" rx="2" />
            <rect x="14" y="3" width="7" height="7" rx="2" />
            <rect x="3" y="14" width="7" height="7" rx="2" />
            <rect x="14" y="14" width="7" height="7" rx="2" />
          </svg>
          {t('Inteligencia de Datos')}
        </button>

        <button
          type="button"
          data-v="set"
          className={currentMenu === 'set' ? 'on' : ''}
          onClick={() => go('set')}
        >
          <svg viewBox="0 0 24 24">
            <circle cx="12" cy="12" r="3" />
            <path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M19 5l-2 2M7 17l-2 2" />
          </svg>
          {t('Configuración')}
        </button>
      </div>

      <div className="sbe" />

      <div className="sbc">
        <svg viewBox="0 0 24 24">
          <path d="M12 2c3 3 4 7 3 12l-3 3-3-3c-1-5 0-9 3-12zM9 17l-3 3v-5M15 17l3 3v-5" />
        </svg>
        NASA Space Apps
        <br />
        Challenge 2026
        <em>{t('Llama en Caída Libre')}</em>
      </div>
    </aside>
  );
}
