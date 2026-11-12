import React from 'react';

export const Header: React.FC = () => {
  return (
    <header className="tb2">
      {/* Bloque izquierdo: corte diagonal (union con el logo NASA) + logo + rayas + escalon naranja */}
      <div className="hd-l">
        <svg viewBox="140 8.5 533 92" width="533" height="92" aria-hidden="true">
          <defs>
            <linearGradient id="hdOrL" x1="140" y1="0" x2="673" y2="0" gradientUnits="userSpaceOnUse">
              <stop offset="0" stopColor="#ff8a2a" stopOpacity=".9" />
              <stop offset=".3" stopColor="#ff7a14" stopOpacity=".75" />
              <stop offset="1" stopColor="#ff8a24" />
            </linearGradient>
            <linearGradient id="hdTopOr" x1="140" y1="0" x2="280" y2="0" gradientUnits="userSpaceOnUse">
              <stop offset="0" stopColor="#ff8a2a" stopOpacity=".9" />
              <stop offset="1" stopColor="#ff8a2a" stopOpacity="0" />
            </linearGradient>
            <linearGradient id="hdStripe" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0" stopColor="#27324a" />
              <stop offset="1" stopColor="#1a2438" />
            </linearGradient>
            <filter id="hdGlowL" x="-10%" y="-300%" width="120%" height="700%">
              <feGaussianBlur stdDeviation="3.2" />
            </filter>
          </defs>
          {/* relleno oscuro del panel a partir del corte diagonal */}
          <path d="M140 8.5 H673 V100.5 H206 Z" fill="#04070d" />
          {/* linea superior */}
          <path d="M140 9.2 H673" fill="none" stroke="#6f7889" strokeWidth="1.2" />
          <path d="M140 9.2 H280" fill="none" stroke="url(#hdTopOr)" strokeWidth="1.4" />
          {/* linea inferior gris en el hueco del escalon */}
          <path d="M635 99.8 H673" fill="none" stroke="#343e50" strokeWidth="1" />
          {/* linea naranja desde el corte diagonal (linea negra junto al logo NASA) + inferior + escalon */}
          <path
            d="M140 9.2 L206 99.8 H635 Q638 99.8 640 97.4 L667 57.6 Q669.4 54.5 673 54.5"
            fill="none"
            stroke="#ff7a14"
            strokeWidth="4.5"
            opacity=".5"
            filter="url(#hdGlowL)"
          />
          <path
            d="M140 9.2 L206 99.8 H635 Q638 99.8 640 97.4 L667 57.6 Q669.4 54.5 673 54.5"
            fill="none"
            stroke="url(#hdOrL)"
            strokeWidth="1.4"
          />
          <g transform="translate(0 10)">
            {/* corte diagonal + linea interna */}
            <path d="M484 25 L506 56" fill="none" stroke="#3a4659" strokeWidth="1" opacity=".9" />
            <path d="M502 68 L512 60 M521 59.5 H637" fill="none" stroke="#2f394c" strokeWidth="1" opacity=".95" />
            {/* rayas inclinadas */}
            <g fill="url(#hdStripe)">
              <path d="M574 39 H589 L577 54 H562 Z" />
              <path d="M595 39 H610 L598 54 H583 Z" />
              <path d="M616 39 H631 L619 54 H604 Z" />
              <path d="M637 39 H652 L640 54 H625 Z" />
            </g>
          </g>
        </svg>
        <div className="hd-brand">
          <b>FIREGUARD</b>
          <span>AI</span>
        </div>
      </div>

      {/* Bloque central elastico: solo lineas horizontales */}
      <div className="hd-m">
        <svg viewBox="0 8.5 100 92" preserveAspectRatio="none" aria-hidden="true">
          <defs>
            <linearGradient id="hdMOr" x1="0" y1="0" x2="100" y2="0" gradientUnits="userSpaceOnUse">
              <stop offset="0" stopColor="#ff8a24" />
              <stop offset=".45" stopColor="#ff7e1a" stopOpacity=".9" />
              <stop offset=".92" stopColor="#5b6578" />
              <stop offset="1" stopColor="#5b6578" />
            </linearGradient>
            <linearGradient id="hdMGl" x1="0" y1="0" x2="100" y2="0" gradientUnits="userSpaceOnUse">
              <stop offset="0" stopColor="#ff7a14" />
              <stop offset=".6" stopColor="#ff7a14" stopOpacity=".5" />
              <stop offset=".9" stopColor="#ff7a14" stopOpacity="0" />
            </linearGradient>
            <filter id="hdGlowM" x="-5%" y="-300%" width="110%" height="700%">
              <feGaussianBlur stdDeviation="3.2" />
            </filter>
          </defs>
          <rect x="0" y="8.5" width="100" height="92" fill="#04070d" />
          <line x1="0" y1="9.2" x2="100" y2="9.2" stroke="#6f7889" strokeWidth="1.2" vectorEffect="non-scaling-stroke" />
          <line x1="0" y1="99.8" x2="100" y2="99.8" stroke="#343e50" strokeWidth="1" vectorEffect="non-scaling-stroke" />
          <line
            className="or"
            x1="0"
            y1="54.5"
            x2="100"
            y2="54.5"
            stroke="url(#hdMGl)"
            strokeWidth="4.5"
            opacity=".6"
            filter="url(#hdGlowM)"
            vectorEffect="non-scaling-stroke"
          />
          <line
            className="or"
            x1="0"
            y1="54.5"
            x2="100"
            y2="54.5"
            stroke="url(#hdMOr)"
            strokeWidth="1.4"
            vectorEffect="non-scaling-stroke"
          />
        </svg>
      </div>

      {/* Bloque derecho: estado + campana + flecha */}
      <div className="hd-r">
        <svg viewBox="0 8.5 311 92" width="311" height="92" aria-hidden="true">
          <defs>
            <linearGradient id="hdInR" x1="18" y1="0" x2="72" y2="0" gradientUnits="userSpaceOnUse">
              <stop offset="0" stopColor="#5b6578" />
              <stop offset="1" stopColor="#5b6578" stopOpacity="0" />
            </linearGradient>
            <linearGradient id="hdCornerR" x1="140" y1="0" x2="311" y2="0" gradientUnits="userSpaceOnUse">
              <stop offset="0" stopColor="#ff7a14" stopOpacity="0" />
              <stop offset=".7" stopColor="#ff7a14" stopOpacity=".85" />
              <stop offset="1" stopColor="#ff8a24" />
            </linearGradient>
            <filter id="hdGlowR" x="-20%" y="-60%" width="140%" height="220%">
              <feGaussianBlur stdDeviation="3.2" />
            </filter>
          </defs>
          <rect x="0" y="8.5" width="311" height="92" fill="#04070d" />
          <path d="M0 9.2 H311" fill="none" stroke="#6f7889" strokeWidth="1.2" />
          <path d="M0 99.8 H311" fill="none" stroke="#343e50" strokeWidth="1" />
          {/* brillo naranja del borde inferior derecho */}
          <path d="M140 99.8 H311" fill="none" stroke="#ff7a14" strokeWidth="4.5" opacity=".55" filter="url(#hdGlowR)" />
          <path d="M140 99.8 H311" fill="none" stroke="url(#hdCornerR)" strokeWidth="1.4" />
          <g transform="translate(0 10)">
            {/* escalon gris y linea interna */}
            <path d="M0 44.5 H0.5 L18 26.5" fill="none" stroke="#5b6578" strokeWidth="1.2" />
            <path d="M18 26.5 H72" fill="none" stroke="url(#hdInR)" strokeWidth="1" />
            {/* punto de estado */}
            <circle cx="75" cy="44" r="9" fill="#25f08a" opacity=".28" filter="url(#hdGlowR)" />
            <circle cx="75" cy="44" r="6" fill="#25f08a" />
            {/* separador */}
            <line x1="203.5" y1="32" x2="203.5" y2="55" stroke="#ffffff3d" strokeWidth="1" />
            {/* campana */}
            <g
              transform="translate(227 30)"
              fill="none"
              stroke="#e8eef8"
              strokeWidth="1.5"
              strokeLinecap="round"
              strokeLinejoin="round"
            >
              <path d="M10 2.2 C5.4 2.2 3.6 6 3.6 9.6 V13.8 L1.4 17.6 H18.6 L16.4 13.8 V9.6 C16.4 6 14.6 2.2 10 2.2 Z" />
              <path d="M10 2.2 V0.8" />
              <path d="M7.6 20.2 C8 21.4 8.9 22.1 10 22.1 C11.1 22.1 12 21.4 12.4 20.2" />
            </g>
            {/* flecha */}
            <path
              d="M266 41 L272 47 L278 41"
              fill="none"
              stroke="#e8eef8"
              strokeWidth="1.5"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </g>
        </svg>
        <span className="hd-st">Sistema en línea</span>
      </div>
    </header>
  );
};
