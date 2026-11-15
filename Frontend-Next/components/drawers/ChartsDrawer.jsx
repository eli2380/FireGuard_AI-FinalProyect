'use client';

import React from 'react';
import DataView from '@/components/views/DataView';
import { useI18n } from '@/context/I18nContext';

export default function ChartsDrawer({ isOpen, onClose }) {
  const { lang, t } = useI18n();
  const isEn = lang === 'en';

  if (!isOpen) return null;

  return (
    <div className="fs-modal-overlay">
      <div className="fs-top-bar">
        <div className="fs-bar-info">
          <span className="fs-dot" />
          <span className="fs-title">NASA PSI · {isEn ? 'Data Intelligence & Telemetry' : 'Inteligencia de Datos y Gráficas'}</span>
        </div>
        <button type="button" className="fs-close-button" onClick={onClose}>
          ✕ {isEn ? 'Close & Return to Home' : 'Cerrar y volver a Home'}
        </button>
      </div>

      <div className="fs-body-scroll">
        <DataView />
      </div>

      <style jsx>{`
        .fs-modal-overlay {
          position: fixed;
          inset: 0;
          width: 100vw;
          height: 100vh;
          background: #040814;
          z-index: 9999;
          display: flex;
          flex-direction: column;
          overflow: hidden;
          animation: fsFade 0.2s ease-out;
        }

        .fs-top-bar {
          height: 48px;
          background: rgba(6, 13, 26, 0.95);
          backdrop-filter: blur(12px);
          -webkit-backdrop-filter: blur(12px);
          border-bottom: 1px solid rgba(56, 189, 248, 0.35);
          padding: 0 24px 0 100px;
          display: flex;
          align-items: center;
          justify-content: space-between;
          flex-shrink: 0;
          z-index: 10;
        }

        .fs-bar-info {
          display: flex;
          align-items: center;
          gap: 8px;
        }

        .fs-dot {
          width: 8px;
          height: 8px;
          border-radius: 50%;
          background: #38bdf8;
          box-shadow: 0 0 8px #38bdf8;
        }

        .fs-title {
          font-size: 11px;
          font-weight: 800;
          letter-spacing: 1px;
          color: #7dd3fc;
          text-transform: uppercase;
        }

        .fs-close-button {
          background: rgba(239, 68, 68, 0.15);
          border: 1px solid rgba(239, 68, 68, 0.4);
          color: #fca5a5;
          font-size: 12px;
          font-weight: 700;
          padding: 6px 16px;
          border-radius: 8px;
          cursor: pointer;
          transition: all 0.2s;
        }

        .fs-close-button:hover {
          background: #ef4444;
          color: #ffffff;
        }

        .fs-body-scroll {
          flex: 1;
          overflow-y: auto;
          position: relative;
        }

        @keyframes fsFade {
          from {
            opacity: 0;
            transform: scale(0.99);
          }
          to {
            opacity: 1;
            transform: scale(1);
          }
        }
      `}</style>
    </div>
  );
}
