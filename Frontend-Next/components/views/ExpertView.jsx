'use client';

import React, { useState } from 'react';
import { useI18n } from '@/context/I18nContext';
import { match, fmt } from '@/lib/evidence';
import { useToast } from '@/context/ToastContext';
import { looValidation } from '@/lib/trendModel';
import { openReport } from '@/lib/report';

export default function ExpertView() {
  const { t } = useI18n();
  const { showToast } = useToast();
  const [tab, setTab] = useState('a'); // 'a': Resumen, 'b': Técnico, 'c': Fuentes

  const loo = looValidation();
  const m = match({ g: 0.16, o: 78, p: 0.3, fuel: 'metano' });

  return (
    <main className="view on z" id="exp">
      <div className="vh">
        <h2>{t('Modo experto')}</h2>
        <button
          type="button"
          className="btn"
          onClick={() => openReport() || showToast(t('Primero ejecuta un análisis'))}
        >
          {t('EXPORTAR INFORME')}
        </button>
      </div>

      <div className="g4">
        <div className="card">
          <div className="tb" data-g="b">
            <button
              type="button"
              className={tab === 'a' ? 'on' : ''}
              onClick={() => setTab('a')}
            >
              {t('Resumen')}
            </button>
            <button
              type="button"
              className={tab === 'b' ? 'on' : ''}
              onClick={() => setTab('b')}
            >
              {t('Técnico')}
            </button>
            <button
              type="button"
              className={tab === 'c' ? 'on' : ''}
              onClick={() => setTab('c')}
            >
              {t('Fuentes')}
            </button>
          </div>

          <h3>Validation plot · medido vs modelo</h3>

          <div id="vp">
            <div className="fgp fgp-none hatch"><b>{loo.informative ? 'VALIDACIÓN' : 'MODELO SIN VALIDAR'}</b><br />{loo.note}<br /><small>{loo.candidates} ensayos candidatos · series temporales: pendientes (backend/pipeline)</small></div>
          </div>

          <p className="mut mono">● Medido — Predicción ░ Incertidumbre</p>

          <div id="eh" style={{ marginTop: '16px' }}>
            <h3 style={{ fontSize: '15px' }}>Experimentos ordenados por similitud</h3>
            <table>
              <thead>
                <tr>
                  <th>Experimento</th>
                  <th>Similitud</th>
                  <th>g</th>
                  <th>O₂</th>
                  <th>P</th>
                  <th>Fuente</th>
                </tr>
              </thead>
              <tbody>
                {m.all.slice(0, 8).map((x, i) => (
                  <tr key={i}>
                    <td>{x.e.name}</td>
                    <td>{Math.round(x.s * 100)} %</td>
                    <td>{x.e.gravity_g} g</td>
                    <td>{fmt(x.e.o2, '%') || 'n/d'}</td>
                    <td>{fmt(x.e.pressure_atm, 'atm') || 'n/d'}</td>
                    <td>
                      <a href={x.e.source_url} target="_blank" rel="noopener noreferrer">
                        enlace
                      </a>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="card">
          <h3>{t('Variables del modelo')}</h3>
          <div className="rw">
            <small>{t('Combustible')}</small>
            <span>Metano</span>
          </div>
          <div className="rw">
            <small>{t('Gravedad')}</small>
            <span>0.16 g</span>
          </div>
          <div className="rw">
            <small>{t('Presión')}</small>
            <span>0.30 atm</span>
          </div>
          <div className="rw">
            <small>{t('Oxígeno')}</small>
            <span>78 %</span>
          </div>
          <div className="rw">
            <small>{t('Ventilación')}</small>
            <span>limitada</span>
          </div>
          <div className="rw">
            <small>{t('Incertidumbre')}</small>
            <span>± banda</span>
          </div>
          <div className="rw">
            <small>Modelo</small>
            <span>Similitud por reglas (sin validar)</span>
          </div>
        </div>
      </div>
    </main>
  );
}