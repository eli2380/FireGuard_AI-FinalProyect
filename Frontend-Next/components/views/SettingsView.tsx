'use client';

import React, { useState } from 'react';

interface SettingsViewProps {
  onToast: (msg: string) => void;
}

export const SettingsView: React.FC<SettingsViewProps> = ({ onToast }) => {
  const [theme, setTheme] = useState<'dark' | 'light' | 'auto'>('dark');
  const [accent, setAccent] = useState<string>('#FF762E');
  const [animations, setAnimations] = useState<boolean>(true);
  const [sounds, setSounds] = useState<boolean>(false);
  const [lang, setLang] = useState<'ES' | 'EN'>('ES');
  const [contrast, setContrast] = useState<boolean>(false);
  const [notifications, setNotifications] = useState<boolean>(true);
  const [missionMode, setMissionMode] = useState<boolean>(true);

  const accentColors = [
    { code: '#FF762E', name: 'Naranja Fuego' },
    { code: '#4C9EFF', name: 'Azul Espacial' },
    { code: '#A77AFF', name: 'Púrpura Llama Fría' },
    { code: '#49D6A0', name: 'Verde Éxito' },
  ];

  const handleAccentChange = (code: string) => {
    setAccent(code);
    document.documentElement.style.setProperty('--cool', code);
    document.documentElement.style.setProperty('--flame', code);
  };

  const handleThemeChange = (newTheme: 'dark' | 'light' | 'auto') => {
    setTheme(newTheme);
    if (newTheme === 'light') {
      document.body.setAttribute('data-theme', 'claro');
    } else {
      document.body.removeAttribute('data-theme');
    }
  };

  return (
    <main className="view on z" id="set">
      <div className="vh">
        <h2>Configuración</h2>
      </div>

      <div className="g2">
        <div className="card">
          <h3>Apariencia</h3>

          <div className="set">
            <span>Tema</span>
            <span className="sw" style={{ margin: 0 }}>
              <button
                type="button"
                className={theme === 'dark' ? 'on' : ''}
                onClick={() => handleThemeChange('dark')}
              >
                Oscuro
              </button>
              <button
                type="button"
                className={theme === 'light' ? 'on' : ''}
                onClick={() => handleThemeChange('light')}
              >
                Claro
              </button>
              <button
                type="button"
                className={theme === 'auto' ? 'on' : ''}
                onClick={() => handleThemeChange('auto')}
              >
                Automático
              </button>
            </span>
          </div>

          <div className="set">
            <span>Color de acento</span>
            <span id="acc">
              {accentColors.map((color) => (
                <i
                  key={color.code}
                  className={`dot ${accent === color.code ? 'on' : ''}`}
                  style={{ background: color.code }}
                  data-c={color.code}
                  onClick={() => handleAccentChange(color.code)}
                />
              ))}
            </span>
          </div>

          <div className="set">
            <span>Animaciones</span>
            <i
              className={`tg ${animations ? 'on' : ''}`}
              id="tga"
              onClick={() => setAnimations((prev) => !prev)}
            />
          </div>

          <div className="set">
            <span>Efectos de sonido</span>
            <i
              className={`tg ${sounds ? 'on' : ''}`}
              onClick={() => {
                setSounds((prev) => !prev);
                onToast('Efectos de sonido actualizados');
              }}
            />
          </div>

          <div className="set">
            <span>Idioma</span>
            <span className="sw" style={{ margin: 0 }}>
              <button
                type="button"
                className={lang === 'ES' ? 'on' : ''}
                onClick={() => setLang('ES')}
              >
                ES
              </button>
              <button
                type="button"
                className={lang === 'EN' ? 'on' : ''}
                onClick={() => setLang('EN')}
              >
                EN
              </button>
            </span>
          </div>

          <div className="set">
            <span>Alto contraste</span>
            <i
              className={`tg ${contrast ? 'on' : ''}`}
              onClick={() => setContrast((prev) => !prev)}
            />
          </div>

          <div className="set">
            <span>Notificaciones</span>
            <i
              className={`tg ${notifications ? 'on' : ''}`}
              onClick={() => setNotifications((prev) => !prev)}
            />
          </div>
        </div>

        <div className="card">
          <h3>Modo Misión</h3>
          <div className="set">
            <span className="mut">Vista simplificada para comprensión rápida</span>
            <i
              className={`tg ${missionMode ? 'on' : ''}`}
              onClick={() => setMissionMode((prev) => !prev)}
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
          ></div>
        </div>
      </div>
    </main>
  );
};
