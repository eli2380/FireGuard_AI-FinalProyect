'use client';

import React from 'react';
import { useNavigation } from '@/context/NavigationContext';
import { useI18n } from '@/context/I18nContext';

export default function HistoryView() {
  const { historyList, go } = useNavigation();
  const { t } = useI18n();

  return (
    <main className="view on z" id="his">
      <div className="vh">
        <h2>{t('Historial de análisis')}</h2>
      </div>

      <div className="card lst" id="hl">
        {historyList.map((item, index) => (
          <div
            key={index}
            style={{ cursor: 'pointer' }}
            onClick={() => {
              sessionStorage.setItem('fg_initial_scenario', item.title);
              go('ana');
            }}
          >
            <span>{item.title}</span>
            <span className="mono mut">{t(item.tag)}</span>
          </div>
        ))}
      </div>
    </main>
  );
}
