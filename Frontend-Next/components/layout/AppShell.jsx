'use client';

import React, { useEffect } from 'react';
import Sidebar from './Sidebar';
import Header from './Header';
import LanguageMenu from './LanguageMenu';
import MarieCurieAgent from '@/components/common/MarieCurieAgent';
import { useNavigation } from '@/context/NavigationContext';
import { useSettings } from '@/context/SettingsContext';
import { clearCurieFilter } from '@/lib/curieSearchService';

export default function AppShell({ children }) {
  const { activeView, activeDrawer, openDrawer, closeDrawer } = useNavigation();
  const { missionMode } = useSettings();

  // Reiniciar estado y purgar cualquier filtro o sesión previa al cargar el sistema (sesiones desde cero)
  useEffect(() => {
    try {
      clearCurieFilter();
      sessionStorage.removeItem('fg_curie_filter');
      sessionStorage.removeItem('fg_initial_scenario');
      sessionStorage.removeItem('fg_curie_prompt');
      sessionStorage.removeItem('fg_sim_experiment');
      sessionStorage.removeItem('fg_sim_vars');
    } catch (e) {}
  }, []);

  const isNotHome = activeView !== 'home';
  const isChat = activeView === 'chat';

  return (
    <div className={`app ${isNotHome ? 'nh' : ''} ${missionMode ? 'mm' : ''}`}>
      <div className="bg" />
      <Sidebar />
      <Header />
      <div className="app-main-content">
        {children}
      </div>
      <LanguageMenu />
      {/* Marie Curie Astronaut Assistant: always visible in bottom-right corner across all pages except on dedicated /chat */}
      {!isChat && <MarieCurieAgent onOpenDrawer={openDrawer} activeDrawer={activeDrawer} />}
    </div>
  );
}
