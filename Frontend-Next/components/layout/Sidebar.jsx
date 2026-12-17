'use client';

import React from 'react';
import { useRouter } from 'next/navigation';
import { useNavigation } from '@/context/NavigationContext';
import { useI18n } from '@/context/I18nContext';

export default function Sidebar() {
  const router = useRouter();
  const { activeView, go } = useNavigation();
  const { t } = useI18n();

  // Sidebar mapping: activeView can be subpages
  const menuMap = {
    exp: 'home',
    det: 'home',
    cmpv: 'data',
    inv: 'home',
    ana: 'data',
    lib: 'home',
  };
  const currentMenu = menuMap[activeView] || activeView;

  return (
    <aside className="sb">
      <div className="sl" onClick={() => go('home')} onMouseEnter={() => router?.prefetch?.('/')} style={{ cursor: 'pointer' }}>
        <img src="/assets/nasa-logo.png" alt="NASA" />
      </div>

      <div id="sbn">
        <button
          type="button"
          data-v="home"
          className={currentMenu === 'home' ? 'on' : ''}
          onClick={() => go('home')}
          onMouseEnter={() => router?.prefetch?.('/')}
          title={t('24 Investigaciones Rankeadas de la NASA')}
        >
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <circle cx="12" cy="12" r="9" />
            <path d="M12 3a9 9 0 0 0 0 18M12 3a9 9 0 0 1 0 18M3 12h18" />
          </svg>
          {t('Investigaciones')}
        </button>

        <button
          type="button"
          data-v="data"
          className={currentMenu === 'data' ? 'on' : ''}
          onClick={() => go('data')}
          onMouseEnter={() => router?.prefetch?.('/data')}
          title={t('Inteligencia de Datos y Reportes Reales')}
        >
          <svg viewBox="0 0 24 24">
            <rect x="3" y="3" width="7" height="7" rx="2" />
            <rect x="14" y="3" width="7" height="7" rx="2" />
            <rect x="3" y="14" width="7" height="7" rx="2" />
            <rect x="14" y="14" width="7" height="7" rx="2" />
          </svg>
          {t('Inteligencia')}
        </button>

        <button
          type="button"
          data-v="set"
          className={currentMenu === 'set' || currentMenu === 'sim3d' ? 'on' : ''}
          onClick={() => go('set')}
          onMouseEnter={() => router?.prefetch?.('/configuracion')}
          title={t('Simulador de Llama 3D (Tierra, Espacio, Luna, Marte)')}
        >
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <path d="M12 2c1 4 5 6 5 11a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3-1-6 1-10z" fill="rgba(255,122,46,0.3)" />
            <circle cx="12" cy="14" r="2" fill="#ff7a2e" />
          </svg>
          {t('Llama 3D')}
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
