"""
Voice & Chat Testing Interface for FireGuard Curie-X
NASA Space Apps Challenge 2026: Flame in Freefall

Provides an interactive in-browser testing cockpit featuring:
- Live Speech-to-Text (STT) dictation via browser Web Speech API.
- Live Text-to-Speech (TTS) natural speech synthesis of Curie's voice.
- Onboarding flow asking for user specialty (Docencia, Estudiantil, Carrera, Investigación).
- Full RAG query evaluation with detected conditions and physical variables.
- Executive session finalization and structured PDF download flow with chat reset.
"""

def get_voice_test_ui_html() -> str:
    return r"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>FireGuard Margaret Hamilton • Centro de Pruebas de Voz e Inteligencia RAG</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
  :root {
    --bg-space: #070b14;
    --card-bg: #0d1527;
    --card-border: #1e293b;
    --curie-blue: #0284c7;
    --curie-cyan: #38bdf8;
    --curie-glow: rgba(56, 189, 248, 0.25);
    --flame-orange: #f97316;
    --text-primary: #f8fafc;
    --text-muted: #94a3b8;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: radial-gradient(circle at 50% 0%, #0f172a 0%, var(--bg-space) 75%);
    color: var(--text-primary);
    font-family: 'Plus Jakarta Sans', sans-serif;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
  }
  header {
    background: rgba(13, 21, 39, 0.85);
    backdrop-filter: blur(12px);
    border-bottom: 1px solid var(--card-border);
    padding: 14px 28px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    position: sticky;
    top: 0;
    z-index: 50;
  }
  .brand { display: flex; align-items: center; gap: 14px; }
  .logo-orb {
    width: 38px; height: 38px; border-radius: 50%;
    background: radial-gradient(circle, #38bdf8 0%, #0369a1 70%, #0284c7 100%);
    box-shadow: 0 0 18px var(--curie-glow);
    display: flex; align-items: center; justify-content: center;
    font-size: 18px; font-weight: 800;
  }
  .brand-text h1 { font-size: 18px; font-weight: 800; letter-spacing: -0.5px; }
  .brand-text p { font-size: 12px; color: var(--curie-cyan); font-weight: 500; }
  .header-actions { display: flex; align-items: center; gap: 12px; }
  .voice-toggle-btn {
    background: #1e293b; color: var(--curie-cyan); border: 1px solid #334155;
    padding: 8px 14px; border-radius: 8px; font-size: 13px; font-weight: 600;
    cursor: pointer; display: flex; align-items: center; gap: 8px; transition: all 0.2s;
  }
  .voice-toggle-btn.active {
    background: rgba(2, 132, 199, 0.25); border-color: var(--curie-cyan);
    box-shadow: 0 0 12px rgba(56, 189, 248, 0.3);
  }
  main {
    flex: 1; display: grid; grid-template-columns: 1fr 340px; gap: 20px;
    max-width: 1400px; width: 100%; margin: 0 auto; padding: 20px;
  }
  .chat-panel {
    background: var(--card-bg); border: 1px solid var(--card-border);
    border-radius: 14px; display: flex; flex-direction: column; overflow: hidden;
    box-shadow: 0 10px 30px rgba(0,0,0,0.5);
  }
  .chat-header {
    padding: 14px 20px; border-bottom: 1px solid var(--card-border);
    display: flex; justify-content: space-between; align-items: center;
    background: rgba(15, 23, 42, 0.6);
  }
  .area-selector {
    display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 10px; padding: 0 20px;
  }
  .area-chip {
    background: #1e293b; color: #cbd5e1; border: 1px solid #334155;
    padding: 5px 12px; border-radius: 20px; font-size: 12px; font-weight: 500;
    cursor: pointer; transition: all 0.2s;
  }
  .area-chip:hover { border-color: var(--curie-cyan); color: #fff; }
  .area-chip.selected {
    background: var(--curie-blue); color: #fff; border-color: var(--curie-cyan);
    box-shadow: 0 0 10px var(--curie-glow);
  }
  .chat-messages {
    flex: 1; padding: 20px; overflow-y: auto; display: flex; flex-direction: column; gap: 16px;
    min-height: 480px; max-height: calc(100vh - 300px);
  }
  .message {
    display: flex; gap: 12px; max-width: 82%; animation: fadeIn 0.25s ease-out;
  }
  @keyframes fadeIn { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: translateY(0); } }
  .message.user { align-self: flex-end; flex-direction: row-reverse; }
  .message.bot { align-self: flex-start; }
  .avatar {
    width: 34px; height: 34px; border-radius: 50%; display: flex;
    align-items: center; justify-content: center; font-size: 14px; font-weight: 700; flex-shrink: 0;
  }
  .message.user .avatar { background: #475569; color: #fff; }
  .message.bot .avatar {
    background: radial-gradient(circle, #38bdf8 0%, #0284c7 100%);
    color: #fff; box-shadow: 0 0 12px var(--curie-glow);
  }
  .bubble {
    background: #1e293b; padding: 14px 18px; border-radius: 12px; font-size: 14px;
    line-height: 1.6; border: 1px solid #334155; position: relative;
    word-break: break-word;
  }
  .bubble h3 { font-size: 15px; font-weight: 700; color: #38bdf8; margin: 6px 0 8px 0; letter-spacing: -0.3px; }
  .bubble h4 { font-size: 13.5px; font-weight: 600; color: #f1f5f9; margin: 10px 0 4px 0; }
  .bubble p { margin-bottom: 8px; }
  .bubble p:last-child { margin-bottom: 0; }
  .bubble ul { margin: 6px 0 10px 18px; padding-left: 0; }
  .bubble li { margin-bottom: 4px; color: #cbd5e1; }
  .bubble strong { color: #f8fafc; font-weight: 700; }
  .bubble blockquote { border-left: 3px solid #0284c7; padding-left: 10px; margin: 8px 0; color: #94a3b8; font-style: italic; }
  .bubble a { color: #38bdf8; text-decoration: underline; font-weight: 600; }
  .chat-pdf-card {
    background: linear-gradient(135deg, rgba(2, 132, 199, 0.25) 0%, rgba(14, 165, 233, 0.12) 100%);
    border: 1px solid #0284c7; border-radius: 10px; padding: 12px 16px; margin-top: 12px;
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    box-shadow: 0 0 16px rgba(56, 189, 248, 0.25);
  }
  .chat-pdf-card .pdf-title { font-weight: 700; font-size: 13.5px; color: #fff; }
  .chat-pdf-card .pdf-sub { font-size: 11.5px; color: #94a3b8; }
  .chat-pdf-card .pdf-btn {
    background: #0284c7; color: #fff !important; text-decoration: none !important;
    padding: 8px 14px; border-radius: 6px; font-size: 12px; font-weight: 700;
    display: inline-flex; align-items: center; gap: 6px; transition: all 0.2s;
    white-space: nowrap; box-shadow: 0 0 10px rgba(2, 132, 199, 0.4);
  }
  .chat-pdf-card .pdf-btn:hover { background: #38bdf8; color: #000 !important; }
  .chat-chart-card {
    background: #0b1120; border: 1px solid rgba(56, 189, 248, 0.3);
    border-radius: 10px; padding: 14px; margin-top: 14px;
    box-shadow: 0 4px 16px rgba(0,0,0,0.4);
  }
  .chat-chart-card .chart-header {
    margin-bottom: 10px; padding-bottom: 6px; border-bottom: 1px solid #1e293b;
  }
  .chat-chart-card .chart-title {
    font-size: 13px; font-weight: 700; color: #38bdf8; display: flex; align-items: center; gap: 6px;
  }
  .chat-chart-card .chart-desc { font-size: 11px; color: #94a3b8; margin-top: 2px; }
  .chat-chart-card .chart-item {
    background: #1e293b; border-radius: 8px; padding: 8px 10px; margin-bottom: 8px;
    border: 1px solid rgba(255,255,255,0.05);
  }
  .chat-chart-card .chart-item-header {
    display: flex; justify-content: space-between; align-items: center; margin-bottom: 5px;
  }
  .chat-chart-card .chart-exp-name { font-weight: 700; font-size: 12.5px; color: #f8fafc; }
  .chat-chart-card .chart-badge {
    font-size: 10.5px; padding: 2px 7px; border-radius: 9999px; font-weight: 700;
  }
  .badge-extinguished { background: rgba(239, 68, 68, 0.2); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.4); }
  .badge-sustained { background: rgba(34, 197, 94, 0.2); color: #4ade80; border: 1px solid rgba(34, 197, 94, 0.4); }
  .badge-unstable { background: rgba(245, 158, 11, 0.2); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.4); }
  .chat-chart-card .chart-bar-container {
    background: #0f172a; height: 16px; border-radius: 9999px; position: relative;
    overflow: hidden; margin-bottom: 5px; border: 1px solid #334155;
  }
  .chat-chart-card .chart-bar {
    background: linear-gradient(90deg, #0284c7 0%, #38bdf8 100%);
    height: 100%; border-radius: 9999px;
  }
  .chat-chart-card .chart-bar-label {
    position: absolute; right: 8px; top: 50%; transform: translateY(-50%);
    font-size: 10.5px; font-weight: 700; color: #ffffff; text-shadow: 0 1px 2px #000;
  }
  .chat-chart-card .chart-item-meta {
    display: flex; justify-content: space-between; font-size: 11px; color: #94a3b8;
  }
  .message.user .bubble {
    background: linear-gradient(135deg, #0284c7 0%, #0369a1 100%);
    border-color: #0284c7; color: #fff;
  }
  .message.bot .bubble { background: #0f172a; border-color: #1e293b; color: #e2e8f0; }
  .bubble .replay-voice-btn {
    display: inline-flex; align-items: center; gap: 4px; background: rgba(56, 189, 248, 0.15);
    border: 1px solid rgba(56, 189, 248, 0.3); color: var(--curie-cyan);
    font-size: 11px; font-weight: 600; padding: 4px 8px; border-radius: 6px;
    cursor: pointer; margin-top: 10px; transition: all 0.2s;
  }
  .bubble .replay-voice-btn:hover { background: rgba(56, 189, 248, 0.3); }
  .chat-input-bar {
    padding: 14px 20px; border-top: 1px solid var(--card-border);
    display: flex; gap: 10px; background: rgba(15, 23, 42, 0.8);
  }
  .chat-input {
    flex: 1; background: #070b14; border: 1px solid #334155; border-radius: 10px;
    padding: 12px 16px; color: #fff; font-size: 14px; outline: none; font-family: inherit;
  }
  .chat-input:focus { border-color: var(--curie-cyan); box-shadow: 0 0 10px var(--curie-glow); }
  .mic-btn {
    background: #1e293b; border: 1px solid #334155; color: #cbd5e1;
    width: 46px; height: 46px; border-radius: 10px; display: flex;
    align-items: center; justify-content: center; font-size: 18px; cursor: pointer; transition: all 0.2s;
  }
  .mic-btn:hover { border-color: var(--curie-cyan); color: #fff; }
  .mic-btn.listening {
    background: #dc2626; border-color: #f87171; color: #fff;
    animation: pulseMic 1.2s infinite;
  }
  @keyframes pulseMic {
    0% { box-shadow: 0 0 0 0 rgba(220, 38, 38, 0.6); }
    70% { box-shadow: 0 0 0 12px rgba(220, 38, 38, 0); }
    100% { box-shadow: 0 0 0 0 rgba(220, 38, 38, 0); }
  }
  .send-btn {
    background: var(--curie-blue); color: #fff; border: none; padding: 0 20px;
    border-radius: 10px; font-weight: 600; cursor: pointer; transition: all 0.2s;
  }
  .send-btn:hover { background: var(--curie-cyan); color: #000; box-shadow: 0 0 14px var(--curie-glow); }
  .sidebar {
    display: flex; flex-direction: column; gap: 16px;
  }
  .side-card {
    background: var(--card-bg); border: 1px solid var(--card-border);
    border-radius: 14px; padding: 18px; box-shadow: 0 6px 20px rgba(0,0,0,0.3);
  }
  .side-card h3 {
    font-size: 13px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px;
    color: var(--curie-cyan); margin-bottom: 12px; display: flex; align-items: center; gap: 8px;
  }
  .kv-row {
    display: flex; justify-content: space-between; font-size: 12.5px; padding: 6px 0;
    border-bottom: 1px solid rgba(255,255,255,0.05);
  }
  .kv-row .k { color: var(--text-muted); }
  .kv-row .v { color: #f8fafc; font-weight: 600; font-family: 'JetBrains Mono', monospace; }
  .btn-action-full {
    width: 100%; padding: 10px 14px; border-radius: 8px; font-weight: 600; font-size: 13px;
    cursor: pointer; border: 1px solid transparent; display: flex; align-items: center; justify-content: center; gap: 8px;
    margin-top: 10px; transition: all 0.2s;
  }
  .btn-finalize {
    background: rgba(249, 115, 22, 0.15); border-color: rgba(249, 115, 22, 0.4); color: #fb923c;
  }
  .btn-finalize:hover { background: rgba(249, 115, 22, 0.3); }
  .btn-reset {
    background: #1e293b; border-color: #334155; color: #94a3b8;
  }
  .btn-reset:hover { background: #334155; color: #fff; }
  .modal-overlay {
    position: fixed; top: 0; left: 0; width: 100%; height: 100%;
    background: rgba(0,0,0,0.7); backdrop-filter: blur(6px);
    display: none; align-items: center; justify-content: center; z-index: 100;
  }
  .modal {
    background: var(--card-bg); border: 1px solid var(--curie-cyan);
    border-radius: 16px; padding: 26px; max-width: 440px; width: 90%;
    text-align: center; box-shadow: 0 0 30px var(--curie-glow);
  }
  .modal h3 { font-size: 18px; margin-bottom: 10px; }
  .modal p { font-size: 14px; color: var(--text-muted); margin-bottom: 20px; line-height: 1.5; }
  .modal-btns { display: flex; gap: 10px; justify-content: center; }
  .modal-btn {
    padding: 10px 18px; border-radius: 8px; font-weight: 600; font-size: 13px; cursor: pointer; border: none;
  }
  .modal-btn.primary { background: var(--curie-blue); color: #fff; }
  .modal-btn.primary:hover { background: var(--curie-cyan); color: #000; }
  .modal-btn.secondary { background: #1e293b; color: #cbd5e1; }
  .modal-btn.secondary:hover { background: #334155; }
</style>
</head>
<body>

<header>
  <div class="brand">
    <div class="logo-orb">⚡</div>
    <div class="brand-text">
      <h1>FireGuard Margaret Hamilton • Centro de Voz</h1>
      <p>NASA Space Apps Challenge 2026 &bull; Flame in Freefall</p>
    </div>
  </div>
  <div class="header-actions">
    <button id="voiceToggle" class="voice-toggle-btn active" title="Activa o desactiva la voz automática de Margaret Hamilton">
      <span>🔊</span> <span id="voiceToggleLabel">Voz de Margaret Hamilton: Activa</span>
    </button>
    <select id="voiceSelect" style="background:#1e293b; color:#fff; border:1px solid #334155; padding:7px 10px; border-radius:8px; font-size:12px; outline:none; max-width:200px;">
      <option value="">Voz automática</option>
    </select>
    <button id="testVoiceBtn" style="background:#1e293b; color:#38bdf8; border:1px solid #334155; padding:7px 12px; border-radius:8px; font-size:12px; font-weight:600; cursor:pointer;" title="Prueba el audio del sintetizador">
      ▶ Probar Audio
    </button>
  </div>
</header>

<main>
  <section class="chat-panel">
    <div class="chat-header">
      <div>
        <strong style="font-size:14px; color:#fff;">Mini-Chat de Margaret Hamilton</strong>
        <span id="sessionStatus" style="font-size:11px; margin-left:8px; color:#38bdf8; font-family:'JetBrains Mono';">Iniciando...</span>
      </div>
      <button id="startSessionBtn" style="background:#0284c7; color:#fff; border:none; padding:6px 14px; border-radius:6px; font-size:12px; font-weight:700; cursor:pointer;">
        ▶ Iniciar / Reiniciar Onboarding
      </button>
    </div>

    <div style="padding: 10px 20px 0 20px;">
      <span style="font-size:11px; color:#94a3b8; text-transform:uppercase; font-weight:700;">Área de Enfoque Personalizada:</span>
      <div class="area-selector" style="padding:6px 0 0 0;">
        <div class="area-chip" data-area="docencia">🍎 Docencia</div>
        <div class="area-chip" data-area="estudiantil">🚀 Estudiantil</div>
        <div class="area-chip" data-area="carrera">🛰️ Carrera / Aeroespacial</div>
        <div class="area-chip" data-area="investigación">🔬 Investigación</div>
        <div class="area-chip" data-area="química">🧪 Química</div>
        <div class="area-chip" data-area="computación">💻 Computación / IA</div>
      </div>
    </div>

    <div class="chat-messages" id="chatFeed">
      <!-- Los mensajes se inyectan dinámicamente -->
    </div>

    <div id="audioStatusIndicator" style="font-size:11.5px; color:#38bdf8; margin: 4px 20px 8px 20px; font-weight:600; min-height:16px; display:flex; align-items:center; gap:6px;">
      <span id="audioStatusDot" style="display:inline-block; width:8px; height:8px; border-radius:50%; background:#94a3b8;"></span>
      <span id="audioStatusText">Listo para tu consulta</span>
    </div>

    <div class="chat-input-bar">
      <button class="mic-btn" id="micBtn" title="Haz clic y habla por tu micrófono">🎙️</button>
      <input type="text" id="userInput" class="chat-input" placeholder="Pregúntale a Curie por voz o texto (ej: ¿por qué el fuego flota en el espacio?)...">
      <button class="send-btn" id="sendBtn">Enviar</button>
    </div>
  </section>

  <aside class="sidebar">
    <div class="side-card">
      <h3><span>📊</span> Estado del Asistente</h3>
      <div class="kv-row"><span class="k">Perfil Activo</span><span class="v" id="statPersona">student</span></div>
      <div class="kv-row"><span class="k">Área Registrada</span><span class="v" id="statArea">General</span></div>
      <div class="kv-row"><span class="k">Coincidencia NASA</span><span class="v" id="statMatch">100%</span></div>
      <div class="kv-row"><span class="k">Confianza Epistémica</span><span class="v" id="statConfidence">MEDIUM</span></div>
      <div class="kv-row"><span class="k">Tendencia Llama</span><span class="v" id="statOutcome">N/A</span></div>
    </div>

    <div class="side-card">
      <h3><span>🧪</span> Variables Detectadas</h3>
      <div class="kv-row"><span class="k">Combustible</span><span class="v" id="condFuel">-</span></div>
      <div class="kv-row"><span class="k">Oxígeno (% O2)</span><span class="v" id="condO2">-</span></div>
      <div class="kv-row"><span class="k">Gravedad</span><span class="v" id="condGrav">-</span></div>
      <div class="kv-row"><span class="k">Flujo de Aire</span><span class="v" id="condFlow">-</span></div>
      <div class="kv-row"><span class="k">Presión (kPa)</span><span class="v" id="condPres">-</span></div>
      <div class="kv-row"><span class="k">Pilar Seguridad</span><span class="v" id="condPillar">-</span></div>
    </div>

    <div class="side-card">
      <h3><span>⚙️</span> Controles de Sesión</h3>
      <button class="btn-action-full btn-finalize" id="finalizeBtn">
        <span>⏹️</span> Finalizar Conversación
      </button>
      <button class="btn-action-full btn-reset" id="resetBtn">
        <span>🔄</span> Restaurar Chat Limpio
      </button>
      <div id="pdfDownloadArea" style="margin-top:10px; display:none;">
        <a id="pdfDownloadLink" href="#" target="_blank" class="btn-action-full" style="background:#0284c7; color:#fff; text-decoration:none;">
          <span>📄</span> Descargar Reporte PDF
        </a>
      </div>
    </div>
  </aside>
</main>

<div class="modal-overlay" id="finalizeModal">
  <div class="modal">
    <div style="font-size:36px; margin-bottom:8px;">📄</div>
    <h3>¿Generar Reporte Ejecutivo en PDF?</h3>
    <p>Curie puede compilar todos los materiales analizados, experimentos de la NASA y recomendaciones discutidas en un documento estructurado.</p>
    <div class="modal-btns">
      <button class="modal-btn primary" id="modalYesBtn">Sí, generar PDF</button>
      <button class="modal-btn secondary" id="modalNoBtn">No, solo cerrar</button>
    </div>
  </div>
</div>

<script>
  let sessionId = null;
  let voiceEnabled = true;
  let selectedArea = null;
  let recognition = null;
  let isListening = false;
  let isSending = false;
  let isCurieSpeaking = false;
  let accumulatedSpeech = '';
  let currentLanguage = 'es';

  function setAudioStatus(text, color = '#38bdf8', pulse = false) {
    const textEl = document.getElementById('audioStatusText');
    const dotEl = document.getElementById('audioStatusDot');
    if (textEl) textEl.textContent = text;
    if (dotEl) {
      dotEl.style.background = color;
      if (pulse) {
        dotEl.style.boxShadow = `0 0 10px ${color}`;
      } else {
        dotEl.style.boxShadow = 'none';
      }
    }
  }

  // Inicialización de síntesis de voz (TTS) con fallback universal para Windows
  function populateVoiceList() {
    if (!('speechSynthesis' in window)) return;
    const voices = window.speechSynthesis.getVoices();
    const select = document.getElementById('voiceSelect');
    if (!select) return;

    select.innerHTML = '<option value="">Voz automática</option>';
    let selectedSet = false;

    voices.forEach((v, i) => {
      const opt = document.createElement('option');
      opt.value = i;
      opt.textContent = `${v.name} (${v.lang})`;

      if (!selectedSet && v.lang.startsWith('es')) {
        opt.selected = true;
        selectedSet = true;
      }
      select.appendChild(opt);
    });

    if (!selectedSet && voices.length > 0) {
      const defIdx = voices.findIndex(v => v.default);
      if (defIdx >= 0) {
        select.options[defIdx + 1].selected = true;
      }
    }
  }

  if ('speechSynthesis' in window) {
    populateVoiceList();
    window.speechSynthesis.onvoiceschanged = populateVoiceList;
  }

  function speakCurie(text) {
    if (!voiceEnabled || !('speechSynthesis' in window) || !text) return;

    // Detener micrófono para evitar eco acústico
    if (recognition && isListening) {
      try { recognition.abort(); } catch(e){}
      isListening = false;
      document.getElementById('micBtn').classList.remove('listening');
    }

    const cleanText = text
      .replace(/[*_#`\[\]]/g, ' ')
      .replace(/\s+/g, ' ')
      .trim();

    if (!cleanText) return;

    const utter = new SpeechSynthesisUtterance(cleanText);
    utter.rate = 1.02;
    utter.pitch = 1.02;

    const select = document.getElementById('voiceSelect');
    const voices = window.speechSynthesis.getVoices();
    let chosenVoice = null;

    // 1. Si el usuario seleccionó una voz en el menú desplegable
    if (select && select.value !== "" && voices[select.value]) {
      chosenVoice = voices[select.value];
    }
    // 2. Buscar voz natural o en español
    if (!chosenVoice) {
      chosenVoice = voices.find(v => v.lang.startsWith('es') && (v.name.includes('Google') || v.name.includes('Natural') || v.name.includes('Sabina') || v.name.includes('Helena') || v.name.includes('Raul')));
    }
    if (!chosenVoice) {
      chosenVoice = voices.find(v => v.lang.startsWith('es'));
    }
    // 3. Fallback crítico: si Windows no tiene voces en español, usar la voz disponible (ej. Zira/David)
    if (!chosenVoice && voices.length > 0) {
      chosenVoice = voices.find(v => v.default) || voices[0];
    }

    if (chosenVoice) {
      utter.voice = chosenVoice;
      // CRUCIAL: utter.lang debe coincidir con chosenVoice.lang para que Windows SAPI no rechace la locución
      utter.lang = chosenVoice.lang;
    } else {
      utter.lang = (navigator.language && navigator.language.startsWith('es')) ? navigator.language : 'es-ES';
    }

    utter.onstart = () => {
      isCurieSpeaking = true;
      setAudioStatus('🔊 Margaret Hamilton hablando... (micrófono en pausa para evitar eco)', '#38bdf8', true);
    };
    utter.onend = () => {
      isCurieSpeaking = false;
      setAudioStatus('Listo para tu consulta', '#94a3b8');
    };
    utter.onerror = (evt) => {
      console.warn("TTS Event / Error:", evt);
      isCurieSpeaking = false;
      if (evt && (evt.error === 'interrupted' || evt.error === 'canceled')) return;
      setAudioStatus('Listo para tu consulta', '#94a3b8');
    };

    // Guardar referencia global en window para evitar recolección de basura prematura en V8/Chrome
    window.__curieActiveUtterance = utter;

    // Cancelar cualquier audio anterior y esperar micro-delay para que Chromium no cancele el nuevo speak()
    window.speechSynthesis.cancel();
    setTimeout(() => {
      if (window.speechSynthesis.paused) {
        window.speechSynthesis.resume();
      }
      window.speechSynthesis.speak(utter);
    }, 60);
  }

  // Normalizador acústico y fonético para STT en tiempo real
  function normalizeSpeechClient(text) {
    if (!text) return "";
    let s = text;

    // 1. Reemplazar variantes fonéticas comunes de "PSI" (psy, pci, p si, p s i, pesey, pe ese i, etc.)
    s = s.replace(/\b(p\s*s\s*y|psy|p\s*c\s*i|pci|p\s+si|p\s+s\s+i|p\.s\.i\.|pesey|pe\s+ese\s+i)\b/gi, 'PSI');

    // 2. Normalizar números hablados en español comunes en los IDs de proyectos NASA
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
      { pattern: /\bveinte\b/gi, val: '20' }
    ];
    for (const item of spokenNums) {
      s = s.replace(item.pattern, item.val);
    }

    // 3. Formato estándar "PSI-159", "PSI-20", etc.
    s = s.replace(/\bPSI\s*[-]?\s*(\d+)\b/gi, 'PSI-$1');

    // 4. Nombres fonéticos de experimentos
    s = s.replace(/\b(bass\s*dos|bass\s*segundo)\b/gi, 'BASS-II');
    s = s.replace(/\b(bass\s*uno|bass\s*primero)\b/gi, 'BASS-I');
    s = s.replace(/\b(flex\s*dos|flex\s*segundo)\b/gi, 'FLEX-2');
    s = s.replace(/\b(flex\s*uno|flex\s*primero)\b/gi, 'FLEX-I');
    s = s.replace(/\b(safire|safir)\b/gi, 'SAFFIRE');
    s = s.replace(/\b(cfi\s*g|cfig)\b/gi, 'CFI-G');
    s = s.replace(/\b(e\s*field|efield)\b/gi, 'E-FIELD');

    return s;
  }

  // Inicialización de Reconocimiento de Voz (STT) con prevención de duplicados
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (SpeechRec) {
    recognition = new SpeechRec();
    recognition.lang = (navigator.language && navigator.language.startsWith('es')) ? navigator.language : 'es-419';
    recognition.continuous = false; // Detiene al pausar la voz
    recognition.interimResults = true; // Muestra transcripción en vivo

    recognition.onstart = () => {
      isListening = true;
      accumulatedSpeech = '';
      document.getElementById('micBtn').classList.add('listening');
      setAudioStatus('🎙️ Escuchando... habla a tu micrófono', '#ef4444', true);
    };

    recognition.onresult = (evt) => {
      // NO enviar mensajes parciales aquí
      let interim = '';
      let final = '';
      for (let i = evt.resultIndex; i < evt.results.length; ++i) {
        if (evt.results[i].isFinal) {
          final += evt.results[i][0].transcript;
        } else {
          interim += evt.results[i][0].transcript;
        }
      }
      if (final) {
        accumulatedSpeech += (accumulatedSpeech ? ' ' : '') + final;
      }
      const rawDisplay = (accumulatedSpeech + ' ' + interim).trim();
      const display = normalizeSpeechClient(rawDisplay);
      document.getElementById('userInput').value = display;
      setAudioStatus(`🎙️ Detectando: "${display}"`, '#38bdf8', true);
    };

    recognition.onerror = (err) => {
      console.warn("Speech recognition error:", err);
      isListening = false;
      document.getElementById('micBtn').classList.remove('listening');
      setAudioStatus('Listo para tu consulta', '#94a3b8');
    };

    recognition.onend = () => {
      isListening = false;
      document.getElementById('micBtn').classList.remove('listening');

      const rawCandidate = (accumulatedSpeech || document.getElementById('userInput').value).trim();
      const textCandidate = normalizeSpeechClient(rawCandidate);
      accumulatedSpeech = '';
      document.getElementById('userInput').value = textCandidate;

      // Auto-enviar una sola vez al terminar la frase
      if (textCandidate && textCandidate.length >= 3 && !isSending && !isCurieSpeaking) {
        setAudioStatus(`🚀 Enviando: "${textCandidate}"`, '#f59e0b');
        sendMessage(textCandidate);
      } else {
        setAudioStatus('Listo para tu consulta', '#94a3b8');
      }
    };
  } else {
    document.getElementById('micBtn').title = "Reconocimiento de voz no soportado en este navegador. Usa Chrome o Edge.";
  }

  document.getElementById('micBtn').addEventListener('click', () => {
    if (!recognition) {
      alert("Tu navegador no soporta reconocimiento de voz nativo (Web Speech API). Te recomendamos usar Google Chrome o Microsoft Edge.");
      return;
    }
    if (isCurieSpeaking) {
      window.speechSynthesis.cancel();
      isCurieSpeaking = false;
    }
    if (isListening) {
      recognition.stop();
    } else {
      accumulatedSpeech = '';
      document.getElementById('userInput').value = '';
      try {
        recognition.start();
      } catch(e) {
        console.warn("Re-iniciando recognition:", e);
      }
    }
  });

  document.getElementById('voiceToggle').addEventListener('click', () => {
    voiceEnabled = !voiceEnabled;
    const btn = document.getElementById('voiceToggle');
    const lbl = document.getElementById('voiceToggleLabel');
    if (voiceEnabled) {
      btn.classList.add('active');
      lbl.textContent = "Voz de Margaret Hamilton: Activa";
    } else {
      btn.classList.remove('active');
      lbl.textContent = "Voz de Margaret Hamilton: Silenciada";
      window.speechSynthesis.cancel();
    }
  });

  // Selector de áreas: al hacer clic, fija el área y opcionalmente notifica a Curie
  document.querySelectorAll('.area-chip').forEach(chip => {
    chip.addEventListener('click', () => {
      document.querySelectorAll('.area-chip').forEach(c => c.classList.remove('selected'));
      chip.classList.add('selected');
      selectedArea = chip.getAttribute('data-area');
      document.getElementById('statArea').textContent = chip.textContent;

      // Si está respondiendo al onboarding, enviar el área seleccionada
      const currentInput = document.getElementById('userInput').value.trim();
      if (!currentInput && !isSending) {
        sendMessage(chip.textContent.trim());
      }
    });
  });

  function formatMarkdown(raw) {
    if (!raw) return '';
    let html = raw
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;');

    // Encabezados
    html = html.replace(/^#### (.*?)$/gm, '<h4>$1</h4>');
    html = html.replace(/^### (.*?)$/gm, '<h3>$1</h3>');
    html = html.replace(/^## (.*?)$/gm, '<h2>$1</h2>');

    // Citas / Blockquotes
    html = html.replace(/^> (.*?)$/gm, '<blockquote>$1</blockquote>');

    // Negritas
    html = html.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');

    // Enlaces Markdown: [texto](url)
    html = html.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>');

    // Listas con viñetas: líneas que empiezan con * o -
    const lines = html.split('\n');
    let inList = false;
    let outLines = [];

    for (let line of lines) {
      const trimmed = line.trim();
      if (/^[*-]\s+(.*)$/.test(trimmed)) {
        const itemContent = trimmed.replace(/^[*-]\s+/, '');
        if (!inList) {
          outLines.push('<ul>');
          inList = true;
        }
        outLines.push(`<li>${itemContent}</li>`);
      } else {
        if (inList) {
          outLines.push('</ul>');
          inList = false;
        }
        outLines.push(line);
      }
    }
    if (inList) {
      outLines.push('</ul>');
    }

    html = outLines.join('\n');

    // Convertir saltos de línea a <br>
    html = html.replace(/\n\n+/g, '<br><br>');
    html = html.replace(/(<\/(?:h2|h3|h4|ul|blockquote)>)\s*<br>/gi, '$1');
    html = html.replace(/<br>\s*(<(?:h2|h3|h4|ul|blockquote)>)/gi, '$1');
    html = html.replace(/\n/g, '<br>');
    return html;
  }

  function appendMessage(sender, text, voiceText = null, uiAction = null) {
    const feed = document.getElementById('chatFeed');
    const msgDiv = document.createElement('div');
    msgDiv.className = `message ${sender}`;

    const avatar = document.createElement('div');
    avatar.className = 'avatar';
    avatar.textContent = sender === 'bot' ? 'C' : 'Tú';

    const bubble = document.createElement('div');
    bubble.className = 'bubble';
    bubble.innerHTML = sender === 'bot' ? formatMarkdown(text) : text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/\n/g, '<br>');

    // Si hay una acción de descarga o enlace de reporte PDF, incrustar la tarjeta de descarga directamente en la burbuja
    let pdfUrl = null;
    if (uiAction && uiAction.action_type === 'DOWNLOAD_REPORT') {
      pdfUrl = uiAction.description || `/api/v1/assistant/session/${sessionId}/report-pdf`;
    } else if (text && text.includes('/report-pdf')) {
      const match = text.match(/\/api\/v1\/assistant\/session\/[^\/ \n\)]+\/report-pdf/);
      if (match) pdfUrl = match[0];
    }

    if (pdfUrl) {
      const pdfCard = document.createElement('div');
      pdfCard.className = 'chat-pdf-card';
      pdfCard.innerHTML = `
        <div class="chat-pdf-title">📄 Reporte Científico Oficial Curie-X (PDF)</div>
        <div class="chat-pdf-desc">Compilación técnica con materiales, experimentos de NASA PSI analizados, parámetros y recomendaciones de investigación.</div>
        <a href="${pdfUrl}" target="_blank" download="Reporte_Curie_NASA.pdf" class="chat-pdf-btn">
          ⬇️ Descargar Reporte en PDF
        </a>
      `;
      bubble.appendChild(pdfCard);
    }

    // Si hay una acción de gráfica de comparación, renderizar la tarjeta de gráfica comparativa directamente en la burbuja
    if (uiAction && uiAction.action_type === 'SHOW_CHART' && uiAction.data_points && uiAction.data_points.length > 0) {
      const chartCard = document.createElement('div');
      chartCard.className = 'chat-chart-card';

      let chartHtml = `
        <div class="chart-header">
          <div class="chart-title">📊 ${uiAction.title || 'Comparativa de Ensayos de la NASA'}</div>
          <div class="chart-desc">${uiAction.description || 'Muestra las variables probadas y el desenlace de llama.'}</div>
        </div>
        <div class="chart-body">
      `;

      const maxVal = Math.max(...uiAction.data_points.map(p => p.value || 0), 40.0);

      uiAction.data_points.slice(0, 4).forEach(dp => {
        const o2Pct = dp.value || 0;
        const barWidth = Math.min(Math.round((o2Pct / maxVal) * 100), 100);
        const presVal = dp.secondary_value ? `${dp.secondary_value} kPa` : 'Presión N/A';
        const outcome = (dp.category || 'desconocido').toLowerCase();

        let badgeClass = 'badge-unstable';
        let badgeLabel = 'Inestable';
        if (outcome.includes('extinguish') || outcome.includes('apag')) {
          badgeClass = 'badge-extinguished';
          badgeLabel = 'Autoextinguida';
        } else if (outcome.includes('sustain') || outcome.includes('sosten')) {
          badgeClass = 'badge-sustained';
          badgeLabel = 'Sostenida';
        }

        chartHtml += `
          <div class="chart-item">
            <div class="chart-item-header">
              <span class="chart-exp-name">🚀 ${dp.label}</span>
              <span class="chart-badge ${badgeClass}">${badgeLabel}</span>
            </div>
            <div class="chart-bar-container">
              <div class="chart-bar" style="width: ${barWidth}%;"></div>
              <span class="chart-bar-label">${o2Pct}% O2</span>
            </div>
            <div class="chart-item-meta">
              <span>🔵 Presión: <strong>${presVal}</strong></span>
              <span>${dp.notes ? dp.notes : ''}</span>
            </div>
          </div>
        `;
      });

      chartHtml += `</div>`;
      chartCard.innerHTML = chartHtml;
      bubble.appendChild(chartCard);
    }

    if (sender === 'bot' && voiceText) {
      const replayBtn = document.createElement('button');
      replayBtn.className = 'replay-voice-btn';
      replayBtn.innerHTML = '<span>🔊</span> Escuchar locución';
      replayBtn.onclick = () => {
        if ('speechSynthesis' in window && window.speechSynthesis.paused) {
          window.speechSynthesis.resume();
        }
        speakCurie(voiceText);
      };
      bubble.appendChild(document.createElement('br'));
      bubble.appendChild(replayBtn);
    }

    msgDiv.appendChild(avatar);
    msgDiv.appendChild(bubble);
    feed.appendChild(msgDiv);
    feed.scrollTop = feed.scrollHeight;
  }

  async function startSession() {
    try {
      const res = await fetch('/api/v1/assistant/session/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ language: 'es', user_area: selectedArea })
      });
      const data = await res.json();
      sessionId = data.session_id;
      document.getElementById('sessionStatus').textContent = `ID: ${sessionId.substring(0,8)}...`;
      document.getElementById('chatFeed').innerHTML = '';

      const fullGreeting = `${data.greeting_text} ${data.prompt_question}`;
      appendMessage('bot', fullGreeting, data.voice_text);
      speakCurie(data.voice_text);

      if (data.applied_persona) {
        document.getElementById('statPersona').textContent = data.applied_persona;
      }
      setAudioStatus('Listo para tu consulta', '#94a3b8');
    } catch (err) {
      console.error("Error iniciando sesión:", err);
    }
  }

  async function sendMessage(textToSend = null) {
    if (isSending) return; // Mutex anti-duplicados estricto
    const input = document.getElementById('userInput');
    const question = (textToSend || input.value).trim();
    if (!question) return;

    isSending = true;
    input.value = '';
    accumulatedSpeech = '';

    if (recognition && isListening) {
      try { recognition.abort(); } catch(e){}
      isListening = false;
      document.getElementById('micBtn').classList.remove('listening');
    }

    appendMessage('user', question);
    setAudioStatus(' Curie analizando datos de NASA...', '#38bdf8', true);

    try {
      const res = await fetch('/api/v1/assistant/ask', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          question: question,
          session_id: sessionId,
          user_area: selectedArea,
          language: 'es'
        })
      });
      const data = await res.json();

      appendMessage('bot', data.plain_language_answer, data.voice_text, data.ui_action);
      speakCurie(data.voice_text);

      // Actualizar métricas del panel lateral
      if (data.applied_persona) document.getElementById('statPersona').textContent = data.applied_persona;
      if (data.user_area) document.getElementById('statArea').textContent = data.user_area;
      if (data.overall_match_percentage) document.getElementById('statMatch').textContent = `${data.overall_match_percentage}%`;
      if (data.confidence) document.getElementById('statConfidence').textContent = data.confidence;
      if (data.outcome_tendency) document.getElementById('statOutcome').textContent = data.outcome_tendency;

      const cond = data.detected_conditions || {};
      document.getElementById('condFuel').textContent = cond.fuel || '-';
      document.getElementById('condO2').textContent = cond.oxygen_percentage ? `${cond.oxygen_percentage}%` : (cond.oxygen_level || '-');
      document.getElementById('condGrav').textContent = cond.gravity_level || '-';
      document.getElementById('condFlow').textContent = cond.flow_velocity || '-';
      document.getElementById('condPres').textContent = cond.pressure_kpa ? `${cond.pressure_kpa} kPa` : '-';
      document.getElementById('condPillar').textContent = cond.safety_pillar || '-';

      // Acciones automáticas de interfaz
      if (data.ui_action) {
        if (data.ui_action.action_type === 'DOWNLOAD_REPORT') {
          showDownloadLink();
          const targetUrl = data.ui_action.description || `/api/v1/assistant/session/${sessionId}/report-pdf`;
          try {
            window.open(targetUrl, '_blank');
          } catch(e) {
            console.log("Auto-open blocked, user can click chat card:", e);
          }
        } else if (data.ui_action.action_type === 'RESET_CHAT') {
          setTimeout(startSession, 2000);
        }
      }
    } catch (err) {
      appendMessage('bot', 'Hubo un error de comunicación con el motor de Curie. Por favor intenta de nuevo.');
    } finally {
      isSending = false;
      if (!isCurieSpeaking) {
        setAudioStatus('Listo para tu consulta', '#94a3b8');
      }
    }
  }

  function showDownloadLink() {
    const area = document.getElementById('pdfDownloadArea');
    const link = document.getElementById('pdfDownloadLink');
    if (area && link && sessionId) {
      link.href = `/api/v1/assistant/session/${sessionId}/report-pdf`;
      area.style.display = 'block';
    }
  }

  // Manejo de finalización
  document.getElementById('finalizeBtn').addEventListener('click', async () => {
    if (!sessionId) return;
    try {
      const res = await fetch(`/api/v1/assistant/session/${sessionId}/finalize`, { method: 'POST' });
      const data = await res.json();
      appendMessage('bot', data.prompt_text, data.voice_text);
      speakCurie(data.voice_text);
      document.getElementById('finalizeModal').style.display = 'flex';
    } catch (err) {
      console.error(err);
    }
  });

  document.getElementById('modalYesBtn').addEventListener('click', async () => {
    document.getElementById('finalizeModal').style.display = 'none';
    const res = await fetch(`/api/v1/assistant/session/${sessionId}/finalize-decision`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ wants_report: true })
    });
    const data = await res.json();
    const pdfUrl = data.pdf_download_url || `/api/v1/assistant/session/${sessionId}/report-pdf`;
    appendMessage('bot', data.message, data.voice_text, { action_type: 'DOWNLOAD_REPORT', description: pdfUrl });
    speakCurie(data.voice_text);
    showDownloadLink();
    try {
      window.open(pdfUrl, '_blank');
    } catch(e) {
      console.log("Auto-open blocked:", e);
    }
  });

  document.getElementById('modalNoBtn').addEventListener('click', async () => {
    document.getElementById('finalizeModal').style.display = 'none';
    const res = await fetch(`/api/v1/assistant/session/${sessionId}/finalize-decision`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ wants_report: false })
    });
    const data = await res.json();
    appendMessage('bot', data.message, data.voice_text);
    speakCurie(data.voice_text);
    setTimeout(startSession, 2500);
  });

  document.getElementById('resetBtn').addEventListener('click', async () => {
    if (!sessionId) return;
    await fetch(`/api/v1/assistant/session/${sessionId}/reset`, { method: 'POST' });
    startSession();
  });

  document.getElementById('testVoiceBtn').addEventListener('click', () => {
    if ('speechSynthesis' in window && window.speechSynthesis.paused) {
      window.speechSynthesis.resume();
    }
    speakCurie("Hola, soy Margaret Hamilton. Mi sistema de locución por voz está activo y funcionando.");
  });

  // Desbloqueo universal de audio del navegador con el primer clic del usuario
  document.addEventListener('click', () => {
    if ('speechSynthesis' in window && window.speechSynthesis.paused) {
      window.speechSynthesis.resume();
    }
  }, { once: true });

  document.getElementById('startSessionBtn').addEventListener('click', () => {
    if ('speechSynthesis' in window && window.speechSynthesis.paused) {
      window.speechSynthesis.resume();
    }
    startSession();
  });
  document.getElementById('sendBtn').addEventListener('click', () => sendMessage());
  document.getElementById('userInput').addEventListener('keydown', (e) => {
    if (e.key === 'Enter') sendMessage();
  });

  // Iniciar automáticamente al cargar la página
  window.addEventListener('DOMContentLoaded', () => {
    startSession();
  });
</script>
</body>
</html>
"""
