'use client';

import React, { useState, useMemo } from 'react';
import { useI18n } from '@/context/I18nContext';
import { catalogExperiments } from '@/lib/api';

export default function ComparatorView() {
  const { t } = useI18n();

  // Deduplicar experimentos del catálogo para evitar IDs repetidos en los botones
  const uniqueExperiments = useMemo(() => {
    if (!catalogExperiments || !Array.isArray(catalogExperiments)) return [];
    const seen = new Set();
    return catalogExperiments.filter((exp) => {
      const key = exp.id || exp.name;
      if (!key || seen.has(key)) return false;
      seen.add(key);
      return true;
    });
  }, []);

  // Selected IDs (2 to 4 experiments) - Usar experimentos reales de NASA PSI
  const [selectedIds, setSelectedIds] = useState(() => {
    if (catalogExperiments && catalogExperiments.length >= 2) {
      return [catalogExperiments[0].id, catalogExperiments[1].id];
    }
    return ['bre-19039-01', 'bre-19039-02'];
  });

  const handleToggle = (id) => {
    setSelectedIds((prev) => {
      if (prev.includes(id)) {
        if (prev.length > 2) return prev.filter((x) => x !== id);
        return prev;
      }
      if (prev.length < 4) return [...prev, id];
      return prev;
    });
  };

  const selectedExperiments = selectedIds
    .map((id) => catalogExperiments.find((e) => e.id === id))
    .filter(Boolean);

  const criteria = [
    { label: t('Gravedad'), key: 'gravity' },
    { label: t('Combustible'), key: 'fuel' },
    {
      label: t('Oxígeno'),
      key: 'o2',
      format: (v) => (v != null ? (Array.isArray(v) ? `${v[0]}–${v[1]} %` : `${v} %`) : null),
    },
    {
      label: t('Presión (kPa)'),
      key: 'pressure_kpa',
      format: (v) => (v != null ? `${v} kPa` : null),
    },
    {
      label: t('Presión (atm)'),
      key: 'pressure_atm',
      format: (v) => (v != null ? `${v} atm` : null),
    },
    {
      label: t('Flujo de ventilación'),
      key: 'flow_cm_s',
      format: (v) => (v != null ? `${v} cm/s` : null),
    },
    {
      label: t('Temperatura'),
      key: 'temp_c',
      format: (v) => (v != null ? `${v} °C` : null),
    },
    { label: t('Resultado / Desenlace'), key: 'result' },
    { label: t('Estado Epistémico'), key: 'epistemic_status' },
    { label: t('Año'), key: 'year' },
  ];

  return (
    <main className="view on z" id="cmpv">
      <div className="vh">
        <h2>{t('Comparador de escenarios')}</h2>
        <span className="tag t-u">{t('DATOS REALES · NASA PSI')}</span>
      </div>

      <div className="fgx">
        <div className="fgintro">
          <span className="tag t-u">CONECTADO · BACKEND FASTAPI & NASA PSI</span>
          <h3>{t('Saber más · ¿Qué significa esto?')}</h3>
          <p>
            {t(
              'En el espacio el fuego no se comporta como en la Tierra: la llama es más redonda y puede seguir ardiendo de formas que no esperamos. Aquí puedes comparar experimentos reales de la NASA para ver en qué se parecen y en qué no.'
            )}
          </p>
          <h4>{t('Estado del análisis: los 4 pasos')}</h4>
          <ol>
            <li>
              <b>{t('Interpretación')}</b> ·{' '}
              {t(
                'detecta lo clave de tu relato (combustible, oxígeno, presión, lugar) y te lo muestra para que lo corrijas o agregues más.'
              )}
            </li>
            <li>
              <b>{t('Búsqueda')}</b> ·{' '}
              {t(
                'revisa si alcanza la información y te pide lo que falte; si no hay experimentos parecidos, lo dice y no inventa nada.'
              )}
            </li>
            <li>
              <b>{t('Análisis')}</b> ·{' '}
              {t(
                'elige los experimentos más parecidos y arma una respuesta corta con su nivel de confianza.'
              )}
            </li>
            <li>
              <b>{t('Resultado')}</b> ·{' '}
              {t(
                'primero la respuesta, después las pruebas: cada experimento usado, con sus condiciones y el enlace a los datos originales.'
              )}
            </li>
          </ol>
          <p className="mut">
            {t(
              'Comparador conectado a la base de datos de microgravedad de la NASA PSI (3,798 ensayos) y motor de comparación FastAPI. Preferimos reportar los valores exactos publicados y marcar como «No disponible» lo no reportado para garantizar rigor científico.'
            )}
          </p>
          <h4>{t('Cómo leer la comparación')}</h4>
          <p>
            {t(
              'Las filas marcadas «Diferencia» son donde los experimentos no coinciden. Cada fuente indica si está verificada o pendiente, para que puedas comprobarlo tú mismo.'
            )}
          </p>
        </div>

        <h3>{t('Elige 2 a 4 experimentos para comparar')}</h3>
        <div className="fgp">
          {uniqueExperiments.map((e, idx) => {
            const isSel = selectedIds.includes(e.id);
            return (
              <button
                key={`${e.id || 'exp'}-${idx}`}
                type="button"
                className={`fgc2 ${isSel ? 'on' : ''}`}
                data-id={e.id}
                onClick={() => handleToggle(e.id)}
              >
                {e.name}
              </button>
            );
          })}
        </div>

        <div
          className="fgt"
          style={{
            gridTemplateColumns: `150px repeat(${selectedExperiments.length}, 1fr)`,
          }}
        >
          <b>{t('Criterio')}</b>
          {selectedExperiments.map((e) => (
            <b key={e.id}>{e.name}</b>
          ))}

          {criteria.map((c) => {
            const values = selectedExperiments.map((e) => {
              const raw = e[c.key];
              return c.format ? c.format(raw) : raw;
            });
            const isDiff = new Set(values.map((v) => v ?? null)).size > 1;

            return (
              <React.Fragment key={c.key}>
                <span className={isDiff ? 'df' : ''}>
                  {c.label}
                  {isDiff ? <em> {t('Diferencia')}</em> : null}
                </span>
                {values.map((v, i) => (
                  <span key={i} className={isDiff ? 'df' : ''}>
                    {v != null ? v : <span className="fgn0">{t('No disponible')}</span>}
                  </span>
                ))}
              </React.Fragment>
            );
          })}

          <span>{t('Fuente')}</span>
          {selectedExperiments.map((e) => (
            <span key={e.id}>
              <a href={e.source.url} target="_blank" rel="noopener noreferrer">
                {e.source.title}
              </a>
              <br />
              <span className={`fgv ${e.verified ? 'ok' : ''}`}>
                {t(e.verified ? 'Verificado' : 'Pendiente de verificar')}
              </span>
            </span>
          ))}
        </div>
      </div>
    </main>
  );
}
