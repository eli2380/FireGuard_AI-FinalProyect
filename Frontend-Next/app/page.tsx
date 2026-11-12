'use client';

import React, { useState, useCallback, useRef } from 'react';
import { ViewId } from '@/types/navigation';
import { Sidebar } from '@/components/layout/Sidebar';
import { Header } from '@/components/layout/Header';
import { Navbar } from '@/components/layout/Navbar';
import { Toast } from '@/components/layout/Toast';
import { LayoutEditor } from '@/components/layout/LayoutEditor';

import { HomeView } from '@/components/views/HomeView';
import { AnalysisView } from '@/components/views/AnalysisView';
import { SimulatorView } from '@/components/views/SimulatorView';
import { ExperimentsView } from '@/components/views/ExperimentsView';
import { DataIntelligenceView } from '@/components/views/DataIntelligenceView';
import { ExpertView } from '@/components/views/ExpertView';
import { SettingsView } from '@/components/views/SettingsView';
import { DetailView } from '@/components/views/DetailView';
import { ComparatorView } from '@/components/views/ComparatorView';
import { HistoryView } from '@/components/views/HistoryView';
import { ReportsView } from '@/components/views/ReportsView';

export default function AppHome() {
  const [currentView, setCurrentView] = useState<ViewId>('home');
  const [selectedExperimentIndex, setSelectedExperimentIndex] = useState<number>(0);
  const [historyItems, setHistoryItems] = useState<{ text: string; time: string }[]>([
    { text: 'Metano · hábitat lunar · O₂ alto', time: 'muestra' },
    { text: 'Heptano en gotas · microgravedad', time: 'muestra' },
  ]);

  const [toastMessage, setToastMessage] = useState<string | null>(null);
  const toastTimeoutRef = useRef<NodeJS.Timeout | null>(null);

  const showToast = useCallback((msg: string) => {
    if (toastTimeoutRef.current) {
      clearTimeout(toastTimeoutRef.current);
    }
    setToastMessage(msg);
    toastTimeoutRef.current = setTimeout(() => {
      setToastMessage(null);
    }, 2600);
  }, []);

  const handleNavigate = useCallback((view: ViewId) => {
    setCurrentView(view);
    if (typeof window !== 'undefined') {
      window.scrollTo(0, 0);
    }
  }, []);

  const handleAddHistoryItem = useCallback((text: string) => {
    setHistoryItems((prev) => [{ text, time: 'ahora' }, ...prev]);
  }, []);

  return (
    <>
      <div className={`app ${currentView !== 'home' ? 'nh' : ''}`}>
        <div className="bg"></div>

        {/* Lateral Sidebar */}
        <Sidebar currentView={currentView} onNavigate={handleNavigate} />

        {/* Top Graphical Tech Header */}
        <Header />

        {/* Global Navigation Tabs & Tools */}
        <Navbar currentView={currentView} onNavigate={handleNavigate} />

        {/* Active View Container */}
        {currentView === 'home' && (
          <HomeView
            onNavigate={handleNavigate}
            onAnalyze={() => handleNavigate('ana')}
          />
        )}

        {currentView === 'ana' && (
          <AnalysisView
            onNavigate={handleNavigate}
            onSelectExperiment={setSelectedExperimentIndex}
            onToast={showToast}
            onAddHistoryItem={handleAddHistoryItem}
          />
        )}

        {currentView === 'sim' && <SimulatorView onNavigate={handleNavigate} />}

        {currentView === 'lib' && (
          <ExperimentsView
            onNavigate={handleNavigate}
            onSelectExperiment={setSelectedExperimentIndex}
            selectedIndex={selectedExperimentIndex}
          />
        )}

        {currentView === 'data' && (
          <DataIntelligenceView onNavigate={handleNavigate} onToast={showToast} />
        )}

        {currentView === 'exp' && <ExpertView />}

        {currentView === 'set' && <SettingsView onToast={showToast} />}

        {currentView === 'det' && (
          <DetailView selectedIndex={selectedExperimentIndex} />
        )}

        {currentView === 'cmpv' && <ComparatorView />}

        {currentView === 'his' && <HistoryView items={historyItems} />}

        {currentView === 'rep' && <ReportsView />}
      </div>

      {/* Interactive Home Layout Editor */}
      <LayoutEditor onNavigate={handleNavigate} />

      {/* Global Toast Notification */}
      <Toast message={toastMessage} />
    </>
  );
}
