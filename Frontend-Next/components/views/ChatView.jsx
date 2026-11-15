'use client';

import React, { useState, useRef, useEffect } from 'react';
import { useI18n } from '@/context/I18nContext';
import { useNavigation } from '@/context/NavigationContext';
import { chatAssistant, catalogExperiments, initAssistantSession, getApiUrl } from '@/lib/api';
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

// Helper para procesar formato markdown enriquecido en las respuestas del bot
function renderInlineMarkdown(str) {
  if (!str) return null;
  const parts = [];
  let remaining = str;
  let key = 0;
  while (remaining.length > 0) {
    const boldMatch = remaining.match(/^(.*?)\*\*(.+?)\*\*(.*)$/s);
    if (boldMatch) {
      if (boldMatch[1]) parts.push(<span key={key++}>{boldMatch[1]}</span>);
      parts.push(<strong key={key++} style={{ color: '#00e5ff' }}>{boldMatch[2]}</strong>);
      remaining = boldMatch[3];
      continue;
    }
    const codeMatch = remaining.match(/^(.*?)`(.+?)`(.*)$/s);
    if (codeMatch) {
      if (codeMatch[1]) parts.push(<span key={key++}>{codeMatch[1]}</span>);
      parts.push(
        <code key={key++} style={{ background: 'rgba(0, 229, 255, 0.1)', color: '#7dd3fc', padding: '2px 5px', borderRadius: '4px', fontSize: '12px' }}>
          {codeMatch[2]}
        </code>
      );
      remaining = codeMatch[3];
      continue;
    }
    parts.push(<span key={key++}>{remaining}</span>);
    break;
  }
  return parts;
}

function formatBotText(raw) {
  if (!raw) return null;
  const paragraphs = raw.split(/\n\n+/);
  return paragraphs.map((p, pIdx) => {
    const lines = p.split('\n');
    const isList = lines.length > 1 && lines.every((l) => /^\s*[-*•]\s+/.test(l) || /^\s*\d+\.\s+/.test(l));
    if (isList) {
      return (
        <ul key={pIdx} style={{ margin: '8px 0', paddingLeft: '20px' }}>
          {lines.map((l, lIdx) => {
            const clean = l.replace(/^\s*[-*•\d.]+\s+/, '');
            return (
              <li key={lIdx} style={{ marginBottom: '4px', lineHeight: 1.5 }}>
                {renderInlineMarkdown(clean)}
              </li>
            );
          })}
        </ul>
      );
    }
    return (
      <p key={pIdx} style={{ margin: '6px 0', lineHeight: 1.55 }}>
        {renderInlineMarkdown(p)}
      </p>
    );
  });
}

// Corrector fonético robusto para reconocimiento de voz en términos de NASA PSI
function normalizeVoiceTranscript(raw) {
  if (!raw) return raw;
  let text = raw;
  text = text.replace(/\b(psy|pci|p\.s\.i\.|pe ese i|pesei|pesi)\b/gi, 'PSI');
  text = text.replace(/\b(nasa psy|nasa pci)\b/gi, 'NASA PSI');
  text = text.replace(/\b(acme bre|acme pre)\b/gi, 'ACME BRE');
  text = text.replace(/\b(safir|safire|safier)\b/gi, 'Saffire');
  text = text.replace(/\b(bass to|bass 2)\b/gi, 'BASS-II');
  text = text.replace(/\b(micro gravedad)\b/gi, 'microgravedad');
  text = text.replace(/\b(o 2|o dos|o-2)\b/gi, 'O2');
  return text;
}

// Base de conocimiento local de respaldo si el backend está apagado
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
      refs: ['flex-01', 'saffire-01'],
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
      refs: ['flex-01'],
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
      refs: ['flex-01'],
    };
  }

  return null;
}

export default function ChatView() {
  const { t, lang } = useI18n();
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
  const [sessionId, setSessionId] = useState(null);
  const [isVoiceMuted, setIsVoiceMuted] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const recognitionRef = useRef(null);
  const endRef = useRef(null);
  const inputRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  // Inicializar sesión con el backend al montar
  useEffect(() => {
    let mounted = true;
    initAssistantSession(lang, 'Ingeniería / Computación / Ciencias', 'Estudiante / Investigador').then((res) => {
      if (mounted && res?.session_id) {
        setSessionId(res.session_id);
      }
    });
    return () => {
      mounted = false;
    };
  }, [lang]);

  // Configuración de reconocimiento de voz (Web Speech API)
  useEffect(() => {
    if (typeof window !== 'undefined' && ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window)) {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      const recog = new SpeechRecognition();
      recog.continuous = false;
      recog.interimResults = true;
      recog.lang = lang === 'en' ? 'en-US' : 'es-ES';

      recog.onstart = () => {
        setIsListening(true);
        setCurieMood('thinking');
      };

      recog.onresult = (event) => {
        let interimTranscript = '';
        let finalTranscript = '';
        for (let i = event.resultIndex; i < event.results.length; ++i) {
          if (event.results[i].isFinal) {
            finalTranscript += event.results[i][0].transcript;
          } else {
            interimTranscript += event.results[i][0].transcript;
          }
        }
        const text = normalizeVoiceTranscript(finalTranscript || interimTranscript);
        setInputVal(text);
        if (finalTranscript) {
          executeSend(normalizeVoiceTranscript(finalTranscript));
        }
      };

      recog.onerror = (event) => {
        setIsListening(false);
        console.warn('Speech recognition error:', event.error);
        setCurieMood('happy');
      };

      recog.onend = () => {
        setIsListening(false);
      };

      recognitionRef.current = recog;
    }
  }, [lang]);

  const toggleListening = () => {
    if (isListening) {
      recognitionRef.current?.stop();
      setIsListening(false);
    } else {
      try {
        if (recognitionRef.current) {
          recognitionRef.current.lang = lang === 'en' ? 'en-US' : 'es-ES';
          recognitionRef.current.start();
        }
      } catch (e) {
        console.warn('Recognition start error:', e);
      }
    }
  };

  // Síntesis de voz auditiva (Curie habla)
  const speakText = (textToSpeak) => {
    if (isVoiceMuted || typeof window === 'undefined' || !window.speechSynthesis || !textToSpeak) return;

    try {
      window.speechSynthesis.cancel();
      // Eliminar formato Markdown antes de hablar
      const cleanText = textToSpeak
        .replace(/[*#_`>~-]/g, ' ')
        .replace(/\s+/g, ' ')
        .trim();
      const utterance = new SpeechSynthesisUtterance(cleanText);
      utterance.lang = lang === 'en' ? 'en-US' : 'es-ES';
      utterance.rate = 1.0;
      utterance.pitch = 1.08;

      const voices = window.speechSynthesis.getVoices();
      const femaleVoice =
        voices.find(
          (v) =>
            v.lang.startsWith(lang === 'en' ? 'en' : 'es') &&
            /female|sabina|monica|helena|zira|victoria|lucia|samantha|karen|paulina/i.test(v.name)
        ) || voices.find((v) => v.lang.startsWith(lang === 'en' ? 'en' : 'es'));
      if (femaleVoice) utterance.voice = femaleVoice;

      utterance.onstart = () => setCurieMood('wink');
      utterance.onend = () => setCurieMood('happy');
      utterance.onerror = () => setCurieMood('happy');

      window.speechSynthesis.speak(utterance);
    } catch (e) {
      console.warn('Speech synthesis failed:', e);
    }
  };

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
      // 1) Consultar al backend RAG con tracking de sesión
      const ans = await chatAssistant(text, { sessionId, lang });
      if (ans?.raw?.session_id) {
        setSessionId(ans.raw.session_id);
      }
      const localAnswer = ans && ans.raw ? null : getEnhancedBotResponse(text, t);
      const chosenAnswer = localAnswer || ans;

      setMessages((prev) => [
        ...prev,
        {
          role: 'b',
          answer: chosenAnswer,
          time: getCurrentTime(),
        },
      ]);
      setCurieMood('happy');

      // 2) Síntesis de voz: Curie habla la respuesta sintetizada
      const textToSpeak = chosenAnswer.voice_text || chosenAnswer.sections?.[0]?.text;
      if (textToSpeak) {
        speakText(textToSpeak);
      }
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
    if (typeof window !== 'undefined' && window.speechSynthesis) {
      window.speechSynthesis.cancel();
    }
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
      <div className="curie-chat-container">
        {/* ==============================================================
            HEADER DE LA VENTANA (FIREGUARD AI NAVY + CIAN + ORANGE)
           ============================================================== */}
        <div className="curie-header">
          <div className="curie-header-top-row">
            <div className="curie-header-brand">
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

              <div className="curie-header-info">
                <h1 className="curie-header-title">Curie</h1>
                <span className="curie-header-subtitle">
                  {t('Tu asistente científica')} ♡ · <span style={{ color: '#00e5ff' }}>NASA PSI Conectado</span>
                </span>
              </div>
            </div>

            {/* Controles de ventana (voz, minimizar y reiniciar) */}
            <div className="curie-window-controls" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
              <button
                type="button"
                className="curie-win-btn"
                title={isVoiceMuted ? t('Activar voz de Curie') : t('Silenciar voz de Curie')}
                onClick={() => {
                  if (!isVoiceMuted && typeof window !== 'undefined' && window.speechSynthesis) {
                    window.speechSynthesis.cancel();
                  }
                  setIsVoiceMuted(!isVoiceMuted);
                }}
                style={{ fontSize: '13px' }}
              >
                {isVoiceMuted ? '🔇' : '🔊'}
              </button>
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
            CUERPO DEL CHAT (MENSAJES, EVIDENCIA Y REPORTES)
           ============================================================== */}
        <div className="curie-chat-body">
          {/* Escena inicial de bienvenida */}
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

              <div className="curie-message-row bot">
                <div className="curie-bubble-avatar">
                  <CurieCharacter type="head" size="avatar" mood={curieMood} isInteractive={false} />
                </div>
                <div className="curie-bubble-bot">
                  <p style={{ fontWeight: 700, fontSize: '16px', color: '#00e5ff' }}>¡Hola! 👋</p>
                  <p>Soy Curie, tu asistente científica de FireGuard AI conectada con 3,798 ensayos de combustión en microgravedad de la NASA.</p>
                  <p style={{ color: '#ffaa40', fontWeight: 600 }}>¿En qué puedo ayudarte hoy?</p>
                </div>
              </div>
            </div>
          </div>

          {/* Flujo de mensajes subsecuentes */}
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
                          <div key={sIdx} style={{ marginBottom: sIdx < m.answer.sections.length - 1 ? '12px' : 0 }}>
                            <b style={{ display: 'block', color: '#00e5ff', fontSize: '15px', marginBottom: '4px' }}>
                              {sec.title}
                            </b>
                            <div>{formatBotText(sec.text)}</div>
                          </div>
                        ))}

                        {/* Visualización de acción reactiva en la UI (Gráfica de barras comparativa) */}
                        {m.answer.ui_action && m.answer.ui_action.action_type === 'SHOW_CHART' && (
                          <div
                            style={{
                              marginTop: '14px',
                              padding: '14px',
                              background: 'rgba(5, 15, 35, 0.75)',
                              border: '1px solid rgba(0, 229, 255, 0.25)',
                              borderRadius: '10px',
                            }}
                          >
                            <b style={{ color: '#00e5ff', fontSize: '13.5px', display: 'block', marginBottom: '4px' }}>
                              📊 {m.answer.ui_action.title || 'Comparativa Experimental'}
                            </b>
                            {m.answer.ui_action.description && (
                              <small style={{ color: '#9cb5d6', display: 'block', marginBottom: '10px' }}>
                                {m.answer.ui_action.description}
                              </small>
                            )}
                            {m.answer.ui_action.data_points && (
                              <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginTop: '8px' }}>
                                {m.answer.ui_action.data_points.map((pt, pIdx) => {
                                  const maxVal = Math.max(
                                    ...m.answer.ui_action.data_points.map((d) => d.value || 0),
                                    1
                                  );
                                  const pct = Math.min(100, Math.round(((pt.value || 0) / maxVal) * 100));
                                  return (
                                    <div key={pIdx} style={{ fontSize: '12px' }}>
                                      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '2px', color: '#c4d7ed' }}>
                                        <span>{pt.label}</span>
                                        <span style={{ fontWeight: 700, color: '#38bdf8' }}>
                                          {pt.value} {pt.unit || ''}
                                        </span>
                                      </div>
                                      <div style={{ width: '100%', height: '7px', background: 'rgba(255, 255, 255, 0.08)', borderRadius: '4px', overflow: 'hidden' }}>
                                        <div style={{ width: `${pct}%`, height: '100%', background: 'linear-gradient(90deg, #00e5ff, #3b82f6)', borderRadius: '4px' }} />
                                      </div>
                                    </div>
                                  );
                                })}
                              </div>
                            )}
                          </div>
                        )}

                        {/* Chips interactivos de experimentos de la NASA citados */}
                        {m.answer.refs && m.answer.refs.length > 0 && (
                          <div style={{ marginTop: '12px', display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
                            <span style={{ fontSize: '11px', color: '#9cb5d6', alignSelf: 'center', fontWeight: 600 }}>
                              {t('Experimentos NASA')}:
                            </span>
                            {m.answer.refs.map((id) => {
                              const exp = catalogExperiments.find(
                                (x) =>
                                  x.id === id ||
                                  x.id?.toLowerCase() === String(id).toLowerCase() ||
                                  x.name?.toLowerCase() === String(id).toLowerCase() ||
                                  String(x.evidence_id) === String(id)
                              );
                              if (!exp) return null;
                              const originalIdx = catalogExperiments.findIndex((x) => x.id === exp.id);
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

                        {/* Botón de descarga de reporte oficial PDF */}
                        {(m.answer.raw?.session_id || m.answer.raw?.download_report_url || m.answer.ui_action?.action_type === 'PROMPT_REPORT') && (
                          <div style={{ marginTop: '14px', paddingTop: '10px', borderTop: '1px solid rgba(0, 229, 255, 0.15)', display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
                            <a
                              href={`${getApiUrl()}/api/assistant/session/${m.answer.raw?.session_id || sessionId}/report-pdf`}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="curie-chip"
                              style={{
                                display: 'inline-flex',
                                alignItems: 'center',
                                gap: '6px',
                                padding: '6px 14px',
                                background: 'rgba(0, 229, 255, 0.15)',
                                borderColor: '#00e5ff',
                                color: '#ffffff',
                                fontWeight: 700,
                                textDecoration: 'none',
                                borderRadius: '8px',
                                fontSize: '12.5px',
                              }}
                            >
                              📄 {t('Descargar Reporte Ejecutivo Oficial (PDF)')}
                            </a>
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

          {/* Indicador de carga */}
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
            BARRA DE ENTRADA INFERIOR (TEXTO Y MICRÓFONO)
           ============================================================== */}
        <div className="curie-input-area">
          <div className="curie-input-pill">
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

            {/* Micrófono por voz */}
            <button
              type="button"
              className={`curie-mic-btn ${isListening ? 'listening' : ''}`}
              onClick={toggleListening}
              title={isListening ? t('Detener dictado por voz') : t('Hablar con Curie')}
              style={{
                background: isListening ? 'rgba(239, 68, 68, 0.25)' : 'transparent',
                border: isListening ? '1px solid #ef4444' : 'none',
                color: isListening ? '#f87171' : '#9cb5d6',
                cursor: 'pointer',
                padding: '6px',
                borderRadius: '50%',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                marginRight: '4px',
                transition: 'all 0.2s',
              }}
            >
              <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z" />
                <path d="M19 10v2a7 7 0 0 1-14 0v-2" />
                <line x1="12" y1="19" x2="12" y2="23" />
                <line x1="8" y1="23" x2="16" y2="23" />
              </svg>
            </button>

            <input
              ref={inputRef}
              className="curie-input-field"
              placeholder={isListening ? t('Escuchando tu voz…') : t('Escribe tu mensaje…')}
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
