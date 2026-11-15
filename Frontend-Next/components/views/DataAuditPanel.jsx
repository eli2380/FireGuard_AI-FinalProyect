'use client';

import React, { useState } from 'react';
import { useI18n } from '@/context/I18nContext';
import { useToast } from '@/context/ToastContext';
import {
  DATA_AUDIT_METRICS,
  NR_VS_ZERO_POLICIES,
  AUDIT_TRANSFORMATION_LOG,
} from '@/lib/data/auditData';

export default function DataAuditPanel() {
  const { t } = useI18n();
  const { showToast } = useToast();
  const [filterStatus, setFilterStatus] = useState('all');

  const filteredLog =
    filterStatus === 'all'
      ? AUDIT_TRANSFORMATION_LOG
      : AUDIT_TRANSFORMATION_LOG.filter((x) => x.treatment.toLowerCase().includes(filterStatus));

  const handleExportAudit = () => {
    try {
      const dataStr =
        'data:text/json;charset=utf-8,' +
        encodeURIComponent(
          JSON.stringify(
            {
              title: 'FIREGUARD AI - Data Audit & Curation Manifest (NASA Space Apps 2026)',
              timestamp: new Date().toISOString(),
              metrics: DATA_AUDIT_METRICS,
              policies: NR_VS_ZERO_POLICIES,
              log: AUDIT_TRANSFORMATION_LOG,
            },
            null,
            2
          )
        );
      const downloadAnchor = document.createElement('a');
      downloadAnchor.setAttribute('href', dataStr);
      downloadAnchor.setAttribute('download', 'fireguard_psi_data_audit_log.json');
      document.body.appendChild(downloadAnchor);
      downloadAnchor.click();
      downloadAnchor.remove();
      showToast(t('Registro de auditoría exportado correctamente (JSON)'));
    } catch (e) {
      showToast(t('Error al exportar'));
    }
  };

  return (
    <div className="fg-audit-container">
      {/* Header del Pipeline */}
      <div className="fg-audit-hero">
        <div className="fg-audit-badge-row">
          <span className="fg-audit-chip">
            <span className="fg-audit-pulse" />
            {t('PIPELINE DE CURACIÓN DE DATOS')} · NASA PSI
          </span>
          <span className="fg-audit-version">ESQUEMA CANÓNICO · CATÁLOGO LOCAL</span>
        </div>
        <h3>{t('Auditoría de Calidad y Registro de Limpieza')}</h3>
        <p>
          {t(
            'Limpia y normaliza los ensayos del repositorio NASA PSI en un solo esquema canónico, registrando cada corrección y distinguiendo explícitamente «no reportado» de «cero». El registro de limpieza es un entregable auditable y reutilizable.'
          )}
        </p>

        {/* Botón de exportación */}
        <div style={{ marginTop: '14px' }}>
          <button type="button" className="fg-audit-export-btn" onClick={handleExportAudit}>
            <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M7 10l5 5 5-5M12 15V3" />
            </svg>
            {t('Exportar registro de auditoría')} (JSON)
          </button>
        </div>
      </div>

      {/* Métricas de Calidad */}
      <div className="fg-audit-metrics-grid">
        <div className="fg-audit-metric-card">
          <small>{t('Ensayos en el catálogo')}</small>
          <b>{DATA_AUDIT_METRICS.rawEntries}</b>
          <span className="fg-audit-card-sub">{t('Todos los cargados')}</span>
        </div>
        <div className="fg-audit-metric-card fg-border-ok">
          <small>{t('Con O₂ o presión')}</small>
          <b style={{ color: '#25f08a' }}>{DATA_AUDIT_METRICS.curatedEntries}</b>
          <span className="fg-audit-card-sub">{t('Utilizables para similitud')}</span>
        </div>
        <div className="fg-audit-metric-card fg-border-warn">
          <small>{t('Sin O₂ ni presión')}</small>
          <b style={{ color: '#ff7a14' }}>{DATA_AUDIT_METRICS.discardedEntries}</b>
          <span className="fg-audit-card-sub">{t('Solo descriptivos (N/R)')}</span>
        </div>
        <div className="fg-audit-metric-card fg-border-blue">
          <small>{t('Con enlace a la fuente')}</small>
          <b style={{ color: '#00c2ff' }}>{DATA_AUDIT_METRICS.traceableToOriginalPaper}</b>
          <span className="fg-audit-card-sub">{t('Publicación NASA citada')}</span>
        </div>
      </div>

      {/* Regla Científica: "No reportado" vs "Cero" */}
      <div className="fg-audit-section">
        <div className="fg-audit-section-header">
          <div className="fg-audit-icon-circle">
            <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="#ff8a24" strokeWidth="2">
              <circle cx="12" cy="12" r="10" />
              <line x1="12" y1="8" x2="12" y2="12" />
              <line x1="12" y1="16" x2="12.01" y2="16" />
            </svg>
          </div>
          <div>
            <h4>{t('Honestidad Epistémica: Distinción de «No Reportado» vs «Cero»')}</h4>
            <p className="fg-audit-section-desc">
              {t(
                'Confundir un valor no reportado con cero distorsiona las inferencias físicas. La plataforma trata cada variable según su semántica física estricta:'
              )}
            </p>
          </div>
        </div>

        <div className="fg-nr-policies-grid">
          {NR_VS_ZERO_POLICIES.map((p, idx) => (
            <div key={idx} className="fg-nr-policy-card">
              <div className="fg-nr-card-header">
                <b>{t(p.parameter)}</b>
              </div>
              <div className="fg-nr-row">
                <span className="fg-tag-zero">0.00 / CERO</span>
                <p>{t(p.zeroMeaning)}</p>
              </div>
              <div className="fg-nr-row">
                <span className="fg-tag-nr">N/R / NO REPORTADO</span>
                <p>{t(p.nrMeaning)}</p>
              </div>
              <div className="fg-nr-action">
                <small>⚡ {t('Acción del modelo')}: {t(p.action)}</small>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Tabla del Log de Transformaciones */}
      <div className="fg-audit-section">
        <div className="fg-audit-section-header" style={{ justifyContent: 'space-between' }}>
          <div>
            <h4>{t('Registro de Transformación de Ensayos')} (Audit Log)</h4>
            <p className="fg-audit-section-desc">
              {t('Detalle trazable de cada parámetro original de NASA PSI convertido al estándar de la misión.')}
            </p>
          </div>
          <div className="fg-audit-filters">
            <button
              type="button"
              className={filterStatus === 'all' ? 'on' : ''}
              onClick={() => setFilterStatus('all')}
            >
              {t('Todos')} ({AUDIT_TRANSFORMATION_LOG.length})
            </button>
            <button
              type="button"
              className={filterStatus === 'normal' ? 'on' : ''}
              onClick={() => setFilterStatus('normal')}
            >
              {t('Normalizado')}
            </button>
            <button
              type="button"
              className={filterStatus === 'n/r' ? 'on' : ''}
              onClick={() => setFilterStatus('n/r')}
            >
              {t('Dato N/R')}
            </button>
            <button
              type="button"
              className={filterStatus === 'descart' ? 'on' : ''}
              onClick={() => setFilterStatus('descart')}
            >
              {t('Descartado')}
            </button>
          </div>
        </div>

        <div className="fg-audit-table-wrap">
          <table className="fg-audit-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>{t('Experimento')}</th>
                <th>{t('Dato original de NASA')}</th>
                <th>{t('Valor canónico')}</th>
                <th>{t('Tratamiento')}</th>
                <th>{t('Justificación física')}</th>
              </tr>
            </thead>
            <tbody>
              {filteredLog.map((row) => (
                <tr key={row.id}>
                  <td>
                    <span className="fg-audit-id">{row.id}</span>
                  </td>
                  <td>
                    <b style={{ color: '#e2e8f0', fontSize: '13px' }}>{row.experiment}</b>
                  </td>
                  <td>
                    <code className="fg-code-raw">{row.originalParam}</code>
                  </td>
                  <td>
                    <code className="fg-code-norm">{row.normalizedValue}</code>
                  </td>
                  <td>
                    <span className={`fg-treatment-badge status-${row.status}`}>
                      {t(row.treatment)}
                    </span>
                  </td>
                  <td style={{ fontSize: '12px', color: '#94a3b8', lineHeight: 1.45 }}>
                    {t(row.reason)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}