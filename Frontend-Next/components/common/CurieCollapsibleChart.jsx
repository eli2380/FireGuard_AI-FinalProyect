'use client';

import React, { useState } from 'react';
import { useI18n } from '@/context/I18nContext';

export default function CurieCollapsibleChart({ uiAction, defaultExpanded = true }) {
  const [isExpanded, setIsExpanded] = useState(defaultExpanded);
  const { t } = useI18n();

  if (!uiAction || !uiAction.data_points || uiAction.data_points.length === 0) {
    return null;
  }

  const maxPoints = uiAction.applied_filters?.exact_count_mode
    ? uiAction.data_points.length
    : Math.min(uiAction.data_points.length, 12);
  const dataPoints = uiAction.data_points.slice(0, maxPoints);
  const title = uiAction.title || 'Comparativa de Ensayos NASA';

  return (
    <div className="curie-collapsible-chart-wrapper curie-natural-enter">
      <button
        type="button"
        className={`curie-chart-toggle-header ${isExpanded ? 'expanded' : ''}`}
        onClick={() => setIsExpanded(!isExpanded)}
        title={isExpanded ? t('Ocultar') : t('Ver gráfica')}
      >
        <div className="curie-chart-toggle-left">
          <span className="chart-icon">📊</span>
          <span className="chart-title-text" title={title}>{t(title)}</span>
          <span className="chart-count-badge">{dataPoints.length} {t('datos')}</span>
        </div>

        <div className="curie-chart-toggle-btn">
          <span>{isExpanded ? t('Ocultar') : t('Ver gráfica')}</span>
          <span className="toggle-chevron">{isExpanded ? '▲' : '▼'}</span>
        </div>
      </button>

      {isExpanded && (
        <div className="curie-chart-body-expanded curie-natural-enter">
          <div className="curie-chart-bars-list">
            {dataPoints.map((dp, idx) => {
              const catLower = (dp.category || '').toLowerCase();
              const isExt = catLower.includes('extinguish') || catLower.includes('extinci') || catLower.includes('autoext') || catLower.includes('quench');
              const isSust = catLower.includes('sustain') || catLower.includes('sostenid') || catLower.includes('estable');
              const barColor = isExt ? '#ef4444' : isSust ? '#22c55e' : '#00e5ff';
              const widthPct = Math.min(Math.max((dp.value / 40) * 100, 18), 100);
              const outcomeLabel = isExt ? t('Autoextinción') : isSust ? t('Combustión Sostenida') : t(dp.category);

              const invMatch = dp.label?.match(/\(([^)]+)\)$/);
              const cleanExpName = invMatch ? dp.label.replace(/\s*\([^)]+\)$/, '').trim() : dp.label;
              const invBadge = invMatch ? invMatch[1] : null;

              return (
                <div key={idx} className="curie-chart-row">
                  <div className="curie-chart-row-header">
                    <span className="curie-chart-exp-label" title={dp.label}>
                      <span className="curie-chart-exp-name">{cleanExpName}</span>
                      {invBadge && (
                        <span className="curie-chart-inv-tag" title={`${t('Investigación')}: ${invBadge}`}>
                          {invBadge}
                        </span>
                      )}
                    </span>
                    <span className="curie-chart-outcome" style={{ color: barColor }}>
                      {outcomeLabel}
                    </span>
                  </div>

                  <div className="curie-chart-track">
                    <div
                      className="curie-chart-fill curie-animated-bar"
                      style={{ width: `${widthPct}%`, background: barColor }}
                    />
                    <span className="curie-chart-val">{dp.value}% O₂</span>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      <style jsx>{`
        .curie-collapsible-chart-wrapper {
          margin-top: 10px;
          border-radius: 12px;
          background: rgba(10, 20, 38, 0.9);
          border: 1px solid rgba(0, 229, 255, 0.3);
          overflow: hidden;
          box-shadow: 0 4px 16px rgba(0, 0, 0, 0.4);
          transition: border-color 0.2s, box-shadow 0.2s;
        }

        .curie-collapsible-chart-wrapper:hover {
          border-color: rgba(0, 229, 255, 0.5);
          box-shadow: 0 6px 20px rgba(0, 0, 0, 0.55), 0 0 15px rgba(0, 229, 255, 0.12);
        }

        .curie-chart-toggle-header {
          width: 100%;
          display: flex;
          align-items: center;
          justify-content: space-between;
          padding: 8px 12px;
          background: rgba(255, 255, 255, 0.03);
          border: none;
          cursor: pointer;
          outline: none;
          text-align: left;
          transition: background 0.2s;
          user-select: none;
        }

        .curie-chart-toggle-header:hover {
          background: rgba(0, 229, 255, 0.08);
        }

        .curie-chart-toggle-header.expanded {
          background: rgba(0, 229, 255, 0.09);
          border-bottom: 1px solid rgba(0, 229, 255, 0.2);
        }

        .curie-chart-toggle-left {
          display: flex;
          align-items: center;
          gap: 8px;
          min-width: 0;
          flex: 1;
        }

        .chart-icon {
          font-size: 13px;
          flex-shrink: 0;
        }

        .chart-title-text {
          font-size: 11.5px;
          font-weight: 700;
          color: #f1f5f9;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }

        .chart-count-badge {
          font-size: 10px;
          font-weight: 600;
          color: #38bdf8;
          background: rgba(56, 189, 248, 0.14);
          border: 1px solid rgba(56, 189, 248, 0.3);
          padding: 1px 6px;
          border-radius: 6px;
          white-space: nowrap;
          flex-shrink: 0;
        }

        .curie-chart-toggle-btn {
          display: inline-flex;
          align-items: center;
          gap: 4px;
          font-size: 11px;
          font-weight: 700;
          color: #00e5ff;
          background: rgba(0, 229, 255, 0.12);
          border: 1px solid rgba(0, 229, 255, 0.35);
          padding: 3px 8px;
          border-radius: 6px;
          flex-shrink: 0;
          transition: all 0.2s;
        }

        .curie-chart-toggle-header:hover .curie-chart-toggle-btn {
          background: rgba(0, 229, 255, 0.22);
          border-color: rgba(0, 229, 255, 0.6);
        }

        .toggle-chevron {
          font-size: 9px;
        }

        .curie-chart-body-expanded {
          padding: 10px 12px;
          background: rgba(5, 12, 26, 0.65);
        }

        .curie-chart-bars-list {
          display: flex;
          flex-direction: column;
          gap: 7px;
        }

        .curie-chart-row {
          display: flex;
          flex-direction: column;
          gap: 2px;
        }

        .curie-chart-row-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          font-size: 10.5px;
        }

        .curie-chart-exp-label {
          color: #cbd5e1;
          font-weight: 600;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
          max-width: 70%;
          display: inline-flex;
          align-items: center;
          gap: 6px;
        }

        .curie-chart-exp-name {
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }

        .curie-chart-inv-tag {
          font-size: 9px;
          font-weight: 700;
          color: #38bdf8;
          background: rgba(56, 189, 248, 0.16);
          border: 1px solid rgba(56, 189, 248, 0.4);
          padding: 1px 5px;
          border-radius: 4px;
          flex-shrink: 0;
          letter-spacing: 0.2px;
        }

        .curie-chart-outcome {
          font-size: 10px;
          font-weight: 700;
          text-transform: capitalize;
        }

        .curie-chart-track {
          position: relative;
          height: 14px;
          background: rgba(255, 255, 255, 0.06);
          border-radius: 4px;
          overflow: hidden;
          display: flex;
          align-items: center;
        }

        .curie-chart-fill {
          height: 100%;
          border-radius: 4px;
          opacity: 0.85;
          transition: width 0.6s cubic-bezier(0.16, 1, 0.3, 1);
        }

        .curie-chart-val {
          position: absolute;
          right: 6px;
          font-size: 9.5px;
          font-weight: 800;
          color: #ffffff;
          text-shadow: 0 1px 2px rgba(0, 0, 0, 0.9);
          letter-spacing: -0.2px;
        }
      `}</style>
    </div>
  );
}
