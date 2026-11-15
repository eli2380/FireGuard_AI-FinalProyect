'use client';

import React from 'react';
import { useNavigation } from '@/context/NavigationContext';
import { useI18n } from '@/context/I18nContext';
import { useToast } from '@/context/ToastContext';
import { openReport } from '@/lib/report';

export default function ReportsView() {
  const { reportsList, addReport } = useNavigation();
  const { t } = useI18n();
  const { showToast } = useToast();

  return (
    <main className="view on z" id="rep">
      <div className="vh">
        <h2>{t('Reportes científicos')}</h2>
        <button type="button" className="btn" onClick={() => { addReport(); openReport() || showToast(t('Primero ejecuta un análisis')); }}>
          {t('GENERAR REPORTE')}
        </button>
      </div>

      <div className="g2">
        <div className="card lst" id="rl">
          {reportsList.map((item, index) => (
            <div
              key={index}
              style={{ cursor: 'pointer' }}
              onClick={() => openReport() || showToast(t('Primero ejecuta un análisis'))}
            >
              <span>{item.title}</span>
              <span className="mono mut">{item.tag}</span>
            </div>
          ))}
        </div>

        <div className="card">
          <h3>{t('Vista previa')}</h3>
          <p className="mut" style={{ lineHeight: 1.6, marginTop: '10px' }}>
            {t(
              'Escenario, variables, estado estimado, nivel de confianza, experimentos usados, vacíos de conocimiento y enlaces a datos originales.'
            )}
          </p>
        </div>
      </div>
    </main>
  );
}