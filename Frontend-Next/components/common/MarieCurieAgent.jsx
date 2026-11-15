'use client';

import React, { useState } from 'react';
import CurieAssistantCockpit from './CurieAssistantCockpit';

export default function MarieCurieAgent({ onOpenDrawer, activeDrawer = null }) {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <>
      {/* Botón flotante de diseño básico de la IA (cuando está cerrado) */}
      {!isOpen && (
        <aside
          className="curie-floating-launcher"
          aria-label="Marie Curie Asistente de IA"
          onClick={() => setIsOpen(true)}
          title="Marie Curie · IA Científica de la NASA (Haz clic para chatear)"
        >
          {/* Halo holográfico orbital */}
          <div className="curie-launcher-halo" />

          {/* Orbe con icono de Curie */}
          <div className="curie-launcher-orb">
            <span className="curie-orb-icon">⚡</span>
            <span className="curie-pulse-dot" />
          </div>

          {/* Etiqueta y estado básico */}
          <div className="curie-launcher-info">
            <div className="curie-launcher-title-row">
              <span className="curie-launcher-name">Curie-X</span>
              <span className="curie-launcher-badge">NASA PSI</span>
            </div>
            <span className="curie-launcher-subtitle">IA Científica &bull; Voz Activa</span>
          </div>

          {/* Mini tooltip invitando al usuario a presionar */}
          <div className="curie-launcher-bubble">
            <span>¡Consúltame! 👋</span>
          </div>
        </aside>
      )}

      {/* Ventana modal / Cockpit completo cuando se presiona */}
      {isOpen && (
        <div
          className="curie-modal-backdrop"
          onClick={(e) => {
            if (e.target === e.currentTarget) setIsOpen(false);
          }}
        >
          <div className="curie-modal-window">
            <CurieAssistantCockpit isModal={true} onClose={() => setIsOpen(false)} />
          </div>
        </div>
      )}

      <style jsx>{`
        /* Botón flotante básico de la IA */
        .curie-floating-launcher {
          position: fixed;
          bottom: 24px;
          right: 28px;
          z-index: 99990;
          display: flex;
          align-items: center;
          gap: 12px;
          background: rgba(13, 21, 39, 0.94);
          border: 1px solid rgba(56, 189, 248, 0.5);
          box-shadow: 0 8px 32px rgba(0, 0, 0, 0.6), 0 0 20px rgba(56, 189, 248, 0.25);
          backdrop-filter: blur(12px);
          padding: 8px 16px 8px 10px;
          border-radius: 9999px;
          cursor: pointer;
          user-select: none;
          transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
          font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
        }

        .curie-floating-launcher:hover {
          transform: translateY(-3px) scale(1.03);
          border-color: #38bdf8;
          box-shadow: 0 12px 36px rgba(0, 0, 0, 0.7), 0 0 28px rgba(56, 189, 248, 0.45);
        }

        .curie-launcher-halo {
          position: absolute;
          inset: -3px;
          border-radius: 9999px;
          background: radial-gradient(circle, rgba(56, 189, 248, 0.4) 0%, transparent 70%);
          z-index: -1;
          pointer-events: none;
          animation: launcherPulse 2.5s infinite alternate;
        }

        @keyframes launcherPulse {
          0% { opacity: 0.4; transform: scale(0.98); }
          100% { opacity: 0.9; transform: scale(1.04); }
        }

        .curie-launcher-orb {
          width: 44px;
          height: 44px;
          border-radius: 50%;
          background: radial-gradient(circle at 35% 35%, #38bdf8 0%, #0284c7 65%, #0369a1 100%);
          display: flex;
          align-items: center;
          justify-content: center;
          position: relative;
          box-shadow: 0 0 16px rgba(56, 189, 248, 0.4);
          flex-shrink: 0;
        }

        .curie-orb-icon {
          font-size: 20px;
          color: #fff;
          filter: drop-shadow(0 0 4px #00e5ff);
        }

        .curie-pulse-dot {
          position: absolute;
          bottom: 1px;
          right: 1px;
          width: 10px;
          height: 10px;
          background: #22c55e;
          border: 2px solid #0d1527;
          border-radius: 50%;
          box-shadow: 0 0 6px #22c55e;
          animation: dotBlink 1.8s infinite;
        }

        @keyframes dotBlink {
          0%, 100% { opacity: 1; transform: scale(1); }
          50% { opacity: 0.6; transform: scale(0.85); }
        }

        .curie-launcher-info {
          display: flex;
          flex-direction: column;
          gap: 2px;
        }

        .curie-launcher-title-row {
          display: flex;
          align-items: center;
          gap: 6px;
        }

        .curie-launcher-name {
          font-weight: 800;
          font-size: 14.5px;
          color: #f8fafc;
          letter-spacing: -0.3px;
        }

        .curie-launcher-badge {
          background: rgba(56, 189, 248, 0.2);
          color: #38bdf8;
          border: 1px solid rgba(56, 189, 248, 0.4);
          font-size: 9.5px;
          padding: 1px 5px;
          border-radius: 4px;
          font-weight: 700;
        }

        .curie-launcher-subtitle {
          font-size: 11px;
          color: #94a3b8;
          font-weight: 500;
        }

        .curie-launcher-bubble {
          position: absolute;
          top: -30px;
          right: 10px;
          background: #0284c7;
          color: #fff;
          font-size: 11px;
          font-weight: 700;
          padding: 3px 8px;
          border-radius: 6px;
          white-space: nowrap;
          box-shadow: 0 4px 12px rgba(0, 0, 0, 0.4);
          pointer-events: none;
          animation: floatBubble 2s infinite ease-in-out;
        }

        .curie-launcher-bubble::after {
          content: '';
          position: absolute;
          bottom: -4px;
          right: 16px;
          border-width: 4px 4px 0 4px;
          border-style: solid;
          border-color: #0284c7 transparent transparent transparent;
        }

        @keyframes floatBubble {
          0%, 100% { transform: translateY(0); }
          50% { transform: translateY(-4px); }
        }

        /* Modal Overlay cuando está abierto */
        .curie-modal-backdrop {
          position: fixed;
          inset: 0;
          background: rgba(7, 11, 20, 0.82);
          backdrop-filter: blur(8px);
          z-index: 99999;
          display: flex;
          align-items: center;
          justify-content: center;
          padding: 16px;
          animation: backdropFade 0.25s ease-out;
        }

        @keyframes backdropFade {
          from { opacity: 0; }
          to { opacity: 1; }
        }

        .curie-modal-window {
          animation: windowPop 0.3s cubic-bezier(0.16, 1, 0.3, 1);
          display: flex;
          justify-content: center;
          align-items: center;
        }

        @keyframes windowPop {
          from { opacity: 0; transform: scale(0.94) translateY(12px); }
          to { opacity: 1; transform: scale(1) translateY(0); }
        }
      `}</style>
    </>
  );
}
