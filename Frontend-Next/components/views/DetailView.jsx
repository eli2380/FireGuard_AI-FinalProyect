'use client';

import React from 'react';
import { useNavigation } from '@/context/NavigationContext';
import { useI18n } from '@/context/I18nContext';
import { catalogExperiments } from '@/lib/api';

export default function DetailView() {
  const { go, selectedExperimentIndex, setSelectedExperimentIndex } = useNavigation();
  const { t } = useI18n();

  const exp = catalogExperiments[selectedExperimentIndex] || catalogExperiments[0];

  const related = catalogExperiments
    .filter((x) => x.id !== exp.id && (x.fuel_type === exp.fuel_type || x.gravity_g === exp.gravity_g))
    .slice(0, 3);

  return (
    <main className="view on z" id="det">
      <div className="vh">
        <h2 id="dett">{exp.name} · {exp.title}</h2>
        <span className="tag t-u">{t('FICHA OFICIAL · NASA PSI')}</span>
      </div>

      <div className="g2">
        <div className="card" id="dd">
          <div className="fgx" style={{ marginTop: 0, padding: 0, border: 0 }}>
            <h3>
              {exp.name} ·{' '}
              <span className={`fgv ${exp.verified ? 'ok' : ''}`}>
                {t(exp.verified ? 'Verificado' : 'Pendiente de verificar')}
              </span>
            </h3>

            <div className="rw">
              <small>{t('Misión')}</small>
              <span>{exp.facility}</span>
            </div>
            <div className="rw">
              <small>{t('Combustible')}</small>
              <span>{exp.fuel}</span>
            </div>
            <div className="rw">
              <small>{t('Gravedad')}</small>
              <span>{exp.gravity}</span>
            </div>
            <div className="rw">
              <small>{t('Presión')}</small>
              <span>{exp.pressure_kpa != null ? `${exp.pressure_kpa} kPa (${exp.pressure_atm} atm)` : exp.pressure_atm != null ? `${exp.pressure_atm} atm` : t('ver ficha NASA')}</span>
            </div>
            <div className="rw">
              <small>{t('Oxígeno')}</small>
              <span>{exp.o2 != null ? (Array.isArray(exp.o2) ? `${exp.o2[0]}–${exp.o2[1]} %` : `${exp.o2} %`) : t('ver ficha NASA')}</span>
            </div>
            <div className="rw">
              <small>{t('Flujo de ventilación')}</small>
              <span>{exp.flow_cm_s != null ? `${exp.flow_cm_s} cm/s` : t('No reportado')}</span>
            </div>
            <div className="rw">
              <small>{t('Resultados')}</small>
              <span>{exp.result || exp.outcome || t('Sin resultado verificado todavía.')}</span>
            </div>
            <div className="rw">
              <small>{t('Estado Epistémico')}</small>
              <span><b style={{ color: '#00e5ff' }}>{exp.epistemic_status || 'OBSERVED'}</b></span>
            </div>

            <div className="rw">
              <small>Objetivo</small>
              <span>{exp.objective || t('No disponible')}</span>
            </div>
            <div className="rw">
              <small>Institución</small>
              <span>{exp.institution || 'NASA'}</span>
            </div>
            <div className="rw">
              <small>{t('Año')}</small>
              <span>{exp.year || t('No disponible')}</span>
            </div>
            <div className="rw">
              <small>{t('Fuente')}</small>
              <span>
                <a href={exp.source?.url} target="_blank" rel="noopener noreferrer">
                  {exp.source?.title || 'NASA PSI'}
                </a>{' '}
                <span className={`fgv ${exp.verified ? 'ok' : ''}`}>
                  {t(exp.verified ? 'Verificado' : 'Pendiente de verificar')}
                </span>
              </span>
            </div>
            <div className="rw">
              <small>Datos</small>
              <span>
                <a href={exp.data_url || 'https://psi.nasa.gov/'} target="_blank" rel="noopener noreferrer">
                  Portal NASA PSI
                </a>{' '}
                · <em className="fgn0">enlace por experimento: requiere backend/scraper de PSI</em>
              </span>
            </div>

            <h3 style={{ marginTop: '14px' }}>{t('Experimentos relacionados')}</h3>
            <div>
              {related.map((x, idx) => {
                const rIndex = catalogExperiments.findIndex((e) => e.id === x.id);
                return (
                  <button
                    key={`${x.id || 'rel'}-${idx}`}
                    type="button"
                    className="fgc2"
                    style={{ cursor: 'pointer' }}
                    onClick={() => {
                      if (rIndex >= 0) {
                        setSelectedExperimentIndex(rIndex);
                        window.scrollTo({ top: 0, behavior: 'smooth' });
                      }
                    }}
                  >
                    {x.name}
                  </button>
                );
              })}
            </div>

            <div style={{ display: 'flex', gap: '10px', marginTop: '16px', flexWrap: 'wrap' }}>
              <button
                type="button"
                className="btn btn-primary"
                style={{
                  background: 'linear-gradient(135deg, #ea580c 0%, #c2410c 100%)',
                  borderColor: '#fb923c',
                  color: '#ffffff',
                  fontWeight: 600,
                  cursor: 'pointer',
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: '6px'
                }}
                onClick={() => {
                  sessionStorage.setItem('fg_sim_experiment', JSON.stringify(exp));
                  go('sim3d');
                }}
              >
                🔥 {t('Simular Llama 3D')}
              </button>
              <button
                type="button"
                className="btn"
                onClick={() => go('lib')}
              >
                ← {t('Volver al catálogo')}
              </button>
            </div>
          </div>
        </div>

        <div className="card">
          <h3>{t('Cámara de referencia')}</h3>
          <img
            id="di"
            src="/assets/thumb-chamber.jpg"
            alt=""
            style={{ width: '100%', borderRadius: '18px', marginTop: '12px' }}
          />
          <p className="mut" style={{ marginTop: '12px' }}>
            {t('Datos originales:')}{' '}
            <a
              href="https://psi.nasa.gov"
              style={{ color: 'var(--cool)' }}
              target="_blank"
              rel="noopener noreferrer"
            >
              NASA Physical Sciences Informatics
            </a>
          </p>
        </div>
      </div>
    </main>
  );
}
