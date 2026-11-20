'use client';

import React, { useEffect } from 'react';
import { useNavigation } from '@/context/NavigationContext';

export default function MarieCurieAgent() {
  const { go } = useNavigation();

  // Escuchar eventos globales para abrir y consultar a Margaret desde cualquier botón de la app
  useEffect(() => {
    const handleCurieAskEvent = (e) => {
      const prompt = e.detail?.prompt || e.detail?.text;
      const preserveCatalog = Boolean(e.detail?.preserveCatalog);
      const isConsultation = Boolean(e.detail?.isConsultation);
      if (prompt && typeof window !== 'undefined') {
        sessionStorage.setItem('fg_curie_prompt', prompt);
        if (preserveCatalog || isConsultation) {
          sessionStorage.setItem('fg_curie_preserve_catalog', 'true');
        }
      }
      go('chat');
    };

    window.addEventListener('curie:open-and-ask', handleCurieAskEvent);
    window.addEventListener('curie:ask', handleCurieAskEvent);

    return () => {
      window.removeEventListener('curie:open-and-ask', handleCurieAskEvent);
      window.removeEventListener('curie:ask', handleCurieAskEvent);
    };
  }, [go]);

  const handleOpenChat = () => {
    go('chat');
  };

  const currentBotAvatar = '/assets/Margaret_Saludando.gif';

  return (
    <>
      {/* Botón Flotante Redondo de Margaret Hamilton */}
      <button
        type="button"
        className="curie-floating-orb"
        aria-label="Consultar a Margaret Hamilton"
        onClick={handleOpenChat}
        title="Margaret Hamilton · Asistente Científica de la NASA (Haz clic para abrir el chat)"
      >
        <div className="curie-avatar-circle">
          <img
            src={currentBotAvatar}
            alt="Margaret Hamilton"
            className="curie-avatar-img"
          />
          <span className="curie-pulse-dot" />
        </div>
      </button>

      <style jsx>{`
        .curie-floating-orb {
          position: fixed;
          bottom: 24px;
          right: 28px;
          z-index: 99990;
          width: 68px;
          height: 68px;
          padding: 0;
          margin: 0;
          border: none;
          background: transparent;
          cursor: pointer;
          outline: none;
          border-radius: 50%;
          display: flex;
          align-items: center;
          justify-content: center;
          user-select: none;
          transition: transform 0.3s cubic-bezier(0.16, 1, 0.3, 1);
          animation: floatCurieMascot 4s ease-in-out infinite;
        }

        @keyframes floatCurieMascot {
          0%, 100% {
            transform: translateY(0);
          }
          50% {
            transform: translateY(-5px);
          }
        }

        .curie-floating-orb:hover {
          transform: translateY(-4px) scale(1.08);
        }

        .curie-floating-orb:active {
          transform: translateY(0) scale(0.96);
        }

        .curie-avatar-circle {
          position: relative;
          width: 62px;
          height: 62px;
          border-radius: 50%;
          border: 2px solid #00f0ff;
          box-shadow: 0 0 16px rgba(0, 240, 255, 0.5), inset 0 0 10px rgba(0, 240, 255, 0.3);
          background: radial-gradient(circle, #081228 0%, #030712 100%);
          display: flex;
          align-items: center;
          justify-content: center;
          overflow: hidden;
          transition: all 0.3s ease;
        }

        .curie-floating-orb:hover .curie-avatar-circle {
          border-color: #38bdf8;
          box-shadow: 0 0 24px rgba(0, 240, 255, 0.8), inset 0 0 14px rgba(0, 240, 255, 0.5);
        }

        .curie-avatar-img {
          width: 100%;
          height: 100%;
          object-fit: cover;
          object-position: top center;
          border-radius: 50%;
          pointer-events: none;
        }

        .curie-pulse-dot {
          position: absolute;
          bottom: 2px;
          right: 2px;
          width: 12px;
          height: 12px;
          border-radius: 50%;
          background: #10b981;
          border: 2px solid #040817;
          box-shadow: 0 0 8px #10b981;
        }
      `}</style>
    </>
  );
}
