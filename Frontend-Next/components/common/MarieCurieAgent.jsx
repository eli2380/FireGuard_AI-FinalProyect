'use client';

import React, { useState, useEffect, useRef } from 'react';
import { useI18n } from '@/context/I18nContext';
import { useNavigation } from '@/context/NavigationContext';
import {
  askCurieBackend,
  initAssistantSession,
  finalizeSessionApi,
  resetSessionApi,
  getReportPdfDownloadUrl
} from '@/lib/api';

const POSES = {
  hablando: '/assets/curie-hablando.png',
  explicando: '/assets/curie-explicando.png',
  pensando: '/assets/curie-pensando.png',
  senalando: '/assets/curie-senalando.png',
  sorprendida: '/assets/curie-sorprendida.png',
};

// Normalizador fonético para términos de la NASA y combustión espacial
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
  text = text.replace(/\b(cfi g|cfig|sefeige)\b/gi, 'CFI-G');
  return text;
}

// Renderizador Markdown simple y estilizado
function FormattedMessage({ text }) {
  if (!text) return null;
  const lines = text.split('\n');

  return (
    <div className="curie-formatted-text">
      {lines.map((line, idx) => {
        const trimmed = line.trim();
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

        if (trimmed.startsWith('|') && trimmed.endsWith('|')) {
          const cells = trimmed.split('|').filter(c => c.trim().length > 0);
          if (cells.every(c => c.trim().includes('---') || c.trim().includes(':---'))) {
            return null;
          }
          return (
            <div key={idx} className="curie-table-row">
              {cells.map((cell, cIdx) => (
                <span key={cIdx} className="curie-table-cell">{cell.trim().replace(/\*\*/g, '')}</span>
              ))}
            </div>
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
  const { lang } = useI18n();
  const { go } = useNavigation();

  // Estado del recuadro flotante
  const [isOpen, setIsOpen] = useState(false);
  const [pose, setPose] = useState('hablando');
  const [isVoiceMuted, setIsVoiceMuted] = useState(false);
  const [isCurieSpeaking, setIsCurieSpeaking] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [audioFeedback, setAudioFeedback] = useState('');
  const [inputValue, setInputValue] = useState('');
  const [isSending, setIsSending] = useState(false);
  const [sessionId, setSessionId] = useState(null);

  // Historial de mensajes
  const [messages, setMessages] = useState([
    {
      id: 1,
      sender: 'curie',
      text: lang === 'en'
        ? 'Hello! I am **Marie Curie**, your NASA scientific assistant. You can ask me about spacecraft combustion, compare NASA trials (like BRE, BASS, or CFI-G), or explore microgravity flame behavior.'
        : '¡Hola! Soy **Marie Curie**, tu asistente científica de la NASA. Puedes consultarme dudas sobre combustión espacial, pedirme comparar experimentos (como BRE, BASS o CFI-G) o explorar el comportamiento de las llamas en microgravedad.',
      speech: lang === 'en'
        ? 'Hello! I am Marie Curie, your NASA scientific assistant. How can I help your mission today?'
        : '¡Hola! Soy Marie Curie, tu asistente científica de la NASA. ¿Qué experimento o duda de combustión espacial deseas consultar?',
      pose: 'hablando',
      time: '00:01'
    }
  ]);

  const messagesEndRef = useRef(null);
  const recognitionRef = useRef(null);
  const isListeningRef = useRef(false);

  // Inicializar sesión con el backend
  useEffect(() => {
    initAssistantSession(lang, 'Ciencias Aeroespaciales y Fuego en Microgravedad', 'Investigador')
      .then(res => {
        if (res?.session_id) setSessionId(res.session_id);
      })
      .catch(() => {});
  }, [lang]);

  // Auto-scroll del feed de chat
  useEffect(() => {
    if (messagesEndRef.current) {
      messagesEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages, isSending, audioFeedback]);

  // Síntesis de voz (TTS)
  const speakVoice = (text) => {
    if (isVoiceMuted || typeof window === 'undefined' || !('speechSynthesis' in window)) return;
    try {
      window.speechSynthesis.cancel();
      const clean = text.replace(/[*_#`\[\]|]/g, ' ').replace(/\s+/g, ' ').trim();
      const utter = new SpeechSynthesisUtterance(clean);
      utter.lang = lang === 'en' ? 'en-US' : 'es-ES';
      utter.rate = 1.05;

      const voices = window.speechSynthesis.getVoices();
      const matchVoice = voices.find(v => v.lang.startsWith(lang === 'en' ? 'en' : 'es') && (v.name.includes('Sabina') || v.name.includes('Natural') || v.name.includes('Google') || v.name.includes('Elena')));
      if (matchVoice) utter.voice = matchVoice;

      utter.onstart = () => {
        setIsCurieSpeaking(true);
        setPose('explicando');
      };
      utter.onend = () => {
        setIsCurieSpeaking(false);
        setPose('hablando');
      };
      utter.onerror = () => {
        setIsCurieSpeaking(false);
        setPose('hablando');
      };

      window.speechSynthesis.speak(utter);
    } catch (e) {
      console.warn('Error en TTS:', e);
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
        setPose('hablando');
      };

      recog.onend = () => {
        isListeningRef.current = false;
        setIsListening(false);
        setPose('hablando');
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

  // Enviar mensaje al backend de Curie
  const handleSend = async (textToSend) => {
    const query = (textToSend || inputValue).trim();
    if (!query || isSending) return;

    if (isListening) {
      stopSpeechRecognition();
    }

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

    try {
      const res = await askCurieBackend(query, lang, { sessionId });
      if (res && res.text) {
        if (res.session_id) setSessionId(res.session_id);

        const botMsg = {
          id: Date.now() + 1,
          sender: 'curie',
          text: res.text,
          speech: res.speech || res.text,
          pose: res.pose || 'explicando',
          ui_action: res.ui_action,
          evidence_used: res.evidence_used || [],
          time: timeStr
        };
        setMessages(prev => [...prev, botMsg]);
        setPose('hablando');

        if (res.speech) {
          speakVoice(res.speech);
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
      }
    } catch (err) {
      console.error('Error enviando consulta:', err);
    } finally {
      setIsSending(false);
    }
  };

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

  return (
    <>
      {/* Botón / Orbe Flotante en la esquina inferior derecha (cuando está cerrado) */}
      {!isOpen && (
        <aside
          className="curie-floating-button"
          aria-label="Marie Curie Asistente de IA"
          onClick={() => setIsOpen(true)}
          title="Marie Curie · IA Científica de la NASA (Haz clic para abrir)"
        >
          <div className="curie-avatar-circle">
            <img src={POSES.hablando} alt="Marie Curie" className="curie-avatar-img" />
            <span className="curie-pulse-dot" />
          </div>

          <div className="curie-floating-pill">
            <div className="curie-pill-title">
              <span className="curie-name">Curie-X</span>
              <span className="curie-pill-badge">NASA PSI</span>
            </div>
            <span className="curie-pill-sub">Voz y Datos &bull; En línea</span>
          </div>

          <div className="curie-floating-tooltip">
            <span>¡Pregúntale a Marie Curie! 👋</span>
          </div>
        </aside>
      )}

      {/* Recuadro flotante en la parte inferior derecha (NO tapa toda la pantalla) */}
      {isOpen && (
        <div className="curie-chat-window" aria-label="Ventana de Chat Marie Curie">
          {/* Header con Avatar de Marie Curie y Controles */}
          <header className="curie-window-header">
            <div className="curie-header-left">
              <div className="curie-header-avatar">
                <img src={POSES[pose] || POSES.hablando} alt="Marie Curie" />
                <span className={`curie-status-dot ${isCurieSpeaking ? 'speaking' : 'online'}`} />
              </div>
              <div className="curie-header-info">
                <div className="curie-title-row">
                  <h4 className="curie-agent-name">Marie Curie</h4>
                  <span className="curie-badge-tag">NASA PSI AI</span>
                </div>
                <span className="curie-status-label">
                  {isCurieSpeaking
                    ? (lang === 'en' ? 'Speaking...' : 'Hablando...')
                    : isSending
                    ? (lang === 'en' ? 'Consulting NASA catalog...' : 'Consultando catálogo NASA...')
                    : isListening
                    ? (lang === 'en' ? 'Listening...' : 'Escuchando tu voz...')
                    : (lang === 'en' ? 'Online • Voice Enabled' : 'En línea • Voz Activa')}
                </span>
              </div>
            </div>

            <div className="curie-header-controls">
              {/* Botón Silenciar / Activar Voz */}
              <button
                type="button"
                className="curie-control-btn"
                onClick={() => setIsVoiceMuted(!isVoiceMuted)}
                title={isVoiceMuted ? 'Activar voz' : 'Silenciar voz'}
              >
                {isVoiceMuted ? '🔇' : '🔊'}
              </button>

              {/* Botón Reiniciar Chat */}
              <button
                type="button"
                className="curie-control-btn"
                onClick={handleReset}
                title="Reiniciar conversación"
              >
                🔄
              </button>

              {/* Botón Cerrar Recuadro */}
              <button
                type="button"
                className="curie-control-btn curie-close-btn"
                onClick={() => {
                  stopSpeechRecognition();
                  if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
                    window.speechSynthesis.cancel();
                  }
                  setIsOpen(false);
                }}
                title="Cerrar chat"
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
          <div className="curie-messages-viewport">
            {messages.map((msg) => (
              <div
                key={msg.id}
                className={`curie-msg-row ${msg.sender === 'user' ? 'user-row' : 'bot-row'}`}
              >
                {/* Avatar de Marie Curie en los mensajes del bot */}
                {msg.sender === 'curie' && (
                  <div className="curie-msg-avatar">
                    <img
                      src={POSES[msg.pose] || POSES.hablando}
                      alt="Curie"
                    />
                  </div>
                )}

                <div className={`curie-msg-bubble ${msg.sender === 'user' ? 'user-bubble' : 'bot-bubble'}`}>
                  <FormattedMessage text={msg.text} />

                  {/* Tarjeta de Gráfica Comparativa de la NASA (si la respuesta incluye ui_action) */}
                  {msg.ui_action?.action_type === 'SHOW_CHART' && msg.ui_action?.data_points && (
                    <div className="curie-inline-chart-card">
                      <div className="curie-chart-header">
                        <span className="chart-icon">📊</span>
                        <span className="chart-title">{msg.ui_action.title || 'Comparativa de Ensayos NASA'}</span>
                      </div>
                      <div className="curie-chart-bars">
                        {msg.ui_action.data_points.slice(0, 4).map((dp, dpIdx) => {
                          const isExt = dp.category?.toLowerCase().includes('extinguish');
                          const isSust = dp.category?.toLowerCase().includes('sustain');
                          const barColor = isExt ? '#ef4444' : isSust ? '#22c55e' : '#38bdf8';
                          const widthPct = Math.min(Math.max((dp.value / 40) * 100, 15), 100);

                          return (
                            <div key={dpIdx} className="curie-bar-row">
                              <div className="bar-label-line">
                                <span className="bar-exp-name">{dp.label}</span>
                                <span className="bar-category" style={{ color: barColor }}>
                                  {isExt ? 'Autoextinguida' : isSust ? 'Sostenida' : dp.category}
                                </span>
                              </div>
                              <div className="bar-track">
                                <div
                                  className="bar-fill"
                                  style={{ width: `${widthPct}%`, background: barColor }}
                                />
                                <span className="bar-val">{dp.value}% O₂</span>
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  )}

                  {/* Botón de Descarga de Reporte PDF */}
                  {msg.ui_action?.action_type === 'DOWNLOAD_REPORT' && msg.ui_action?.description && (
                    <div className="curie-inline-pdf-card">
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

                  <span className="curie-msg-time">{msg.time}</span>
                </div>
              </div>
            ))}

            {/* Indicador de Pensando / Escribiendo */}
            {isSending && (
              <div className="curie-msg-row bot-row">
                <div className="curie-msg-avatar">
                  <img src={POSES.pensando} alt="Curie Pensando" />
                </div>
                <div className="curie-msg-bubble bot-bubble curie-typing-bubble">
                  <span className="typing-dot" />
                  <span className="typing-dot" />
                  <span className="typing-dot" />
                </div>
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
              placeholder={isListening ? 'Escuchando tu voz...' : 'Escribe tu pregunta para Marie Curie...'}
              disabled={isSending}
            />

            {/* Botón de Micrófono (Audio STT) */}
            <button
              type="button"
              className={`curie-mic-btn ${isListening ? 'recording' : ''}`}
              onClick={toggleMic}
              title={isListening ? 'Detener micrófono' : 'Hablar por micrófono'}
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
              title="Enviar mensaje"
            >
              ➤
            </button>
          </div>
        </div>
      )}

      {/* Estilos encapsulados para el recuadro flotante y el lanzador */}
      <style jsx>{`
        /* Botón / Orbe Flotante (Cerrado) */
        .curie-floating-button {
          position: fixed;
          bottom: 24px;
          right: 28px;
          z-index: 99990;
          display: flex;
          align-items: center;
          gap: 12px;
          background: rgba(10, 17, 34, 0.94);
          border: 1px solid rgba(0, 194, 255, 0.4);
          box-shadow: 0 10px 30px rgba(0, 0, 0, 0.6), 0 0 24px rgba(0, 194, 255, 0.25);
          backdrop-filter: blur(14px);
          padding: 8px 16px 8px 10px;
          border-radius: 9999px;
          cursor: pointer;
          user-select: none;
          transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
          font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
        }

        .curie-floating-button:hover {
          transform: translateY(-3px) scale(1.02);
          border-color: #38bdf8;
          box-shadow: 0 14px 40px rgba(0, 0, 0, 0.7), 0 0 32px rgba(56, 189, 248, 0.45);
        }

        .curie-avatar-circle {
          position: relative;
          width: 44px;
          height: 44px;
          border-radius: 50%;
          border: 2px solid #38bdf8;
          overflow: hidden;
          background: #0f172a;
          display: flex;
          align-items: center;
          justify-content: center;
          flex-shrink: 0;
        }

        .curie-avatar-img {
          width: 100%;
          height: 100%;
          object-fit: cover;
        }

        .curie-pulse-dot {
          position: absolute;
          bottom: 2px;
          right: 2px;
          width: 10px;
          height: 10px;
          border-radius: 50%;
          background: #22c55e;
          border: 2px solid #0a1122;
          box-shadow: 0 0 8px #22c55e;
        }

        .curie-floating-pill {
          display: flex;
          flex-direction: column;
        }

        .curie-pill-title {
          display: flex;
          align-items: center;
          gap: 6px;
        }

        .curie-name {
          font-size: 0.95rem;
          font-weight: 700;
          color: #f8fafc;
        }

        .curie-pill-badge {
          background: rgba(56, 189, 248, 0.18);
          color: #38bdf8;
          border: 1px solid rgba(56, 189, 248, 0.4);
          font-size: 0.65rem;
          font-weight: 800;
          padding: 1px 6px;
          border-radius: 6px;
          letter-spacing: 0.5px;
        }

        .curie-pill-sub {
          font-size: 0.72rem;
          color: #94a3b8;
        }

        .curie-floating-tooltip {
          background: rgba(14, 165, 233, 0.15);
          color: #bae6fd;
          font-size: 0.75rem;
          font-weight: 600;
          padding: 4px 10px;
          border-radius: 12px;
          border: 1px solid rgba(14, 165, 233, 0.3);
          margin-left: 4px;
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
          font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
          animation: slideUpIn 0.25s ease-out;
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
          width: 34px;
          height: 34px;
          border-radius: 50%;
          border: 1.5px solid #38bdf8;
          overflow: hidden;
          background: #0f172a;
          flex-shrink: 0;
          box-shadow: 0 0 10px rgba(56, 189, 248, 0.2);
        }

        .curie-msg-avatar img {
          width: 100%;
          height: 100%;
          object-fit: cover;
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

        .curie-msg-time {
          display: block;
          font-size: 0.65rem;
          color: #94a3b8;
          margin-top: 4px;
          text-align: right;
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
