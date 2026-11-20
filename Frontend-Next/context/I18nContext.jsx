'use client';

import React, { createContext, useContext, useEffect } from 'react';

const I18nContext = createContext(null);

const SPANISH_LANG = {
  code: 'es',
  name: 'Español',
  short: 'ES',
  flag: '🇪🇸',
  agency: 'NASA en Español / ESA',
};

export function I18nProvider({ children }) {
  const lang = 'es';

  useEffect(() => {
    try {
      localStorage.setItem('fg_lang', 'es');
      document.documentElement.lang = 'es';
    } catch (e) {
      // ignore
    }
  }, []);

  const setLang = () => {};

  const t = (key, fallback) => {
    if (!key && key !== 0) return '';
    const strKey = String(key).trim();
    return fallback !== undefined && !strKey ? fallback : strKey;
  };

  return (
    <I18nContext.Provider
      value={{
        lang: 'es',
        setLang,
        t,
        languages: [SPANISH_LANG],
        currentLanguage: SPANISH_LANG,
        isMenuOpen: false,
        anchorRect: null,
        openMenu: () => {},
        closeMenu: () => {},
        toggleMenu: () => {},
      }}
    >
      {children}
    </I18nContext.Provider>
  );
}

export function useI18n() {
  const context = useContext(I18nContext);
  if (!context) {
    throw new Error('useI18n must be used within an I18nProvider');
  }
  return context;
}
