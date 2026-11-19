'use client';

import React, { useState, useEffect } from 'react';

/**
 * CurieCharacter: Interactive, animated vector robot identical to the uploaded reference,
 * updated to harmonize with FireGuard AI's aerospace palette (crisp white armor, electric cyan,
 * deep space navy, and fiery orange/gold energy accents).
 */
export default function CurieCharacter({
  type = 'full', // 'full' | 'head'
  size = 'large', // 'large' | 'medium' | 'small' | 'avatar'
  mood = 'happy',
  isInteractive = true,
  onClick = null,
}) {
  const [internalMood, setInternalMood] = useState(mood);
  const [isBlinking, setIsBlinking] = useState(false);
  const [isHovered, setIsHovered] = useState(false);

  useEffect(() => {
    setInternalMood(mood);
  }, [mood]);

  // Periodic natural blinking
  useEffect(() => {
    const blinkInterval = setInterval(() => {
      setIsBlinking(true);
      setTimeout(() => setIsBlinking(false), 220);
    }, 3800);
    return () => clearInterval(blinkInterval);
  }, []);

  const handleClick = (e) => {
    if (onClick) onClick(e);
    // Playful wink and smile on click
    setInternalMood('wink');
    setTimeout(() => setInternalMood(mood), 1300);
  };

  const isHeadOnly = type === 'head';
  const scale = size === 'large' ? 1 : size === 'medium' ? 0.75 : size === 'small' ? 0.52 : 0.38;

  const viewBox = isHeadOnly ? '40 6 180 156' : '0 0 260 280';
  const width = isHeadOnly ? (size === 'avatar' ? 44 : 64) : 260 * scale;
  const height = isHeadOnly ? (size === 'avatar' ? 44 : 64) : 280 * scale;

  const currentEyeState = isBlinking ? 'blink' : isHovered ? 'happy' : internalMood;

  return (
    <div
      className={`curie-robot-wrap ${isInteractive ? 'interactive' : ''}`}
      onClick={isInteractive ? handleClick : undefined}
      onMouseEnter={() => isInteractive && setIsHovered(true)}
      onMouseLeave={() => isInteractive && setIsHovered(false)}
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        justifyContent: 'center',
        cursor: isInteractive ? 'pointer' : 'default',
        userSelect: 'none',
      }}
      title="Margaret Hamilton · Asistente de IA FireGuard"
    >
      <svg
        width={width}
        height={height}
        viewBox={viewBox}
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        className="curie-svg"
      >
        <defs>
          {/* Gradients harmonized with FireGuard AI */}
          <linearGradient id="curieBodyGrad" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#ffffff" />
            <stop offset="65%" stopColor="#f0f5fc" />
            <stop offset="100%" stopColor="#d3e2f5" />
          </linearGradient>

          <linearGradient id="curieEarGrad" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#00c2ff" />
            <stop offset="50%" stopColor="#164e8a" />
            <stop offset="100%" stopColor="#0a1d38" />
          </linearGradient>

          <linearGradient id="curieEarRing" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#7dd3fc" />
            <stop offset="100%" stopColor="#0284c7" />
          </linearGradient>

          <linearGradient id="curieVisorGrad" x1="0%" y1="0%" x2="0%" y2="100%">
            <stop offset="0%" stopColor="#08101f" />
            <stop offset="60%" stopColor="#050a14" />
            <stop offset="100%" stopColor="#02050a" />
          </linearGradient>

          <linearGradient id="curieVisorGlass" x1="0%" y1="0%" x2="100%" y2="50%">
            <stop offset="0%" stopColor="#38bdf8" stopOpacity="0.32" />
            <stop offset="40%" stopColor="#ffffff" stopOpacity="0.12" />
            <stop offset="100%" stopColor="#ffffff" stopOpacity="0" />
          </linearGradient>

          <linearGradient id="curieLaptopGrad" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#142642" />
            <stop offset="100%" stopColor="#091322" />
          </linearGradient>

          {/* Glowing Filters */}
          <filter id="curieGlow" x="-30%" y="-30%" width="160%" height="160%">
            <feGaussianBlur stdDeviation="3.5" result="blur" />
            <feMerge>
              <feMergeNode in="blur" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>

          <filter id="curieStrongGlow" x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur stdDeviation="5" result="blur" />
            <feMerge>
              <feMergeNode in="blur" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>

          <filter id="curieSoftShadow" x="-20%" y="-20%" width="140%" height="140%">
            <feDropShadow dx="0" dy="8" stdDeviation="10" floodColor="#040b18" floodOpacity="0.45" />
          </filter>
        </defs>

        {!isHeadOnly && (
          <ellipse cx="130" cy="268" rx="64" ry="9" fill="#040b18" opacity="0.35" />
        )}

        <g className={!isHeadOnly ? 'curie-float-group' : ''}>
          {/* Back Glowing Orbital Ring */}
          {!isHeadOnly && (
            <g className="curie-orbital-back">
              <ellipse
                cx="130"
                cy="188"
                rx="105"
                ry="32"
                transform="rotate(-13 130 188)"
                fill="none"
                stroke="#00c2ff"
                strokeWidth="2.5"
                strokeDasharray="6 3"
                opacity="0.75"
                filter="url(#curieGlow)"
              />
            </g>
          )}

          {/* ROBOT TORSO & ARMS */}
          {!isHeadOnly && (
            <g className="curie-torso" filter="url(#curieSoftShadow)">
              {/* Neck collar */}
              <path
                d="M106 142 C106 138 154 138 154 142 L150 156 C150 159 110 159 110 156 Z"
                fill="#0284c7"
              />

              {/* Torso main plate */}
              <path
                d="M94 154 C82 168 85 218 90 236 C94 246 166 246 170 236 C175 218 178 168 166 154 C152 149 108 149 94 154 Z"
                fill="url(#curieBodyGrad)"
                stroke="#b9d0ec"
                strokeWidth="2"
              />

              {/* Armor contours */}
              <path d="M96 168 C92 186 94 216 98 230" stroke="#9bbadc" strokeWidth="1.6" fill="none" />
              <path d="M164 168 C168 186 166 216 162 230" stroke="#9bbadc" strokeWidth="1.6" fill="none" />

              {/* ATOM SYMBOL ON CHEST (Cyan core & Gold orbits) */}
              <g transform="translate(130, 185) scale(0.65)" filter="url(#curieGlow)">
                <circle cx="0" cy="0" r="4" fill="#00e5ff" />
                <ellipse cx="0" cy="0" rx="20" ry="7.5" fill="none" stroke="#00c2ff" strokeWidth="2.2" />
                <ellipse cx="0" cy="0" rx="20" ry="7.5" transform="rotate(60)" fill="none" stroke="#ff9a3a" strokeWidth="2.2" />
                <ellipse cx="0" cy="0" rx="20" ry="7.5" transform="rotate(120)" fill="none" stroke="#00c2ff" strokeWidth="2.2" />
              </g>

              {/* Arms holding laptop */}
              <g className="curie-left-arm">
                <circle cx="78" cy="166" r="14" fill="#0284c7" />
                <circle cx="78" cy="166" r="9" fill="url(#curieBodyGrad)" />
                <path
                  d="M72 174 C62 196 66 220 84 224 C90 226 95 216 88 206 C80 196 79 184 82 176 Z"
                  fill="url(#curieBodyGrad)"
                  stroke="#b9d0ec"
                  strokeWidth="1.5"
                />
                <ellipse cx="94" cy="226" rx="8" ry="7" fill="#0369a1" />
              </g>

              <g className="curie-right-arm">
                <circle cx="182" cy="166" r="14" fill="#0284c7" />
                <circle cx="182" cy="166" r="9" fill="url(#curieBodyGrad)" />
                <path
                  d="M188 174 C198 196 194 220 176 224 C170 226 165 216 172 206 C180 196 181 184 178 176 Z"
                  fill="url(#curieBodyGrad)"
                  stroke="#b9d0ec"
                  strokeWidth="1.5"
                />
                <ellipse cx="166" cy="226" rx="8" ry="7" fill="#0369a1" />
              </g>

              {/* SCIENTIFIC LAPTOP / TABLET */}
              <g className="curie-tablet" transform="translate(130, 224)">
                <rect
                  x="-36"
                  y="-26"
                  width="72"
                  height="48"
                  rx="8"
                  fill="url(#curieLaptopGrad)"
                  stroke="#0284c7"
                  strokeWidth="2"
                  transform="rotate(6)"
                />
                <path
                  d="M-36 20 L36 28 L32 35 L-40 27 Z"
                  fill="#091426"
                  stroke="#17345b"
                  strokeWidth="1"
                />
                {/* Glowing atom on back of laptop */}
                <g transform="translate(0, -2) rotate(6) scale(0.52)" filter="url(#curieStrongGlow)">
                  <circle cx="0" cy="0" r="3.5" fill="#ffaa40" />
                  <ellipse cx="0" cy="0" rx="19" ry="7" fill="none" stroke="#00e5ff" strokeWidth="2.2" />
                  <ellipse cx="0" cy="0" rx="19" ry="7" transform="rotate(60)" fill="none" stroke="#ff7a14" strokeWidth="2.2" />
                  <ellipse cx="0" cy="0" rx="19" ry="7" transform="rotate(120)" fill="none" stroke="#00e5ff" strokeWidth="2.2" />
                </g>
              </g>
            </g>
          )}

          {/* Front Glowing Orbital Ring (FireGuard Flame Orange / Cyan dual ring) */}
          {!isHeadOnly && (
            <g className="curie-orbital-front">
              <path
                d="M26 195 C45 220 205 230 236 175"
                fill="none"
                stroke="#00e5ff"
                strokeWidth="3.2"
                strokeLinecap="round"
                filter="url(#curieGlow)"
              />
              <circle cx="218" cy="186" r="3.5" fill="#ffaa40" filter="url(#curieStrongGlow)" />
            </g>
          )}

          {/* HEAD & HELMET */}
          <g className="curie-head" filter="url(#curieSoftShadow)">
            {/* Top Antenna stalk & sphere with Cyan beacon */}
            <rect x="127" y="14" width="6" height="24" rx="3" fill="#0284c7" />
            <circle cx="130" cy="12" r="7.5" fill="url(#curieBodyGrad)" stroke="#0369a1" strokeWidth="2" />
            <circle cx="130" cy="12" r="3.5" fill="#00e5ff" filter="url(#curieGlow)" />

            {/* Left Ear Muff */}
            <g className="curie-ear-left">
              <rect x="52" y="70" width="18" height="42" rx="9" fill="url(#curieEarGrad)" />
              <ellipse cx="61" cy="91" rx="8" ry="17" fill="url(#curieEarRing)" />
              <ellipse cx="61" cy="91" rx="4.5" ry="11" fill="#081b36" />
              <circle cx="61" cy="91" r="3" fill="#00e5ff" filter="url(#curieGlow)" />
            </g>

            {/* Right Ear Muff */}
            <g className="curie-ear-right">
              <rect x="190" y="70" width="18" height="42" rx="9" fill="url(#curieEarGrad)" />
              <ellipse cx="199" cy="91" rx="8" ry="17" fill="url(#curieEarRing)" />
              <ellipse cx="199" cy="91" rx="4.5" ry="11" fill="#081b36" />
              <circle cx="199" cy="91" r="3" fill="#00e5ff" filter="url(#curieGlow)" />
            </g>

            {/* Helmet Dome */}
            <path
              d="M66 94 C66 48 94 32 130 32 C166 32 194 48 194 94 C194 134 166 148 130 148 C94 148 66 134 66 94 Z"
              fill="url(#curieBodyGrad)"
              stroke="#b9d0ec"
              strokeWidth="2.2"
            />

            {/* Helmet Highlight */}
            <path
              d="M86 46 C102 38 126 36 138 36 C144 36 112 40 96 52 C88 58 84 66 84 66 C84 66 82 50 86 46 Z"
              fill="#ffffff"
              opacity="0.85"
            />

            {/* Visor Mask */}
            <rect
              x="78"
              y="60"
              width="104"
              height="68"
              rx="34"
              fill="url(#curieVisorGrad)"
              stroke="#0ea5e9"
              strokeWidth="2"
            />

            {/* Visor Glass Reflection */}
            <path
              d="M84 76 C106 64 154 64 176 76 C168 84 142 88 114 88 C94 88 86 82 84 76 Z"
              fill="url(#curieVisorGlass)"
            />

            {/* EYES & BLUSH */}
            <g className="curie-eyes-group">
              {/* Warm energetic blush marks */}
              <g className="curie-blush" opacity={isHovered ? '0.95' : '0.75'} filter="url(#curieGlow)">
                <line x1="91" y1="106" x2="88" y2="114" stroke="#ff7a2e" strokeWidth="2.2" strokeLinecap="round" />
                <line x1="95" y1="106" x2="92" y2="114" stroke="#ff7a2e" strokeWidth="2.2" strokeLinecap="round" />
                <line x1="99" y1="106" x2="96" y2="114" stroke="#ff7a2e" strokeWidth="2.2" strokeLinecap="round" />

                <line x1="161" y1="106" x2="164" y2="114" stroke="#ff7a2e" strokeWidth="2.2" strokeLinecap="round" />
                <line x1="165" y1="106" x2="168" y2="114" stroke="#ff7a2e" strokeWidth="2.2" strokeLinecap="round" />
                <line x1="169" y1="106" x2="172" y2="114" stroke="#ff7a2e" strokeWidth="2.2" strokeLinecap="round" />
              </g>

              {currentEyeState === 'blink' ? (
                <g filter="url(#curieStrongGlow)">
                  <line x1="96" y1="92" x2="120" y2="92" stroke="#00e5ff" strokeWidth="4.5" strokeLinecap="round" />
                  <line x1="140" y1="92" x2="164" y2="92" stroke="#00e5ff" strokeWidth="4.5" strokeLinecap="round" />
                </g>
              ) : currentEyeState === 'wink' ? (
                <g filter="url(#curieStrongGlow)">
                  <path
                    d="M96 97 C100 83 116 83 120 97"
                    fill="none"
                    stroke="#00f0ff"
                    strokeWidth="5"
                    strokeLinecap="round"
                  />
                  <line x1="140" y1="93" x2="164" y2="93" stroke="#00e5ff" strokeWidth="4.5" strokeLinecap="round" />
                </g>
              ) : currentEyeState === 'thinking' ? (
                <g filter="url(#curieStrongGlow)">
                  <circle cx="108" cy="90" r="10" fill="none" stroke="#00e5ff" strokeWidth="4" />
                  <circle cx="110" cy="88" r="4" fill="#ffffff" />
                  <circle cx="152" cy="90" r="10" fill="none" stroke="#00e5ff" strokeWidth="4" />
                  <circle cx="154" cy="88" r="4" fill="#ffffff" />
                </g>
              ) : (
                <g filter="url(#curieStrongGlow)">
                  {/* Left smiling crescent eye */}
                  <path
                    d="M96 96 C100 81 116 81 120 96"
                    fill="none"
                    stroke="#00e5ff"
                    strokeWidth="5.5"
                    strokeLinecap="round"
                  />
                  <path
                    d="M98 94 C102 83 114 83 118 94"
                    fill="none"
                    stroke="#ffffff"
                    strokeWidth="2.2"
                    strokeLinecap="round"
                  />

                  {/* Right smiling crescent eye */}
                  <path
                    d="M140 96 C144 81 160 81 164 96"
                    fill="none"
                    stroke="#00e5ff"
                    strokeWidth="5.5"
                    strokeLinecap="round"
                  />
                  <path
                    d="M142 94 C146 83 158 83 162 94"
                    fill="none"
                    stroke="#ffffff"
                    strokeWidth="2.2"
                    strokeLinecap="round"
                  />
                </g>
              )}
            </g>
          </g>

          {/* SPARKLES (Cyan & Warm gold stars) */}
          <g className="curie-sparkles" filter="url(#curieStrongGlow)">
            <path
              d="M196 28 Q202 28 202 22 Q202 28 208 28 Q202 28 202 34 Q202 28 196 28 Z"
              fill="#00e5ff"
              className="curie-star-pulse"
            />
            <path
              d="M44 140 Q49 140 49 135 Q49 140 54 140 Q49 140 49 145 Q49 140 44 140 Z"
              fill="#ffaa40"
              className="curie-star-pulse"
              style={{ animationDelay: '0.6s' }}
            />
            <path
              d="M216 235 Q220 235 220 231 Q220 235 224 235 Q220 235 220 239 Q220 235 216 235 Z"
              fill="#38bdf8"
              className="curie-star-pulse"
              style={{ animationDelay: '1.2s' }}
            />
          </g>
        </g>
      </svg>
    </div>
  );
}
