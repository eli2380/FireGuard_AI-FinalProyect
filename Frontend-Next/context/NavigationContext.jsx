'use client';

import React, { createContext, useContext, useState, useEffect } from 'react';
import { usePathname, useRouter } from 'next/navigation';

const VIEW_MAP = {
  '/': 'home',
  '/ana': 'data',
  '/analisis': 'data',
  '/sim': 'sim',
  '/simulador': 'sim',
  '/lib': 'lib',
  '/experimentos': 'lib',
  '/data': 'data',
  '/chat': 'chat',
  '/asistente': 'chat',
  '/set': 'set',
  '/configuracion': 'set',
  '/exp': 'lib',
  '/experto': 'lib',
  '/det': 'det',
  '/detalle': 'det',
  '/cmpv': 'cmpv',
  '/comparador': 'cmpv',
  '/his': 'his',
  '/historial': 'his',
  '/rep': 'rep',
  '/reportes': 'rep',
  '/inv': 'home',
  '/investigaciones': 'home',
  '/catalogo': 'home',
  '/sim3d': 'sim3d',
  '/llama3d': 'sim3d',
};

const ROUTE_MAP = {
  home: '/',
  ana: '/data',
  sim: '/sim',
  sim3d: '/sim3d',
  llama3d: '/sim3d',
  lib: '/experimentos',
  data: '/data',
  chat: '/chat',
  set: '/configuracion',
  exp: '/experimentos',
  det: '/detalle',
  cmpv: '/comparador',
  his: '/historial',
  rep: '/reportes',
  inv: '/',
};

const NavigationContext = createContext(null);

export function NavigationProvider({ children }) {
  const router = useRouter();
  const pathname = usePathname();

  const initialView = VIEW_MAP[pathname] || 'home';
  const [activeView, setActiveView] = useState(initialView);
  const [selectedExperimentIndex, setSelectedExperimentIndexState] = useState(0);
  const [activeDrawer, setActiveDrawer] = useState(null);

  useEffect(() => {
    try {
      const saved = sessionStorage.getItem('fg_selected_exp');
      if (saved != null) {
        const parsed = parseInt(saved, 10);
        if (!isNaN(parsed)) setSelectedExperimentIndexState(parsed);
      }
    } catch (e) {
      // ignore
    }
  }, []);

  const setSelectedExperimentIndex = (idx) => {
    setSelectedExperimentIndexState(idx);
    try {
      sessionStorage.setItem('fg_selected_exp', String(idx));
    } catch (e) {
      // ignore
    }
  };

  const [historyList, setHistoryList] = useState([
    { title: 'Metano · hábitat lunar · O₂ alto', tag: 'muestra' },
    { title: 'Heptano en gotas · microgravedad', tag: 'muestra' },
  ]);

  const [reportsList, setReportsList] = useState([
    { title: 'Reporte · Metano en hábitat lunar', tag: 'PDF' },
  ]);

  useEffect(() => {
    const view = VIEW_MAP[pathname] || 'home';
    setActiveView(view);
    window.scrollTo(0, 0);
  }, [pathname]);

  // Precarga anticipada de rutas principales para navegación instantánea
  useEffect(() => {
    try {
      router.prefetch('/');
      router.prefetch('/data');
      router.prefetch('/configuracion');
      router.prefetch('/sim3d');
    } catch (e) {
      // prefetch fallback
    }
  }, [router]);

  const go = (viewId) => {
    if (viewId === 'lib' || viewId === 'exp' || viewId === 'experimentos') {
      setActiveView('home');
      router.push('/');
      setTimeout(() => {
        const el = document.getElementById('home-experiments');
        if (el) el.scrollIntoView({ behavior: 'smooth' });
      }, 150);
      return;
    }
    const route = ROUTE_MAP[viewId] || '/';
    setActiveView(viewId);
    router.push(route);
    window.scrollTo(0, 0);
  };

  const openDrawer = (drawerId) => {
    setActiveDrawer(drawerId);
  };

  const closeDrawer = () => {
    setActiveDrawer(null);
  };

  const addHistoryItem = (title) => {
    setHistoryList((prev) => [{ title, tag: 'ahora' }, ...prev]);
  };

  const addReport = () => {
    const timeStr = new Date().toLocaleTimeString();
    setReportsList((prev) => [
      { title: `Reporte · ${timeStr}`, tag: 'PDF' },
      ...prev,
    ]);
  };

  return (
    <NavigationContext.Provider
      value={{
        activeView,
        go,
        activeDrawer,
        openDrawer,
        closeDrawer,
        selectedExperimentIndex,
        setSelectedExperimentIndex,
        historyList,
        addHistoryItem,
        reportsList,
        addReport,
      }}
    >
      {children}
    </NavigationContext.Provider>
  );
}

export function useNavigation() {
  const context = useContext(NavigationContext);
  if (!context) {
    throw new Error('useNavigation must be used within a NavigationProvider');
  }
  return context;
}
