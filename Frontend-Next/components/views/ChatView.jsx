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
    const isFar = el.scrollHeight - el.scrollTop - el.clientHeight > 80;
    setShowScrollBottom(isFar);
  };

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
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
      if (initial) {
        sessionStorage.removeItem('fg_initial_scenario');
        sessionStorage.removeItem('fg_curie_prompt');
        setTimeout(() => {
          handleSend(initial);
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

  const handleLaunch2DSimulation = (exp) => {
    if (!exp) return;
    const rawData = exp.raw_data || exp;
    const o2 = rawData.o2 ?? exp.key_variables?.o2 ?? 21;
    const pAtm = rawData.pressure_atm ?? (rawData.pressure_kpa ? rawData.pressure_kpa / 101.325 : 1.0);
    const g = rawData.gravity_g ?? 0;
    try {
      sessionStorage.setItem('fg_sim_vars', JSON.stringify({ o: o2, p: pAtm, g }));
    } catch (e) {}
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
    setIsCurieSpeaking(false);
    go('sim');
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
  const handleSend = async (textToSend) => {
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

        let evidenceList = res.evidence_used || [];
        if (!evidenceList || evidenceList.length === 0) {
          const clientMatches = searchExperimentsByVariables(query, res.detected_conditions);
          if (clientMatches && clientMatches.length > 0) {
            evidenceList = clientMatches;
          }
        }

        const activeFilters = res.active_filters || {};
        const explicitInvs = Array.isArray(activeFilters.investigations) ? activeFilters.investigations : [];
        const filterPillar = activeFilters.pillar || null;

        const queryLower = query.toLowerCase();
        const reqCount = res.detected_conditions?.requested_count || res.active_filters?.count;
        if (reqCount && reqCount > 0 && evidenceList.length > reqCount) {
          evidenceList = evidenceList.slice(0, reqCount);
        }

        const showExperiments = shouldShowExperimentsList(query, res.detected_conditions, res.ui_action);

        const isResetOrShowAll = /\b(todas?\s+las?\s+investigaciones|ver\s+todas?|mostrar\s+todas?|todas\s+las\s+24|todas\s+las\s+pruebas|limpiar\s+filtros?|quitar\s+filtros?|sin\s+filtros?|restablecer|reset(?:ear)?\s+filtros?)\b/i.test(queryLower);

        if (isResetOrShowAll) {
          clearCurieFilter();
        } else if (showExperiments && ((explicitInvs && explicitInvs.length > 0) || filterPillar || (evidenceList && evidenceList.length > 0))) {
          // Sincronizar inmediatamente el catálogo con la nueva petición del usuario
          applyCurieFilterToFrontend({
            query: filterPillar && explicitInvs.length > 0
              ? `Pilar: ${filterPillar === 'Detection' ? 'Detección' : filterPillar === 'Suppression' ? 'Supresión' : 'Prevención'} (${explicitInvs.length} ${explicitInvs.length > 1 ? 'investigaciones' : 'investigación'})`
              : query,
            detectedConditions: res.detected_conditions,
            experiments: evidenceList,
            investigations: explicitInvs,
            pillar: filterPillar,
            count: res.active_filters?.count || res.detected_conditions?.requested_count,
            exact_count_mode: res.active_filters?.exact_count_mode || false,
          });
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

        const botMsgId = Date.now() + 1;
        const botMsg = {
          id: botMsgId,
          sender: 'curie',
          text: '',
          fullText: res.text,
          speech: res.speech || res.text,
          pose: res.pose || 'explicando',
          evidence_used: evidenceList,
          should_show_experiments: showExperiments,
          detected_conditions: res.detected_conditions,
          active_filters: res.active_filters || null,
          sufficiency_status: res.sufficiency_status,
          sim_experiment: isNoData ? null : simExp,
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
            if (chatViewportRef.current) {
              const el = chatViewportRef.current;
              if (el.scrollHeight - el.scrollTop - el.clientHeight > 70) {
                setShowScrollBottom(true);
              }
            }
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
                {isCurieSpeaking ? 'HABLANDO EN VIVO' : 'NASA PSI AI ONLINE'}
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

                {/* Gráfica de Barras Comparativa de la NASA con animación natural */}
                {!msg.isStreaming && msg.ui_action?.action_type === 'SHOW_CHART' && msg.ui_action?.data_points && (
                  <div className="curie-inline-chart-card curie-natural-enter" style={{ marginTop: '12px', padding: '12px', background: 'rgba(10, 18, 36, 0.95)', border: '1px solid rgba(0, 229, 255, 0.35)', borderRadius: '12px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '10px' }}>
                      <span style={{ fontSize: '15px' }}>📊</span>
                      <b style={{ fontSize: '13px', color: '#00e5ff' }}>{msg.ui_action.title || 'Comparativa de Ensayos NASA'}</b>
                    </div>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                      {msg.ui_action.data_points.slice(0, 5).map((dp, dpIdx) => {
                        const isExt = dp.category?.toLowerCase().includes('extinguish');
                        const isSust = dp.category?.toLowerCase().includes('sustain');
                        const barColor = isExt ? '#ef4444' : isSust ? '#22c55e' : '#38bdf8';
                        const widthPct = Math.min(Math.max((dp.value / 40) * 100, 15), 100);

                        return (
                          <div key={dpIdx} style={{ display: 'flex', flexDirection: 'column', gap: '3px' }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11px' }}>
                              <span style={{ color: '#e2e8f0', fontWeight: 600 }}>{dp.label}</span>
                              <span style={{ color: barColor, fontWeight: 700 }}>
                                {isExt ? 'Autoextinguida' : isSust ? 'Sostenida' : dp.category}
                              </span>
                            </div>
                            <div style={{ position: 'relative', height: '16px', background: 'rgba(255, 255, 255, 0.08)', borderRadius: '4px', overflow: 'hidden', display: 'flex', alignItems: 'center' }}>
                              <div
                                className="curie-match-progress-fill"
                                style={{ width: `${widthPct}%`, background: barColor, height: '100%', borderRadius: '4px' }}
                              />
                              <span style={{ position: 'absolute', right: '6px', fontSize: '10px', fontWeight: 700, color: '#f8fafc', textShadow: '0 1px 2px rgba(0, 0, 0, 0.8)' }}>
                                {dp.value}% O₂
                              </span>
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                )}

                {/* Experimentos Encontrados / Evidencia con Origen de Investigación y Variables */}
                {!msg.isStreaming && msg.should_show_experiments && msg.evidence_used && msg.evidence_used.length > 0 && (
                  <CurieMatchedExperiments
                    experiments={msg.evidence_used}
                    detectedConditions={msg.detected_conditions}
                    onLaunch3D={handleLaunch3DSimulation}
                    onLaunch2D={handleLaunch2DSimulation}
                  />
                )}

                {/* Tarjeta de Simulación 3D sugerida si no hay lista de evidencia */}
                {!msg.isStreaming && (!msg.evidence_used || msg.evidence_used.length === 0) && msg.sim_experiment && !msg.model_used?.toLowerCase().includes('guide') && msg.sufficiency_status !== 'NO_DATA' && (
                  <div
                    className="curie-sim-card-animated curie-natural-enter"
                    style={{
                      marginTop: '12px',
                      padding: '10px 14px',
                      borderRadius: '10px',
                      background: 'rgba(255, 122, 20, 0.1)',
                      border: '1px solid rgba(255, 122, 20, 0.35)',
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      flexWrap: 'wrap',
                      gap: '8px',
                    }}
                  >
                    <div>
                      <div style={{ fontSize: '12px', fontWeight: 700, color: '#ff9a4a' }}>
                        🔥 Simular este experimento en 3D
                      </div>
                      <div style={{ fontSize: '11px', color: '#cbd5e1' }}>
                        {msg.sim_experiment.title || msg.sim_experiment.name || msg.sim_experiment.id} ({msg.sim_experiment.fuel})
                      </div>
                    </div>

                    <button
                      type="button"
                      className="curie-chip"
                      onClick={() => handleLaunch3DSimulation(msg.sim_experiment)}
                      style={{
                        padding: '5px 12px',
                        fontSize: '11.5px',
                        background: 'rgba(255, 122, 20, 0.25)',
                        borderColor: '#ff7a14',
                        color: '#ff9a4a',
                        fontWeight: 700,
                        borderRadius: '6px',
                        cursor: 'pointer',
                      }}
                    >
                      🚀 Abrir Simulador 3D →
                    </button>
                  </div>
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

        {/* Línea e indicador para ir hasta el final estilo Gemini */}
        {showScrollBottom && (
          <div className="curie-scroll-bottom-container">
            <div className="curie-scroll-bottom-line" />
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
          placeholder={isListening ? 'Escuchando tu voz por micrófono...' : 'Haz tu pregunta científica a Margaret...'}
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
          title={isListening ? 'Detener micrófono' : 'Hablar por micrófono'}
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
