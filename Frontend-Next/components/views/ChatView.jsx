'use client';

import React, { useState, useRef, useEffect } from 'react';
import { useI18n } from '@/context/I18nContext';
import { useNavigation } from '@/context/NavigationContext';
import { chatAssistant, catalogExperiments } from '@/lib/api';
import CurieCharacter from '@/components/common/CurieCharacter';

const PROMPT_SUGGESTIONS = [
  {
    icon: '🛰️',
    text: '¿Por qué el fuego en el espacio es una esfera azul y no cónico?',
  },
  {
    icon: '❄️',
    text: '¿Qué es una "llama fría" y en qué experimento de la ISS se descubrió?',
  },
  {
    icon: '🌙',
    text: '¿Cómo reacciona un incendio con metano en la Luna a 0.16 g?',
  },
  {
    icon: '🧯',
    text: '¿Qué protocolos de extinción de fuego utiliza la NASA en naves espaciales?',
  },
  {
    icon: '🧪',
    text: '¿Cuáles son los límites críticos de oxígeno evaluados en Saffire y FLEX?',
  },
];

// Rich local knowledge base fallback for public questions
function getEnhancedBotResponse(rawText, t) {
  const s = rawText.toLowerCase().trim();

  if (/hola|buenos|saludos|hey|hi|hello/i.test(s) && s.length < 25) {
    return {
      answerable: true,
      sections: [
        {
          title: t('¡Hola! Me alegra saludarte ♡'),
          text: t(
            'Soy Curie, tu asistente de inteligencia artificial para la seguridad contra incendios en microgravedad. Estoy conectada con el catálogo científico de la NASA (FLEX, Saffire, SoFIE, BASS). ¿Qué duda o escenario espacial deseas explorar hoy?'
          ),
        },
      ],
      refs: ['flex', 'saffire'],
    };
  }

  if (/por qu[eé].*(esfera|azul|redonda|forma)/i.test(s) || /forma.*(llama|fuego)/i.test(s)) {
    return {
      answerable: true,
      sections: [
        {
          title: t('Geometría Esférica y Color Azul en Microgravedad'),
          text: t(
            'En la Tierra, el aire caliente sube por flotabilidad boyante (convección natural), arrastrando partículas de hollín incandescentes que dan forma de lágrima y luz amarilla. En microgravedad (0 g), ¡no hay flotabilidad! El oxígeno se transporta únicamente por difusión molecular esférica y uniforme. Sin flujo ascendente rápido, el combustible se quema sin formar hollín luminoso, emitiendo una suave luz azul debida a la quimioluminiscencia de radicales moleculares (CH y C₂).'
          ),
        },
        {
          title: t('Dato Clave de la Misión'),
          text: t(
            'Estas llamas consumen menos combustible por segundo pero pueden mantenerse vivas con corrientes de aire microscópicas, siendo casi invisibles a simple vista.'
          ),
        },
      ],
      refs: ['flex', 'iss'],
    };
  }

  if (/llama fr[ií]a|cool flame|fr[ií]a/i.test(s)) {
    return {
      answerable: true,
      sections: [
        {
          title: t('El Descubrimiento de las Llamas Frías (FLEX)'),
          text: t(
            'Durante el experimento FLEX en la Estación Espacial Internacional (ISS), cuando la llama visible de gotas de heptano se extinguió, los sensores detectaron que la gota seguía quemándose invisiblemente con una "llama fría" a temperaturas de 200 °C a 500 °C (frente a los 1,500 °C habituales).'
          ),
        },
        {
          title: t('Impacto para la Tierra y el Espacio'),
          text: t(
            'Este hallazgo ayuda a diseñar motores de combustión terrestre más limpios y es crítico para evitar reigniciones fantasma en naves espaciales.'
          ),
        },
      ],
      refs: ['flex'],
    };
  }

  if (/luna|lunar|0\.?16|marte|0\.?38/i.test(s)) {
    return {
      answerable: true,
      sections: [
        {
          title: t('Combustión en Gravedad Reducida (Luna 0.16 g / Marte 0.38 g)'),
          text: t(
            'En la Luna (0.16 g) existe una flotabilidad débil. La llama adopta un estado intermedio: no es perfectamente esférica como en 0 g, pero tampoco es alargada como en la Tierra. En un hábitat con metano y alto oxígeno, el fuego es peligroso porque la baja convección sobrecalienta el entorno inmediato sin alertar a los detectores convencionales.'
          ),
        },
      ],
      refs: ['saffire', 'dtc'],
    };
  }

  if (/extin|apagar|protocolo|supresi[oó]n|bombero|seguridad/i.test(s)) {
    return {
      answerable: true,
      sections: [
        {
          title: t('Protocolos de Supresión de Incendio en Naves Espaciales'),
          text: t(
            '1. Corte de flujo: Se apagan los ventiladores para detener la difusión forzada de oxígeno.\n2. Extintores de CO₂ y agua nebulizada: La NASA evita polvos químicos que dañen el soporte vital (ECLSS).\n3. Despresurización: Como medida extrema en módulos estancos, se expone la cabina al vacío del espacio.'
          ),
        },
      ],
      refs: ['saffire'],
    };
  }

  if (/saffire|cygnus/i.test(s)) {
    return {
      answerable: true,
      sections: [
        {
          title: t('Proyecto Saffire (Incendios a Gran Escala en el Espacio)'),
          text: t(
            'Saffire provocó incendios intencionales dentro de cápsulas Cygnus no tripuladas tras desacoplarse de la ISS. Evaluó telas de algodón, acrílicos PMMA y materiales de trajes espaciales con diferentes presiones y hasta 31% de oxígeno.'
          ),
        },
      ],
      refs: ['saffire'],
    };
  }

  return null;
}

export default function ChatView() {
  const { t } = useI18n();
  const { go, setSelectedExperimentIndex } = useNavigation();

  // Chat message state
  const [messages, setMessages] = useState([
    {
      role: 'u',
      text: 'Hola Curie ♡',
      time: '10:00 AM',
    },
    {
      role: 'b',
      text: '¡Hola! 👋\nSoy Curie, tu asistente científica.\n¿En qué puedo ayudarte hoy?',
      answer: null,
      time: '10:00 AM',
    },
  ]);

  const [inputVal, setInputVal] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [curieMood, setCurieMood] = useState('happy');
  const endRef = useRef(null);
  const inputRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  const getCurrentTime = () => {
    const d = new Date();
    return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  const executeSend = async (queryText) => {
    const text = (queryText || inputVal).trim();
    if (!text || isLoading) return;

    setInputVal('');
    const userMsg = {
      role: 'u',
      text,
      time: getCurrentTime(),
    };
    setMessages((prev) => [...prev, userMsg]);
    setIsLoading(true);
    setCurieMood('thinking');

    try {
      // 1) Se consulta primero al backend (chatAssistant en lib/api.js).
      //    Si el backend responde, la respuesta trae `raw`.
      // 2) Si el backend está apagado, se usan las respuestas locales de respaldo.
      const ans = await chatAssistant(text);
      const localAnswer = ans && ans.raw ? null : getEnhancedBotResponse(text, t);
      setMessages((prev) => [
        ...prev,
        {
          role: 'b',
          answer: localAnswer || ans,
          time: getCurrentTime(),
        },
      ]);
      setCurieMood('happy');
    } catch (e) {
      setMessages((prev) => [
        ...prev,
        {
          role: 'b',
          error: e.message || t('Error al procesar la respuesta'),
          time: getCurrentTime(),
        },
      ]);
      setCurieMood('happy');
    } finally {
      setIsLoading(false);
      setTimeout(() => inputRef.current?.focus(), 50);
    }
  };

  const handlePromptClick = (promptText) => {
    executeSend(promptText);
  };

  const handleResetChat = () => {
    setMessages([
      {
        role: 'u',
        text: 'Hola Curie ♡',
        time: getCurrentTime(),
      },
      {
        role: 'b',
        text: '¡Hola de nuevo! ✨ ¿Qué otra duda sobre la ciencia del fuego en el espacio quieres que exploremos?',
        answer: null,
        time: getCurrentTime(),
      },
    ]);
    setCurieMood('wink');
    setTimeout(() => setCurieMood('happy'), 1200);
  };

  return (
    <main className="view on z curie-full-tab-wrapper" id="chat">
      {/* CONTENEDOR PRINCIPAL: OCUPA TODA LA PESTAÑA CON EL TEMA FIREGUARD AI */}
      <div className="curie-chat-container">
        {/* ==============================================================
            HEADER DE LA VENTANA (FIREGUARD AI NAVY + CIAN + ORANGE)
           ============================================================== */}
        <div className="curie-header">
          <div className="curie-header-top-row">
            <div className="curie-header-brand">
              {/* Badge circular con el robot Curie que sobresale */}
              <div className="curie-header-badge-wrap">
                <div
                  className="curie-header-badge"
                  onClick={() => {
                    setCurieMood('wink');
                    setTimeout(() => setCurieMood('happy'), 1300);
                  }}
                  title="Haz clic para interactuar con Curie ♡"
                  style={{ cursor: 'pointer' }}
                >
                  <CurieCharacter type="head" size="medium" mood={curieMood} isInteractive={false} />
                </div>
              </div>

              {/* Título y subtítulo limpios */}
              <div className="curie-header-info">
                <h1 className="curie-header-title">Curie</h1>
                <span className="curie-header-subtitle">
                  {t('Tu asistente científica')} ♡
                </span>
              </div>
            </div>

            {/* Controles de ventana (minimizar y reiniciar) */}
            <div className="curie-window-controls">
              <button
                type="button"
                className="curie-win-btn"
                title={t('Minimizar')}
                onClick={() => setCurieMood('wink')}
              >
                —
              </button>
              <button
                type="button"
                className="curie-win-btn"
                title={t('Reiniciar conversación')}
                onClick={handleResetChat}
              >
                ✕
              </button>
            </div>
          </div>

          {/* Divisor en forma de onda que une el header con el fondo blanco */}
          <svg
            className="curie-header-wave"
            viewBox="0 0 960 20"
            preserveAspectRatio="none"
            fill="#ffffff"
          >
            <path d="M0 20 C140 20 180 0 280 0 C400 0 480 18 960 18 L960 20 L0 20 Z" />
          </svg>
        </div>

        {/* ==============================================================
            CUERPO DEL CHAT (LIMPIO, ELEGANTE Y ENFOCADO EN LA CONVERSACIÓN)
           ============================================================== */}
        <div className="curie-chat-body">
          {/* ESCENA INICIAL:
              Curie a la izquierda con su laptop y anillos orbitales,
              y a su lado la burbuja de saludo con su avatar */}
          <div className="curie-welcome-scene">
            <div className="curie-character-column">
              <CurieCharacter
                type="full"
                size="large"
                mood={curieMood}
                isInteractive={true}
                onClick={() => {
                  setCurieMood('wink');
                  setTimeout(() => setCurieMood('happy'), 1300);
                }}
              />
            </div>

            <div style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: '16px' }}>
              {/* Primer mensaje de usuario */}
              <div className="curie-message-row user">
                <div className="curie-bubble-user">
                  <span>Hola Curie ♡</span>
                </div>
                <div className="curie-user-avatar">
                  <svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor">
                    <circle cx="12" cy="8" r="4.5" />
                    <path d="M20 20a8 8 0 1 0-16 0" />
                  </svg>
                </div>
              </div>

              {/* Mensaje de bienvenida de Curie */}
              <div className="curie-message-row bot">
                <div className="curie-bubble-avatar">
                  <CurieCharacter type="head" size="avatar" mood={curieMood} isInteractive={false} />
                </div>
                <div className="curie-bubble-bot">
                  <p style={{ fontWeight: 700, fontSize: '16px', color: '#00e5ff' }}>¡Hola! 👋</p>
                  <p>Soy Curie, tu asistente científica de FireGuard AI.</p>
                  <p style={{ color: '#ffaa40', fontWeight: 600 }}>¿En qué puedo ayudarte hoy?</p>
                </div>
              </div>
            </div>
          </div>

          {/* FLUJO CONTINUO DE CONVERSACIÓN (MENSAJES SUBSECUENTES) */}
          {messages.slice(2).map((m, idx) => {
            const isUser = m.role === 'u';

            if (isUser) {
              return (
                <div key={idx} className="curie-message-row user">
                  <div className="curie-bubble-user">
                    <span>{m.text}</span>
                  </div>
                  <div className="curie-user-avatar">
                    <svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor">
                      <circle cx="12" cy="8" r="4.5" />
                      <path d="M20 20a8 8 0 1 0-16 0" />
                    </svg>
                  </div>
                </div>
              );
            }

            return (
              <div key={idx} className="curie-message-row bot">
                <div className="curie-bubble-avatar">
                  <CurieCharacter type="head" size="avatar" mood="happy" isInteractive={false} />
                </div>

                <div className="curie-bubble-bot">
                  {m.error && (
                    <p style={{ color: '#ff6b84', margin: 0 }}>⚠ {m.error}</p>
                  )}

                  {m.answer ? (
                    m.answer.answerable ? (
                      <>
                        {m.answer.sections.map((sec, sIdx) => (
                          <div key={sIdx} style={{ marginBottom: sIdx < m.answer.sections.length - 1 ? '10px' : 0 }}>
                            <b style={{ display: 'block', color: '#00e5ff', fontSize: '15px', marginBottom: '4px' }}>
                              {sec.title}
                            </b>
                            <p style={{ margin: 0, whiteSpace: 'pre-line' }}>{sec.text}</p>
                          </div>
                        ))}

                        {m.answer.refs && m.answer.refs.length > 0 && (
                          <div style={{ marginTop: '12px', display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
                            <span style={{ fontSize: '11px', color: '#9cb5d6', alignSelf: 'center', fontWeight: 600 }}>
                              {t('Experimentos NASA')}:
                            </span>
                            {m.answer.refs.map((id) => {
                              const exp = catalogExperiments.find((x) => x.id === id);
                              if (!exp) return null;
                              const originalIdx = catalogExperiments.findIndex((x) => x.id === id);
                              return (
                                <button
                                  key={id}
                                  type="button"
                                  className="curie-chip"
                                  style={{ padding: '3px 10px', fontSize: '11.5px', borderColor: '#00c2ff', color: '#7dd3fc' }}
                                  onClick={() => {
                                    setSelectedExperimentIndex(originalIdx >= 0 ? originalIdx : 0);
                                    go('det');
                                  }}
                                >
                                  📄 {exp.name} ({exp.facility || 'NASA'}) →
                                </button>
                              );
                            })}
                          </div>
                        )}
                      </>
                    ) : (
                      <p style={{ margin: 0 }}>
                        {t('No dispongo de evidencia experimental en el catálogo para corroborar ese escenario específico.')}
                      </p>
                    )
                  ) : (
                    <p style={{ margin: 0, whiteSpace: 'pre-line' }}>{m.text}</p>
                  )}
                </div>
              </div>
            );
          })}

          {/* INDICADOR DE CARGA / CURIE PENSANDO */}
          {isLoading && (
            <div className="curie-message-row bot">
              <div className="curie-bubble-avatar">
                <CurieCharacter type="head" size="avatar" mood="thinking" isInteractive={false} />
              </div>
              <div className="curie-bubble-bot" style={{ padding: '14px 22px' }}>
                <span style={{ fontSize: '13px', color: '#38bdf8', fontWeight: 600 }}>
                  Curie está analizando la ciencia de la NASA…
                </span>
                <div className="dots" style={{ marginTop: '8px' }}>
                  <i style={{ background: '#00e5ff' }} />
                  <i style={{ background: '#00e5ff' }} />
                  <i style={{ background: '#00e5ff' }} />
                </div>
              </div>
            </div>
          )}

          <div ref={endRef} />
        </div>

        {/* ==============================================================
            BARRA DE ENTRADA INFERIOR (FULL WIDTH, GLASS NAVY ELEGANTE)
           ============================================================== */}
        <div className="curie-input-area">
          <div className="curie-input-pill">
            {/* Ícono clip de adjunto */}
            <button
              type="button"
              className="curie-clip-btn"
              title={t('Pregunta rápida')}
              onClick={() => {
                const randomPrompt = PROMPT_SUGGESTIONS[Math.floor(Math.random() * PROMPT_SUGGESTIONS.length)];
                setInputVal(randomPrompt.text);
              }}
            >
              <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M21.44 11.05l-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48" />
              </svg>
            </button>

            {/* Input de texto con el placeholder */}
            <input
              ref={inputRef}
              className="curie-input-field"
              placeholder={t('Escribe tu mensaje…')}
              value={inputVal}
              onChange={(e) => setInputVal(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  executeSend();
                }
              }}
              disabled={isLoading}
            />

            {/* Botón circular naranja de envío con la flecha blanca */}
            <button
              type="button"
              className="curie-send-btn"
              onClick={() => executeSend()}
              disabled={isLoading || !inputVal.trim()}
              title={t('Enviar mensaje a Curie')}
            >
              <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="2.4">
                <line x1="22" y1="2" x2="11" y2="13" />
                <polygon points="22 2 15 22 11 13 2 9 22 2" fill="currentColor" stroke="none" />
              </svg>
            </button>
          </div>

          {/* Sugerencias rápidas debajo del input */}
          <div className="curie-chips-row">
            {PROMPT_SUGGESTIONS.slice(0, 4).map((sug, idx) => (
              <button
                key={idx}
                type="button"
                className="curie-chip"
                onClick={() => handlePromptClick(sug.text)}
                disabled={isLoading}
              >
                <span>{sug.icon}</span> {sug.text}
              </button>
            ))}
          </div>
        </div>
      </div>
    </main>
  );
}