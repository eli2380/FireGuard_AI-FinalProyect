'use client';

import React, { useState, useEffect, useRef } from 'react';
import {
  initAssistantSession,
  askCurieBackend,
  finalizeSessionApi,
  decideFinalizeReportApi,
  resetSessionApi,
  getReportPdfDownloadUrl,
  getApiUrl
} from '@/lib/api';
import { splitTextIntoChunks, streamChunks, PROCESSING_STAGES } from '@/lib/chunkStreamer';

const AREA_CHIPS = [
  { id: 'docencia', label: '🍎 Docencia' },
  { id: 'estudiantil', label: '🚀 Estudiantil' },
  { id: 'carrera', label: '🛰️ Carrera / Aeroespacial' },
  { id: 'investigación', label: '🔬 Investigación' },
  { id: 'química', label: '🧪 Química' },
  { id: 'computación', label: '💻 Computación / IA' },
];

export default function CurieAssistantCockpit({ isModal = false, onClose = null }) {
  const [sessionId, setSessionId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [isSending, setIsSending] = useState(false);

  // Audio / Voz
  const [voiceEnabled, setVoiceEnabled] = useState(true);
  const [voices, setVoices] = useState([]);
  const [selectedVoiceIndex, setSelectedVoiceIndex] = useState('');
  const [isCurieSpeaking, setIsCurieSpeaking] = useState(false);
  const [audioStatus, setAudioStatus] = useState({ text: 'Listo para tu consulta', color: '#94a3b8', pulse: false });

  // Reconocimiento de voz (STT)
  const [isListening, setIsListening] = useState(false);
  const recognitionRef = useRef(null);
  const accumulatedSpeechRef = useRef('');

  // Área seleccionada
  const [selectedArea, setSelectedArea] = useState(null);

  // Métricas de estado (Sidebar)
  const [statPersona, setStatPersona] = useState('student');
  const [statArea, setStatArea] = useState('General');
  const [statMatch, setStatMatch] = useState('100%');
  const [statConfidence, setStatConfidence] = useState('MEDIUM');
  const [statOutcome, setStatOutcome] = useState('N/A');

  // Variables detectadas (Sidebar)
  const [condFuel, setCondFuel] = useState('-');
  const [condO2, setCondO2] = useState('-');
  const [condGrav, setCondGrav] = useState('-');
  const [condFlow, setCondFlow] = useState('-');
  const [condPres, setCondPres] = useState('-');
  const [condPillar, setCondPillar] = useState('-');

  // Modal de finalización
  const [showFinalizeModal, setShowFinalizeModal] = useState(false);
  const [pdfDownloadUrl, setPdfDownloadUrl] = useState(null);

  const [showScrollBottom, setShowScrollBottom] = useState(false);
  const messagesEndRef = useRef(null);
  const chatViewportRef = useRef(null);
  const activeStreamRef = useRef(null);
  const processingIntervalRef = useRef(null);

  // Limpieza al desmontar
  useEffect(() => {
    return () => {
      if (activeStreamRef.current) activeStreamRef.current.abort();
      if (processingIntervalRef.current) clearInterval(processingIntervalRef.current);
    };
  }, []);

  // Manejo de scroll estilo Gemini (libre, sin forzar scroll continuo)
  const handleScroll = (e) => {
    const el = e.currentTarget;
    const isFar = el.scrollHeight - el.scrollTop - el.clientHeight > 80;
    setShowScrollBottom(isFar);
  };

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    setShowScrollBottom(false);
  };

  // Inicializar voces del navegador (TTS)
  useEffect(() => {
    if (typeof window === 'undefined' || !('speechSynthesis' in window)) return;

    const populateVoices = () => {
      const avail = window.speechSynthesis.getVoices();
      setVoices(avail);
      // Auto-seleccionar voz femenina o en español si no está fijada
      const esIdx = avail.findIndex((v) =>
        v.lang.startsWith('es') && (v.name.includes('Google') || v.name.includes('Natural') || v.name.includes('Sabina') || v.name.includes('Helena'))
      );
      if (esIdx >= 0) {
        setSelectedVoiceIndex(String(esIdx));
      } else {
        const anyEs = avail.findIndex((v) => v.lang.startsWith('es'));
        if (anyEs >= 0) setSelectedVoiceIndex(String(anyEs));
      }
    };

    populateVoices();
    window.speechSynthesis.onvoiceschanged = populateVoices;

    // Desbloquear audio con el primer clic del usuario
    const unlockAudio = () => {
      if (window.speechSynthesis.paused) {
        window.speechSynthesis.resume();
      }
    };
    window.addEventListener('click', unlockAudio, { once: true });

    return () => {
      window.removeEventListener('click', unlockAudio);
    };
  }, []);

  // Función de locución de Curie (TTS)
  const speakCurie = (text) => {
    if (!voiceEnabled || typeof window === 'undefined' || !('speechSynthesis' in window) || !text) return;

    // Detener micrófono para evitar eco
    if (recognitionRef.current && isListening) {
      try { recognitionRef.current.abort(); } catch (e) {}
      setIsListening(false);
    }

    const cleanText = text
      .replace(/[*_#`\[\]]/g, ' ')
      .replace(/\s+/g, ' ')
      .trim();

    if (!cleanText) return;

    const utter = new SpeechSynthesisUtterance(cleanText);
    utter.rate = 1.02;
    utter.pitch = 1.02;

    const avail = window.speechSynthesis.getVoices();
    let chosenVoice = null;

    if (selectedVoiceIndex !== '' && avail[parseInt(selectedVoiceIndex, 10)]) {
      chosenVoice = avail[parseInt(selectedVoiceIndex, 10)];
    } else {
      chosenVoice = avail.find((v) => v.lang.startsWith('es') && (v.name.includes('Google') || v.name.includes('Natural') || v.name.includes('Sabina') || v.name.includes('Helena') || v.name.includes('Raul')))
        || avail.find((v) => v.lang.startsWith('es'))
        || avail.find((v) => v.default)
        || avail[0];
    }

    if (chosenVoice) {
      utter.voice = chosenVoice;
      utter.lang = chosenVoice.lang;
    } else {
      utter.lang = 'es-ES';
    }

    utter.onstart = () => {
      setIsCurieSpeaking(true);
      setAudioStatus({ text: '🔊 Margaret hablando... (micrófono en pausa)', color: '#38bdf8', pulse: true });
    };

    utter.onend = () => {
      setIsCurieSpeaking(false);
      setAudioStatus({ text: 'Listo para tu consulta', color: '#94a3b8', pulse: false });
    };

    utter.onerror = (evt) => {
      setIsCurieSpeaking(false);
      if (evt && (evt.error === 'interrupted' || evt.error === 'canceled')) return;
      setAudioStatus({ text: 'Listo para tu consulta', color: '#94a3b8', pulse: false });
    };

    window.__curieActiveUtterance = utter;
    window.speechSynthesis.cancel();
    setTimeout(() => {
      if (window.speechSynthesis.paused) {
        window.speechSynthesis.resume();
      }
      window.speechSynthesis.speak(utter);
    }, 60);
  };

  // Normalizador fonético para términos de la NASA
  const normalizeSpeech = (text) => {
    if (!text) return '';
    let s = text;
    s = s.replace(/\b(p\s*s\s*y|psy|p\s*c\s*i|pci|p\s+si|p\s+s\s+i|p\.s\.i\.|pesey|pe\s+ese\s+i)\b/gi, 'PSI');
    const spokenNums = [
      { pattern: /\bciento\s+cincuenta\s+y\s+nueve\b/gi, val: '159' },
      { pattern: /\bciento\s+cincuenta\s+y\s+ocho\b/gi, val: '158' },
      { pattern: /\bciento\s+dos\b/gi, val: '102' },
      { pattern: /\bciento\s+uno\b/gi, val: '101' },
      { pattern: /\bnoventa\s+y\s+nueve\b/gi, val: '99' },
      { pattern: /\bsesenta\s+y\s+nueve\b/gi, val: '69' },
      { pattern: /\bsesenta\s+y\s+ocho\b/gi, val: '68' },
      { pattern: /\bveintis[eé]is\b/gi, val: '26' },
      { pattern: /\bveinticinco\b/gi, val: '25' },
      { pattern: /\bveinticuatro\b/gi, val: '24' },
      { pattern: /\bveintitr[eé]s\b/gi, val: '23' },
      { pattern: /\bveintid[oó]s\b/gi, val: '22' },
      { pattern: /\bveintiuno\b/gi, val: '21' },
      { pattern: /\bveinte\b/gi, val: '20' },
    ];
    for (const item of spokenNums) {
      s = s.replace(item.pattern, item.val);
    }
    s = s.replace(/\bPSI\s*[-]?\s*(\d+)\b/gi, 'PSI-$1');
    s = s.replace(/\b(bass\s*dos|bass\s*segundo)\b/gi, 'BASS-II');
    s = s.replace(/\b(bass\s*uno|bass\s*primero)\b/gi, 'BASS-I');
    s = s.replace(/\b(flex\s*dos|flex\s*segundo)\b/gi, 'FLEX-2');
    s = s.replace(/\b(flex\s*uno|flex\s*primero)\b/gi, 'FLEX-I');
    s = s.replace(/\b(safire|safir)\b/gi, 'SAFFIRE');
    s = s.replace(/\b(cfi\s*g|cfig)\b/gi, 'CFI-G');
    s = s.replace(/\b(e\s*field|efield)\b/gi, 'E-FIELD');
    return s;
  };

  // Reconocimiento de voz (STT)
  const isListeningRef = useRef(false);

  const startListening = () => {
    if (typeof window === 'undefined') return;
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRec) {
      alert('Tu navegador no soporta reconocimiento de voz nativo (Web Speech API). Te recomendamos usar Google Chrome o Microsoft Edge.');
      return;
    }

    if (isCurieSpeaking && 'speechSynthesis' in window) {
      window.speechSynthesis.cancel();
      setIsCurieSpeaking(false);
    }

    try {
      const recog = new SpeechRec();
      recog.lang = 'es-ES';
      recog.continuous = true;
      recog.interimResults = true;

      recog.onstart = () => {
        isListeningRef.current = true;
        setIsListening(true);
        accumulatedSpeechRef.current = '';
        setAudioStatus({ text: '🎙️ Escuchando... habla a tu micrófono', color: '#ef4444', pulse: true });
      };

      recog.onresult = (evt) => {
        let interim = '';
        let final = '';
        for (let i = evt.resultIndex; i < evt.results.length; ++i) {
          if (evt.results[i].isFinal) final += evt.results[i][0].transcript;
          else interim += evt.results[i][0].transcript;
        }
        if (final) {
          accumulatedSpeechRef.current += (accumulatedSpeechRef.current ? ' ' : '') + final;
        }
        const rawDisplay = (accumulatedSpeechRef.current + ' ' + interim).trim();
        const display = normalizeSpeech(rawDisplay);
        setInputValue(display);
        setAudioStatus({ text: `🎙️ Detectando: "${display}"`, color: '#38bdf8', pulse: true });
      };

      recog.onerror = (err) => {
        console.warn('Speech recognition error:', err);
        if (err.error === 'not-allowed') {
          alert('Permiso de micrófono denegado en el navegador.');
        }
        isListeningRef.current = false;
        setIsListening(false);
        setAudioStatus({ text: 'Listo para tu consulta', color: '#94a3b8', pulse: false });
      };

      recog.onend = () => {
        isListeningRef.current = false;
        setIsListening(false);
        setAudioStatus({ text: 'Listo para tu consulta', color: '#94a3b8', pulse: false });
      };

      recognitionRef.current = recog;
      recog.start();
    } catch (err) {
      console.warn('Error al iniciar reconocimiento:', err);
      setIsListening(false);
    }
  };

  const stopListening = () => {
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
      stopListening();
      const textCandidate = normalizeSpeech(accumulatedSpeechRef.current || inputValue).trim();
      if (textCandidate && textCandidate.length >= 3 && !isSending) {
        handleSend(textCandidate);
      }
    } else {
      startListening();
    }
  };

  // Iniciar / Reiniciar sesión de Curie
  const handleStartSession = async (area = selectedArea) => {
    try {
      setAudioStatus({ text: 'Iniciando sesión con Margaret...', color: '#38bdf8', pulse: true });
      const data = await initAssistantSession('es', area);
      if (data) {
        setSessionId(data.session_id);
        const fullGreeting = `${data.greeting_text} ${data.prompt_question}`;
        const initialMsg = {
          id: Date.now(),
          sender: 'bot',
          text: fullGreeting,
          voiceText: data.voice_text,
          time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        };
        setMessages([initialMsg]);
        speakCurie(data.voice_text);

        if (data.applied_persona) setStatPersona(data.applied_persona);
        setAudioStatus({ text: 'Listo para tu consulta', color: '#94a3b8', pulse: false });
      }
    } catch (err) {
      console.error('Error iniciando sesión:', err);
      setAudioStatus({ text: 'Error al conectar', color: '#ef4444', pulse: false });
    }
  };

  // Cargar sesión inicial al montar
  useEffect(() => {
    handleStartSession();
  }, []);

  // Enviar mensaje
  const handleSend = async (textToSend = null) => {
    const question = (textToSend || inputValue).trim();
    if (!question || isSending) return;

    if (activeStreamRef.current) {
      activeStreamRef.current.fastForward();
      activeStreamRef.current = null;
    }

    setIsSending(true);
    setInputValue('');
    accumulatedSpeechRef.current = '';

    if (recognitionRef.current && isListening) {
      try { recognitionRef.current.abort(); } catch (e) {}
      setIsListening(false);
    }

    const userMsg = {
      id: Date.now(),
      sender: 'user',
      text: question,
      time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    };
    setMessages((prev) => [...prev, userMsg]);
    setTimeout(scrollToBottom, 60);
    setAudioStatus({ text: PROCESSING_STAGES.es[0], color: '#38bdf8', pulse: true });

    let pIdx = 0;
    if (processingIntervalRef.current) clearInterval(processingIntervalRef.current);
    processingIntervalRef.current = setInterval(() => {
      pIdx = (pIdx + 1) % 4;
      setAudioStatus({ text: PROCESSING_STAGES.es[pIdx], color: '#38bdf8', pulse: true });
    }, 1300);

    try {
      const url = getApiUrl();
      const res = await fetch(`${url}/api/assistant/ask`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          question,
          session_id: sessionId || undefined,
          user_area: selectedArea || undefined,
          language: 'es',
        }),
      });

      if (processingIntervalRef.current) clearInterval(processingIntervalRef.current);

      if (!res.ok) throw new Error('Error en ask API');
      const data = await res.json();

      if (data.session_id && data.session_id !== sessionId) {
        setSessionId(data.session_id);
      }

      const botMsgId = Date.now() + 1;
      const botMsg = {
        id: botMsgId,
        sender: 'bot',
        text: '',
        fullText: data.plain_language_answer,
        voiceText: data.voice_text,
        uiAction: data.ui_action,
        time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        isStreaming: true,
      };
      setMessages((prev) => [...prev, botMsg]);
      speakCurie(data.voice_text);

      const chunks = splitTextIntoChunks(data.plain_language_answer);
      activeStreamRef.current = streamChunks(chunks, {
        onChunk: (accumulated) => {
          setMessages((prev) =>
            prev.map((m) => (m.id === botMsgId ? { ...m, text: accumulated } : m))
          );
        },
        onComplete: (fullText) => {
          setMessages((prev) =>
            prev.map((m) => (m.id === botMsgId ? { ...m, text: fullText, isStreaming: false } : m))
          );
          activeStreamRef.current = null;
          if (chatViewportRef.current) {
            const el = chatViewportRef.current;
            if (el.scrollHeight - el.scrollTop - el.clientHeight > 70) {
              setShowScrollBottom(true);
            }
          }
        },
        chunkDelay: 28,
      });

      // Actualizar métricas del sidebar
      if (data.applied_persona) setStatPersona(data.applied_persona);
      if (data.user_area) setStatArea(data.user_area);
      if (data.overall_match_percentage != null) setStatMatch(`${data.overall_match_percentage}%`);
      if (data.confidence) setStatConfidence(data.confidence);
      if (data.outcome_tendency) setStatOutcome(data.outcome_tendency);

      const cond = data.detected_conditions || {};
      setCondFuel(cond.fuel || '-');
      setCondO2(cond.oxygen_percentage ? `${cond.oxygen_percentage}%` : cond.oxygen_level || '-');
      setCondGrav(cond.gravity_level || '-');
      setCondFlow(cond.flow_velocity || '-');
      setCondPres(cond.pressure_kpa ? `${cond.pressure_kpa} kPa` : '-');
      setCondPillar(cond.safety_pillar || '-');

      // Acciones automáticas de interfaz
      if (data.ui_action) {
        if (data.ui_action.action_type === 'DOWNLOAD_REPORT') {
          const downloadUrl = data.ui_action.description || getReportPdfDownloadUrl(data.session_id || sessionId);
          setPdfDownloadUrl(downloadUrl);
          try {
            window.open(downloadUrl, '_blank');
          } catch (e) {
            console.log('Ventana emergente bloqueada:', e);
          }
        } else if (data.ui_action.action_type === 'RESET_CHAT') {
          setTimeout(() => handleStartSession(), 2000);
        }
      }
    } catch (err) {
      console.error('Error consultando asistente:', err);
      const errMsg = {
        id: Date.now() + 1,
        sender: 'bot',
        text: 'Hubo un error de comunicación con el motor de Margaret. Por favor intenta de nuevo.',
        time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      };
      setMessages((prev) => [...prev, errMsg]);
    } finally {
      setIsSending(false);
      if (!isCurieSpeaking) {
        setAudioStatus({ text: 'Listo para tu consulta', color: '#94a3b8', pulse: false });
      }
    }
  };

  // Manejo de chips de área
  const handleSelectArea = (chip) => {
    setSelectedArea(chip.id);
    setStatArea(chip.label);
    if (!inputValue.trim() && !isSending) {
      handleSend(chip.label);
    }
  };

  // Finalizar conversación
  const handleFinalizeClick = async () => {
    if (!sessionId) return;
    try {
      const data = await finalizeSessionApi(sessionId);
      if (data) {
        const promptMsg = {
          id: Date.now(),
          sender: 'bot',
          text: data.prompt_text,
          voiceText: data.voice_text,
          time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        };
        setMessages((prev) => [...prev, promptMsg]);
        speakCurie(data.voice_text);
        setShowFinalizeModal(true);
      }
    } catch (err) {
      console.error(err);
    }
  };

  // Decisión de generar PDF
  const handleFinalizeDecision = async (wantsReport) => {
    setShowFinalizeModal(false);
    if (!sessionId) return;
    try {
      const data = await decideFinalizeReportApi(sessionId, wantsReport);
      if (data) {
        const targetPdfUrl = data.pdf_download_url || getReportPdfDownloadUrl(sessionId);
        const actionPayload = wantsReport ? { action_type: 'DOWNLOAD_REPORT', description: targetPdfUrl } : null;
        const msg = {
          id: Date.now(),
          sender: 'bot',
          text: data.message,
          voiceText: data.voice_text,
          uiAction: actionPayload,
          time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        };
        setMessages((prev) => [...prev, msg]);
        speakCurie(data.voice_text);

        if (wantsReport) {
          setPdfDownloadUrl(targetPdfUrl);
          try {
            window.open(targetPdfUrl, '_blank');
          } catch (e) {
            console.log('Auto-open blocked:', e);
          }
        } else {
          setTimeout(() => handleStartSession(), 2500);
        }
      }
    } catch (err) {
      console.error(err);
    }
  };

  // Restaurar chat limpio
  const handleResetSession = async () => {
    if (sessionId) {
      await resetSessionApi(sessionId);
    }
    handleStartSession();
  };

  // Renderizar contenido Markdown
  const renderFormattedMarkdown = (raw) => {
    if (!raw) return null;
    const lines = raw.split('\n');
    const nodes = [];
    let currentList = [];

    const flushList = () => {
      if (currentList.length > 0) {
        nodes.push(
          <ul key={`ul-${nodes.length}`} className="cockpit-ul">
            {currentList.map((item, idx) => (
              <li key={idx}>{renderInlineMarkdown(item)}</li>
            ))}
          </ul>
        );
        currentList = [];
      }
    };

    lines.forEach((line, lIdx) => {
      const trimmed = line.trim();
      if (!trimmed) {
        flushList();
        return;
      }

      if (trimmed.startsWith('#### ')) {
        flushList();
        nodes.push(<h4 key={lIdx} className="cockpit-h4">{trimmed.replace(/^####\s+/, '')}</h4>);
      } else if (trimmed.startsWith('### ')) {
        flushList();
        nodes.push(<h3 key={lIdx} className="cockpit-h3">{trimmed.replace(/^###\s+/, '')}</h3>);
      } else if (trimmed.startsWith('## ')) {
        flushList();
        nodes.push(<h2 key={lIdx} className="cockpit-h2">{trimmed.replace(/^##\s+/, '')}</h2>);
      } else if (trimmed.startsWith('> ')) {
        flushList();
        nodes.push(<blockquote key={lIdx} className="cockpit-quote">{renderInlineMarkdown(trimmed.replace(/^>\s+/, ''))}</blockquote>);
      } else if (/^[*-]\s+/.test(trimmed)) {
        currentList.push(trimmed.replace(/^[*-]\s+/, ''));
      } else {
        flushList();
        nodes.push(<p key={lIdx} className="cockpit-p">{renderInlineMarkdown(trimmed)}</p>);
      }
    });

    flushList();
    return nodes;
  };

  const renderInlineMarkdown = (text) => {
    if (!text) return null;
    const parts = text.split(/(\*\*[^*]+\*\*|\[[^\]]+\]\([^)]+\)|`[^`]+`)/g);
    return parts.map((part, idx) => {
      if (part.startsWith('**') && part.endsWith('**')) {
        return <strong key={idx} className="cockpit-bold">{part.slice(2, -2)}</strong>;
      }
      if (part.startsWith('`') && part.endsWith('`')) {
        return <code key={idx} className="cockpit-code">{part.slice(1, -1)}</code>;
      }
      const linkMatch = part.match(/^\[([^\]]+)\]\(([^)]+)\)$/);
      if (linkMatch) {
        return (
          <a key={idx} href={linkMatch[2]} target="_blank" rel="noopener noreferrer" className="cockpit-link">
            {linkMatch[1]}
          </a>
        );
      }
      return part;
    });
  };

  return (
    <div className={`cockpit-container ${isModal ? 'as-modal' : 'as-page'}`}>
      {/* Header */}
      <header className="cockpit-header">
        <div className="brand">
          <div className="logo-orb">⚡</div>
          <div className="brand-text">
            <h1>FireGuard Margaret Hamilton • Centro de Voz</h1>
            <p>NASA Space Apps Challenge &bull; Flame in Freefall</p>
          </div>
        </div>

        <div className="header-actions">
          {/* Toggle de voz */}
          <button
            type="button"
            className={`voice-toggle-btn ${voiceEnabled ? 'active' : ''}`}
            onClick={() => {
              const next = !voiceEnabled;
              setVoiceEnabled(next);
              if (!next && typeof window !== 'undefined' && window.speechSynthesis) {
                window.speechSynthesis.cancel();
              }
            }}
            title="Activa o desactiva la voz automática de Margaret"
          >
            <span>{voiceEnabled ? '🔊' : '🔇'}</span>
            <span>{voiceEnabled ? 'Voz de Margaret: Activa' : 'Voz de Margaret: Silenciada'}</span>
          </button>

          {/* Selector de voces */}
          <select
            className="voice-select"
            value={selectedVoiceIndex}
            onChange={(e) => setSelectedVoiceIndex(e.target.value)}
          >
            <option value="">Voz automática</option>
            {voices.map((v, i) => (
              <option key={i} value={i}>
                {v.name} ({v.lang})
              </option>
            ))}
          </select>

          {/* Botón probar audio */}
          <button
            type="button"
            className="test-voice-btn"
            onClick={() => {
              if (typeof window !== 'undefined' && window.speechSynthesis && window.speechSynthesis.paused) {
                window.speechSynthesis.resume();
              }
              speakCurie('Hola, soy Margaret Hamilton. Mi sistema de locución por voz está activo y funcionando.');
            }}
            title="Prueba el audio del sintetizador"
          >
            ▶ Probar Audio
          </button>

          {/* Botón cerrar si es modal */}
          {isModal && onClose && (
            <button type="button" className="close-btn" onClick={onClose} title="Cerrar Asistente">
              ✕
            </button>
          )}
        </div>
      </header>

      {/* Main Grid */}
      <div className="cockpit-main">
        {/* Chat Panel */}
        <section className="chat-panel">
          <div className="chat-header">
            <div>
              <strong style={{ fontSize: '14px', color: '#fff' }}>Mini-Chat de Margaret</strong>
              <span className="session-status">
                {sessionId ? `ID: ${sessionId.substring(0, 8)}...` : 'Iniciando...'}
              </span>
            </div>
            <button
              type="button"
              className="start-session-btn"
              onClick={() => handleStartSession()}
            >
              ▶ Iniciar / Reiniciar Onboarding
            </button>
          </div>

          {/* Chips de Área */}
          <div className="area-selector-container">
            <span className="area-selector-title">Área de Enfoque Personalizada:</span>
            <div className="area-chips-row">
              {AREA_CHIPS.map((chip) => (
                <button
                  key={chip.id}
                  type="button"
                  className={`area-chip ${selectedArea === chip.id ? 'selected' : ''}`}
                  onClick={() => handleSelectArea(chip)}
                >
                  {chip.label}
                </button>
              ))}
            </div>
          </div>

          {/* Feed de mensajes */}
          <div className="chat-messages" ref={chatViewportRef} onScroll={handleScroll}>
            {messages.map((m) => {
              const isBot = m.sender === 'bot';
              let pdfUrl = null;
              if (m.uiAction && m.uiAction.action_type === 'DOWNLOAD_REPORT') {
                pdfUrl = m.uiAction.description || (sessionId ? getReportPdfDownloadUrl(sessionId) : null);
              } else if (m.text && m.text.includes('/report-pdf')) {
                const match = m.text.match(/\/api(?:\/v1)?\/assistant\/session\/[^\/ \n\)]+\/report-pdf/);
                if (match) pdfUrl = match[0];
              }

              return (
                <div key={m.id} className={`message ${m.sender}`}>
                  <div className="avatar">{isBot ? 'M' : 'Tú'}</div>
                  <div className="bubble">
                    <div className="bubble-text">
                      {isBot ? renderFormattedMarkdown(m.text) : m.text}
                      {m.isStreaming && <span className="curie-streaming-cursor">▋</span>}
                    </div>

                    {/* Controles de chunks en streaming */}
                    {m.isStreaming && (
                      <div style={{ marginTop: '8px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <span className="curie-chunk-badge" style={{ fontSize: '9.5px' }}>
                          ⚡ Recibiendo chunks...
                        </span>
                        <button
                          type="button"
                          className="curie-fastforward-btn"
                          onClick={() => activeStreamRef.current?.fastForward()}
                          style={{ fontSize: '10.5px' }}
                        >
                          ⏩ Mostrar todo
                        </button>
                      </div>
                    )}

                    {/* Tarjeta de descarga de reporte PDF */}
                    {pdfUrl && (
                      <div className="chat-pdf-card">
                        <div>
                          <div className="pdf-title">📄 Reporte Científico Oficial Curie-X (PDF)</div>
                          <div className="pdf-sub">
                            Compilación técnica con materiales, experimentos de NASA PSI analizados y recomendaciones.
                          </div>
                        </div>
                        <a
                          href={pdfUrl}
                          target="_blank"
                          rel="noopener noreferrer"
                          download="Reporte_Margaret_NASA.pdf"
                          className="pdf-btn"
                        >
                          ⬇️ Descargar Reporte en PDF
                        </a>
                      </div>
                    )}

                    {/* Tarjeta de gráfica de barras comparativa de la NASA */}
                    {m.uiAction && m.uiAction.action_type === 'SHOW_CHART' && m.uiAction.data_points && (
                      <div className="chat-chart-card curie-natural-enter">
                        <div className="chart-header">
                          <div className="chart-title">📊 {m.uiAction.title || 'Comparativa de Ensayos de la NASA'}</div>
                          <div className="chart-desc">{m.uiAction.description || 'Nivel de oxígeno y desenlace observado.'}</div>
                        </div>
                        <div className="chart-body">
                          {m.uiAction.data_points.slice(0, m.uiAction.applied_filters?.exact_count_mode ? m.uiAction.data_points.length : 12).map((dp, pIdx) => {
                            const o2Val = dp.value || 0;
                            const maxVal = Math.max(...m.uiAction.data_points.map((p) => p.value || 0), 40.0);
                            const barWidth = Math.min(Math.round((o2Val / maxVal) * 100), 100);
                            const presVal = dp.secondary_value ? `${dp.secondary_value} kPa` : 'Presión N/A';
                            const outcome = String(dp.category || '').toLowerCase();

                            let badgeClass = 'badge-unstable';
                            let badgeLabel = 'Inestable';
                            if (outcome.includes('extinguish') || outcome.includes('apag')) {
                              badgeClass = 'badge-extinguished';
                              badgeLabel = 'Autoextinguida';
                            } else if (outcome.includes('sustain') || outcome.includes('sosten')) {
                              badgeClass = 'badge-sustained';
                              badgeLabel = 'Sostenida';
                            }

                            return (
                              <div key={pIdx} className="chart-item">
                                <div className="chart-item-header">
                                  <span className="chart-exp-name">🚀 {dp.label}</span>
                                  <span className={`chart-badge ${badgeClass}`}>{badgeLabel}</span>
                                </div>
                                <div className="chart-bar-container">
                                  <div className="chart-bar curie-animated-bar" style={{ width: `${barWidth}%` }} />
                                  <span className="chart-bar-label">{o2Val}% O2</span>
                                </div>
                                <div className="chart-item-meta">
                                  <span>🔵 Presión: <strong>{presVal}</strong></span>
                                  <span>{dp.notes || ''}</span>
                                </div>
                              </div>
                            );
                          })}
                        </div>
                      </div>
                    )}

                    {/* Botón para volver a escuchar locución */}
                    {isBot && m.voiceText && (
                      <button
                        type="button"
                        className="replay-voice-btn"
                        onClick={() => speakCurie(m.voiceText)}
                      >
                        <span>🔊</span> Escuchar locución
                      </button>
                    )}
                  </div>
                </div>
              );
            })}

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
                  <span>Ir hasta el final</span>
                  <span className="scroll-btn-arrow">↓</span>
                </button>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {/* Indicador de estado de audio */}
          <div className="audio-status-indicator">
            <span
              className="audio-status-dot"
              style={{
                background: audioStatus.color,
                boxShadow: audioStatus.pulse ? `0 0 10px ${audioStatus.color}` : 'none',
              }}
            />
            <span className="audio-status-text">{audioStatus.text}</span>
          </div>

          {/* Barra de entrada */}
          <div className="chat-input-bar">
            <button
              type="button"
              className={`mic-btn ${isListening ? 'listening' : ''}`}
              onClick={toggleMic}
              title={isListening ? 'Detener dictado' : 'Hablar por tu micrófono'}
            >
              🎙️
            </button>
            <input
              type="text"
              className="chat-input"
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter') handleSend();
              }}
              placeholder="Pregúntale a Margaret por voz o texto (ej: ¿por qué el fuego flota en el espacio?)..."
              disabled={isSending}
            />
            <button
              type="button"
              className="send-btn"
              onClick={() => handleSend()}
              disabled={isSending || !inputValue.trim()}
            >
              {isSending ? '...' : 'Enviar'}
            </button>
          </div>
        </section>

        {/* Sidebar */}
        <aside className="sidebar">
          {/* Tarjeta de métricas */}
          <div className="side-card">
            <h3><span>📊</span> Estado del Asistente</h3>
            <div className="kv-row"><span className="k">Perfil Activo</span><span className="v">{statPersona}</span></div>
            <div className="kv-row"><span className="k">Área Registrada</span><span className="v">{statArea}</span></div>
            <div className="kv-row"><span className="k">Coincidencia NASA</span><span className="v">{statMatch}</span></div>
            <div className="kv-row"><span className="k">Confianza Epistémica</span><span className="v">{statConfidence}</span></div>
            <div className="kv-row"><span className="k">Tendencia Llama</span><span className="v">{statOutcome}</span></div>
          </div>

          {/* Tarjeta de variables */}
          <div className="side-card">
            <h3><span>🧪</span> Variables Detectadas</h3>
            <div className="kv-row"><span className="k">Combustible</span><span className="v">{condFuel}</span></div>
            <div className="kv-row"><span className="k">Oxígeno (% O2)</span><span className="v">{condO2}</span></div>
            <div className="kv-row"><span className="k">Gravedad</span><span className="v">{condGrav}</span></div>
            <div className="kv-row"><span className="k">Flujo de Aire</span><span className="v">{condFlow}</span></div>
            <div className="kv-row"><span className="k">Presión (kPa)</span><span className="v">{condPres}</span></div>
            <div className="kv-row"><span className="k">Pilar Seguridad</span><span className="v">{condPillar}</span></div>
          </div>

          {/* Controles de sesión */}
          <div className="side-card">
            <h3><span>⚙️</span> Controles de Sesión</h3>
            <button
              type="button"
              className="btn-action-full btn-finalize"
              onClick={handleFinalizeClick}
            >
              <span>⏹️</span> Finalizar Conversación
            </button>
            <button
              type="button"
              className="btn-action-full btn-reset"
              onClick={handleResetSession}
            >
              <span>🔄</span> Restaurar Chat Limpio
            </button>

            {pdfDownloadUrl && (
              <div style={{ marginTop: '10px' }}>
                <a
                  href={pdfDownloadUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="btn-action-full"
                  style={{ background: '#0284c7', color: '#fff', textDecoration: 'none' }}
                >
                  <span>📄</span> Descargar Reporte PDF
                </a>
              </div>
            )}
          </div>
        </aside>
      </div>

      {/* Modal de Finalización */}
      {showFinalizeModal && (
        <div className="modal-overlay">
          <div className="modal">
            <div style={{ fontSize: '36px', marginBottom: '8px' }}>📄</div>
            <h3>¿Generar Reporte Ejecutivo en PDF?</h3>
            <p>
              Margaret puede compilar todos los materiales analizados, experimentos de la NASA y recomendaciones
              discutidas en un documento estructurado.
            </p>
            <div className="modal-btns">
              <button
                type="button"
                className="modal-btn primary"
                onClick={() => handleFinalizeDecision(true)}
              >
                Sí, generar PDF
              </button>
              <button
                type="button"
                className="modal-btn secondary"
                onClick={() => handleFinalizeDecision(false)}
              >
                No, solo cerrar
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Estilos CSS nativos idénticos a voice_test_ui.py */}
      <style jsx>{`
        .cockpit-container {
          --bg-space: #070b14;
          --card-bg: #0d1527;
          --card-border: #1e293b;
          --curie-blue: #0284c7;
          --curie-cyan: #38bdf8;
          --curie-glow: rgba(56, 189, 248, 0.25);
          --flame-orange: #f97316;
          --text-primary: #f8fafc;
          --text-muted: #94a3b8;
          background: radial-gradient(circle at 50% 0%, #0f172a 0%, var(--bg-space) 75%);
          color: var(--text-primary);
          font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
          display: flex;
          flex-direction: column;
        }

        .cockpit-container.as-modal {
          width: 95vw;
          max-width: 1280px;
          height: 88vh;
          max-height: 860px;
          border-radius: 16px;
          border: 1px solid var(--curie-cyan);
          box-shadow: 0 0 40px var(--curie-glow), 0 20px 50px rgba(0, 0, 0, 0.9);
          overflow: hidden;
        }

        .cockpit-container.as-page {
          min-height: calc(100vh - 60px);
          width: 100%;
        }

        .cockpit-header {
          background: rgba(13, 21, 39, 0.92);
          backdrop-filter: blur(12px);
          border-bottom: 1px solid var(--card-border);
          padding: 12px 24px;
          display: flex;
          justify-content: space-between;
          align-items: center;
          position: sticky;
          top: 0;
          z-index: 50;
        }

        .brand {
          display: flex;
          align-items: center;
          gap: 12px;
        }

        .logo-orb {
          width: 36px;
          height: 36px;
          border-radius: 50%;
          background: radial-gradient(circle, #38bdf8 0%, #0369a1 70%, #0284c7 100%);
          box-shadow: 0 0 16px var(--curie-glow);
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 17px;
          font-weight: 800;
        }

        .brand-text h1 {
          font-size: 16px;
          font-weight: 800;
          letter-spacing: -0.5px;
          margin: 0;
        }

        .brand-text p {
          font-size: 11px;
          color: var(--curie-cyan);
          font-weight: 500;
          margin: 0;
        }

        .header-actions {
          display: flex;
          align-items: center;
          gap: 10px;
          flex-wrap: wrap;
        }

        .voice-toggle-btn {
          background: #1e293b;
          color: var(--curie-cyan);
          border: 1px solid #334155;
          padding: 7px 12px;
          border-radius: 8px;
          font-size: 12px;
          font-weight: 600;
          cursor: pointer;
          display: flex;
          align-items: center;
          gap: 6px;
          transition: all 0.2s;
        }

        .voice-toggle-btn.active {
          background: rgba(2, 132, 199, 0.25);
          border-color: var(--curie-cyan);
          box-shadow: 0 0 12px rgba(56, 189, 248, 0.3);
        }

        .voice-select {
          background: #1e293b;
          color: #fff;
          border: 1px solid #334155;
          padding: 6px 10px;
          border-radius: 8px;
          font-size: 11.5px;
          outline: none;
          max-width: 180px;
        }

        .test-voice-btn {
          background: #1e293b;
          color: #38bdf8;
          border: 1px solid #334155;
          padding: 6px 10px;
          border-radius: 8px;
          font-size: 11.5px;
          font-weight: 600;
          cursor: pointer;
        }

        .close-btn {
          background: #ef4444;
          color: #fff;
          border: none;
          width: 28px;
          height: 28px;
          border-radius: 50%;
          cursor: pointer;
          font-size: 14px;
          font-weight: bold;
          display: flex;
          align-items: center;
          justify-content: center;
          margin-left: 6px;
        }

        .close-btn:hover {
          background: #dc2626;
        }

        .cockpit-main {
          flex: 1;
          display: grid;
          grid-template-columns: 1fr 320px;
          gap: 16px;
          max-width: 1400px;
          width: 100%;
          margin: 0 auto;
          padding: 16px;
          overflow: hidden;
        }

        @media (max-width: 960px) {
          .cockpit-main {
            grid-template-columns: 1fr;
            overflow-y: auto;
          }
        }

        .chat-panel {
          background: var(--card-bg);
          border: 1px solid var(--card-border);
          border-radius: 12px;
          display: flex;
          flex-direction: column;
          overflow: hidden;
          box-shadow: 0 10px 30px rgba(0,0,0,0.5);
          min-height: 0;
        }

        .chat-header {
          padding: 10px 16px;
          border-bottom: 1px solid var(--card-border);
          display: flex;
          justify-content: space-between;
          align-items: center;
          background: rgba(15, 23, 42, 0.6);
        }

        .session-status {
          font-size: 11px;
          margin-left: 8px;
          color: #38bdf8;
          font-family: monospace;
        }

        .start-session-btn {
          background: #0284c7;
          color: #fff;
          border: none;
          padding: 5px 12px;
          border-radius: 6px;
          font-size: 11.5px;
          font-weight: 700;
          cursor: pointer;
        }

        .start-session-btn:hover {
          background: #0369a1;
        }

        .area-selector-container {
          padding: 8px 16px 0 16px;
        }

        .area-selector-title {
          font-size: 10.5px;
          color: #94a3b8;
          text-transform: uppercase;
          font-weight: 700;
        }

        .area-chips-row {
          display: flex;
          gap: 6px;
          flex-wrap: wrap;
          padding: 5px 0 0 0;
        }

        .area-chip {
          background: #1e293b;
          color: #cbd5e1;
          border: 1px solid #334155;
          padding: 4px 10px;
          border-radius: 16px;
          font-size: 11px;
          font-weight: 500;
          cursor: pointer;
          transition: all 0.2s;
        }

        .area-chip:hover {
          border-color: var(--curie-cyan);
          color: #fff;
        }

        .area-chip.selected {
          background: var(--curie-blue);
          color: #fff;
          border-color: var(--curie-cyan);
          box-shadow: 0 0 8px var(--curie-glow);
        }

        .chat-messages {
          flex: 1;
          padding: 16px;
          overflow-y: auto;
          display: flex;
          flex-direction: column;
          gap: 14px;
          min-height: 280px;
        }

        .message {
          display: flex;
          gap: 10px;
          max-width: 86%;
          animation: fadeIn 0.25s ease-out;
        }

        @keyframes fadeIn {
          from { opacity: 0; transform: translateY(6px); }
          to { opacity: 1; transform: translateY(0); }
        }

        .message.user {
          align-self: flex-end;
          flex-direction: row-reverse;
        }

        .message.bot {
          align-self: flex-start;
        }

        .avatar {
          width: 30px;
          height: 30px;
          border-radius: 50%;
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 13px;
          font-weight: 700;
          flex-shrink: 0;
        }

        .message.user .avatar {
          background: #475569;
          color: #fff;
        }

        .message.bot .avatar {
          background: radial-gradient(circle, #38bdf8 0%, #0284c7 100%);
          color: #fff;
          box-shadow: 0 0 10px var(--curie-glow);
        }

        .bubble {
          background: #0f172a;
          padding: 12px 16px;
          border-radius: 12px;
          font-size: 13.5px;
          line-height: 1.55;
          border: 1px solid #1e293b;
          word-break: break-word;
          color: #e2e8f0;
        }

        .message.user .bubble {
          background: linear-gradient(135deg, #0284c7 0%, #0369a1 100%);
          border-color: #0284c7;
          color: #fff;
        }

        .cockpit-h2 {
          font-size: 15px;
          font-weight: 700;
          color: #38bdf8;
          margin: 6px 0 6px 0;
        }

        .cockpit-h3 {
          font-size: 14px;
          font-weight: 700;
          color: #38bdf8;
          margin: 6px 0 6px 0;
        }

        .cockpit-h4 {
          font-size: 13px;
          font-weight: 600;
          color: #f1f5f9;
          margin: 8px 0 4px 0;
        }

        .cockpit-p {
          margin-bottom: 6px;
        }

        .cockpit-ul {
          margin: 4px 0 8px 18px;
          padding-left: 0;
        }

        .cockpit-bold {
          color: #f8fafc;
          font-weight: 700;
        }

        .cockpit-code {
          background: rgba(56, 189, 248, 0.12);
          color: #7dd3fc;
          padding: 2px 5px;
          border-radius: 4px;
          font-size: 12px;
          font-family: monospace;
        }

        .cockpit-quote {
          border-left: 3px solid #0284c7;
          padding-left: 10px;
          margin: 8px 0;
          color: #94a3b8;
          font-style: italic;
        }

        .cockpit-link {
          color: #38bdf8;
          text-decoration: underline;
          font-weight: 600;
        }

        .replay-voice-btn {
          display: inline-flex;
          align-items: center;
          gap: 4px;
          background: rgba(56, 189, 248, 0.15);
          border: 1px solid rgba(56, 189, 248, 0.3);
          color: var(--curie-cyan);
          font-size: 11px;
          font-weight: 600;
          padding: 4px 8px;
          border-radius: 6px;
          cursor: pointer;
          margin-top: 8px;
          transition: all 0.2s;
        }

        .replay-voice-btn:hover {
          background: rgba(56, 189, 248, 0.3);
        }

        /* PDF Card */
        .chat-pdf-card {
          background: linear-gradient(135deg, rgba(2, 132, 199, 0.25) 0%, rgba(14, 165, 233, 0.12) 100%);
          border: 1px solid #0284c7;
          border-radius: 10px;
          padding: 10px 14px;
          margin-top: 10px;
          display: flex;
          align-items: center;
          justify-content: space-between;
          gap: 12px;
          box-shadow: 0 0 16px rgba(56, 189, 248, 0.25);
        }

        .pdf-title {
          font-weight: 700;
          font-size: 13px;
          color: #fff;
        }

        .pdf-sub {
          font-size: 11px;
          color: #94a3b8;
        }

        .pdf-btn {
          background: #0284c7;
          color: #fff !important;
          text-decoration: none !important;
          padding: 6px 12px;
          border-radius: 6px;
          font-size: 11.5px;
          font-weight: 700;
          display: inline-flex;
          align-items: center;
          gap: 4px;
          white-space: nowrap;
          box-shadow: 0 0 10px rgba(2, 132, 199, 0.4);
        }

        .pdf-btn:hover {
          background: #38bdf8;
          color: #000 !important;
        }

        /* Chart Card */
        .chat-chart-card {
          background: #0b1120;
          border: 1px solid rgba(56, 189, 248, 0.3);
          border-radius: 10px;
          padding: 12px;
          margin-top: 12px;
          box-shadow: 0 4px 16px rgba(0,0,0,0.4);
        }

        .chart-header {
          margin-bottom: 8px;
          padding-bottom: 4px;
          border-bottom: 1px solid #1e293b;
        }

        .chart-title {
          font-size: 12.5px;
          font-weight: 700;
          color: #38bdf8;
          display: flex;
          align-items: center;
          gap: 6px;
        }

        .chart-desc {
          font-size: 11px;
          color: #94a3b8;
          margin-top: 2px;
        }

        .chart-item {
          background: #1e293b;
          border-radius: 8px;
          padding: 8px 10px;
          margin-bottom: 6px;
          border: 1px solid rgba(255,255,255,0.05);
        }

        .chart-item-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 4px;
        }

        .chart-exp-name {
          font-weight: 700;
          font-size: 12px;
          color: #f8fafc;
        }

        .chart-badge {
          font-size: 10px;
          padding: 2px 6px;
          border-radius: 9999px;
          font-weight: 700;
        }

        .badge-extinguished {
          background: rgba(239, 68, 68, 0.2);
          color: #f87171;
          border: 1px solid rgba(239, 68, 68, 0.4);
        }

        .badge-sustained {
          background: rgba(34, 197, 94, 0.2);
          color: #4ade80;
          border: 1px solid rgba(34, 197, 94, 0.4);
        }

        .badge-unstable {
          background: rgba(245, 158, 11, 0.2);
          color: #fbbf24;
          border: 1px solid rgba(245, 158, 11, 0.4);
        }

        .chart-bar-container {
          background: #0f172a;
          height: 14px;
          border-radius: 9999px;
          position: relative;
          overflow: hidden;
          margin-bottom: 4px;
          border: 1px solid #334155;
        }

        .chart-bar {
          background: linear-gradient(90deg, #0284c7 0%, #38bdf8 100%);
          height: 100%;
          border-radius: 9999px;
        }

        .chart-bar-label {
          position: absolute;
          right: 8px;
          top: 50%;
          transform: translateY(-50%);
          font-size: 10px;
          font-weight: 700;
          color: #ffffff;
          text-shadow: 0 1px 2px #000;
        }

        .chart-item-meta {
          display: flex;
          justify-content: space-between;
          font-size: 10.5px;
          color: #94a3b8;
        }

        /* Audio Status Indicator */
        .audio-status-indicator {
          font-size: 11px;
          color: #38bdf8;
          margin: 2px 16px 6px 16px;
          font-weight: 600;
          min-height: 16px;
          display: flex;
          align-items: center;
          gap: 6px;
        }

        .audio-status-dot {
          display: inline-block;
          width: 8px;
          height: 8px;
          border-radius: 50%;
        }

        /* Input Bar */
        .chat-input-bar {
          padding: 10px 16px;
          border-top: 1px solid var(--card-border);
          display: flex;
          gap: 8px;
          background: rgba(15, 23, 42, 0.85);
        }

        .chat-input {
          flex: 1;
          background: #070b14;
          border: 1px solid #334155;
          border-radius: 8px;
          padding: 10px 14px;
          color: #fff;
          font-size: 13.5px;
          outline: none;
          font-family: inherit;
        }

        .chat-input:focus {
          border-color: var(--curie-cyan);
          box-shadow: 0 0 10px var(--curie-glow);
        }

        .mic-btn {
          background: #1e293b;
          border: 1px solid #334155;
          color: #cbd5e1;
          width: 42px;
          height: 42px;
          border-radius: 8px;
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 17px;
          cursor: pointer;
          transition: all 0.2s;
        }

        .mic-btn:hover {
          border-color: var(--curie-cyan);
          color: #fff;
        }

        .mic-btn.listening {
          background: #dc2626;
          border-color: #f87171;
          color: #fff;
          animation: pulseMic 1.2s infinite;
        }

        @keyframes pulseMic {
          0% { box-shadow: 0 0 0 0 rgba(220, 38, 38, 0.6); }
          70% { box-shadow: 0 0 0 10px rgba(220, 38, 38, 0); }
          100% { box-shadow: 0 0 0 0 rgba(220, 38, 38, 0); }
        }

        .send-btn {
          background: var(--curie-blue);
          color: #fff;
          border: none;
          padding: 0 18px;
          border-radius: 8px;
          font-weight: 600;
          font-size: 13px;
          cursor: pointer;
          transition: all 0.2s;
        }

        .send-btn:hover {
          background: var(--curie-cyan);
          color: #000;
          box-shadow: 0 0 14px var(--curie-glow);
        }

        .send-btn:disabled {
          opacity: 0.5;
          cursor: not-allowed;
        }

        /* Sidebar */
        .sidebar {
          display: flex;
          flex-direction: column;
          gap: 12px;
          overflow-y: auto;
        }

        .side-card {
          background: var(--card-bg);
          border: 1px solid var(--card-border);
          border-radius: 12px;
          padding: 14px;
          box-shadow: 0 6px 20px rgba(0,0,0,0.3);
        }

        .side-card h3 {
          font-size: 12px;
          font-weight: 700;
          text-transform: uppercase;
          letter-spacing: 0.5px;
          color: var(--curie-cyan);
          margin-bottom: 10px;
          display: flex;
          align-items: center;
          gap: 6px;
        }

        .kv-row {
          display: flex;
          justify-content: space-between;
          font-size: 11.5px;
          padding: 5px 0;
          border-bottom: 1px solid rgba(255,255,255,0.05);
        }

        .kv-row .k {
          color: var(--text-muted);
        }

        .kv-row .v {
          color: #f8fafc;
          font-weight: 600;
          font-family: monospace;
        }

        .btn-action-full {
          width: 100%;
          padding: 9px 12px;
          border-radius: 8px;
          font-weight: 600;
          font-size: 12px;
          cursor: pointer;
          border: 1px solid transparent;
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 6px;
          margin-top: 8px;
          transition: all 0.2s;
        }

        .btn-finalize {
          background: rgba(249, 115, 22, 0.15);
          border-color: rgba(249, 115, 22, 0.4);
          color: #fb923c;
        }

        .btn-finalize:hover {
          background: rgba(249, 115, 22, 0.3);
        }

        .btn-reset {
          background: #1e293b;
          border-color: #334155;
          color: #94a3b8;
        }

        .btn-reset:hover {
          background: #334155;
          color: #fff;
        }

        /* Modal Overlay */
        .modal-overlay {
          position: fixed;
          top: 0;
          left: 0;
          width: 100%;
          height: 100%;
          background: rgba(0,0,0,0.75);
          backdrop-filter: blur(6px);
          display: flex;
          align-items: center;
          justify-content: center;
          z-index: 10000;
        }

        .modal {
          background: var(--card-bg);
          border: 1px solid var(--curie-cyan);
          border-radius: 14px;
          padding: 22px;
          max-width: 420px;
          width: 90%;
          text-align: center;
          box-shadow: 0 0 30px var(--curie-glow);
        }

        .modal h3 {
          font-size: 17px;
          margin-bottom: 8px;
          color: #fff;
        }

        .modal p {
          font-size: 13px;
          color: var(--text-muted);
          margin-bottom: 18px;
          line-height: 1.5;
        }

        .modal-btns {
          display: flex;
          gap: 10px;
          justify-content: center;
        }

        .modal-btn {
          padding: 9px 16px;
          border-radius: 8px;
          font-weight: 600;
          font-size: 12.5px;
          cursor: pointer;
          border: none;
        }

        .modal-btn.primary {
          background: var(--curie-blue);
          color: #fff;
        }

        .modal-btn.primary:hover {
          background: var(--curie-cyan);
          color: #000;
        }

        .modal-btn.secondary {
          background: #1e293b;
          color: #cbd5e1;
        }

        .modal-btn.secondary:hover {
          background: #334155;
        }
      `}</style>
    </div>
  );
}
