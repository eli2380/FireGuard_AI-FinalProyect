'use client';

import React from 'react';
import { ViewId, NavTabItem, NavMoreItem } from '@/types/navigation';

interface NavbarProps {
  currentView: ViewId;
  onNavigate: (view: ViewId) => void;
  onOpenSettings?: () => void;
}

const TABS: NavTabItem[] = [
  { id: 'home', label: 'INICIO' },
  { id: 'ana', label: 'ANÁLISIS' },
  { id: 'sim', label: 'SIMULADOR' },
  { id: 'lib', label: 'EXPERIMENTOS' },
  { id: 'data', label: 'DATOS' },
  { id: 'exp', label: 'EXPERTO' },
  { id: 'set', label: 'CONFIGURACIÓN' },
];

const MORE_ITEMS: NavMoreItem[] = [
  { id: 'det', label: 'Detalle de experimento' },
  { id: 'cmpv', label: 'Comparador de escenarios' },
  { id: 'his', label: 'Historial de análisis' },
  { id: 'rep', label: 'Reportes científicos' },
];

export const Navbar: React.FC<NavbarProps> = ({ currentView, onNavigate, onOpenSettings }) => {
  return (
    <nav className="z">
      <div className="logo" onClick={() => onNavigate('home')} style={{ cursor: 'pointer' }}>
        <i />
        FIREGUARD AI
      </div>

      <div className="tabs" id="tabs">
        {TABS.map((tab) => (
          <button
            key={tab.id}
            type="button"
            className={currentView === tab.id ? 'on' : ''}
            data-v={tab.id}
            onClick={() => onNavigate(tab.id)}
          >
            {tab.label}
          </button>
        ))}

        <span className="more" tabIndex={0}>
          <b>MÁS ▾</b>
          <div>
            {MORE_ITEMS.map((item) => (
              <button
                key={item.id}
                type="button"
                data-v={item.id}
                onClick={() => onNavigate(item.id)}
              >
                {item.label}
              </button>
            ))}
          </div>
        </span>
      </div>

      <div className="tools">
        <span title="Buscar">⌕</span>
        <span title="Historial" onClick={() => onNavigate('his')} style={{ cursor: 'pointer' }}>
          ◔
        </span>
        <span
          title="Configuración"
          onClick={() => (onOpenSettings ? onOpenSettings() : onNavigate('set'))}
          style={{ cursor: 'pointer' }}
        >
          ⚙
        </span>
        <span
          className="mono"
          style={{
            fontSize: '11px',
            width: 'auto',
            padding: '0 16px',
            borderRadius: '22px',
            color: 'var(--ok)',
          }}
        >
          ● SISTEMA EN LÍNEA
        </span>
      </div>
    </nav>
  );
};
