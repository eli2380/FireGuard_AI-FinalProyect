'use client';

import React, { useState, useEffect, useRef } from 'react';
import { useI18n } from '@/context/I18nContext';
import { useNavigation } from '@/context/NavigationContext';
import {
  askCurieBackend,
  initAssistantSession,
  resetSessionApi,
} from '@/lib/api';
import {
  BENCHMARK_EXPERIMENTS,
  detectFuelProfile,
  FUEL_PROFILES,
} from '@/lib/flame3dProfiles';
import CurieMatchedExperiments from '@/components/common/CurieMatchedExperiments';
import CurieCollapsibleChart from '@/components/common/CurieCollapsibleChart';
import { searchExperimentsByVariables, applyCurieFilterToFrontend, shouldShowExperimentsList } from '@/lib/curieSearchService';
import { splitTextIntoChunks, streamChunks, PROCESSING_STAGES } from '@/lib/chunkStreamer';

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

// Renderizador Markdown simple y estilizado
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
    <div className="curie-formatted-text" style={{ fontSize: '13.5px', lineHeight: 1.6, color: '#e2e8f0' }}>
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
              <table style={{ width: '100%', minWidth: '520px', borderCollapse: 'collapse', fontSize: '12px', textAlign: 'left', display: 'table' }}>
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
                        <td key={cIdx} style={{ padding: '7px 12px', color: '#cbd5e1', lineHeight: 1.4, display: 'table-cell', borderRight: '1px solid rgba(255, 255, 255, 0.05)' }}>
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
        if (!trimmed) return <div key={idx} style={{ height: '8px' }} />;

        if (trimmed.startsWith('### ')) {
          return (
            <h4 key={idx} style={{ margin: '12px 0 6px 0', fontSize: '15px', color: '#00e5ff', fontWeight: 700 }}>
              {trimmed.replace(/^###\s+/, '')}
            </h4>
          );
        }
        if (trimmed.startsWith('#### ')) {
          return (
            <h5 key={idx} style={{ margin: '10px 0 4px 0', fontSize: '14px', color: '#38bdf8', fontWeight: 600 }}>
              {trimmed.replace(/^####\s+/, '')}
            </h5>
          );
        }

        if (trimmed.startsWith('> ')) {
          return (
            <blockquote
              key={idx}
              style={{
                margin: '8px 0',
                padding: '8px 14px',
                borderLeft: '3px solid #00e5ff',
                background: 'rgba(0, 229, 255, 0.08)',
                borderRadius: '0 8px 8px 0',
                color: '#cbd5e1',
                fontSize: '13px',
              }}
            >
              {trimmed.replace(/^>\s+/, '')}
            </blockquote>
          );
        }

        if (trimmed.startsWith('* ') || trimmed.startsWith('- ') || /^\d+\./.test(trimmed)) {
          const cleanLine = trimmed.replace(/^(\*|-|\d+\.)\s+/, '');
          return (
            <div key={idx} style={{ display: 'flex', gap: '8px', margin: '4px 0', alignItems: 'flex-start' }}>
              <span style={{ color: '#00e5ff', fontWeight: 800 }}>•</span>
              <span>{renderInlineMarkdown(cleanLine)}</span>
            </div>
          );
        }

        return (
          <p key={idx} style={{ margin: '4px 0' }}>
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
        return (
          <span
            key={i}
            style={{
              background: 'rgba(244, 63, 94, 0.15)',
              color: '#f43f5e',
              border: '1px solid rgba(244, 63, 94, 0.3)',
              padding: '1px 6px',
              borderRadius: '4px',
              fontWeight: 700,
            }}
          >
            {boldText}
          </span>
        );
      }
      if (boldText.toLowerCase().includes('sostenida') || boldText.toLowerCase().includes('sustained')) {
        return (
          <span
            key={i}
            style={{
              background: 'rgba(37, 240, 138, 0.15)',
              color: '#25f08a',
              border: '1px solid rgba(37, 240, 138, 0.3)',
              padding: '1px 6px',
              borderRadius: '4px',
              fontWeight: 700,
            }}
          >
            {boldText}
          </span>
        );
      }
      return <strong key={i} style={{ color: '#ffffff', fontWeight: 700 }}>{boldText}</strong>;
    }
    if (part.startsWith('*') && part.endsWith('*')) {
      return <em key={i} style={{ color: '#38bdf8' }}>{part.slice(1, -1)}</em>;
    }
    return part;
  });
}

export default function ChatView() {
  const { lang, t } = useI18n();
  const { go } = useNavigation();

  const [pose, setPose] = useState('quieta');
  const [talkingFrame, setTalkingFrame] = useState(0);
  const [isCurieSpeaking, setIsCurieSpeaking] = useState(false);
  const [isVoiceMuted, setIsVoiceMuted] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [inputValue, setInputValue] = useState('');
  const [isSending, setIsSending] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const [processingStageIndex, setProcessingStageIndex] = useState(0);
  const [showScrollBottom, setShowScrollBottom] = useState(false);

  const activeStreamRef = useRef(null);
  const processingIntervalRef = useRef(null);
  const chatViewportRef = useRef(null);

  const [messages, setMessages] = useState([
    {
      id: 1,
      sender: 'curie',
      text:
        lang === 'en'
          ? 'Hello! I am **Margaret Hamilton**, your NASA scientific assistant. You can ask me about spacecraft combustion, compare NASA trials (like BRE, BASS, or CFI-G), or explore microgravity flame behavior.'
          : '¡Hola! Soy **Margaret Hamilton**, tu asistente científica de la NASA. Puedes consultarme dudas sobre combustión espacial, pedirme comparar experimentos (como BRE, BASS o CFI-G) o explorar el comportamiento de las llamas en microgravedad.',
      speech:
        lang === 'en'
          ? 'Hello! I am Margaret Hamilton, your NASA scientific assistant. How can I help your mission today?'
          : '¡Hola! Soy Margaret Hamilton, tu asistente científica de la NASA. ¿Qué experimento o duda de combustión espacial deseas consultar?',
      pose: 'saludando',
      time: '00:01',
    },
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
      .then((res) => {
        if (res?.session_id) setSessionId(res.session_id);
      })
      .catch(() => {});
  }, [lang]);

  // Manejo de scroll estilo Gemini (libre, sin forzar scroll continuo en cada chunk)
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

  // Limpieza al desmontar para evitar fugas de memoria o timeouts colgados
  useEffect(() => {
    return () => {
      if (activeStreamRef.current) activeStreamRef.current.abort();
      if (processingIntervalRef.current) clearInterval(processingIntervalRef.current);
    };
  }, []);

  // Revisar si había una consulta guardada en sessionStorage
  useEffect(() => {
    try {
      const initial = sessionStorage.getItem('fg_initial_scenario') || sessionStorage.getItem('fg_curie_prompt');
      const isPreserveCatalog = sessionStorage.getItem('fg_curie_preserve_catalog') === 'true';
      if (initial) {
        sessionStorage.removeItem('fg_initial_scenario');
        sessionStorage.removeItem('fg_curie_prompt');
        sessionStorage.removeItem('fg_curie_preserve_catalog');
        setTimeout(() => {
          handleSend(initial, { preserveCatalog: isPreserveCatalog, isConsultation: isPreserveCatalog });
        }, 300);
      }
    } catch (e) {}
  }, [sessionId, lang]);

  // Síntesis de voz (TTS) fluida y continua con keepalive heartbeat anti-corte Chromium
  const speakVoice = (text) => {
    if (isVoiceMuted || typeof window === 'undefined' || !('speechSynthesis' in window)) return;
    try {
      window.speechSynthesis.cancel();
      if (!text) return;

      const clean = text.replace(/[*_#`\[\]|]/g, ' ').replace(/\s+/g, ' ').trim();
      if (!clean) return;

      const voices = window.speechSynthesis.getVoices();
      const matchVoice = voices.find(
        (v) =>
          v.lang.startsWith(lang === 'en' ? 'en' : 'es') &&
          (v.name.includes('Sabina') ||
            v.name.includes('Natural') ||
            v.name.includes('Google') ||
            v.name.includes('Elena') ||
            v.name.includes('Raul'))
      );

      setIsCurieSpeaking(true);
      setPose('explicando');

      // Reproducción continua y natural en una sola emisión fluida
      const utter = new SpeechSynthesisUtterance(clean);
      utter.lang = lang === 'en' ? 'en-US' : 'es-ES';
      utter.rate = 1.05;
      if (matchVoice) utter.voice = matchVoice;

      // Keepalive heartbeat para evitar el bug de corte de 15s de Chromium en Windows
      let keepAliveTimer = setInterval(() => {
        if (typeof window !== 'undefined' && 'speechSynthesis' in window && window.speechSynthesis.speaking) {
          window.speechSynthesis.pause();
          window.speechSynthesis.resume();
        } else {
          clearInterval(keepAliveTimer);
        }
      }, 5000);

      utter.onend = () => {
        clearInterval(keepAliveTimer);
        setIsCurieSpeaking(false);
        setPose('quieta');
      };

      utter.onerror = () => {
        clearInterval(keepAliveTimer);
        setIsCurieSpeaking(false);
        setPose('quieta');
      };

      window.speechSynthesis.speak(utter);
    } catch (e) {
      console.warn('Error en TTS:', e);
      setIsCurieSpeaking(false);
    }
  };

  // Reconocimiento de voz (STT)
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
      recog.continuous = false;
      recog.interimResults = false;

      recog.onstart = () => {
        isListeningRef.current = true;
        setIsListening(true);
        setPose('pensando');
      };

      recog.onresult = (event) => {
        const rawText = event.results[0][0].transcript;
        const text = normalizeVoiceTranscript(rawText);
        if (text) {
          setInputValue(text);
          setTimeout(() => {
            handleSend(text);
          }, 200);
        }
      };

      recog.onerror = () => {
        isListeningRef.current = false;
        setIsListening(false);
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
      setIsListening(false);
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
  };

  const toggleMic = () => {
    if (isListening) {
      stopSpeechRecognition();
    } else {
      startSpeechRecognition();
    }
  };

  // Lanzar la Simulación 3D de Llama del experimento
  const handleLaunch3DSimulation = (exp) => {
    if (!exp) return;
    try {
      sessionStorage.setItem('fg_sim_experiment', JSON.stringify(exp));
    } catch (e) {}
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
    setIsCurieSpeaking(false);
    go('sim3d');
  };

  const handleReflectInCatalog = (experiments, conditions) => {
    applyCurieFilterToFrontend(experiments, conditions);
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
    setIsCurieSpeaking(false);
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
    setInputValue('');
    setIsSending(true);
    setPose('pensando');

    const now = new Date();
    const timeStr = `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`;

    const userMsg = {
      id: Date.now(),
      sender: 'user',
      text: query,
      time: timeStr,
    };
    setMessages((prev) => [...prev, userMsg]);
    setTimeout(scrollToBottom, 60);

    try {
      const res = await askCurieBackend(query, lang, { sessionId });
      if (res && res.text) {
        if (res.session_id) setSessionId(res.session_id);

        const queryLower = (query || '').toLowerCase();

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

        const activeFilters = res.active_filters || {};
        const explicitInvs = Array.isArray(activeFilters.investigations) ? activeFilters.investigations : [];
        const filterPillar = (explicitInvs.length > 0) ? null : (activeFilters.pillar || null);
        const filterTier = (explicitInvs.length > 0) ? null : (activeFilters.tier || null);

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
          const isInvOnly = res.active_filters?.target_type === 'investigations_with_experiments'
            ? false
            : (!showExperiments || res.active_filters?.is_investigations_request || (explicitInvs.length > 0 && (!evidenceList || evidenceList.length === 0)));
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
            if (explicitInvs.length > 0) {
              filterLabel = `${explicitInvs.join(' y ')} (${expCount} ${expCount === 1 ? 'experimento' : 'experimentos'})`;
            } else if (filterPillar) {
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
            pillar: explicitInvs.length > 0 ? null : filterPillar,
            tier: explicitInvs.length > 0 ? null : filterTier,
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
            simExp = BENCHMARK_EXPERIMENTS[0];
          } else if (/\b(flex|heptano|heptan|gotas?)\b/i.test(queryLower) || /\bllamas?\s+fr[ií]as?\b/i.test(queryLower)) {
            simExp = BENCHMARK_EXPERIMENTS[3];
          } else if (/\b(bass|pmma|acr[ií]lic|s[oó]lidos?)\b/i.test(queryLower)) {
            simExp = BENCHMARK_EXPERIMENTS[4];
          } else if (/\b(saffire|algod[oó]n|cotton|sibal|telas?)\b/i.test(queryLower)) {
            simExp = BENCHMARK_EXPERIMENTS[5];
          } else if (/\b(bre|acme\s+bre|etileno|etilen|c2h4|psi[- ]?20)\b/i.test(queryLower)) {
            simExp = BENCHMARK_EXPERIMENTS[1];
          }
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
        }

        const isSimulationQuery =
          queryLower.includes('simul') ||
          queryLower.includes('3d') ||
          queryLower.includes('llama') ||
          queryLower.includes('fuego') ||
          queryLower.includes('como arde') ||
          queryLower.includes('color');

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
        setMessages((prev) => [...prev, botMsg]);
        setPose('hablando');

        if (res.speech) {
          speakVoice(res.speech);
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
      } else {
        const errorMsg = {
          id: Date.now() + 1,
          sender: 'curie',
          text: 'No pude conectar con el módulo de Margaret. Por favor verifica que el backend FastAPI esté ejecutándose.',
          speech: 'No pude conectar con el servidor.',
          pose: 'sorprendida',
          time: timeStr,
        };
        setMessages((prev) => [...prev, errorMsg]);
        setPose('sorprendida');
      }
    } catch (err) {
      console.error('Error enviando consulta:', err);
    } finally {
      setIsSending(false);
    }
  };

  const handleReset = async () => {
    if (sessionId) {
      await resetSessionApi(sessionId).catch(() => {});
    }
    setMessages([
      {
        id: Date.now(),
        sender: 'curie',
        text: 'Chat restaurado. ¿En qué puedo asistirte ahora en tu misión?',
        speech: 'Chat restaurado.',
        pose: 'hablando',
        time: '00:01',
      },
    ]);
  };

  const avatarSrc = isCurieSpeaking
    ? (pose === 'saludando' ? POSES.saludando : POSES.explicando)
    : (isSending || pose === 'pensando'
        ? POSES.pensando
        : (pose === 'saludando' ? POSES.saludando : POSES.quieta));

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        height: 'calc(100vh - 80px)',
        maxHeight: 'calc(100vh - 80px)',
        padding: '16px 28px',
        boxSizing: 'border-box',
        overflow: 'hidden',
      }}
    >
      {/* HEADER DE MARGARET */}
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          flexWrap: 'wrap',
          gap: '12px',
          padding: '14px 20px',
          background: 'rgba(9, 17, 34, 0.95)',
          border: '1px solid rgba(0, 229, 255, 0.35)',
          borderRadius: '16px',
          boxShadow: '0 8px 30px rgba(0, 0, 0, 0.5), 0 0 20px rgba(0, 229, 255, 0.12)',
          marginBottom: '14px',
          flexShrink: 0,
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          {/* Avatar Animado de Margaret */}
          <div
            style={{
              position: 'relative',
              width: '58px',
              height: '58px',
              borderRadius: '50%',
              border: isCurieSpeaking ? '3px solid #00f0ff' : '2px solid rgba(0, 229, 255, 0.5)',
              overflow: 'hidden',
              background: 'radial-gradient(circle, #172554 0%, #070d1b 100%)',
              boxShadow: isCurieSpeaking ? '0 0 25px rgba(0, 240, 255, 0.8)' : '0 4px 15px rgba(0, 0, 0, 0.6)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              flexShrink: 0,
              transition: 'all 0.2s ease',
            }}
          >
            <img
              src={avatarSrc}
              alt="Margaret"
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                objectPosition: 'top center',
                transform: isCurieSpeaking ? 'scale(1.05)' : 'scale(1)',
                transition: 'transform 0.15s ease',
              }}
            />
            <span
              style={{
                position: 'absolute',
                bottom: '2px',
                right: '2px',
                width: '12px',
                height: '12px',
                borderRadius: '50%',
                background: isCurieSpeaking ? '#00f0ff' : '#25f08a',
                border: '2px solid #091122',
                boxShadow: isCurieSpeaking ? '0 0 8px #00f0ff' : '0 0 6px #25f08a',
              }}
            />
          </div>

          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
              <h2 style={{ margin: 0, fontSize: '20px', color: '#ffffff', fontWeight: 800 }}>
                Margaret Hamilton
              </h2>
              <span
                style={{
                  fontSize: '11px',
                  fontWeight: 800,
                  padding: '2px 8px',
                  borderRadius: '6px',
                  background: isCurieSpeaking ? 'rgba(0, 240, 255, 0.2)' : 'rgba(37, 240, 138, 0.15)',
                  color: isCurieSpeaking ? '#00f0ff' : '#25f08a',
                  border: isCurieSpeaking ? '1px solid #00f0ff' : '1px solid rgba(37, 240, 138, 0.4)',
                }}
              >
                {isCurieSpeaking ? (lang === 'en' ? 'LIVE AUDIO' : 'HABLANDO EN VIVO') : (lang === 'en' ? 'ONLINE' : 'EN LÍNEA')}
              </span>
            </div>
            <p style={{ margin: '3px 0 0 0', fontSize: '12.5px', color: '#94a3b8' }}>
              {isCurieSpeaking
                ? 'Transmitiendo síntesis de voz científica...'
                : isSending
                ? 'Procesando modelo físico-químico con el backend...'
                : isListening
                ? 'Escuchando tu voz por micrófono...'
                : 'Asistente de inteligencia artificial y física de combustión espacial'}
            </p>
          </div>
        </div>

        {/* Controles de Voz y Reset */}
        <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
          <button
            type="button"
            className="curie-chip"
            onClick={() => setIsVoiceMuted(!isVoiceMuted)}
            style={{
              padding: '6px 12px',
              fontSize: '12px',
              background: isVoiceMuted ? 'rgba(244, 63, 94, 0.15)' : 'rgba(0, 229, 255, 0.15)',
              borderColor: isVoiceMuted ? '#f43f5e' : '#00e5ff',
              color: isVoiceMuted ? '#f43f5e' : '#38bdf8',
              borderRadius: '8px',
              cursor: 'pointer',
              fontWeight: 600,
            }}
          >
            {isVoiceMuted ? '🔇 Voz Desactivada' : '🔊 Voz Activada'}
          </button>

          <button
            type="button"
            className="curie-chip"
            onClick={handleReset}
            style={{
              padding: '6px 12px',
              fontSize: '12px',
              background: 'rgba(255, 255, 255, 0.06)',
              borderColor: 'rgba(255, 255, 255, 0.2)',
              color: '#cbd5e1',
              borderRadius: '8px',
              cursor: 'pointer',
              fontWeight: 600,
            }}
          >
            🔄 Reiniciar Chat
          </button>
        </div>
      </div>

      {/* FEED DE MENSAJES */}
      <div
        ref={chatViewportRef}
        onScroll={handleScroll}
        style={{
          flex: 1,
          overflowY: 'auto',
          position: 'relative',
          background: 'rgba(5, 11, 24, 0.75)',
          border: '1px solid rgba(255, 255, 255, 0.08)',
          borderRadius: '16px',
          padding: '20px',
          display: 'flex',
          flexDirection: 'column',
          gap: '16px',
          marginBottom: '12px',
          boxShadow: 'inset 0 2px 14px rgba(0, 0, 0, 0.6)',
        }}
      >
        {messages.map((msg) => {
          const isCurie = msg.sender === 'curie';
          return (
            <div
              key={msg.id}
              style={{
                display: 'flex',
                gap: '12px',
                alignItems: 'flex-start',
                flexDirection: isCurie ? 'row' : 'row-reverse',
              }}
            >
              {/* Avatar de Mensaje */}
              <div
                style={{
                  width: '38px',
                  height: '38px',
                  borderRadius: '50%',
                  overflow: 'hidden',
                  background: isCurie ? '#0e1e38' : '#0369a1',
                  border: isCurie ? '1.5px solid #00e5ff' : '1.5px solid #38bdf8',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  flexShrink: 0,
                }}
              >
                {isCurie ? (
                  <img
                    src={avatarSrc}
                    alt="Margaret Hamilton"
                    style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: 'top center' }}
                  />
                ) : (
                  <span style={{ fontSize: '15px' }}>👨‍🚀</span>
                )}
              </div>

              {/* Burbuja de Mensaje */}
              <div
                style={{
                  maxWidth: '78%',
                  padding: '14px 18px',
                  borderRadius: isCurie ? '4px 18px 18px 18px' : '18px 4px 18px 18px',
                  background: isCurie ? 'rgba(11, 23, 48, 0.95)' : 'rgba(2, 132, 199, 0.25)',
                  border: isCurie ? '1px solid rgba(0, 229, 255, 0.25)' : '1px solid rgba(56, 189, 248, 0.4)',
                  boxShadow: '0 4px 15px rgba(0, 0, 0, 0.4)',
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '8px', marginBottom: '6px' }}>
                  <span style={{ fontSize: '11px', fontWeight: 800, color: isCurie ? '#00e5ff' : '#38bdf8' }}>
                    {isCurie ? 'Margaret Hamilton' : 'Tú'}
                  </span>
                  <span style={{ fontSize: '10.5px', color: '#64748b' }}>{msg.time}</span>
                </div>

                <FormattedMessage text={msg.text} />
                {msg.isStreaming && <span className="curie-streaming-cursor">▋</span>}

                {/* Controles de chunks en streaming */}
                {msg.isStreaming && (
                  <div style={{ marginTop: '10px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
                    <span className="curie-chunk-badge">
                      ⚡ {lang === 'en' ? 'Streaming response chunks...' : 'Recibiendo información en chunks...'}
                    </span>
                    <button
                      type="button"
                      className="curie-fastforward-btn"
                      onClick={() => activeStreamRef.current?.fastForward()}
                    >
                      ⏩ {lang === 'en' ? 'Show all' : 'Mostrar todo'}
                    </button>
                  </div>
                )}

                {/* Gráfica de Barras Comparativa de la NASA (colapsable y ligera) */}
                {!msg.isStreaming && msg.ui_action?.action_type === 'SHOW_CHART' && msg.ui_action?.data_points && (
                  <CurieCollapsibleChart uiAction={msg.ui_action} />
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
              </div>
            </div>
          );
        })}

        {isSending && (
          <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
            <div
              style={{
                width: '38px',
                height: '38px',
                borderRadius: '50%',
                overflow: 'hidden',
                border: '1.5px solid #00e5ff',
                flexShrink: 0,
              }}
            >
              <img src={POSES.pensando} alt="Margaret Pensando" style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: 'top center' }} />
            </div>
            <div className="curie-processing-box">
              <span className="curie-processing-spinner" />
              <span>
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

      {/* SUGERENCIAS RÁPIDAS */}
      <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', marginBottom: '10px', flexShrink: 0 }}>
        <button
          type="button"
          className="curie-chip"
          onClick={() => handleSend('¿Qué investigaciones de la NASA estudian llamas frías?')}
          style={{ padding: '4px 10px', fontSize: '11.5px', background: 'rgba(255, 255, 255, 0.05)', color: '#38bdf8', borderRadius: '6px', cursor: 'pointer' }}
        >
          ❄️ Llamas Frías en NASA PSI
        </button>
        <button
          type="button"
          className="curie-chip"
          onClick={() => handleSend('Compara el experimento BRE-19039-01 con BRE-19039-02')}
          style={{ padding: '4px 10px', fontSize: '11.5px', background: 'rgba(255, 255, 255, 0.05)', color: '#38bdf8', borderRadius: '6px', cursor: 'pointer' }}
        >
          ⚖️ Comparar Ensayos BRE
        </button>
        <button
          type="button"
          className="curie-chip"
          onClick={() => handleSend('¿Por qué las llamas de microgravedad son esféricas y no puntiagudas?')}
          style={{ padding: '4px 10px', fontSize: '11.5px', background: 'rgba(255, 255, 255, 0.05)', color: '#38bdf8', borderRadius: '6px', cursor: 'pointer' }}
        >
          🌌 Llama Esférica vs Cono
        </button>
        <button
          type="button"
          className="curie-chip"
          onClick={() => handleSend('¿Cómo se extinguen incendios en naves espaciales como Cygnus o la ISS?')}
          style={{ padding: '4px 10px', fontSize: '11.5px', background: 'rgba(255, 255, 255, 0.05)', color: '#38bdf8', borderRadius: '6px', cursor: 'pointer' }}
        >
          🛑 Extinción en Hábitats
        </button>
      </div>

      {/* ÁREA DE INPUT CON BOTÓN DE MICRÓFONO */}
      <div
        style={{
          display: 'flex',
          gap: '10px',
          alignItems: 'center',
          background: 'rgba(9, 17, 34, 0.95)',
          border: '1px solid rgba(0, 229, 255, 0.35)',
          borderRadius: '12px',
          padding: '8px 12px',
          flexShrink: 0,
        }}
      >
        <input
          type="text"
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
              e.preventDefault();
              handleSend();
            }
          }}
          placeholder={isListening ? t('Escuchando tu voz...') : t('Escribe tu pregunta para Margaret...')}
          disabled={isSending}
          style={{
            flex: 1,
            background: 'transparent',
            border: 'none',
            outline: 'none',
            color: '#ffffff',
            fontSize: '13.5px',
          }}
        />

        <button
          type="button"
          onClick={toggleMic}
          title={isListening ? t('Detener micrófono') : t('Hablar por micrófono')}
          style={{
            background: isListening ? 'rgba(244, 63, 94, 0.25)' : 'rgba(255, 255, 255, 0.08)',
            border: isListening ? '1px solid #f43f5e' : '1px solid rgba(255, 255, 255, 0.2)',
            color: '#ffffff',
            fontSize: '15px',
            width: '36px',
            height: '36px',
            borderRadius: '8px',
            cursor: 'pointer',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          {isListening ? '🛑' : '🎙️'}
        </button>

        <button
          type="button"
          onClick={() => handleSend()}
          disabled={isSending || !inputValue.trim()}
          title={t('Enviar mensaje')}
          style={{
            background: 'linear-gradient(135deg, #00e5ff 0%, #0284c7 100%)',
            border: 'none',
            color: '#070d1b',
            fontWeight: 800,
            fontSize: '16px',
            width: '38px',
            height: '36px',
            borderRadius: '8px',
            cursor: isSending || !inputValue.trim() ? 'not-allowed' : 'pointer',
            opacity: isSending || !inputValue.trim() ? 0.4 : 1,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          ➤
        </button>
      </div>
    </div>
  );
}
