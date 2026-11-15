'use client';

import React from 'react';
import Sidebar from './Sidebar';
import Header from './Header';
import LanguageMenu from './LanguageMenu';
import MarieCurieAgent from '@/components/common/MarieCurieAgent';
import { useNavigation } from '@/context/NavigationContext';
import { useSettings } from '@/context/SettingsContext';

export default function AppShell({ children }) {
  const { activeView, activeDrawer, openDrawer, closeDrawer } = useNavigation();
  const { missionMode } = useSettings();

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
