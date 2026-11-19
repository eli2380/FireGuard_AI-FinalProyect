'use client';

import React, { createContext, useContext, useState, useEffect } from 'react';
import { SUPPORTED_LANGUAGES, TRANSLATIONS } from '@/lib/data/i18nData';

const I18nContext = createContext(null);

export function I18nProvider({ children }) {
  const [lang, setLangState] = useState('es');
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const [anchorRect, setAnchorRect] = useState(null);

  useEffect(() => {
    try {
      const saved = localStorage.getItem('fg_lang');
      const isValid = SUPPORTED_LANGUAGES.some((item) => item.code === saved);
      if (saved && isValid) {
        setLangState(saved);
        document.documentElement.lang = saved;
      } else {
        setLangState('es');
        document.documentElement.lang = 'es';
        localStorage.setItem('fg_lang', 'es');
      }
    } catch (e) {
      // ignore
    }
  }, []);

  const setLang = (l) => {
    const targetLang = SUPPORTED_LANGUAGES.some((item) => item.code === l) ? l : 'en';
    setLangState(targetLang);
    try {
      localStorage.setItem('fg_lang', targetLang);
    } catch (e) {
      // ignore
    }
    document.documentElement.lang = targetLang;
  };

  const t = (key, fallback) => {
    if (!key && key !== 0) return '';
    const strKey = String(key).trim();
    if (lang === 'es') return strKey;

    const currentDict = TRANSLATIONS[lang];
    if (currentDict && currentDict[strKey]) {
      return currentDict[strKey];
    }

    // Fallback al inglés si no existe en el idioma seleccionado
    if (TRANSLATIONS.en && TRANSLATIONS.en[strKey]) {
      return TRANSLATIONS.en[strKey];
    }

    return fallback !== undefined ? fallback : strKey;
  };

  const currentLanguage =
    SUPPORTED_LANGUAGES.find((item) => item.code === lang) || SUPPORTED_LANGUAGES[0];

  const openMenu = (anchorElement) => {
    if (anchorElement && anchorElement.getBoundingClientRect) {
      setAnchorRect(anchorElement.getBoundingClientRect());
    } else {
      setAnchorRect(null);
    }
    setIsMenuOpen(true);
  };

  const closeMenu = () => {
    setIsMenuOpen(false);
    setAnchorRect(null);
  };

  const toggleMenu = (anchorElement) => {
    if (isMenuOpen) {
      closeMenu();
    } else {
      openMenu(anchorElement);
    }
  };

  return (
    <I18nContext.Provider
      value={{
        lang,
        setLang,
        t,
        languages: SUPPORTED_LANGUAGES,
        currentLanguage,
        isMenuOpen,
        anchorRect,
        openMenu,
        closeMenu,
        toggleMenu,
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
