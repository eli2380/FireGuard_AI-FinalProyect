'use client';

import React, { useState, useEffect, useRef } from 'react';
import { useI18n } from '@/context/I18nContext';
import { useNavigation } from '@/context/NavigationContext';
import { queryCurieBrain } from '@/lib/marieCurieBrain';
import { askCurieBackend, initAssistantSession } from '@/lib/api';

const POSES = {
  explicando: '/assets/curie-explicando.png',
  hablando: '/assets/curie-hablando.png',
  pensando: '/assets/curie-pensando.png',
  senalando: '/assets/curie-senalando.png',
  sorprendida: '/assets/curie-sorprendida.png',
};

function FormattedMessageContent({ text }) {
  if (!text) return null;

  const lines = text.split('\n');

  return (
    <div className="curie-formatted-msg">
      {lines.map((line, idx) => {
        const trimmed = line.trim();
        if (!trimmed) {
          return <div key={idx} className="curie-msg-spacer" />;
        }

        // Section Headers (e.g. 🔬, 📌)
        if (trimmed.startsWith('🔬') || trimmed.startsWith('📌')) {
          const cleanText = trimmed.replace(/\*\*/g, '');
          return (
            <div key={idx} className="curie-msg-header">
              {cleanText}
            </div>
          );
        }

        // Warning / Disclaimer
        if (trimmed.startsWith('⚠️')) {
          const cleanText = trimmed.replace(/[\*\_]/g, '');
          return (
            <div key={idx} className="curie-msg-disclaimer">
              {cleanText}
            </div>
          );
        }

        // Bullet point lines (• or 1. or 2.)
        if (trimmed.startsWith('•') || /^\d+\./.test(trimmed)) {
          const parts = trimmed.split(/(\*\*[^*]+\*\*)/g);
          return (
            <div key={idx} className="curie-msg-bullet">
              {parts.map((p, pIdx) => {
                if (p.startsWith('**') && p.endsWith('**')) {
                  return <strong key={pIdx} className="curie-bold">{p.slice(2, -2)}</strong>;
                }
                if (p.startsWith('*') && p.endsWith('*')) {
                  return <em key={pIdx} className="curie-italic">{p.slice(1, -1)}</em>;
                }
                return <span key={pIdx}>{p}</span>;
              })}
            </div>
          );
        }

        // Standard line
        const parts = trimmed.split(/(\*\*[^*]+\*\*|\*[^*]+\*)/g);
        return (
          <p key={idx} className="curie-msg-p">
            {parts.map((p, pIdx) => {
              if (p.startsWith('**') && p.endsWith('**')) {
                return <strong key={pIdx} className="curie-bold">{p.slice(2, -2)}</strong>;
              }
              if (p.startsWith('*') && p.endsWith('*')) {
                return <em key={pIdx} className="curie-italic">{p.slice(1, -1)}</em>;
              }
              return <span key={pIdx}>{p}</span>;
            })}
          </p>
        );
      })}
    </div>
  );
}

export default function MarieCurieAgent({ onOpenDrawer, activeDrawer = null }) {
  const { lang, t } = useI18n();
  const { go, openDrawer } = useNavigation();
  const [conversationLang, setConversationLang] = useState(lang);
  const [curieSessionId, setCurieSessionId] = useState(null);
  const isEn = conversationLang === 'en';

  useEffect(() => {
    setConversationLang(lang);
    initAssistantSession(lang, 'Ciencias Aeroespaciales y Fuego en Microgravedad', 'Investigador / Ingeniero de Misión')
      .then((res) => {
        if (res?.session_id) {
          setCurieSessionId(res.session_id);
        }
      })
      .catch(() => {});
  }, [lang]);

  const navigateToFeature = (drawerId) => {
    if (onOpenDrawer) onOpenDrawer(drawerId);
    if (openDrawer) openDrawer(drawerId);
    if (drawerId === 'simulator') go('sim');
    else if (drawerId === 'experiments') go('lib');
    else if (drawerId === 'comparator') go('cmpv');
    else if (drawerId === 'charts') go('data');
    else if (drawerId === 'report') go('rep');
  };

  // AI Active toggle (Point 2: Activar / Desactivar IA)
  const [isAiActive, setIsAiActive] = useState(true);

  // Chat window minimized/expanded state
  const [isExpanded, setIsExpanded] = useState(true);

  // Current pose: 'explicando' | 'hablando' | 'pensando' | 'senalando' | 'sorprendida'
  const [pose, setPose] = useState('hablando');
  const [isBlinking, setIsBlinking] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [subtitle, setSubtitle] = useState('');
  const [inputValue, setInputValue] = useState('');
  const [isVoiceMuted, setIsVoiceMuted] = useState(false);

  // Conversation history
  const [messages, setMessages] = useState([
    {
      id: 1,
      sender: 'curie',
      text: isEn
        ? 'Hello, Astronaut! I am Marie Curie. I am here to assist your spacecraft fire safety mission with verified NASA experimental data. How can I help you today?'
        : '¡Hola, tripulante! Soy Marie Curie, tu asistente científica de misión en microgravedad. Dime qué escenario o duda sobre fuego espacial deseas investigar.',
      time: '00:01',
      pose: 'hablando',
    },
  ]);

  const messagesEndRef = useRef(null);
  const recognitionRef = useRef(null);
  const synthRef = useRef(typeof window !== 'undefined' ? window.speechSynthesis : null);

  // Auto-scroll messages
  useEffect(() => {
    if (messagesEndRef.current) {
      messagesEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages, isSpeaking, subtitle]);

  // Periodic natural blinking
  useEffect(() => {
    const timer = setInterval(() => {
      setIsBlinking(true);
      setTimeout(() => setIsBlinking(false), 240);
    }, 4500);
    return () => clearInterval(timer);
  }, []);

  // Natural animation loop while speaking: moves mouth and alternates gestures
  useEffect(() => {
    let animTimer = null;
    if (isSpeaking) {
      let toggle = false;
      animTimer = setInterval(() => {
        toggle = !toggle;
        setPose(toggle ? 'explicando' : 'hablando');
      }, 1400);
    }
    return () => {
      if (animTimer) clearInterval(animTimer);
    };
  }, [isSpeaking]);

  // Sync pose when activeDrawer changes from parent
  useEffect(() => {
    if (activeDrawer) {
      setPose('senalando');
      setIsBlinking(true);
      const timer = setTimeout(() => {
        setIsBlinking(false);
        setPose('explicando');
      }, 2500);
      return () => clearTimeout(timer);
    }
  }, [activeDrawer]);

  // Corrector fonético robusto para términos científicos y NASA PSI
  const normalizeVoiceTranscript = (raw) => {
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
  };

  // Web Speech Recognition setup
  useEffect(() => {
    if (typeof window !== 'undefined' && ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window)) {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      const recog = new SpeechRecognition();
      recog.continuous = false;
      recog.interimResults = true;
      recog.lang = conversationLang === 'en' ? 'en-US' : 'es-ES';

      recog.onstart = () => {
        setIsListening(true);
        setPose('pensando');
        setSubtitle(conversationLang === 'en' ? 'Listening to your voice...' : 'Escuchando tu voz...');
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
        setSubtitle(text);
        if (finalTranscript) {
          handleSend(normalizeVoiceTranscript(finalTranscript));
        }
      };

      recog.onerror = (event) => {
        setIsListening(false);
        console.warn('Speech recognition error:', event.error);
        setSubtitle('');
        setPose('hablando');
      };

      recog.onend = () => {
        setIsListening(false);
      };

      recognitionRef.current = recog;
    }
  }, [conversationLang]);

  // Voice synthesis helper
  const speakText = (text, targetLang = conversationLang) => {
    if (isVoiceMuted || typeof window === 'undefined' || !window.speechSynthesis) return;

    try {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.lang = targetLang === 'en' ? 'en-US' : 'es-ES';
      utterance.rate = 1.0;
      utterance.pitch = 1.1;

      // Select female voice if available for target language
      const voices = window.speechSynthesis.getVoices();
      const femaleVoice =
        voices.find(
          (v) =>
            v.lang.startsWith(targetLang === 'en' ? 'en' : 'es') &&
            /female|sabina|monica|helena|zira|victoria|lucia|samantha|karen/i.test(v.name)
        ) || voices.find((v) => v.lang.startsWith(targetLang === 'en' ? 'en' : 'es'));
      if (femaleVoice) utterance.voice = femaleVoice;

      utterance.onstart = () => {
        setIsSpeaking(true);
        setPose('hablando');
      };

      utterance.onend = () => {
        setIsSpeaking(false);
        setSubtitle(''); // Clear subtitle after voice finishes
        setIsBlinking(true);
        setPose('sorprendida'); // Smiles / perked up at the end
        setTimeout(() => {
          setIsBlinking(false);
          setPose('hablando');
        }, 1200);
      };

      utterance.onerror = () => {
        setIsSpeaking(false);
        setSubtitle('');
      };

      window.speechSynthesis.speak(utterance);
    } catch (err) {
      console.warn('Speech synthesis failed:', err);
    }
  };

  const toggleListening = () => {
    if (!isAiActive) return;
    if (isListening) {
      recognitionRef.current?.stop();
      setIsListening(false);
    } else {
      if (recognitionRef.current) {
        try {
          recognitionRef.current.lang = conversationLang === 'en' ? 'en-US' : 'es-ES';
          recognitionRef.current.start();
        } catch (e) {
          console.warn('Recognition start error:', e);
        }
      }
    }
  };

  const handleSend = (textToSend = null) => {
    const raw = textToSend || inputValue;
    if (!raw.trim()) return;

    const userMsg = {
      id: Date.now(),
      sender: 'user',
      text: raw.trim(),
      time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    };

    setMessages((prev) => [...prev, userMsg]);
    setInputValue('');
    if (!isListening) {
      setSubtitle(''); // Only show subtitle during microphone speech
    }

    if (!isAiActive) {
      const offlineMsg = {
        id: Date.now() + 1,
        sender: 'curie',
        text: isEn
          ? 'AI is currently deactivated. Turn on the "Activate AI" switch to enable scientific intelligence and voice.'
          : 'La inteligencia artificial está desactivada. Activa el interruptor "Activar IA" en la parte superior para consultar a Marie Curie.',
        time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        pose: 'pensando',
      };
      setMessages((prev) => [...prev, offlineMsg]);
      return;
    }

    // Curie smiles and gets ready to respond
    setPose('pensando');

    // Process with scientific brain
    setTimeout(async () => {
      // 1. Siempre consultar al backend RAG real de FireGuard (con memoria de sesión)
      let live = null;
      try {
        live = await askCurieBackend(raw, conversationLang, { sessionId: curieSessionId });
        if (live?.raw?.session_id) {
          setCurieSessionId(live.raw.session_id);
        }
      } catch (err) {
        console.warn('[Curie] Error al consultar askCurieBackend:', err);
      }

      // 2. Si el backend responde, usar su respuesta científica basada en datos reales
      let response = null;
      if (live && live.text) {
        response = live;
      } else {
        // 3. Respaldo local enriquecido únicamente si el backend está apagado
        const local = queryCurieBrain(raw, {}, conversationLang);
        response = local;
      }
      const resLang = response.lang || conversationLang;
      if (resLang !== conversationLang) {
        setConversationLang(resLang);
      }
      setPose(response.pose || 'explicando');

      const curieMsg = {
        id: Date.now() + 2,
        sender: 'curie',
        text: response.text,
        time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        pose: response.pose,
        action: response.action,
        drawerId: response.drawerId,
        actionButtonLabel: response.actionButtonLabel,
        analysis: response.analysis,
      };

      setMessages((prev) => [...prev, curieMsg]);
      
      // ONLY set subtitle to the short audio sentence while speaking, NOT the whole markdown report!
      if (response.speech) {
        setSubtitle(response.speech);
        speakText(response.speech, resLang);
      } else {
        setSubtitle('');
      }

      if (response.action === 'open_drawer' && response.drawerId) {
        setPose('senalando');
        setIsBlinking(true);
        setTimeout(() => {
          setIsBlinking(false);
          setPose('explicando');
        }, 1800);
        navigateToFeature(response.drawerId);
      }
    }, 450);
  };

  const handleInputChange = (e) => {
    setInputValue(e.target.value);
    if (!isSpeaking) {
      if (e.target.value.length > 0) {
        setPose('pensando'); // User is typing -> Curie curious expression
      } else {
        setPose('hablando');
      }
    }
  };

  const getStatusText = () => {
    if (!isAiActive) return isEn ? 'AI Deactivated' : 'IA Desactivada';
    if (isSpeaking) return isEn ? 'Explaining science...' : 'Explicando datos...';
    if (isListening) return isEn ? 'Listening to you...' : 'Escuchándote...';
    return isEn ? 'Online · Scientific Assistant' : 'En línea · Asistente Científica';
  };

  return (
    <aside
      className={`curie-assistant-root ${isExpanded ? 'expanded' : 'collapsed'}`}
      aria-label="Marie Curie Asistente de IA"
    >
      {/* Expanded Chat & Voice Container */}
      {isExpanded && (
        <div className="curie-chat-card">
          {/* Header */}
          <div className="curie-header">
            <div className="curie-header-title">
              <span className="curie-avatar-mini">
                <img src={POSES[pose] || POSES.hablando} alt="Curie" />
                <span className={`curie-live-dot ${isAiActive ? 'online' : 'offline'}`} />
              </span>
              <div>
                <div className="curie-name-row">
                  <h4>Marie Curie</h4>
                  <span className="curie-badge-sub">NASA PSI</span>
                </div>
                <small className="curie-status-text">{getStatusText()}</small>
              </div>
            </div>

            <div className="curie-header-actions">
              {/* AI On/Off Switch */}
              <button
                type="button"
                className={`curie-toggle-ai ${isAiActive ? 'active' : 'inactive'}`}
                onClick={() => setIsAiActive(!isAiActive)}
                title={isAiActive ? t('Desactivar IA') : t('Activar IA')}
              >
                <span className="toggle-switch-ball" />
                <span className="toggle-label">{isAiActive ? 'IA ACTIVA' : 'IA OFF'}</span>
              </button>

              {/* Sound mute toggle */}
              <button
                type="button"
                className="curie-icon-btn"
                onClick={() => setIsVoiceMuted(!isVoiceMuted)}
                title={isVoiceMuted ? 'Activar voz' : 'Silenciar voz'}
              >
                {isVoiceMuted ? '🔇' : '🔊'}
              </button>

              {/* Minimize */}
              <button
                type="button"
                className="curie-icon-btn"
                onClick={() => setIsExpanded(false)}
                title="Minimizar"
              >
                –
              </button>
            </div>
          </div>

          {/* Subtitle live bar (Point 2.1) - only displayed during voice recognition or speaking */}
          {((isListening && subtitle) || (isSpeaking && subtitle)) && (
            <div className="curie-subtitles-bar">
              <div className="sub-tag">
                {isListening ? '🎙️ TU VOZ (MICRÓFONO)' : '🗣️ CURIE (VOZ)'}
              </div>
              <p className="sub-text">{subtitle}</p>
            </div>
          )}

          {/* Contextual guidance banner when experiments drawer or catalog is open */}
          {activeDrawer === 'experiments' && (
            <div className="curie-drawer-guide-banner">
              <div className="guide-header">
                <span className="guide-icon">👩‍🚀</span>
                <b>{isEn ? 'Marie Curie · Research Assistant' : 'Marie Curie · Asistente de Investigación'}</b>
              </div>
              <p className="guide-text">
                {isEn
                  ? 'Do you wish to inspect a specific experiment (such as Saffire, FLEX, or SoFIE), explore its variables, review documented results, or request a comparison?'
                  : '¿Deseas consultar algún experimento específico (como Saffire, FLEX o SoFIE), conocer sus variables, revisar sus resultados o solicitar información más detallada?'}
              </p>
              <div className="guide-chips">
                <button
                  type="button"
                  onClick={() => handleSend(isEn ? 'Tell me about Saffire-VI at 30% oxygen' : 'Cuéntame sobre Saffire-VI a 30% de oxígeno')}
                >
                  Saffire-VI (30% O₂)
                </button>
                <button
                  type="button"
                  onClick={() => handleSend(isEn ? 'What are cool flames in NASA FLEX?' : '¿Qué descubrió NASA FLEX sobre llamas frías?')}
                >
                  FLEX (Llamas frías)
                </button>
                <button
                  type="button"
                  onClick={() => handleSend(isEn ? 'Compare Saffire-I and Saffire-III' : 'Comparar Saffire-I y Saffire-III')}
                >
                  Comparar Saffire
                </button>
              </div>
            </div>
          )}

          {/* Messages list */}
          <div className="curie-messages-body">
            {messages.map((m) => (
              <div key={m.id} className={`curie-msg-row ${m.sender}`}>
                {m.sender === 'curie' && (
                  <img
                    src={POSES[m.pose] || POSES.hablando}
                    alt="Curie"
                    className="curie-msg-avatar"
                  />
                )}
                <div className="curie-msg-bubble">
                  <div className="curie-msg-content">
                    <FormattedMessageContent text={m.text} />
                  </div>

                  {/* Action pill if message suggests a drawer */}
                  {m.action === 'open_drawer' && m.drawerId && (
                    <button
                      type="button"
                      className="curie-action-pill"
                      onClick={() => navigateToFeature(m.drawerId)}
                    >
                      <span>🚀</span>
                      {m.actionButtonLabel || (
                        m.drawerId === 'simulator'
                          ? (isEn ? 'Open Dual Simulator' : 'Abrir Simulador')
                          : m.drawerId === 'experiments'
                          ? (isEn ? 'View Experiments Catalog' : 'Ver Catálogo de Experimentos')
                          : m.drawerId === 'comparator'
                          ? (isEn ? 'Open Comparator' : 'Abrir Comparador')
                          : m.drawerId === 'charts'
                          ? (isEn ? 'View Charts' : 'Ver Gráficas')
                          : (isEn ? 'Generate Scientific Report' : 'Generar Reporte Científico')
                      )}
                    </button>
                  )}

                  <span className="curie-msg-time">{m.time}</span>
                </div>
              </div>
            ))}
            <div ref={messagesEndRef} />
          </div>

          {/* Quick suggestions pills */}
          <div className="curie-quick-prompts">
            <button
              type="button"
              className="quick-chip"
              onClick={() => handleSend(isEn ? 'Analyze a lunar base with 30% oxygen, 10.2 psi, polymers, and controlled ventilation' : 'Analiza una base lunar con 30% de oxígeno, 10.2 psi, polímeros y ventilación controlada')}
            >
              🌙 {isEn ? 'Lunar Base (30% O₂)' : 'Base Lunar (30% O₂)'}
            </button>
            <button
              type="button"
              className="quick-chip"
              onClick={() => handleSend(isEn ? 'Show me all available experiments' : 'Quiero ver todos los experimentos disponibles')}
            >
              📚 {isEn ? 'All experiments' : 'Ver experimentos'}
            </button>
            <button
              type="button"
              className="quick-chip"
              onClick={() => handleSend(isEn ? 'Why are microgravity flames spherical and blue?' : '¿Por qué la llama en el espacio es una esfera azul?')}
            >
              🔵 {isEn ? 'Spherical blue flame' : 'Llama esférica azul'}
            </button>
            <button
              type="button"
              className="quick-chip"
              onClick={() => handleSend(isEn ? 'What is a cold flame in NASA FLEX?' : '¿Qué es una llama fría en NASA FLEX?')}
            >
              ❄️ {isEn ? 'Cold flames' : 'Llamas frías'}
            </button>
            <button
              type="button"
              className="quick-chip"
              onClick={() => handleSend(isEn ? 'Open the combustion simulator' : 'Abre el simulador de combustión')}
            >
              🔥 {isEn ? 'Simulator' : 'Simulador'}
            </button>
            <button
              type="button"
              className="quick-chip"
              onClick={() => handleSend(isEn ? 'Generate mission scientific report' : 'Generar reporte científico de misión')}
            >
              📄 {isEn ? 'Report' : 'Reporte'}
            </button>
          </div>

          {/* Input & voice controls bar */}
          <div className="curie-input-bar">
            {/* Voice microphone button */}
            <button
              type="button"
              className={`curie-mic-btn ${isListening ? 'listening' : ''}`}
              onClick={toggleListening}
              disabled={!isAiActive}
              title={isListening ? 'Detener dictado' : 'Hablar con Marie Curie'}
            >
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z" />
                <path d="M19 10v2a7 7 0 0 1-14 0v-2" />
                <line x1="12" y1="19" x2="12" y2="23" />
                <line x1="8" y1="23" x2="16" y2="23" />
              </svg>
            </button>

            {/* Manual text input */}
            <input
              type="text"
              className="curie-input-field"
              placeholder={
                isAiActive
                  ? isEn
                    ? 'Ask Curie or describe a lunar/space scenario…'
                    : 'Pregúntale a Curie o describe un escenario…'
                  : isEn
                  ? 'AI deactivated (turn on switch above)'
                  : 'IA desactivada (activa el botón arriba)'
              }
              value={inputValue}
              onChange={handleInputChange}
              onKeyDown={(e) => e.key === 'Enter' && handleSend()}
              disabled={!isAiActive}
            />

            {/* Send button */}
            <button
              type="button"
              className="curie-send-btn"
              onClick={() => handleSend()}
              disabled={!isAiActive || !inputValue.trim()}
              title="Enviar consulta"
            >
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <line x1="22" y1="2" x2="11" y2="13" />
                <polygon points="22 2 15 22 11 13 2 9 22 2" />
              </svg>
            </button>
          </div>
        </div>
      )}

      {/* Marie Curie Astronaut Character in the bottom right corner */}
      <div
        className={`curie-astronaut-figure ${isSpeaking ? 'speaking' : ''} ${isListening ? 'listening' : ''}`}
        onClick={() => setIsExpanded(!isExpanded)}
        title="Marie Curie · Asistente Espacial (Clic para abrir/cerrar)"
      >
        {/* Holographic orbital halo */}
        <div className="curie-halo" />

        {/* Speech bubble indicator when collapsed */}
        {!isExpanded && (
          <div className="curie-collapsed-bubble">
            <span>👋 {isEn ? 'Ask me!' : '¡Consúltame!'}</span>
          </div>
        )}

        {/* Real cropped astronaut image matching reference */}
        <div className="curie-img-wrapper">
          <img
            src={POSES[pose] || POSES.hablando}
            alt={`Marie Curie ${pose}`}
            className={`curie-suit-img ${isBlinking ? 'blink' : ''}`}
          />
        </div>

        {/* Small live status pill */}
        <div className="curie-status-pill">
          <span className="dot" />
          <span>Curie</span>
        </div>
      </div>

      <style jsx>{`
        .curie-assistant-root {
          position: fixed;
          bottom: 24px;
          right: 28px;
          z-index: 99999;
          display: flex;
          align-items: flex-end;
          gap: 16px;
          font-family: inherit;
        }

        /* Character Figure */
        .curie-astronaut-figure {
          position: relative;
          width: 140px;
          height: 180px;
          cursor: pointer;
          user-select: none;
          transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1);
          filter: drop-shadow(0 14px 28px rgba(0, 194, 255, 0.25));
        }

        .curie-astronaut-figure:hover {
          transform: translateY(-4px) scale(1.03);
        }

        .curie-halo {
          position: absolute;
          inset: -10px;
          border-radius: 50%;
          background: radial-gradient(circle, rgba(0, 194, 255, 0.18) 0%, transparent 70%);
          animation: curiePulse 4s infinite ease-in-out;
          pointer-events: none;
        }

        .curie-img-wrapper {
          position: relative;
          width: 100%;
          height: 100%;
          display: flex;
          align-items: flex-end;
          justify-content: center;
        }

        .curie-suit-img {
          max-width: 100%;
          max-height: 100%;
          object-fit: contain;
          transition: opacity 0.15s ease, filter 0.3s ease;
        }

        .curie-suit-img.blink {
          opacity: 0.88;
        }

        .curie-astronaut-figure.speaking .curie-suit-img {
          animation: curieSpeakBob 0.6s infinite alternate ease-in-out;
        }

        .curie-astronaut-figure.listening .curie-halo {
          background: radial-gradient(circle, rgba(255, 122, 20, 0.3) 0%, transparent 70%);
          animation: curiePulse 1s infinite alternate ease-in-out;
        }

        .curie-status-pill {
          position: absolute;
          bottom: 2px;
          left: 50%;
          transform: translateX(-50%);
          display: inline-flex;
          align-items: center;
          gap: 6px;
          background: rgba(8, 18, 38, 0.9);
          border: 1px solid rgba(0, 194, 255, 0.4);
          padding: 2px 10px;
          border-radius: 999px;
          font-size: 11px;
          font-weight: 600;
          color: #7dd3fc;
          box-shadow: 0 4px 12px rgba(0, 0, 0, 0.4);
        }

        .curie-status-pill .dot {
          width: 6px;
          height: 6px;
          border-radius: 50%;
          background: #00c2ff;
          box-shadow: 0 0 8px #00c2ff;
        }

        .curie-collapsed-bubble {
          position: absolute;
          top: -34px;
          right: 0;
          background: #00c2ff;
          color: #031127;
          font-weight: 700;
          font-size: 12px;
          padding: 4px 12px;
          border-radius: 12px;
          box-shadow: 0 6px 16px rgba(0, 194, 255, 0.4);
          white-space: nowrap;
          animation: floatTag 3s infinite ease-in-out;
        }

        /* Chat Card */
        .curie-chat-card {
          width: 480px;
          max-width: calc(100vw - 180px);
          height: 620px;
          max-height: calc(100vh - 80px);
          background: rgba(6, 15, 32, 0.96);
          backdrop-filter: blur(24px);
          -webkit-backdrop-filter: blur(24px);
          border: 1px solid rgba(0, 194, 255, 0.35);
          border-radius: 20px;
          display: flex;
          flex-direction: column;
          overflow: hidden;
          box-shadow: 0 20px 50px rgba(0, 0, 0, 0.7), 0 0 35px rgba(0, 194, 255, 0.18);
          animation: slideUpFade 0.3s ease-out;
        }

        /* Header */
        .curie-header {
          padding: 12px 16px;
          background: linear-gradient(180deg, rgba(0, 194, 255, 0.12) 0%, rgba(6, 15, 32, 0.4) 100%);
          border-bottom: 1px solid rgba(255, 255, 255, 0.08);
          display: flex;
          align-items: center;
          justify-content: space-between;
        }

        .curie-header-title {
          display: flex;
          align-items: center;
          gap: 12px;
        }

        .curie-avatar-mini {
          position: relative;
          width: 38px;
          height: 38px;
          border-radius: 50%;
          background: #081a38;
          border: 1.5px solid #00c2ff;
          overflow: hidden;
          display: flex;
          align-items: center;
          justify-content: center;
        }

        .curie-avatar-mini img {
          width: 100%;
          height: 100%;
          object-fit: cover;
          object-position: top center;
        }

        .curie-live-dot {
          position: absolute;
          bottom: 1px;
          right: 1px;
          width: 8px;
          height: 8px;
          border-radius: 50%;
          border: 1.5px solid #060f20;
        }

        .curie-live-dot.online {
          background: #10b981;
          box-shadow: 0 0 6px #10b981;
        }

        .curie-live-dot.offline {
          background: #64748b;
        }

        .curie-name-row {
          display: flex;
          align-items: center;
          gap: 8px;
        }

        .curie-name-row h4 {
          margin: 0;
          font-size: 15px;
          font-weight: 700;
          color: #ffffff;
        }

        .curie-badge-sub {
          background: rgba(0, 194, 255, 0.18);
          border: 1px solid rgba(0, 194, 255, 0.4);
          color: #7dd3fc;
          font-size: 10px;
          padding: 1px 6px;
          border-radius: 6px;
          font-weight: 700;
          letter-spacing: 0.5px;
        }

        .curie-status-text {
          font-size: 11px;
          color: #94a3b8;
        }

        .curie-header-actions {
          display: flex;
          align-items: center;
          gap: 8px;
        }

        .curie-toggle-ai {
          display: inline-flex;
          align-items: center;
          gap: 6px;
          background: rgba(15, 23, 42, 0.8);
          border: 1px solid rgba(0, 194, 255, 0.4);
          border-radius: 20px;
          padding: 4px 10px;
          cursor: pointer;
          font-size: 10px;
          font-weight: 700;
          color: #94a3b8;
          transition: all 0.2s ease;
        }

        .curie-toggle-ai.active {
          border-color: #00c2ff;
          color: #38bdf8;
          background: rgba(0, 194, 255, 0.15);
        }

        .toggle-switch-ball {
          width: 8px;
          height: 8px;
          border-radius: 50%;
          background: #64748b;
          transition: all 0.2s ease;
        }

        .curie-toggle-ai.active .toggle-switch-ball {
          background: #00c2ff;
          box-shadow: 0 0 6px #00c2ff;
        }

        .curie-icon-btn {
          background: transparent;
          border: 1px solid rgba(255, 255, 255, 0.1);
          color: #cbd5e1;
          width: 28px;
          height: 28px;
          border-radius: 8px;
          display: flex;
          align-items: center;
          justify-content: center;
          cursor: pointer;
          font-size: 13px;
          transition: all 0.2s ease;
        }

        .curie-icon-btn:hover {
          background: rgba(255, 255, 255, 0.1);
          color: #ffffff;
        }

        /* Subtitles bar */
        .curie-subtitles-bar {
          background: rgba(0, 194, 255, 0.08);
          border-bottom: 1px solid rgba(0, 194, 255, 0.2);
          padding: 8px 14px;
        }

        .sub-tag {
          font-size: 9px;
          font-weight: 800;
          color: #00c2ff;
          letter-spacing: 0.6px;
          margin-bottom: 2px;
        }

        .sub-text {
          margin: 0;
          font-size: 12px;
          line-height: 1.4;
          color: #e2e8f0;
          font-style: italic;
        }

        /* Drawer Guide Banner */
        .curie-drawer-guide-banner {
          background: linear-gradient(135deg, rgba(0, 194, 255, 0.16) 0%, rgba(14, 30, 60, 0.7) 100%);
          border-bottom: 1px solid rgba(0, 194, 255, 0.35);
          padding: 10px 14px;
          animation: slideDown 0.25s ease-out;
        }

        .guide-header {
          display: flex;
          align-items: center;
          gap: 6px;
          font-size: 11px;
          color: #38bdf8;
          font-weight: 700;
          margin-bottom: 4px;
        }

        .guide-icon {
          font-size: 14px;
        }

        .guide-text {
          margin: 0 0 8px 0;
          font-size: 11.5px;
          line-height: 1.4;
          color: #e2e8f0;
        }

        .guide-chips {
          display: flex;
          flex-wrap: wrap;
          gap: 6px;
        }

        .guide-chips button {
          all: unset;
          cursor: pointer;
          font-size: 10.5px;
          font-weight: 600;
          padding: 3px 8px;
          border-radius: 12px;
          background: rgba(0, 194, 255, 0.2);
          border: 1px solid rgba(0, 194, 255, 0.4);
          color: #f0f9ff;
          transition: all 0.15s ease;
        }

        .guide-chips button:hover {
          background: #00c2ff;
          color: #031127;
        }

        /* Messages Body */
        .curie-messages-body {
          flex: 1;
          overflow-y: auto;
          padding: 14px;
          display: flex;
          flex-direction: column;
          gap: 12px;
        }

        .curie-msg-row {
          display: flex;
          align-items: flex-end;
          gap: 10px;
        }

        .curie-msg-row.user {
          justify-content: flex-end;
        }

        .curie-msg-avatar {
          width: 36px;
          height: 36px;
          border-radius: 50%;
          object-fit: cover;
          object-position: top center;
          background: #091730;
          border: 1.5px solid #00c2ff;
          box-shadow: 0 0 10px rgba(0, 194, 255, 0.3);
          flex-shrink: 0;
          margin-bottom: 2px;
        }

        .curie-msg-bubble {
          max-width: 86%;
          padding: 14px 18px;
          border-radius: 18px;
          font-size: 13.5px;
          line-height: 1.55;
          position: relative;
          box-shadow: 0 6px 20px rgba(0, 0, 0, 0.45);
        }

        .curie-msg-row.curie .curie-msg-bubble {
          background: #09152b;
          border: 1.5px solid #174070;
          color: #f1f5f9;
          border-bottom-left-radius: 4px;
        }

        .curie-msg-row.user .curie-msg-bubble {
          background: linear-gradient(135deg, #0284c7 0%, #0369a1 100%);
          color: #ffffff;
          border-bottom-right-radius: 4px;
          border: 1px solid rgba(255, 255, 255, 0.2);
        }

        .curie-msg-content {
          max-height: 280px;
          overflow-y: auto;
          overflow-x: hidden;
          padding-right: 6px;
          scrollbar-width: thin;
          scrollbar-color: #00c2ff rgba(255, 255, 255, 0.05);
          scroll-behavior: smooth;
        }

        .curie-msg-content::-webkit-scrollbar {
          width: 6px;
        }

        .curie-msg-content::-webkit-scrollbar-track {
          background: rgba(255, 255, 255, 0.04);
          border-radius: 6px;
        }

        .curie-msg-content::-webkit-scrollbar-thumb {
          background: #00c2ff;
          border-radius: 6px;
        }

        .curie-msg-content::-webkit-scrollbar-thumb:hover {
          background: #38bdf8;
        }

        /* Formatted Message Elements */
        .curie-formatted-msg {
          font-size: 13.5px;
          line-height: 1.55;
        }

        .curie-msg-header {
          font-size: 14px;
          font-weight: 700;
          color: #38bdf8;
          margin-bottom: 6px;
          display: flex;
          align-items: center;
          gap: 6px;
          border-bottom: 1px solid rgba(0, 194, 255, 0.2);
          padding-bottom: 4px;
        }

        .curie-msg-bullet {
          margin: 5px 0;
          padding-left: 4px;
          line-height: 1.55;
        }

        .curie-msg-p {
          margin: 5px 0;
          line-height: 1.55;
        }

        .curie-msg-spacer {
          height: 6px;
        }

        .curie-bold {
          color: #7dd3fc;
          font-weight: 700;
        }

        .curie-italic {
          font-style: italic;
          color: #cbd5e1;
        }

        .curie-msg-disclaimer {
          margin-top: 8px;
          padding: 8px 10px;
          background: rgba(255, 122, 20, 0.12);
          border-left: 3px solid #ff7a14;
          border-radius: 0 8px 8px 0;
          font-size: 11.5px;
          line-height: 1.45;
          color: #fed7aa;
        }

        .curie-msg-time {
          display: block;
          font-size: 10.5px;
          color: #71829d;
          margin-top: 6px;
          text-align: right;
          font-family: inherit;
        }

        .curie-action-pill {
          margin-top: 8px;
          display: inline-flex;
          align-items: center;
          gap: 6px;
          background: rgba(0, 194, 255, 0.2);
          border: 1px solid #00c2ff;
          color: #e0f2fe;
          font-weight: 700;
          font-size: 12px;
          padding: 6px 12px;
          border-radius: 10px;
          cursor: pointer;
          transition: all 0.2s ease;
        }

        .curie-action-pill:hover {
          background: #00c2ff;
          color: #031127;
        }

        /* Quick chips */
        .curie-quick-prompts {
          display: flex;
          gap: 6px;
          padding: 6px 12px;
          overflow-x: auto;
          background: rgba(4, 10, 22, 0.6);
          border-top: 1px solid rgba(255, 255, 255, 0.05);
        }

        .curie-quick-prompts::-webkit-scrollbar {
          height: 3px;
        }

        .curie-quick-prompts::-webkit-scrollbar-thumb {
          background: rgba(0, 194, 255, 0.3);
        }

        .quick-chip {
          flex-shrink: 0;
          background: rgba(15, 23, 42, 0.9);
          border: 1px solid rgba(0, 194, 255, 0.25);
          color: #bae6fd;
          font-size: 11px;
          padding: 4px 10px;
          border-radius: 20px;
          cursor: pointer;
          white-space: nowrap;
          transition: all 0.2s ease;
        }

        .quick-chip:hover {
          background: rgba(0, 194, 255, 0.2);
          border-color: #00c2ff;
          color: #ffffff;
        }

        /* Input Bar */
        .curie-input-bar {
          padding: 10px 12px;
          background: rgba(6, 15, 32, 0.98);
          border-top: 1px solid rgba(255, 255, 255, 0.08);
          display: flex;
          align-items: center;
          gap: 8px;
        }

        .curie-mic-btn {
          width: 38px;
          height: 38px;
          border-radius: 12px;
          background: rgba(15, 23, 42, 0.8);
          border: 1px solid rgba(0, 194, 255, 0.35);
          color: #38bdf8;
          display: flex;
          align-items: center;
          justify-content: center;
          cursor: pointer;
          transition: all 0.2s ease;
        }

        .curie-mic-btn svg {
          width: 18px;
          height: 18px;
        }

        .curie-mic-btn:hover:not(:disabled) {
          background: rgba(0, 194, 255, 0.2);
          border-color: #00c2ff;
          color: #ffffff;
        }

        .curie-mic-btn.listening {
          background: #ff7a14;
          border-color: #ff9a4a;
          color: #ffffff;
          animation: pulseOrange 1.2s infinite;
        }

        .curie-input-field {
          flex: 1;
          background: rgba(15, 23, 42, 0.8);
          border: 1px solid rgba(255, 255, 255, 0.12);
          border-radius: 12px;
          padding: 8px 12px;
          font-size: 13px;
          color: #ffffff;
          outline: none;
          transition: border-color 0.2s ease;
        }

        .curie-input-field:focus {
          border-color: #00c2ff;
        }

        .curie-input-field:disabled {
          opacity: 0.5;
          cursor: not-allowed;
        }

        .curie-send-btn {
          width: 38px;
          height: 38px;
          border-radius: 12px;
          background: #00c2ff;
          border: none;
          color: #031127;
          display: flex;
          align-items: center;
          justify-content: center;
          cursor: pointer;
          transition: all 0.2s ease;
        }

        .curie-send-btn svg {
          width: 18px;
          height: 18px;
        }

        .curie-send-btn:hover:not(:disabled) {
          background: #38bdf8;
          transform: scale(1.04);
        }

        .curie-send-btn:disabled {
          background: rgba(255, 255, 255, 0.1);
          color: rgba(255, 255, 255, 0.3);
          cursor: not-allowed;
        }

        /* Animations */
        @keyframes curiePulse {
          0%, 100% {
            transform: scale(1);
            opacity: 0.6;
          }
          50% {
            transform: scale(1.08);
            opacity: 0.9;
          }
        }

        @keyframes curieSpeakBob {
          0% {
            transform: translateY(0);
          }
          100% {
            transform: translateY(-4px);
          }
        }

        @keyframes floatTag {
          0%, 100% {
            transform: translateY(0);
          }
          50% {
            transform: translateY(-4px);
          }
        }

        @keyframes slideUpFade {
          from {
            opacity: 0;
            transform: translateY(16px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }

        @keyframes pulseOrange {
          0%, 100% {
            box-shadow: 0 0 0 0 rgba(255, 122, 20, 0.6);
          }
          50% {
            box-shadow: 0 0 0 10px rgba(255, 122, 20, 0);
          }
        }
      `}</style>
    </aside>
  );
}