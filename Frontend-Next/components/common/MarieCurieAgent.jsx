'use client';

import React, { useState, useEffect, useRef, useMemo } from 'react';
import { useI18n } from '@/context/I18nContext';
import { useNavigation } from '@/context/NavigationContext';
import {
  askCurieBackend,
  initAssistantSession,
  finalizeSessionApi,
  resetSessionApi,
  getReportPdfDownloadUrl
} from '@/lib/api';
import {
  BENCHMARK_EXPERIMENTS,
  detectFuelProfile,
  FUEL_PROFILES
} from '@/lib/flame3dProfiles';
import CurieMatchedExperiments from '@/components/common/CurieMatchedExperiments';
import CurieCollapsibleChart from '@/components/common/CurieCollapsibleChart';
import { searchExperimentsByVariables, applyCurieFilterToFrontend, shouldShowExperimentsList } from '@/lib/curieSearchService';
import { splitTextIntoChunks, streamChunks, PROCESSING_STAGES } from '@/lib/chunkStreamer';

function getFlameColorName(exp) {
  if (!exp) return 'Azul Eléctrico / Ámbar';
  const fuelStr = exp.fuel || exp.raw_data?.fuel || exp.key_variables?.fuel || exp.name || '';
  const fuelType = exp.fuel_type || exp.raw_data?.fuel_type || '';
  const key = detectFuelProfile(fuelStr, fuelType, exp.title || exp.name);
  return FUEL_PROFILES[key]?.baseColorName || 'Azul en Microgravedad';
}

const POSES = {
  quieta: '/assets/Margaret_Quieta.gif',
  hablando: '/assets/Margaret_Explicando.gif',
  saludando: '/assets/Margaret_Saludando.gif',
  explicando: '/assets/Margaret_Explicando.gif',
  pensando: '/assets/Margaret_Pensando.gif',
  senalando: '/assets/Margaret_Explicando.gif',
  sorprendida: '/assets/Margaret_Explicando.gif',
};

// Normalizador fonético para términos de la NASA y combustión espacial
function normalizeVoiceTranscript(raw) {
  if (!raw) return raw;
  let text = raw;
  text = text.replace(/\bvoy\s+a\s+explicarme\b/gi, 'puedes explicarme');
  text = text.replace(/\b(psy|pci|p\.s\.i\.|pe ese i|pesei|pesi)\b/gi, 'PSI');
  text = text.replace(/\b(nasa psy|nasa pci)\b/gi, 'NASA PSI');
  text = text.replace(/\b(acme bre|acme pre)\b/gi, 'ACME BRE');
  text = text.replace(/\b(safir|safire|safier)\b/gi, 'Saffire');
  text = text.replace(/\b(bass to|bass 2)\b/gi, 'BASS-II');
  text = text.replace(/\b(micro gravedad)\b/gi, 'microgravedad');
  text = text.replace(/\b(o 2|o dos|o-2)\b/gi, 'O2');
  text = text.replace(/\b(cfi g|cfig|sefeige)\b/gi, 'CFI-G');
  text = text.replace(/\b(?:que\s+marca|marca|pilar\s+de|pilar|de\s+los\s+\d+\s+que\s+marca|sobre|en)\s+su\s+presi[oó]n\b/gi, '$1 supresión');
  text = text.replace(/\b(\d+)\s+de\s+(?:los\s+)?(\d+)\s+(?:que\s+marca\s+)?su\s+presi[oó]n\b/gi, '$1 de los $2 que marca supresión');
  text = text.replace(/\bsu\s+presi[oó]n\b/gi, 'supresión');
  text = text.replace(/\b(\d+|tres|dos|cuatro|cinco|seis)\s+d[ií]as\b/gi, '$1 de ellas');
  text = text.replace(/\bmu[eé]strame\s+(\d+|tres|dos|cuatro|cinco|seis)?\s*d[ií]as\b/gi, 'muéstrame $1 de ellas');
  text = text.replace(/\bexpl[ií]came\s+(\d+|tres|dos|cuatro|cinco|seis)?\s*d[ií]as\b/gi, 'explícame $1 de ellas');
  return text;
}

// Renderizador Markdown simple y estilizado con soporte completo de tablas
function FormattedMessage({ text }) {
  if (!text) return null;
  const rawLines = text.split('\n');

  // Pre-procesar para agrupar bloques de tabla contiguos
  const elements = [];
  let tableBuffer = [];

  const flushTable = () => {
    if (tableBuffer.length === 0) return;
    const rows = tableBuffer.filter(line => {
      const cells = line.split('|').filter(c => c.trim().length > 0);
      return !cells.every(c => c.trim().includes('---') || c.trim().includes(':---'));
    });

    if (rows.length > 0) {
      const headerLine = rows[0];
      const headerCells = headerLine.split('|').filter(c => c.trim().length > 0).map(c => c.trim());
      const bodyLines = rows.slice(1);

      elements.push({
        type: 'table',
        headers: headerCells,
        rows: bodyLines.map(l => l.split('|').filter(c => c.trim().length > 0).map(c => c.trim())),
      });
    }
    tableBuffer = [];
  };

  rawLines.forEach((line) => {
    const trimmed = line.trim();
    if (trimmed.startsWith('|') && trimmed.endsWith('|')) {
      tableBuffer.push(trimmed);
    } else {
      flushTable();
      elements.push({ type: 'line', content: line });
    }
  });
  flushTable();

  return (
    <div className="curie-formatted-text">
      {elements.map((el, idx) => {
        if (el.type === 'table') {
          return (
            <div
              key={idx}
              className="curie-table-wrapper"
              style={{
                overflowX: 'auto',
                WebkitOverflowScrolling: 'touch',
                margin: '12px 0',
                borderRadius: '8px',
                border: '1px solid rgba(0, 229, 255, 0.35)',
                background: 'rgba(5, 12, 26, 0.95)',
                boxShadow: '0 4px 16px rgba(0, 0, 0, 0.4)',
                maxWidth: '100%',
              }}
            >
              <table style={{ width: '100%', minWidth: '520px', borderCollapse: 'collapse', fontSize: '11.5px', textAlign: 'left', display: 'table' }}>
                <thead>
                  <tr style={{ background: 'rgba(0, 229, 255, 0.15)', borderBottom: '1px solid rgba(0, 229, 255, 0.35)', display: 'table-row' }}>
                    {el.headers.map((h, i) => (
                      <th key={i} style={{ padding: '8px 12px', color: '#00e5ff', fontWeight: 700, whiteSpace: 'nowrap', display: 'table-cell', borderRight: '1px solid rgba(0, 229, 255, 0.15)' }}>
                        {renderInlineMarkdown(h)}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {el.rows.map((row, rIdx) => (
                    <tr
                      key={rIdx}
                      style={{
                        borderBottom: '1px solid rgba(255, 255, 255, 0.08)',
                        background: rIdx % 2 === 0 ? 'transparent' : 'rgba(255, 255, 255, 0.03)',
                        display: 'table-row',
                      }}
                    >
                      {row.map((cell, cIdx) => (
                        <td key={cIdx} style={{ padding: '6px 12px', color: '#cbd5e1', lineHeight: 1.4, display: 'table-cell', borderRight: '1px solid rgba(255, 255, 255, 0.05)' }}>
                          {renderInlineMarkdown(cell)}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          );
        }

        const trimmed = el.content.trim();
        if (!trimmed) return <div key={idx} className="curie-msg-spacer" />;

        if (trimmed.startsWith('### ')) {
          return <h4 key={idx} className="curie-h3">{trimmed.replace(/^###\s+/, '')}</h4>;
        }
        if (trimmed.startsWith('#### ')) {
          return <h5 key={idx} className="curie-h4">{trimmed.replace(/^####\s+/, '')}</h5>;
        }

        if (trimmed.startsWith('> ')) {
          return (
            <blockquote key={idx} className="curie-quote">
              {trimmed.replace(/^>\s+/, '')}
            </blockquote>
          );
        }

        if (trimmed.startsWith('* ') || trimmed.startsWith('- ') || /^\d+\./.test(trimmed)) {
          const cleanLine = trimmed.replace(/^(\*|-|\d+\.)\s+/, '');
          return (
            <div key={idx} className="curie-bullet">
              <span className="curie-bullet-dot">•</span>
              <span className="curie-bullet-text">
                {renderInlineMarkdown(cleanLine)}
              </span>
            </div>
          );
        }

        return (
          <p key={idx} className="curie-p">
            {renderInlineMarkdown(trimmed)}
          </p>
        );
      })}
    </div>
  );
}

function renderInlineMarkdown(str) {
  const parts = str.split(/(\*\*[^*]+\*\*|\*[^*]+\*)/g);
  return parts.map((part, i) => {
    if (part.startsWith('**') && part.endsWith('**')) {
      const boldText = part.slice(2, -2);
      if (boldText.toLowerCase().includes('autoextinguida') || boldText.toLowerCase().includes('extinguished')) {
        return <span key={i} className="curie-badge badge-ext">{boldText}</span>;
      }
      if (boldText.toLowerCase().includes('sostenida') || boldText.toLowerCase().includes('sustained')) {
        return <span key={i} className="curie-badge badge-sust">{boldText}</span>;
      }
      return <strong key={i} className="curie-strong">{boldText}</strong>;
    }
    if (part.startsWith('*') && part.endsWith('*')) {
      return <em key={i} className="curie-em">{part.slice(1, -1)}</em>;
    }
    return part;
  });
}

export default function MarieCurieAgent({ onOpenDrawer, activeDrawer = null }) {
  const { lang, t } = useI18n();
  const { go } = useNavigation();

  // Estado del recuadro flotante
  const [isOpen, setIsOpen] = useState(false);
  const [pose, setPose] = useState('quieta');
  const [isVoiceMuted, setIsVoiceMuted] = useState(false);
  const [isCurieSpeaking, setIsCurieSpeaking] = useState(false);
  const [speakingMsgId, setSpeakingMsgId] = useState(null);
  const [talkingFrame, setTalkingFrame] = useState(0);
  const [hasSpokenGreeting, setHasSpokenGreeting] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [audioFeedback, setAudioFeedback] = useState('');
  const [inputValue, setInputValue] = useState('');
  const [isSending, setIsSending] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const [processingStageIndex, setProcessingStageIndex] = useState(0);
  const [showScrollBottom, setShowScrollBottom] = useState(false);
  const [isMaximized, setIsMaximized] = useState(false);

  const activeStreamRef = useRef(null);
  const processingIntervalRef = useRef(null);
  const chatViewportRef = useRef(null);
  const windowContainerRef = useRef(null);
  const activeUtteranceRef = useRef(null);

  // Historial de mensajes
  const [messages, setMessages] = useState([
    {
      id: 1,
      sender: 'curie',
      text: lang === 'en'
        ? 'Hello! I am **Margaret Hamilton**, your NASA scientific assistant. You can ask me about spacecraft combustion, compare NASA trials (like BRE, BASS, or CFI-G), or explore microgravity flame behavior.'
        : '¡Hola! Soy **Margaret Hamilton**, tu asistente científica de la NASA. Puedes consultarme dudas sobre combustión espacial, pedirme comparar experimentos (como BRE, BASS o CFI-G) o explorar el comportamiento de las llamas en microgravedad.',
      speech: lang === 'en'
        ? 'Hello! I am Margaret Hamilton, your NASA scientific assistant. How can I help your mission today?'
        : '¡Hola! Soy Margaret Hamilton, tu asistente científica de la NASA. ¿Qué experimento o duda de combustión espacial deseas consultar?',
      pose: 'saludando',
      time: '00:01'
    }
  ]);

  const messagesEndRef = useRef(null);
  const recognitionRef = useRef(null);
  const isListeningRef = useRef(false);

  // Sincronizar el mensaje inicial de bienvenida dinámicamente con el idioma activo
  useEffect(() => {
    setMessages((prev) => {
      if (prev.length > 0 && prev[0].id === 1) {
        const updated = [...prev];
        updated[0] = {
          ...updated[0],
          text:
            lang === 'en'
              ? 'Hello! I am **Margaret Hamilton**, your NASA scientific assistant. You can ask me about spacecraft combustion, compare NASA trials (like BRE, BASS, or CFI-G), or explore microgravity flame behavior.'
              : '¡Hola! Soy **Margaret Hamilton**, tu asistente científica de la NASA. Puedes consultarme dudas sobre combustión espacial, pedirme comparar experimentos (como BRE, BASS o CFI-G) o explorar el comportamiento de las llamas en microgravedad.',
          speech:
            lang === 'en'
              ? 'Hello! I am Margaret Hamilton, your NASA scientific assistant. How can I help your mission today?'
              : '¡Hola! Soy Margaret Hamilton, tu asistente científica de la NASA. ¿Qué experimento o duda de combustión espacial deseas consultar?',
        };
        return updated;
      }
      return prev;
    });
  }, [lang]);

  // Ciclo dinámico de fotogramas de habla de Marie Curie (boca y gesticulación)
  useEffect(() => {
    if (!isCurieSpeaking) {
      setTalkingFrame(0);
      return;
    }
    const interval = setInterval(() => {
      setTalkingFrame((prev) => (prev === 0 ? 1 : 0));
    }, 160);
    return () => clearInterval(interval);
  }, [isCurieSpeaking]);

  // Inicializar sesión limpia con el backend desde cero (sin precargar áreas ni datos previos)
  useEffect(() => {
    initAssistantSession(lang, null, null)
      .then(res => {
        if (res?.session_id) setSessionId(res.session_id);
      })
      .catch(() => {});
  }, [lang]);

  // Avatar visual unificado y sincronizado en todos los elementos del agente (orbe exterior, header y mensajes)
  const currentBotAvatar = useMemo(() => {
    if (isCurieSpeaking) {
      return pose === 'saludando' ? POSES.saludando : POSES.explicando;
    }
    if (isSending || pose === 'pensando') {
      return POSES.pensando;
    }
    if (pose === 'saludando') {
      return POSES.saludando;
    }
    return POSES.quieta;
  }, [isCurieSpeaking, isSending, pose]);

  // Manejo de scroll estilo Gemini (libre, sin tirones continuos durante la generación)
  const handleScroll = (e) => {
    const el = e.currentTarget;
    const isFar = el.scrollHeight - el.scrollTop - el.clientHeight > 140;
    setShowScrollBottom(isFar);
  };

  const scrollToBottom = (behavior = 'smooth') => {
    if (chatViewportRef.current) {
      chatViewportRef.current.scrollTo({
        top: chatViewportRef.current.scrollHeight,
        behavior: behavior,
      });
    } else if (messagesEndRef.current) {
      messagesEndRef.current.scrollIntoView({ behavior: behavior });
    }
    setShowScrollBottom(false);
  };

  // Ciclo de etapas de procesamiento dinámicas mientras Curie consulta la base de datos
  useEffect(() => {
    if (isSending) {
      setProcessingStageIndex(0);
      processingIntervalRef.current = setInterval(() => {
        setProcessingStageIndex((prev) => (prev + 1) % 4);
      }, 1300);
    } else {
      if (processingIntervalRef.current) clearInterval(processingIntervalRef.current);
    }
    return () => {
      if (processingIntervalRef.current) clearInterval(processingIntervalRef.current);
    };
  }, [isSending]);

  // Limpieza al desmontar y precarga de voces TTS nativas
  useEffect(() => {
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      window.speechSynthesis.getVoices();
      const onVoices = () => {
        window.speechSynthesis.getVoices();
      };
      window.speechSynthesis.addEventListener('voiceschanged', onVoices);
      return () => {
        window.speechSynthesis.removeEventListener('voiceschanged', onVoices);
        if (activeStreamRef.current) activeStreamRef.current.abort();
        if (processingIntervalRef.current) clearInterval(processingIntervalRef.current);
      };
    }
    return () => {
      if (activeStreamRef.current) activeStreamRef.current.abort();
      if (processingIntervalRef.current) clearInterval(processingIntervalRef.current);
    };
  }, []);

  // Aislar scroll: cuando el mouse está dentro del chat (pequeño o grande), sólo scrollea el chat y no la página
  useEffect(() => {
    const windowEl = windowContainerRef.current;
    if (!windowEl || !isOpen) return;

    const onWheel = (e) => {
      e.stopPropagation();
      e.preventDefault();
      if (chatViewportRef.current) {
        chatViewportRef.current.scrollTop += e.deltaY;
      }
    };

    windowEl.addEventListener('wheel', onWheel, { passive: false });
    return () => {
      windowEl.removeEventListener('wheel', onWheel);
    };
  }, [isOpen, isMaximized]);

  // Limpieza y fonética natural para síntesis de voz sin trabas ni lectura de símbolos técnicos
  const cleanTextForSpeech = (rawText) => {
    if (!rawText) return '';
    return rawText
      // 1. Eliminar fórmulas display multilínea $$...$$
      .replace(/\$\$[\s\S]*?\$\$/g, '')
      // 2. Eliminar fórmulas en línea $...$
      .replace(/\$[^$]*?\$/g, '')
      // 3. Enlaces Markdown [texto](url) -> texto
      .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
      .replace(/https?:\/\/\S+/g, '')
      // 4. Filas divisorias de tablas Markdown
      .replace(/\|[\s-:]+\|/g, ' ')
      .replace(/\|/g, ', ')
      // 5. Viñetas Markdown
      .replace(/^[ \t]*[•\-\*][ \t]*/gm, '')
      // 6. Fórmulas químicas y variables a palabras naturales
      .replace(/\bO[₂2]\b/g, 'oxígeno')
      .replace(/\bCO[₂2]\b/g, 'dióxido de carbono')
      .replace(/\bC[₂2]H[₄4]\b/g, 'etileno')
      .replace(/\bC[₂2]H[₆6]\b/g, 'etano')
      .replace(/\bC[₄4]H[₁1][₀0]\b/g, 'butano')
      .replace(/\bCH[₄4]\b/g, 'metano')
      // 7. Unidades físicas a nombres pronunciables
      .replace(/\bkPa\b/gi, ' kilopascales')
      .replace(/\batm\b/gi, ' atmósferas')
      .replace(/\bcm\/s\b/gi, ' centímetros por segundo')
      .replace(/\bm\/s\b/gi, ' metros por segundo')
      .replace(/%/g, ' por ciento')
      .replace(/→|->/g, ' produce ')
      .replace(/≈/g, ' aproximadamente ')
      // 8. Emojis Unicode
      .replace(/[\u{1F300}-\u{1FAFF}\u{2600}-\u{26FF}\u{2700}-\u{27BF}]/gu, '')
      // 9. Markdown decorativo (*, _, #, `, ~, >)
      .replace(/[*_#`~>]/g, ' ')
      // 10. Espacios múltiples
      .replace(/\s+/g, ' ')
      .trim();
  };

  // Síntesis de voz (TTS) fluida, natural, clara y sin trabas
  const speakVoice = (text, msgId = null) => {
    if (isVoiceMuted || typeof window === 'undefined' || !('speechSynthesis' in window)) return;
    try {
      window.speechSynthesis.cancel();
      if (window.speechSynthesis.paused) {
        window.speechSynthesis.resume();
      }
      if (!text) return;

      const clean = cleanTextForSpeech(text);
      if (!clean) return;

      const voices = window.speechSynthesis.getVoices();
      const targetLang = lang === 'en' ? 'en' : 'es';
      const langVoices = voices.filter(v => v.lang && v.lang.toLowerCase().startsWith(targetLang));

      // Seleccionar voz en español garantizada para pronunciación natural y clara
      const matchVoice =
        langVoices.find(v => /natural|online|neural/i.test(v.name)) ||
        langVoices.find(v => /sabina|helena|elena|laura|paulina|monica|raul|jorge|dalia|hilda/i.test(v.name)) ||
        langVoices.find(v => /google/i.test(v.name)) ||
        langVoices[0] ||
        null;

      setIsCurieSpeaking(true);
      setSpeakingMsgId(msgId);
      setPose('explicando');

      // Reproducción continua y completa de toda la respuesta sin acortar
      const utter = new SpeechSynthesisUtterance(clean);
      if (matchVoice) {
        utter.voice = matchVoice;
        utter.lang = matchVoice.lang;
      } else {
        utter.lang = lang === 'en' ? 'en-US' : 'es-ES';
      }
      utter.rate = 1.0;
      utter.pitch = 1.05;

      // Mantener referencia activa en memoria para evitar cortes sin necesidad de pausar el audio
      activeUtteranceRef.current = utter;

      utter.onend = () => {
        activeUtteranceRef.current = null;
        setIsCurieSpeaking(false);
        setSpeakingMsgId(null);
        setPose('quieta');
      };

      utter.onerror = () => {
        activeUtteranceRef.current = null;
        setIsCurieSpeaking(false);
        setSpeakingMsgId(null);
        setPose('quieta');
      };

      window.speechSynthesis.speak(utter);
      window.speechSynthesis.resume();
    } catch (e) {
      console.warn('Error en TTS:', e);
      activeUtteranceRef.current = null;
      setIsCurieSpeaking(false);
      setSpeakingMsgId(null);
    }
  };

  // Reconocimiento de voz (STT) - Configuración estable y robusta
  const startSpeechRecognition = () => {
    if (typeof window === 'undefined') return;
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRec) {
      alert('Tu navegador no tiene soporte para reconocimiento de voz Web Speech API. Te recomendamos Google Chrome o Edge.');
      return;
    }

    if (isCurieSpeaking && 'speechSynthesis' in window) {
      window.speechSynthesis.cancel();
      setIsCurieSpeaking(false);
    }

    try {
      const recog = new SpeechRec();
      recog.lang = lang === 'en' ? 'en-US' : 'es-ES';
      recog.continuous = true;
      recog.interimResults = true;

      recog.onstart = () => {
        isListeningRef.current = true;
        setIsListening(true);
        setPose('pensando');
        setAudioFeedback(lang === 'en' ? '🎙️ Listening to your voice...' : '🎙️ Escuchando tu voz...');
      };

      recog.onresult = (event) => {
        let interimText = '';
        let finalText = '';
        for (let i = event.resultIndex; i < event.results.length; ++i) {
          if (event.results[i].isFinal) {
            finalText += event.results[i][0].transcript;
          } else {
            interimText += event.results[i][0].transcript;
          }
        }
        const detected = normalizeVoiceTranscript(finalText || interimText);
        if (detected) {
          setAudioFeedback(`🎙️ "${detected}"`);
          setInputValue(detected);
        }
      };

      recog.onerror = (event) => {
        console.warn('SpeechRecognition error:', event.error);
        if (event.error === 'not-allowed') {
          alert('Permiso de micrófono denegado. Por favor permite el acceso al micrófono en tu navegador.');
        }
        isListeningRef.current = false;
        setIsListening(false);
        setAudioFeedback('');
        setPose('quieta');
      };

      recog.onend = () => {
        isListeningRef.current = false;
        setIsListening(false);
        setPose('quieta');
      };

      recognitionRef.current = recog;
      recog.start();
    } catch (err) {
      console.warn('Error al iniciar micrófono:', err);
      setIsListening(false);
      setAudioFeedback('');
    }
  };

  const stopSpeechRecognition = () => {
    if (recognitionRef.current && isListeningRef.current) {
      try {
        recognitionRef.current.stop();
      } catch (e) {}
    }
    isListeningRef.current = false;
    setIsListening(false);
    setAudioFeedback('');
  };

  const toggleMic = () => {
    if (isListening) {
      stopSpeechRecognition();
      if (inputValue.trim().length >= 3) {
        handleSend(inputValue.trim());
      }
    } else {
      startSpeechRecognition();
    }
  };

  // Lanzar la Simulación 3D de Llama del experimento seleccionado
  const handleLaunch3DSimulation = (exp) => {
    if (!exp) return;
    const rawData = exp.raw_data || exp;
    const expPayload = {
      id: exp.experiment_name || exp.id || 'EXP-NASA',
      name: exp.experiment_name || exp.name || exp.id,
      title: exp.title || exp.experiment_name || exp.name,
      fuel: rawData.fuel || exp.key_variables?.fuel || exp.fuel || 'Combustible NASA',
      fuel_type: rawData.fuel_type || exp.fuel_type || 'Gas',
      o2: rawData.o2 ?? exp.key_variables?.o2 ?? exp.key_variables?.oxygen_percentage ?? exp.o2 ?? 25.0,
      pressure_kpa: rawData.pressure_kpa ?? exp.key_variables?.pressure_kpa ?? exp.pressure_kpa ?? 101.3,
      flow_cm_s: rawData.flow_cm_s ?? exp.key_variables?.flow_cm_s ?? exp.flow_cm_s ?? 0.0,
      temp_c: rawData.temp_c ?? exp.temp_c ?? 1200,
      result: rawData.result || exp.result || 'Combustión en microgravedad',
      outcome: rawData.outcome || exp.outcome || 'sustained',
    };

    try {
      sessionStorage.setItem('fg_sim_experiment', JSON.stringify(expPayload));
    } catch (e) {}

    // Emitir evento para actualización en tiempo real si el simulador 3D está montado
    if (typeof window !== 'undefined') {
      window.dispatchEvent(new CustomEvent('fg:simulate-experiment', { detail: expPayload }));
    }

    // Detener voz activa de Curie
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
    setIsCurieSpeaking(false);

    // Si ya estamos en /sim3d, no cerramos abruptamente el chat modal para permitirle al usuario seguir interactuando
    if (typeof window !== 'undefined' && (window.location.pathname.includes('/sim3d') || window.location.pathname.includes('/llama3d'))) {
      return;
    }
    setIsOpen(false);
    go('sim3d');
  };

  const handleReflectInCatalog = (experiments, conditions) => {
    applyCurieFilterToFrontend(experiments, conditions);
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
    setIsCurieSpeaking(false);
    setIsOpen(false);
    go('home');
  };

  // Enviar mensaje al backend de Curie
  const handleSend = async (textToSend, options = {}) => {
    const query = (textToSend || inputValue).trim();
    if (!query || isSending) return;

    if (activeStreamRef.current) {
      activeStreamRef.current.fastForward();
      activeStreamRef.current = null;
    }

    if (isListening) {
      stopSpeechRecognition();
    }

    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
    setIsCurieSpeaking(false);
    setSpeakingMsgId(null);
    setInputValue('');
    setIsSending(true);
    setPose('pensando');
    setAudioFeedback('');

    const now = new Date();
    const timeStr = `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`;

    const userMsg = {
      id: Date.now(),
      sender: 'user',
      text: query,
      time: timeStr
    };
    setMessages(prev => [...prev, userMsg]);
    setTimeout(scrollToBottom, 60);

    try {
      const res = await askCurieBackend(query, lang, { sessionId });
      if (res && res.text) {
        if (res.session_id) setSessionId(res.session_id);

        const queryLower = query.toLowerCase();
        const isSimulationQuery =
          queryLower.includes('simul') ||
          queryLower.includes('3d') ||
          queryLower.includes('llama') ||
          queryLower.includes('fuego') ||
          queryLower.includes('como arde') ||
          queryLower.includes('color');

        const activeFilters = res.active_filters || {};
        const explicitInvs = Array.isArray(activeFilters.investigations) ? activeFilters.investigations : [];
        const filterPillar = activeFilters.pillar || null;
        const filterTier = activeFilters.tier || null;

        const isConsultationInquiry = Boolean(
          options?.preserveCatalog ||
          options?.isConsultation ||
          (/\b(analicemos|analizar|expl[ií]came|cu[eé]ntame|h[aá]blame|qu[eé]\s+es|informaci[oó]n|fenomenolog[ií]a|mecanismo\s+de\s+extinci[oó]n|relevancia)\b/i.test(queryLower) &&
            !/\b(mu[eé]str\w*|mostr\w*|dame|listar?|busc\w*|filtr\w*)\b/i.test(queryLower)) ||
          /\b(?:el\s+experimento|el\s+ensayo)\s+[A-Za-z0-9_-]+\b/i.test(queryLower)
        );

        const isInvRequest = Boolean(
          res.active_filters?.is_investigations_request ||
          res.active_filters?.target_type === 'investigations' ||
          (/\b(?:investigaci\w*|estudio\w*|proyecto\w*)\b/i.test(queryLower) && !/\b(?:experimento|ensayo|prueba|corrida)\b/i.test(queryLower))
        );

        let evidenceList = res.evidence_used || [];
        // NUNCA buscar experimentos heurísticos si la petición del usuario fue explícitamente de investigaciones o consulta de análisis
        if (!isInvRequest && !isConsultationInquiry && (!evidenceList || evidenceList.length === 0)) {
          const clientMatches = searchExperimentsByVariables(query, res.detected_conditions);
          if (clientMatches && clientMatches.length > 0) {
            evidenceList = clientMatches;
          }
        }

        const reqCount = res.active_filters?.count ?? res.detected_conditions?.requested_count;
        if (!res.active_filters?.exact_count_mode && reqCount && reqCount > 0 && evidenceList.length > reqCount) {
          evidenceList = evidenceList.slice(0, reqCount);
        }

        const showExperiments = !isInvRequest && !isConsultationInquiry && shouldShowExperimentsList(query, res.detected_conditions, res.ui_action);

        const isResetOrShowAll = /\b(todas?\s+las?\s+investigaciones|ver\s+todas?|mostrar\s+todas?|todas\s+las\s+24|todas\s+las\s+pruebas|limpiar\s+filtros?|quitar\s+filtros?|sin\s+filtros?|restablecer|reset(?:ear)?\s+filtros?)\b/i.test(queryLower);

        const isSingleInvInquiry = /\b(cu[eé]ntame\s+sobre\s+la\s+investigaci[oó]n|qu[eé]\s+es\s+la\s+investigaci[oó]n|h[aá]blame\s+de\s+la\s+investigaci[oó]n|expl[ií]came\s+la\s+investigaci[oó]n|informaci[oó]n\s+de\s+la\s+investigaci[oó]n)\b/i.test(queryLower);
        const shouldPreserveCatalog = Boolean(options?.preserveCatalog) || isSingleInvInquiry || isConsultationInquiry;

        const isInvFilter = !shouldPreserveCatalog && ((explicitInvs && explicitInvs.length > 0) || filterPillar || filterTier || res.active_filters?.is_investigations_request);
        const shouldApplyFilter = !shouldPreserveCatalog && (showExperiments || isInvFilter);

        if (isResetOrShowAll) {
          clearCurieFilter();
        } else if (shouldApplyFilter && ((explicitInvs && explicitInvs.length > 0) || filterPillar || filterTier || (evidenceList && evidenceList.length > 0))) {
          const isInvOnly = (res.ui_action?.action_type === 'SHOW_CHART' && evidenceList && evidenceList.length > 0)
            ? false
            : (res.active_filters?.target_type === 'investigations_with_experiments'
              ? false
              : (!showExperiments || res.active_filters?.is_investigations_request || (explicitInvs.length > 0 && (!evidenceList || evidenceList.length === 0))));
          // Sincronizar inmediatamente el catálogo con la nueva petición del usuario
          let filterLabel = query;
          if (isInvOnly) {
            if (filterTier && explicitInvs.length > 0) {
              const tName = filterTier === 'CORE' ? 'Prioridad 1 (Core Flight)' : 'Prioridad 2 (Modelado & Catálogo)';
              filterLabel = `${tName} (${explicitInvs.length} ${explicitInvs.length > 1 ? 'investigaciones' : 'investigación'})`;
            } else if (filterPillar && explicitInvs.length > 0) {
              const pName = filterPillar === 'Detection' ? 'Detección' : filterPillar === 'Suppression' ? 'Supresión' : 'Prevención';
              filterLabel = `Pilar: ${pName} (${explicitInvs.length} ${explicitInvs.length > 1 ? 'investigaciones' : 'investigación'})`;
            }
          } else {
            const expCount = evidenceList.length || res.active_filters?.count || 0;
            if (filterPillar) {
              const pName = filterPillar === 'Detection' ? 'Detección' : filterPillar === 'Suppression' ? 'Supresión' : 'Prevención';
              filterLabel = `Pilar: ${pName} (${expCount} ${expCount === 1 ? 'experimento' : 'experimentos'})`;
            } else if (filterTier) {
              const tName = filterTier === 'CORE' ? 'Prioridad 1' : 'Prioridad 2';
              filterLabel = `${tName} (${expCount} ${expCount === 1 ? 'experimento' : 'experimentos'})`;
            }
          }

          const filterPayload = applyCurieFilterToFrontend({
            query: filterLabel,
            detectedConditions: res.detected_conditions,
            experiments: isInvOnly ? [] : evidenceList,
            investigations: explicitInvs,
            pillar: filterPillar,
            tier: filterTier,
            count: isInvOnly ? explicitInvs.length : (res.active_filters?.count || res.detected_conditions?.requested_count),
            exact_count_mode: res.active_filters?.exact_count_mode || false,
            is_investigations_request: isInvOnly,
            target_type: isInvOnly ? 'investigations' : (res.active_filters?.target_type || 'experiments'),
          });
          if (!isInvOnly && filterPayload && Array.isArray(filterPayload.experiments) && filterPayload.experiments.length > 0) {
            evidenceList = filterPayload.experiments;
          }
        }

        let simExp = null;
        const isGuideOrMeta = res.model_used?.toLowerCase().includes('guide') || res.model_used?.toLowerCase().includes('meta');
        const isNoData = res.sufficiency_status === 'NO_DATA';

        if (evidenceList && evidenceList.length > 0) {
          simExp = evidenceList[0];
        } else if (!isGuideOrMeta && !isNoData) {
          if (/\b(metano|metan|ch4)\b/i.test(queryLower) || (/\bazul\b/i.test(queryLower) && !/\betilen/i.test(queryLower))) {
            simExp = BENCHMARK_EXPERIMENTS[0]; // Metano con llama azul pura
          } else if (/\b(flex|heptano|heptan|gotas?)\b/i.test(queryLower) || /\bllamas?\s+fr[ií]as?\b/i.test(queryLower)) {
            simExp = BENCHMARK_EXPERIMENTS[3]; // FLEX gota de heptano / llama fría
          } else if (/\b(bass|pmma|acr[ií]lic|s[oó]lidos?)\b/i.test(queryLower)) {
            simExp = BENCHMARK_EXPERIMENTS[4]; // BASS PMMA sólido
          } else if (/\b(saffire|algod[oó]n|cotton|sibal|telas?)\b/i.test(queryLower)) {
            simExp = BENCHMARK_EXPERIMENTS[5]; // SAFFIRE tela de algodón
          } else if (/\b(bre|acme\s+bre|etileno|etilen|c2h4|psi[- ]?20)\b/i.test(queryLower)) {
            simExp = BENCHMARK_EXPERIMENTS[1]; // BRE Etileno
          } else if (isSimulationQuery) {
            simExp = BENCHMARK_EXPERIMENTS[0];
          }
        } else if (isSimulationQuery && !isNoData) {
          simExp = BENCHMARK_EXPERIMENTS[0];
        }

        let simExpPayload = null;
        if (simExp) {
          const rawData = simExp.raw_data || simExp;
          simExpPayload = {
            id: simExp.experiment_name || simExp.id || 'EXP-NASA',
            name: simExp.experiment_name || simExp.name || simExp.id,
            title: simExp.title || simExp.experiment_name || simExp.name,
            fuel: rawData.fuel || simExp.key_variables?.fuel || simExp.fuel || 'Combustible NASA',
            fuel_type: rawData.fuel_type || simExp.fuel_type || 'Gas',
            o2: rawData.o2 ?? simExp.key_variables?.o2 ?? simExp.key_variables?.oxygen_percentage ?? simExp.o2 ?? (res.detected_conditions?.oxygen_percentage ?? 25.0),
            pressure_kpa: rawData.pressure_kpa ?? simExp.key_variables?.pressure_kpa ?? (res.detected_conditions?.pressure_kpa ?? 101.3),
            flow_cm_s: rawData.flow_cm_s ?? simExp.key_variables?.flow_cm_s ?? (res.detected_conditions?.flow_cm_s ?? 0.0),
            temp_c: rawData.temp_c ?? simExp.temp_c ?? 1200,
            outcome: rawData.outcome || simExp.outcome || 'sustained',
          };

          // Si el usuario preguntó por llamas o simulación, emitir para el visor 3D en tiempo real
          if (isSimulationQuery && typeof window !== 'undefined') {
            try {
              sessionStorage.setItem('fg_sim_experiment', JSON.stringify(simExpPayload));
            } catch (e) {}
            window.dispatchEvent(new CustomEvent('fg:simulate-experiment', { detail: simExpPayload }));
          }
        }

        const matchingFlames = (evidenceList && evidenceList.length > 0)
          ? evidenceList.slice(0, 6).map((e) => {
              const raw = e.raw_data || e;
              return {
                id: e.experiment_name || e.id,
                name: e.experiment_name || e.name || e.id,
                title: e.title || e.experiment_name || e.name,
                fuel: raw.fuel || e.key_variables?.fuel || e.fuel || 'NASA',
                fuel_type: raw.fuel_type || e.fuel_type || 'Gas',
                o2: raw.o2 ?? e.key_variables?.oxygen_percentage ?? e.key_variables?.o2 ?? e.o2 ?? 21.0,
                pressure_kpa: raw.pressure_kpa ?? e.key_variables?.pressure_kpa ?? 101.3,
                flow_cm_s: raw.flow_cm_s ?? e.key_variables?.flow_cm_s ?? 0.0,
                outcome: raw.outcome || e.outcome || 'sustained',
              };
            })
          : [];

        const botMsgId = Date.now() + 1;
        const botMsg = {
          id: botMsgId,
          sender: 'curie',
          text: '',
          fullText: res.text,
          speech: res.speech || res.text,
          pose: res.pose || 'explicando',
          ui_action: res.ui_action,
          evidence_used: (isInvRequest || isConsultationInquiry) ? [] : evidenceList,
          should_show_experiments: showExperiments,
          detected_conditions: res.detected_conditions,
          active_filters: res.active_filters || null,
          sufficiency_status: res.sufficiency_status,
          sim_experiment: isNoData ? null : (simExpPayload || simExp),
          matching_flames: matchingFlames,
          is_simulation_query: isSimulationQuery,
          time: timeStr,
          isStreaming: true,
        };
        setMessages(prev => [...prev, botMsg]);
        setPose('hablando');

        if (res.speech) {
          speakVoice(res.speech, botMsgId);
        }

        const chunks = splitTextIntoChunks(res.text);
        activeStreamRef.current = streamChunks(chunks, {
          onChunk: (accumulated) => {
            setMessages((prev) =>
              prev.map((m) => (m.id === botMsgId ? { ...m, text: accumulated } : m))
            );
            if (chatViewportRef.current) {
              const el = chatViewportRef.current;
              const isNearBottom = el.scrollHeight - el.scrollTop - el.clientHeight < 150;
              if (isNearBottom) {
                el.scrollTop = el.scrollHeight;
              }
            }
          },
          onComplete: (fullText) => {
            setMessages((prev) =>
              prev.map((m) =>
                m.id === botMsgId ? { ...m, text: fullText, isStreaming: false } : m
              )
            );
            activeStreamRef.current = null;
            setIsSending(false);
            if (typeof window !== 'undefined' && (!window.speechSynthesis || !window.speechSynthesis.speaking)) {
              setIsCurieSpeaking(false);
              setSpeakingMsgId(null);
              setPose('quieta');
            }
            setTimeout(() => {
              if (chatViewportRef.current) {
                const el = chatViewportRef.current;
                const isNearBottom = el.scrollHeight - el.scrollTop - el.clientHeight < 160;
                if (isNearBottom) {
                  el.scrollTop = el.scrollHeight;
                  setShowScrollBottom(false);
                } else {
                  setShowScrollBottom(true);
                }
              }
            }, 60);
          },
          chunkDelay: 28,
        });

        // Si el usuario pidió explícitamente ser llevado a la simulación
        if (
          queryLower.includes('llevame') ||
          queryLower.includes('llévame') ||
          queryLower.includes('abre la simulacion') ||
          queryLower.includes('abre la simulación') ||
          queryLower.includes('ir a la simulacion') ||
          queryLower.includes('ir a la simulación')
        ) {
          setTimeout(() => {
            handleLaunch3DSimulation(simExp || BENCHMARK_EXPERIMENTS[0]);
          }, 1600);
        }
      } else {
        const errorMsg = {
          id: Date.now() + 1,
          sender: 'curie',
          text: lang === 'en'
            ? 'I could not connect to the backend server. Please verify FastAPI is running at http://localhost:8000.'
            : 'No pude conectar con el servidor backend. Por favor verifica que FastAPI esté activo en http://localhost:8000.',
          speech: 'No pude conectar con el servidor.',
          pose: 'sorprendida',
          time: timeStr
        };
        setMessages(prev => [...prev, errorMsg]);
        setPose('sorprendida');
        speakVoice(errorMsg.speech, errorMsg.id);
      }
    } catch (err) {
      console.error('Error enviando consulta:', err);
    } finally {
      setIsSending(false);
    }
  };

  // Escuchar eventos globales para abrir y consultar a Marie Curie desde cualquier botón de investigación o experimento
  useEffect(() => {
    const handleCurieAskEvent = (e) => {
      const prompt = e.detail?.prompt || e.detail?.text;
      const preserveCatalog = Boolean(e.detail?.preserveCatalog);
      const isConsultation = Boolean(e.detail?.isConsultation);
      setIsOpen(true);
      if (prompt) {
        setTimeout(() => {
          handleSend(prompt, { preserveCatalog, isConsultation });
        }, 150);
      }
    };

    window.addEventListener('curie:open-and-ask', handleCurieAskEvent);
    window.addEventListener('curie:ask', handleCurieAskEvent);

    // Revisar si había una consulta guardada al cargar la página
    try {
      const savedPrompt = sessionStorage.getItem('fg_curie_prompt') || sessionStorage.getItem('fg_initial_scenario');
      if (savedPrompt) {
        sessionStorage.removeItem('fg_curie_prompt');
        sessionStorage.removeItem('fg_initial_scenario');
        setIsOpen(true);
        setTimeout(() => {
          handleSend(savedPrompt);
        }, 250);
      }
    } catch (e) {}

    return () => {
      window.removeEventListener('curie:open-and-ask', handleCurieAskEvent);
      window.removeEventListener('curie:ask', handleCurieAskEvent);
    };
  }, [sessionId, lang]);

  // Reiniciar conversación limpia
  const handleReset = async () => {
    if (sessionId) {
      await resetSessionApi(sessionId).catch(() => {});
    }
    setMessages([
      {
        id: Date.now(),
        sender: 'curie',
        text: lang === 'en'
          ? 'Chat reset. How can I assist your space mission now?'
          : 'Chat restaurado. ¿En qué puedo asistirte ahora en tu misión?',
        speech: lang === 'en' ? 'Chat reset.' : 'Chat restaurado.',
        pose: 'hablando',
        time: '00:01'
      }
    ]);
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  // Abrir chat y presentar saludo con voz hablada animada
  const handleOpenChat = () => {
    setIsOpen(true);
    if (!hasSpokenGreeting && !isVoiceMuted) {
      setHasSpokenGreeting(true);
      setTimeout(() => {
        const welcomeSpeech =
          lang === 'en'
            ? 'Hello! I am Margaret Hamilton, your NASA scientific assistant. How can I help your mission today?'
            : '¡Hola! Soy Margaret Hamilton, tu asistente científica de la NASA. ¿Qué experimento o duda de combustión espacial deseas consultar?';
        speakVoice(messages[0]?.speech || welcomeSpeech, 1);
      }, 250);
    }
  };

  return (
    <>
      {/* Botón Flotante Redondo de Margaret (Solo la foto animada) */}
      {!isOpen && (
        <button
          type="button"
          className={`curie-floating-orb ${isCurieSpeaking ? 'orb-speaking' : ''}`}
          aria-label="Hablar con Margaret"
          onClick={handleOpenChat}
          title="Margaret · IA Científica de la NASA (Haz clic para hablar)"
        >
          {/* Ondas externas de voz al hablar */}
          {isCurieSpeaking && (
            <div className="curie-outer-waves">
              <span className="curie-voice-ring ring-1" />
              <span className="curie-voice-ring ring-2" />
              <span className="curie-voice-ring ring-3" />
            </div>
          )}

          {/* Avatar principal circular de Margaret Hamilton */}
          <div className={`curie-avatar-circle ${isCurieSpeaking ? 'curie-avatar-talking' : ''}`}>
            <img
              src={currentBotAvatar}
              alt="Margaret Hamilton"
              className={`curie-avatar-img ${isCurieSpeaking ? 'img-talking' : ''}`}
            />
            <span className={`curie-pulse-dot ${isCurieSpeaking ? 'speaking-dot' : ''}`} />
          </div>

          {/* Mini ecualizador de voz sobre el avatar */}
          {isCurieSpeaking && (
            <div className="curie-mini-eq" title="Margaret transmitiendo voz">
              <span className="eq-bar b1" />
              <span className="eq-bar b2" />
              <span className="eq-bar b3" />
              <span className="eq-bar b4" />
            </div>
          )}
        </button>
      )}

      {/* Recuadro flotante en la parte inferior derecha o maximizado */}
      {isOpen && (
        <>
          {isMaximized && (
            <div
              className="curie-maximized-backdrop"
              onClick={() => setIsMaximized(false)}
            />
          )}
          <div
            ref={windowContainerRef}
            className={`curie-chat-window ${isMaximized ? 'curie-maximized' : ''}`}
            aria-label="Ventana de Chat Margaret"
          >
            {/* Header con Avatar de Margaret y Controles */}
            <header className="curie-window-header">
              <div className="curie-header-left">
                <div className="curie-header-avatar-box">
                  {isCurieSpeaking && (
                    <>
                      <span className="curie-voice-ring ring-1" />
                      <span className="curie-voice-ring ring-2" />
                      <span className="curie-voice-ring ring-3" />
                    </>
                  )}
                  <div className={`curie-header-avatar ${isCurieSpeaking ? 'curie-avatar-talking' : ''}`}>
                    <img
                      src={currentBotAvatar}
                      alt="Margaret Hamilton"
                      className={`curie-avatar-img ${isCurieSpeaking ? 'img-talking' : ''}`}
                    />
                    <span className={`curie-status-dot ${isCurieSpeaking ? 'speaking' : 'online'}`} />
                  </div>

                  {isCurieSpeaking && (
                    <div className="curie-mini-eq" title="Margaret Hamilton transmitiendo voz">
                      <span className="eq-bar b1" />
                      <span className="eq-bar b2" />
                      <span className="eq-bar b3" />
                      <span className="eq-bar b4" />
                    </div>
                  )}
                </div>
                <div className="curie-header-info">
                  <div className="curie-title-row">
                    <h4 className="curie-agent-name">Margaret Hamilton</h4>
                  </div>
                  <span className="curie-status-label">
                    {isCurieSpeaking ? (
                      <span className="curie-speaking-text">
                        <span className="curie-eq-inline">
                          <span className="mini-bar mb1" />
                          <span className="mini-bar mb2" />
                          <span className="mini-bar mb3" />
                        </span>
                        {t('Hablando por voz...')}
                      </span>
                    ) : isSending ? (
                      t('Consultando catálogo NASA...')
                    ) : isListening ? (
                      t('Escuchando tu voz...')
                    ) : (
                      t('En línea • Voz Activa')
                    )}
                  </span>
                </div>
              </div>

              <div className="curie-header-controls">
                {/* Botón Silenciar / Activar Voz */}
                <button
                  type="button"
                  className="curie-control-btn"
                  onClick={() => setIsVoiceMuted(!isVoiceMuted)}
                  title={isVoiceMuted ? t('Activar voz') : t('Silenciar voz')}
                  aria-label={isVoiceMuted ? t('Activar voz') : t('Silenciar voz')}
                >
                  {isVoiceMuted ? '🔇' : '🔊'}
                </button>

                {/* Botón Reiniciar Chat */}
                <button
                  type="button"
                  className="curie-control-btn"
                  onClick={handleReset}
                  title={t('Reiniciar conversación')}
                  aria-label={t('Reiniciar conversación')}
                >
                  🔄
                </button>

                {/* Botón Agrandar / Minimizar */}
                {isMaximized ? (
                  <button
                    type="button"
                    className="curie-control-btn curie-minimize-btn"
                    onClick={() => setIsMaximized(false)}
                    title={t('Minimizar a tamaño normal')}
                    aria-label={t('Minimizar a tamaño normal')}
                  >
                    <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" strokeWidth="2.2">
                      <path d="M4 14h6v6M20 10h-6V4M14 10l7-7M10 14l-7 7" />
                    </svg>
                  </button>
                ) : (
                  <button
                    type="button"
                    className="curie-control-btn curie-expand-btn"
                    onClick={() => setIsMaximized(true)}
                    title={t('Agrandar chat')}
                    aria-label={t('Agrandar chat')}
                  >
                    <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" strokeWidth="2.2">
                      <path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7" />
                    </svg>
                  </button>
                )}

                {/* Botón Quitar / Cerrar Chat */}
                <button
                  type="button"
                  className="curie-control-btn curie-close-btn"
                  onClick={() => {
                    stopSpeechRecognition();
                    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
                      window.speechSynthesis.cancel();
                    }
                    setIsOpen(false);
                    setIsMaximized(false);
                  }}
                  title={t('Quitar chat')}
                  aria-label={t('Quitar chat')}
                >
                  ✕
                </button>
              </div>
            </header>

          {/* Subtítulo / Indicador de Audio en Vivo */}
          {audioFeedback && (
            <div className="curie-audio-bar">
              <span className="curie-audio-wave">●</span>
              <span className="curie-audio-text">{audioFeedback}</span>
            </div>
          )}

          {/* Feed de Mensajes */}
          <div className="curie-messages-viewport" ref={chatViewportRef} onScroll={handleScroll}>
            {messages.map((msg) => (
              <div
                key={msg.id}
                className={`curie-msg-row ${msg.sender === 'user' ? 'user-row' : 'bot-row'}`}
              >
                {/* Avatar de Marie Curie en los mensajes del bot */}
                {msg.sender === 'curie' && (
                  <div className="curie-msg-avatar-box">
                    {isCurieSpeaking && (speakingMsgId === msg.id || (!speakingMsgId && msg.id === messages[messages.length - 1]?.id)) && (
                      <>
                        <span className="curie-voice-ring ring-1" />
                        <span className="curie-voice-ring ring-2" />
                      </>
                    )}
                    <div
                      className={`curie-msg-avatar ${
                        isCurieSpeaking && (speakingMsgId === msg.id || (!speakingMsgId && msg.id === messages[messages.length - 1]?.id))
                          ? 'curie-avatar-talking'
                          : ''
                      }`}
                    >
                      <img
                        src={currentBotAvatar}
                        alt="Margaret Hamilton"
                        className={`curie-avatar-img ${
                          isCurieSpeaking && (speakingMsgId === msg.id || (!speakingMsgId && msg.id === messages[messages.length - 1]?.id))
                            ? 'img-talking'
                            : ''
                        }`}
                      />
                    </div>
                  </div>
                )}

                <div className={`curie-msg-bubble ${msg.sender === 'user' ? 'user-bubble' : 'bot-bubble'}`}>
                  <FormattedMessage text={msg.text} />
                  {msg.isStreaming && <span className="curie-streaming-cursor">▋</span>}

                  {/* Controles de chunks en streaming */}
                  {msg.isStreaming && (
                    <div style={{ marginTop: '8px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '6px' }}>
                      <span className="curie-chunk-badge" style={{ fontSize: '9px' }}>
                        ⚡ {lang === 'en' ? 'Streaming response chunks...' : 'Recibiendo información en chunks...'}
                      </span>
                      <button
                        type="button"
                        className="curie-fastforward-btn"
                        onClick={() => activeStreamRef.current?.fastForward()}
                        style={{ fontSize: '10px', padding: '2px 8px' }}
                      >
                        ⏩ {lang === 'en' ? 'Show all' : 'Mostrar todo'}
                      </button>
                    </div>
                  )}

                  {/* Tarjeta de Gráfica Comparativa de la NASA (colapsable y ligera) */}
                  {!msg.isStreaming && msg.ui_action?.action_type === 'SHOW_CHART' && msg.ui_action?.data_points && (
                    <CurieCollapsibleChart uiAction={msg.ui_action} />
                  )}

                  {/* Botón de Descarga de Reporte PDF */}
                  {!msg.isStreaming && msg.ui_action?.action_type === 'DOWNLOAD_REPORT' && msg.ui_action?.description && (
                    <div className="curie-inline-pdf-card curie-natural-enter">
                      <a
                        href={msg.ui_action.description}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="curie-pdf-download-btn"
                      >
                        📄 Descargar Reporte Ejecutivo en PDF
                      </a>
                    </div>
                  )}

                  {/* Tarjeta Interactiva de Llama 3D Configurada */}
                  {!msg.isStreaming && msg.sim_experiment && (msg.is_simulation_query || msg.ui_action?.action_type === 'SHOW_SIMULATION') && (
                    <div
                      className="curie-flame-sim-card curie-natural-enter"
                      style={{
                        marginTop: '10px',
                        padding: '12px 14px',
                        borderRadius: '12px',
                        background: 'linear-gradient(135deg, rgba(255, 118, 46, 0.15) 0%, rgba(9, 17, 34, 0.95) 100%)',
                        border: '1px solid rgba(255, 118, 46, 0.45)',
                        boxShadow: '0 6px 20px rgba(0, 0, 0, 0.5)',
                        display: 'flex',
                        flexDirection: 'column',
                        gap: '8px',
                      }}
                    >
                      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '8px' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                          <span style={{ fontSize: '18px' }}>🔥</span>
                          <div>
                            <b style={{ fontSize: '12.5px', color: '#ff9a4a', letterSpacing: '-0.2px' }}>
                              Llama 3D Configurada: {msg.sim_experiment.name || msg.sim_experiment.id}
                            </b>
                            <div style={{ fontSize: '11px', color: '#94a3b8' }}>
                              {msg.sim_experiment.fuel || 'Combustible NASA'} · O₂: <b>{msg.sim_experiment.o2}%</b> · P: <b>{msg.sim_experiment.pressure_kpa || 101.3} kPa</b>
                            </div>
                          </div>
                        </div>

                        <button
                          type="button"
                          onClick={() => handleLaunch3DSimulation(msg.sim_experiment)}
                          style={{
                            padding: '6px 14px',
                            background: 'linear-gradient(135deg, #f97316 0%, #ea580c 100%)',
                            color: '#ffffff',
                            border: 'none',
                            borderRadius: '8px',
                            fontWeight: 700,
                            fontSize: '11.5px',
                            cursor: 'pointer',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '6px',
                            boxShadow: '0 0 12px rgba(249, 115, 22, 0.4)',
                            transition: 'transform 0.15s',
                          }}
                        >
                          <span>🔥</span>
                          <span>{t('Simular Llama 3D')}</span>
                        </button>
                      </div>

                      {/* Selector de Otras Llamas Coincidentes */}
                      {msg.matching_flames && msg.matching_flames.length > 1 && (
                        <div style={{ borderTop: '1px solid rgba(255, 118, 46, 0.2)', paddingTop: '8px', display: 'flex', alignItems: 'center', gap: '6px', flexWrap: 'wrap' }}>
                          <span style={{ fontSize: '10.5px', color: '#cbd5e1', fontWeight: 600 }}>
                            {t('Otras llamas coincidentes:')}
                          </span>
                          {msg.matching_flames.map((fExp, fIdx) => {
                            const isCurr = (msg.sim_experiment?.id === fExp.id || msg.sim_experiment?.name === fExp.name);
                            return (
                              <button
                                key={`${fExp.id || 'fexp'}-${fIdx}`}
                                type="button"
                                onClick={() => handleLaunch3DSimulation(fExp)}
                                style={{
                                  padding: '2px 8px',
                                  fontSize: '10px',
                                  borderRadius: '6px',
                                  background: isCurr ? 'rgba(255, 118, 46, 0.35)' : 'rgba(255, 255, 255, 0.06)',
                                  border: `1px solid ${isCurr ? '#ff762e' : 'rgba(255, 255, 255, 0.15)'}`,
                                  color: isCurr ? '#ffffff' : '#94a3b8',
                                  cursor: 'pointer',
                                  fontWeight: isCurr ? 700 : 500,
                                }}
                              >
                                {fExp.name || fExp.id} ({fExp.fuel || 'NASA'}, {fExp.o2}% O₂)
                              </button>
                            );
                          })}
                        </div>
                      )}
                    </div>
                  )}

                  {/* Experimentos Encontrados / Evidencia con Origen de Investigación y Variables */}
                  {!msg.isStreaming && msg.should_show_experiments && msg.evidence_used && msg.evidence_used.length > 0 && (
                    <CurieMatchedExperiments
                      experiments={msg.evidence_used}
                      detectedConditions={msg.detected_conditions}
                      onSimulate={handleLaunch3DSimulation}
                    />
                  )}

                  <div className="curie-msg-footer">
                    <span className="curie-msg-time">{msg.time}</span>
                    {msg.sender === 'curie' && (
                      <button
                        type="button"
                        className={`curie-msg-speech-btn ${isCurieSpeaking && speakingMsgId === msg.id ? 'active' : ''}`}
                        onClick={() => {
                          if (isCurieSpeaking && speakingMsgId === msg.id) {
                            if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
                              window.speechSynthesis.cancel();
                            }
                            setIsCurieSpeaking(false);
                            setSpeakingMsgId(null);
                          } else {
                            speakVoice(msg.speech || msg.text, msg.id);
                          }
                        }}
                        title={isCurieSpeaking && speakingMsgId === msg.id ? 'Detener voz' : 'Escuchar a Margaret hablar'}
                      >
                        {isCurieSpeaking && speakingMsgId === msg.id ? '⏹️ Detener' : '🔊 Escuchar'}
                      </button>
                    )}
                  </div>
                </div>
              </div>
            ))}

            {/* Indicador de Pensando / Procesando en vivo */}
            {isSending && (
              <div className="curie-msg-row bot-row">
                <div className="curie-msg-avatar">
                  <img src={POSES.pensando} alt="Margaret Pensando" />
                </div>
                <div className="curie-msg-bubble bot-bubble curie-processing-box" style={{ maxWidth: '85%' }}>
                  <span className="curie-processing-spinner" />
                  <span style={{ fontSize: '11.5px', color: '#7dd3fc', lineHeight: 1.4 }}>
                    {PROCESSING_STAGES[lang]?.[processingStageIndex] || PROCESSING_STAGES.es[processingStageIndex % 4]}
                  </span>
                </div>
              </div>
            )}

            {/* Botón flotante para ir hasta el final */}
            {showScrollBottom && (
              <div className="curie-scroll-bottom-container">
                <button
                  type="button"
                  className="curie-scroll-bottom-btn"
                  onClick={scrollToBottom}
                  title="Ir hasta el final del chat"
                >
                  <span className="scroll-btn-arrow">↓</span>
                  <span>{lang === 'en' ? 'Scroll to bottom' : 'Ir hasta el final'}</span>
                  <span className="scroll-btn-arrow">↓</span>
                </button>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {/* Sugerencias Rápidas */}
          <div className="curie-quick-chips">
            <button
              type="button"
              className="curie-chip"
              onClick={() => handleSend('compara el experimento BRE-19039-01 con BRE-19039-02')}
            >
              ⚖️ Comparar ensayos BRE
            </button>
            <button
              type="button"
              className="curie-chip"
              onClick={() => handleSend('cuéntame sobre la investigación CFI-G y llamas frías')}
            >
              🔬 ¿Qué es CFI-G?
            </button>
            <button
              type="button"
              className="curie-chip"
              onClick={() => handleSend('¿Por qué el fuego se apaga en microgravedad?')}
            >
              🌌 Fuego en Microgravedad
            </button>
          </div>

          {/* Barra de Entrada de Mensaje con Botón de Audio / Micrófono */}
          <div className="curie-input-area">
            <input
              type="text"
              className="curie-text-input"
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={isListening ? t('Escuchando tu voz...') : t('Escribe tu pregunta para Margaret...')}
              disabled={isSending}
            />

            {/* Botón de Micrófono (Audio STT) */}
            <button
              type="button"
              className={`curie-mic-btn ${isListening ? 'recording' : ''}`}
              onClick={toggleMic}
              title={isListening ? t('Detener micrófono') : t('Hablar por micrófono')}
              disabled={isSending}
            >
              {isListening ? '🛑' : '🎙️'}
            </button>

            {/* Botón Enviar */}
            <button
              type="button"
              className="curie-send-btn"
              onClick={() => handleSend()}
              disabled={isSending || !inputValue.trim()}
              title={t('Enviar mensaje')}
            >
              ➤
            </button>
          </div>
        </div>
      </>
    )}

      {/* Estilos encapsulados para el recuadro flotante y el lanzador */}
      <style jsx>{`
        /* Botón Flotante Redondo de Marie Curie (Solo la foto con animación) */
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

        .curie-floating-orb.orb-speaking {
          animation: floatingButtonTalkPulse 1s infinite alternate;
        }

        @keyframes floatingButtonTalkPulse {
          0% {
            transform: translateY(0) scale(1);
          }
          100% {
            transform: translateY(-2px) scale(1.04);
          }
        }

        /* Contenedores relativos para el avatar con ondas de voz y ecualizador */
        .curie-avatar-box {
          position: relative;
          width: 56px;
          height: 56px;
          display: flex;
          align-items: center;
          justify-content: center;
          flex-shrink: 0;
        }

        .curie-header-avatar-box {
          position: relative;
          width: 40px;
          height: 40px;
          display: flex;
          align-items: center;
          justify-content: center;
          flex-shrink: 0;
        }

        .curie-msg-avatar-box {
          position: relative;
          width: 34px;
          height: 34px;
          display: flex;
          align-items: center;
          justify-content: center;
          flex-shrink: 0;
          margin-top: 2px;
        }

        /* Ondas expansivas de voz (Holographic Voice Waves) */
        .curie-outer-waves {
          position: absolute;
          inset: 0;
          border-radius: 50%;
          pointer-events: none;
          z-index: 1;
        }

        .curie-voice-ring {
          position: absolute;
          inset: -4px;
          border-radius: 50%;
          border: 1.5px solid #00f0ff;
          pointer-events: none;
          z-index: 1;
          opacity: 0;
          animation: voiceRingPulse 1.4s cubic-bezier(0.1, 0.8, 0.3, 1) infinite;
        }

        .curie-voice-ring.ring-1 {
          animation-delay: 0s;
        }
        .curie-voice-ring.ring-2 {
          animation-delay: 0.45s;
        }
        .curie-voice-ring.ring-3 {
          animation-delay: 0.9s;
        }

        @keyframes voiceRingPulse {
          0% {
            transform: scale(0.96);
            opacity: 0.95;
            border-color: rgba(0, 240, 255, 0.95);
            box-shadow: 0 0 10px rgba(0, 240, 255, 0.6);
          }
          50% {
            border-color: rgba(56, 189, 248, 0.5);
            box-shadow: 0 0 16px rgba(56, 189, 248, 0.35);
          }
          100% {
            transform: scale(1.68);
            opacity: 0;
            border-color: rgba(0, 240, 255, 0);
            box-shadow: none;
          }
        }

        .curie-avatar-circle {
          position: relative;
          width: 68px;
          height: 68px;
          border-radius: 50%;
          border: 2.5px solid #00f0ff;
          overflow: hidden;
          background: radial-gradient(circle, #172554 0%, #070d1b 100%);
          display: flex;
          align-items: center;
          justify-content: center;
          flex-shrink: 0;
          z-index: 2;
          box-shadow: 0 10px 30px rgba(0, 0, 0, 0.8), 0 0 25px rgba(0, 240, 255, 0.45);
          transition: border-color 0.3s, box-shadow 0.3s, transform 0.3s;
        }

        .curie-floating-orb:hover .curie-avatar-circle {
          border-color: #38bdf8;
          box-shadow: 0 14px 40px rgba(0, 0, 0, 0.9), 0 0 35px rgba(0, 240, 255, 0.7);
        }

        /* Avatar en estado hablando (Borde resplandeciente) */
        .curie-avatar-talking {
          border-color: #00f0ff !important;
          box-shadow: 0 0 24px rgba(0, 240, 255, 0.95), 0 0 40px rgba(56, 189, 248, 0.5), inset 0 0 12px rgba(0, 240, 255, 0.5) !important;
          animation: talkingBorderGlow 0.7s infinite alternate !important;
        }

        @keyframes talkingBorderGlow {
          0% {
            border-color: #38bdf8;
            box-shadow: 0 0 10px rgba(56, 189, 248, 0.7), inset 0 0 4px rgba(56, 189, 248, 0.3);
          }
          100% {
            border-color: #00f0ff;
            box-shadow: 0 0 20px rgba(0, 240, 255, 0.95), 0 0 32px rgba(0, 194, 255, 0.5), inset 0 0 10px rgba(0, 240, 255, 0.6);
          }
        }

        .curie-avatar-img {
          width: 100%;
          height: 100%;
          object-fit: cover;
          object-position: top center;
          transition: transform 0.15s ease-out;
        }

        /* Movimiento de cabeza y boca mientras Curie habla */
        .img-talking {
          animation: curieTalkingHead 0.32s infinite ease-in-out alternate;
          filter: drop-shadow(0 0 4px rgba(0, 240, 255, 0.4));
        }

        @keyframes curieTalkingHead {
          0% {
            transform: scale(1.02) translateY(0);
          }
          50% {
            transform: scale(1.06, 0.96) translateY(-1.5px);
          }
          100% {
            transform: scale(0.98, 1.03) translateY(1px);
          }
        }

        /* Mini ecualizador de audio en el casco de Marie Curie */
        .curie-mini-eq {
          position: absolute;
          bottom: -4px;
          left: 50%;
          transform: translateX(-50%);
          display: flex;
          align-items: flex-end;
          gap: 2px;
          height: 12px;
          background: rgba(7, 13, 27, 0.9);
          padding: 2px 4px;
          border-radius: 6px;
          border: 1px solid rgba(0, 240, 255, 0.6);
          box-shadow: 0 0 8px rgba(0, 240, 255, 0.7);
          z-index: 10;
        }

        .eq-bar {
          width: 2.5px;
          background: #00f0ff;
          border-radius: 1px;
          animation: eqDance 0.5s infinite ease-in-out alternate;
        }
        .eq-bar.b1 { height: 4px; animation-delay: 0.05s; }
        .eq-bar.b2 { height: 10px; animation-delay: 0.22s; }
        .eq-bar.b3 { height: 7px; animation-delay: 0.12s; }
        .eq-bar.b4 { height: 9px; animation-delay: 0.3s; }

        @keyframes eqDance {
          0% { height: 3px; background: #38bdf8; }
          50% { height: 11px; background: #00f0ff; }
          100% { height: 4px; background: #38bdf8; }
        }

        .curie-pulse-dot {
          position: absolute;
          bottom: 2px;
          right: 2px;
          width: 12px;
          height: 12px;
          border-radius: 50%;
          background: #22c55e;
          border: 2px solid #070d1b;
          box-shadow: 0 0 8px #22c55e;
          z-index: 3;
        }

        /* Punto de estado cuando está hablando */
        .speaking-dot {
          background: #00f0ff !important;
          border-color: #070d1b !important;
          box-shadow: 0 0 10px #00f0ff !important;
          animation: pulseSpeakingDot 0.6s infinite alternate !important;
        }

        @keyframes pulseSpeakingDot {
          0% { transform: scale(0.9); opacity: 0.8; }
          100% { transform: scale(1.35); opacity: 1; box-shadow: 0 0 14px #00f0ff; }
        }


        /* Fondo difuminado al maximizar el chat */
        .curie-maximized-backdrop {
          position: fixed;
          inset: 0;
          background: rgba(3, 8, 20, 0.72);
          backdrop-filter: blur(10px);
          -webkit-backdrop-filter: blur(10px);
          z-index: 99985;
          animation: curieBackdropFade 0.25s ease-out;
        }

        @keyframes curieBackdropFade {
          from { opacity: 0; }
          to { opacity: 1; }
        }

        /* Ventana / Recuadro Flotante en la Esquina Inferior Derecha */
        .curie-chat-window {
          position: fixed;
          bottom: 84px;
          right: 24px;
          width: 440px;
          max-width: calc(100vw - 32px);
          height: 600px;
          max-height: calc(100vh - 100px);
          background: rgba(7, 13, 27, 0.97);
          border: 1px solid rgba(56, 189, 248, 0.35);
          border-radius: 20px;
          box-shadow: 0 20px 50px rgba(0, 0, 0, 0.8), 0 0 35px rgba(56, 189, 248, 0.2);
          backdrop-filter: blur(20px);
          -webkit-backdrop-filter: blur(20px);
          z-index: 99990;
          display: flex;
          flex-direction: column;
          overflow: hidden;
          overscroll-behavior: contain !important;
          font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
          animation: slideUpIn 0.25s ease-out;
          transition: width 0.28s cubic-bezier(0.16, 1, 0.3, 1), height 0.28s cubic-bezier(0.16, 1, 0.3, 1), transform 0.28s cubic-bezier(0.16, 1, 0.3, 1), border-radius 0.28s ease;
        }

        /* Estado Maximizado / Agrandado del Chat */
        .curie-chat-window.curie-maximized {
          bottom: auto;
          right: auto;
          top: 50%;
          left: 50%;
          transform: translate(-50%, -50%);
          width: min(1200px, calc(100vw - 48px));
          max-width: calc(100vw - 48px);
          height: min(840px, calc(100vh - 48px));
          max-height: calc(100vh - 48px);
          border-radius: 22px;
          border: 1.5px solid rgba(0, 229, 255, 0.5);
          box-shadow: 0 25px 80px rgba(0, 0, 0, 0.95), 0 0 60px rgba(0, 229, 255, 0.3);
        }

        .curie-chat-window.curie-maximized .curie-msg-bubble {
          max-width: 80%;
          font-size: 14.5px;
          line-height: 1.6;
        }

        .curie-chat-window.curie-maximized .curie-messages-viewport {
          padding: 24px 32px;
          gap: 16px;
        }

        @keyframes slideUpIn {
          from {
            opacity: 0;
            transform: translateY(16px) scale(0.97);
          }
          to {
            opacity: 1;
            transform: translateY(0) scale(1);
          }
        }

        /* Header */
        .curie-window-header {
          padding: 12px 16px;
          background: linear-gradient(180deg, rgba(56, 189, 248, 0.12) 0%, rgba(7, 13, 27, 0.6) 100%);
          border-bottom: 1px solid rgba(56, 189, 248, 0.2);
          display: flex;
          align-items: center;
          justify-content: space-between;
          flex-shrink: 0;
        }

        .curie-header-left {
          display: flex;
          align-items: center;
          gap: 10px;
        }

        .curie-header-avatar {
          position: relative;
          width: 40px;
          height: 40px;
          border-radius: 50%;
          border: 2px solid #38bdf8;
          overflow: hidden;
          background: #0f172a;
          flex-shrink: 0;
        }

        .curie-header-avatar img {
          width: 100%;
          height: 100%;
          object-fit: cover;
          object-position: top center;
        }

        .curie-status-dot {
          position: absolute;
          bottom: 1px;
          right: 1px;
          width: 9px;
          height: 9px;
          border-radius: 50%;
          background: #22c55e;
          border: 2px solid #070d1b;
        }

        .curie-status-dot.speaking {
          background: #38bdf8;
          box-shadow: 0 0 8px #38bdf8;
          animation: pulseSpeaking 1s infinite alternate;
        }

        @keyframes pulseSpeaking {
          0% { transform: scale(0.9); }
          100% { transform: scale(1.3); }
        }

        .curie-title-row {
          display: flex;
          align-items: center;
          gap: 6px;
        }

        .curie-agent-name {
          margin: 0;
          font-size: 0.95rem;
          font-weight: 700;
          color: #f8fafc;
        }

        .curie-badge-tag {
          font-size: 0.62rem;
          font-weight: 800;
          background: rgba(56, 189, 248, 0.2);
          color: #38bdf8;
          border: 1px solid rgba(56, 189, 248, 0.4);
          padding: 1px 5px;
          border-radius: 4px;
        }

        .badge-speaking {
          background: rgba(0, 240, 255, 0.25) !important;
          color: #00f0ff !important;
          border-color: rgba(0, 240, 255, 0.6) !important;
          box-shadow: 0 0 10px rgba(0, 240, 255, 0.4) !important;
          animation: pulseSpeakingBadge 1s infinite alternate;
        }

        @keyframes pulseSpeakingBadge {
          0% { opacity: 0.85; }
          100% { opacity: 1; }
        }

        .curie-speaking-text {
          color: #00f0ff;
          font-weight: 600;
          display: inline-flex;
          align-items: center;
          gap: 4px;
        }

        .curie-eq-inline {
          display: inline-flex;
          align-items: flex-end;
          gap: 2px;
          height: 10px;
        }

        .mini-bar {
          width: 2px;
          background: #00f0ff;
          border-radius: 1px;
          animation: eqDance 0.45s infinite ease-in-out alternate;
        }
        .mini-bar.mb1 { height: 3px; animation-delay: 0.05s; }
        .mini-bar.mb2 { height: 9px; animation-delay: 0.2s; }
        .mini-bar.mb3 { height: 6px; animation-delay: 0.12s; }

        .curie-status-label {
          font-size: 0.72rem;
          color: #94a3b8;
          display: block;
        }

        .curie-header-controls {
          display: flex;
          align-items: center;
          gap: 6px;
        }

        .curie-control-btn {
          background: rgba(255, 255, 255, 0.06);
          border: 1px solid rgba(255, 255, 255, 0.1);
          color: #cbd5e1;
          width: 32px;
          height: 32px;
          border-radius: 8px;
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 0.85rem;
          transition: all 0.2s;
        }

        .curie-control-btn:hover {
          background: rgba(56, 189, 248, 0.2);
          color: #38bdf8;
          border-color: rgba(56, 189, 248, 0.4);
        }

        .curie-expand-btn:hover {
          background: rgba(0, 240, 255, 0.2);
          color: #00f0ff;
          border-color: rgba(0, 240, 255, 0.5);
          box-shadow: 0 0 10px rgba(0, 240, 255, 0.3);
        }

        .curie-minimize-btn:hover {
          background: rgba(168, 85, 247, 0.2);
          color: #c084fc;
          border-color: rgba(168, 85, 247, 0.5);
          box-shadow: 0 0 10px rgba(168, 85, 247, 0.3);
        }

        .curie-close-btn:hover {
          background: rgba(239, 68, 68, 0.25);
          color: #ef4444;
          border-color: rgba(239, 68, 68, 0.4);
        }

        /* Barra de Audio */
        .curie-audio-bar {
          background: rgba(56, 189, 248, 0.1);
          border-bottom: 1px solid rgba(56, 189, 248, 0.2);
          padding: 6px 14px;
          display: flex;
          align-items: center;
          gap: 8px;
          font-size: 0.75rem;
          color: #38bdf8;
        }

        .curie-audio-wave {
          color: #ef4444;
          animation: waveBlink 0.8s infinite;
        }

        @keyframes waveBlink {
          0%, 100% { opacity: 1; }
          50% { opacity: 0.3; }
        }

        .curie-audio-text {
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }

        /* Viewport de Mensajes */
        .curie-messages-viewport {
          flex: 1;
          overflow-y: auto;
          overscroll-behavior: contain !important;
          padding: 14px;
          display: flex;
          flex-direction: column;
          gap: 12px;
        }

        .curie-msg-row {
          display: flex;
          gap: 10px;
          align-items: flex-start;
        }

        .curie-msg-row.user-row {
          justify-content: flex-end;
        }

        .curie-msg-avatar {
          position: relative;
          width: 34px;
          height: 34px;
          border-radius: 50%;
          border: 1.5px solid #38bdf8;
          overflow: hidden;
          background: #0f172a;
          flex-shrink: 0;
          box-shadow: 0 0 10px rgba(56, 189, 248, 0.2);
          z-index: 2;
          transition: border-color 0.3s, box-shadow 0.3s;
        }

        .curie-msg-avatar img {
          width: 100%;
          height: 100%;
          object-fit: cover;
          object-position: top center;
          transition: transform 0.15s ease-out;
        }

        .curie-msg-bubble {
          max-width: 82%;
          padding: 10px 14px;
          border-radius: 14px;
          font-size: 0.85rem;
          line-height: 1.45;
          position: relative;
        }

        .curie-msg-bubble.user-bubble {
          background: linear-gradient(135deg, #0284c7 0%, #0369a1 100%);
          color: #f0f9ff;
          border-bottom-right-radius: 4px;
          border: 1px solid rgba(56, 189, 248, 0.4);
        }

        .curie-msg-bubble.bot-bubble {
          background: rgba(15, 23, 42, 0.85);
          color: #e2e8f0;
          border-bottom-left-radius: 4px;
          border: 1px solid rgba(56, 189, 248, 0.25);
          box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
        }

        .curie-msg-footer {
          display: flex;
          align-items: center;
          justify-content: space-between;
          margin-top: 6px;
          padding-top: 4px;
          border-top: 1px solid rgba(255, 255, 255, 0.05);
        }

        .curie-msg-time {
          font-size: 0.65rem;
          color: #94a3b8;
        }

        .curie-msg-speech-btn {
          background: rgba(56, 189, 248, 0.1);
          border: 1px solid rgba(56, 189, 248, 0.3);
          color: #7dd3fc;
          font-size: 0.7rem;
          font-weight: 600;
          padding: 2px 7px;
          border-radius: 6px;
          cursor: pointer;
          display: inline-flex;
          align-items: center;
          gap: 4px;
          transition: all 0.2s ease;
        }

        .curie-msg-speech-btn:hover {
          background: rgba(0, 240, 255, 0.2);
          border-color: #00f0ff;
          color: #ffffff;
          transform: scale(1.05);
        }

        .curie-msg-speech-btn.active {
          background: rgba(0, 240, 255, 0.3);
          border-color: #00f0ff;
          color: #00f0ff;
          box-shadow: 0 0 10px rgba(0, 240, 255, 0.6);
          animation: pulseSpeakingBadge 0.8s infinite alternate;
        }

        /* Formateo de Mensaje */
        .curie-formatted-text {
          display: flex;
          flex-direction: column;
          gap: 6px;
        }

        .curie-h3 {
          font-size: 0.95rem;
          font-weight: 700;
          color: #38bdf8;
          margin: 4px 0 2px 0;
        }

        .curie-h4 {
          font-size: 0.88rem;
          font-weight: 600;
          color: #bae6fd;
          margin: 2px 0;
        }

        .curie-p {
          margin: 0;
        }

        .curie-msg-spacer {
          height: 4px;
        }

        .curie-bullet {
          display: flex;
          align-items: flex-start;
          gap: 6px;
        }

        .curie-bullet-dot {
          color: #38bdf8;
        }

        .curie-quote {
          margin: 4px 0;
          padding: 4px 10px;
          background: rgba(56, 189, 248, 0.08);
          border-left: 3px solid #38bdf8;
          font-style: italic;
          color: #cbd5e1;
        }

        .curie-table-row {
          display: flex;
          gap: 8px;
          padding: 4px 0;
          border-bottom: 1px solid rgba(255, 255, 255, 0.06);
          font-size: 0.78rem;
        }

        .curie-table-cell {
          flex: 1;
        }

        .curie-badge {
          display: inline-block;
          font-size: 0.7rem;
          font-weight: 700;
          padding: 1px 6px;
          border-radius: 4px;
          margin: 0 2px;
        }

        .curie-badge.badge-ext {
          background: rgba(239, 68, 68, 0.2);
          color: #fca5a5;
          border: 1px solid rgba(239, 68, 68, 0.4);
        }

        .curie-badge.badge-sust {
          background: rgba(34, 197, 94, 0.2);
          color: #86efac;
          border: 1px solid rgba(34, 197, 94, 0.4);
        }

        .curie-strong {
          color: #f8fafc;
          font-weight: 700;
        }

        .curie-em {
          color: #93c5fd;
          font-style: italic;
        }

        /* Tarjeta de Gráfica Inline */
        .curie-inline-chart-card {
          margin-top: 8px;
          padding: 10px;
          background: rgba(10, 18, 36, 0.9);
          border: 1px solid rgba(56, 189, 248, 0.3);
          border-radius: 10px;
        }

        .curie-chart-header {
          display: flex;
          align-items: center;
          gap: 6px;
          margin-bottom: 8px;
          font-size: 0.78rem;
          font-weight: 700;
          color: #38bdf8;
        }

        .curie-chart-bars {
          display: flex;
          flex-direction: column;
          gap: 6px;
        }

        .curie-bar-row {
          display: flex;
          flex-direction: column;
          gap: 2px;
        }

        .bar-label-line {
          display: flex;
          justify-content: space-between;
          font-size: 0.72rem;
        }

        .bar-exp-name {
          color: #e2e8f0;
          font-weight: 600;
        }

        .bar-category {
          font-size: 0.68rem;
          font-weight: 700;
        }

        .bar-track {
          position: relative;
          height: 14px;
          background: rgba(255, 255, 255, 0.08);
          border-radius: 4px;
          overflow: hidden;
          display: flex;
          align-items: center;
        }

        .bar-fill {
          height: 100%;
          border-radius: 4px;
          transition: width 0.4s ease;
        }

        .bar-val {
          position: absolute;
          right: 6px;
          font-size: 0.65rem;
          font-weight: 700;
          color: #f8fafc;
          text-shadow: 0 1px 2px rgba(0, 0, 0, 0.8);
        }

        /* Botón de Descarga PDF */
        .curie-inline-pdf-card {
          margin-top: 8px;
        }

        .curie-pdf-download-btn {
          display: block;
          text-align: center;
          background: linear-gradient(135deg, #0284c7 0%, #0369a1 100%);
          color: #f0f9ff;
          padding: 8px 12px;
          border-radius: 8px;
          font-weight: 600;
          font-size: 0.78rem;
          text-decoration: none;
          border: 1px solid rgba(56, 189, 248, 0.4);
          transition: transform 0.2s;
        }

        .curie-pdf-download-btn:hover {
          transform: translateY(-1px);
          background: linear-gradient(135deg, #0369a1 0%, #075985 100%);
        }

        /* Tarjeta Interactiva de Simulación 3D */
        .curie-inline-sim-card {
          margin-top: 10px;
          margin-bottom: 4px;
          padding: 12px 14px;
          background: linear-gradient(135deg, rgba(8, 18, 40, 0.95) 0%, rgba(14, 30, 68, 0.9) 100%);
          border: 1.5px solid rgba(0, 240, 255, 0.45);
          border-radius: 12px;
          box-shadow: 0 4px 18px rgba(0, 240, 255, 0.15);
        }

        .curie-sim-header {
          display: flex;
          align-items: center;
          gap: 10px;
          margin-bottom: 10px;
        }

        .sim-fire-icon {
          font-size: 1.35rem;
          filter: drop-shadow(0 0 6px rgba(0, 240, 255, 0.8));
          animation: flamePulse 1.5s infinite alternate;
        }

        @keyframes flamePulse {
          0% { transform: scale(0.95); }
          100% { transform: scale(1.15); }
        }

        .sim-header-info {
          display: flex;
          flex-direction: column;
          gap: 2px;
        }

        .sim-title {
          font-size: 0.82rem;
          color: #f8fafc;
          font-weight: 700;
        }

        .sim-subtitle {
          font-size: 0.72rem;
          color: #94a3b8;
        }

        .curie-sim-launch-btn {
          width: 100%;
          display: flex;
          align-items: center;
          justify-content: space-between;
          padding: 8px 14px;
          background: linear-gradient(135deg, #0284c7 0%, #0369a1 100%);
          color: #ffffff;
          border: 1px solid #38bdf8;
          border-radius: 8px;
          font-size: 0.78rem;
          font-weight: 700;
          cursor: pointer;
          transition: all 0.2s ease;
          box-shadow: 0 4px 12px rgba(2, 132, 199, 0.3);
        }

        .curie-sim-launch-btn:hover {
          background: linear-gradient(135deg, #0ea5e9 0%, #0284c7 100%);
          border-color: #00f0ff;
          transform: translateY(-1px);
          box-shadow: 0 6px 18px rgba(0, 240, 255, 0.4);
        }

        .sim-badge-cta {
          font-size: 0.65rem;
          background: rgba(0, 0, 0, 0.35);
          padding: 2px 6px;
          border-radius: 4px;
          color: #7dd3fc;
        }

        /* Typing Dots */
        .curie-typing-bubble {
          display: flex;
          align-items: center;
          gap: 4px;
          padding: 10px 14px;
        }

        .typing-dot {
          width: 6px;
          height: 6px;
          border-radius: 50%;
          background: #38bdf8;
          animation: typingBounce 1.2s infinite ease-in-out;
        }

        .typing-dot:nth-child(2) { animation-delay: 0.2s; }
        .typing-dot:nth-child(3) { animation-delay: 0.4s; }

        @keyframes typingBounce {
          0%, 60%, 100% { transform: translateY(0); opacity: 0.4; }
          30% { transform: translateY(-4px); opacity: 1; }
        }

        /* Chips Rápidos */
        .curie-quick-chips {
          padding: 6px 14px;
          display: flex;
          gap: 6px;
          overflow-x: auto;
          white-space: nowrap;
          border-top: 1px solid rgba(255, 255, 255, 0.05);
          background: rgba(5, 10, 22, 0.6);
          scrollbar-width: none;
        }

        .curie-quick-chips::-webkit-scrollbar {
          display: none;
        }

        .curie-chip {
          background: rgba(56, 189, 248, 0.1);
          border: 1px solid rgba(56, 189, 248, 0.25);
          color: #bae6fd;
          font-size: 0.72rem;
          padding: 4px 10px;
          border-radius: 12px;
          cursor: pointer;
          transition: all 0.2s;
          flex-shrink: 0;
        }

        .curie-chip:hover {
          background: rgba(56, 189, 248, 0.22);
          border-color: #38bdf8;
          color: #f0f9ff;
        }

        /* Área de Input */
        .curie-input-area {
          padding: 10px 14px;
          background: rgba(10, 17, 34, 0.95);
          border-top: 1px solid rgba(56, 189, 248, 0.2);
          display: flex;
          align-items: center;
          gap: 8px;
          flex-shrink: 0;
        }

        .curie-text-input {
          flex: 1;
          background: rgba(15, 23, 42, 0.85);
          border: 1px solid rgba(56, 189, 248, 0.3);
          border-radius: 10px;
          color: #f8fafc;
          padding: 8px 12px;
          font-size: 0.82rem;
          outline: none;
          transition: border-color 0.2s;
        }

        .curie-text-input:focus {
          border-color: #38bdf8;
          box-shadow: 0 0 10px rgba(56, 189, 248, 0.2);
        }

        .curie-text-input:disabled {
          opacity: 0.5;
        }

        .curie-mic-btn {
          width: 36px;
          height: 36px;
          border-radius: 10px;
          background: rgba(255, 255, 255, 0.08);
          border: 1px solid rgba(255, 255, 255, 0.15);
          color: #f8fafc;
          font-size: 1rem;
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          transition: all 0.2s;
        }

        .curie-mic-btn:hover {
          background: rgba(56, 189, 248, 0.2);
          border-color: #38bdf8;
        }

        .curie-mic-btn.recording {
          background: rgba(239, 68, 68, 0.25);
          border-color: #ef4444;
          box-shadow: 0 0 12px rgba(239, 68, 68, 0.5);
          animation: micPulse 1s infinite alternate;
        }

        @keyframes micPulse {
          0% { transform: scale(1); }
          100% { transform: scale(1.08); }
        }

        .curie-send-btn {
          width: 36px;
          height: 36px;
          border-radius: 10px;
          background: linear-gradient(135deg, #0284c7 0%, #0369a1 100%);
          border: 1px solid rgba(56, 189, 248, 0.4);
          color: #f0f9ff;
          font-size: 0.9rem;
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          transition: all 0.2s;
        }

        .curie-send-btn:hover:not(:disabled) {
          background: linear-gradient(135deg, #0369a1 0%, #075985 100%);
          transform: translateY(-1px);
        }

        .curie-send-btn:disabled {
          opacity: 0.4;
          cursor: not-allowed;
        }
      `}</style>
    </>
  );
}
