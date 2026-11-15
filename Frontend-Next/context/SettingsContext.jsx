'use client';

import React, { createContext, useContext, useState, useEffect } from 'react';

const SettingsContext = createContext(null);

export function SettingsProvider({ children }) {
  const [theme, setTheme] = useState('dark');
  const [accent, setAccent] = useState('#FF762E');
  const [animations, setAnimations] = useState(true);
  const [sound, setSound] = useState(false);
  const [highContrast, setHighContrast] = useState(false);
  const [notifications, setNotifications] = useState(true);
  const [missionMode, setMissionMode] = useState(false);

  useEffect(() => {
    try {
      const mm = localStorage.getItem('fg_mm');
      if (mm === '1') setMissionMode(true);

      const savedAccent = localStorage.getItem('fg_accent');
      if (savedAccent) {
        setAccent(savedAccent);
        document.documentElement.style.setProperty('--cool', savedAccent);
      }
    } catch (e) {
      // ignore
    }
  }, []);

  const changeAccent = (color) => {
    setAccent(color);
    document.documentElement.style.setProperty('--cool', color);
    try {
      localStorage.setItem('fg_accent', color);
    } catch (e) {
      // ignore
    }
  };

  const toggleMissionMode = () => {
    setMissionMode((prev) => {
      const next = !prev;
      try {
        localStorage.setItem('fg_mm', next ? '1' : '');
      } catch (e) {
        // ignore
      }
      return next;
    });
  };

  return (
    <SettingsContext.Provider
      value={{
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
      }}
    >
      {children}
    </SettingsContext.Provider>
  );
}

export function useSettings() {
  const context = useContext(SettingsContext);
  if (!context) {
    throw new Error('useSettings must be used within a SettingsProvider');
  }
  return context;
}
