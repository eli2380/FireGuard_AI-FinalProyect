'use client';

import React from 'react';
import { useSettings } from '@/context/SettingsContext';
import { useI18n } from '@/context/I18nContext';

export default function SettingsView() {
  const {
    theme,
    setTheme,
    accent,
    changeAccent,
    animations,
    setAnimations,
    sound,
    setSound,
    highContrast,
    setHighContrast,
    notifications,
    setNotifications,
    missionMode,
    toggleMissionMode,
  } = useSettings();
  const { t } = useI18n();

  const accentColors = ['#FF762E', '#4C9EFF', '#A77AFF', '#49D6A0'];

  return (
    <main className="view on z" id="set">
      <div className="vh">
        <h2>{t('Configuración')}</h2>
      </div>

      <div className="g2">
        <div className="card">
          <h3>{t('Apariencia')}</h3>

          <div className="set">
            <span>{t('Tema')}</span>
            <span className="sw" style={{ margin: 0 }}>
              <button
                type="button"
                className={theme === 'dark' ? 'on' : ''}
                onClick={() => setTheme('dark')}
              >
                {t('Oscuro')}
              </button>
              <button
                type="button"
                className={theme === 'light' ? 'on' : ''}
                onClick={() => setTheme('light')}
              >
                {t('Claro')}
              </button>
              <button
                type="button"
                className={theme === 'auto' ? 'on' : ''}
                onClick={() => setTheme('auto')}
              >
                {t('Automático')}
              </button>
            </span>
          </div>

          <div className="set">
            <span>{t('Color de acento')}</span>
            <span id="acc">
              {accentColors.map((col) => (
                <i
                  key={col}
                  className={`dot ${accent.toLowerCase() === col.toLowerCase() ? 'on' : ''}`}
                  style={{ background: col }}
                  onClick={() => changeAccent(col)}
                />
              ))}
            </span>
          </div>

          <div className="set">
            <span>{t('Animaciones')}</span>
            <i
              className={`tg ${animations ? 'on' : ''}`}
              id="tga"
              onClick={() => setAnimations(!animations)}
            />
          </div>

          <div className="set">
            <span>{t('Efectos de sonido')}</span>
            <i
              className={`tg ${sound ? 'on' : ''}`}
              onClick={() => setSound(!sound)}
            />
          </div>

          <div className="set">
            <span>{t('Alto contraste')}</span>
            <i
              className={`tg ${highContrast ? 'on' : ''}`}
              onClick={() => setHighContrast(!highContrast)}
            />
          </div>

          <div className="set">
            <span>{t('Notificaciones')}</span>
            <i
              className={`tg ${notifications ? 'on' : ''}`}
              onClick={() => setNotifications(!notifications)}
            />
          </div>
        </div>

        <div className="card">
          <h3>{t('Modo Misión')}</h3>
          <div className="set">
            <span className="mut">{t('Vista simplificada para comprensión rápida')}</span>
            <i
              className={`tg ${missionMode ? 'on' : ''}`}
              onClick={toggleMissionMode}
            />
          </div>
          <div
            className="hatch"
            style={{
              height: '220px',
              borderRadius: '18px',
              marginTop: '16px',
              backgroundImage: 'url(/assets/settings-mission-mode.jpg)',
              backgroundSize: 'cover',
              border: 0,
            }}
          />
        </div>
      </div>
    </main>
  );
}
