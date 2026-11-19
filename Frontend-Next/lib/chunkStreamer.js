/**
 * FIREGUARD AI - Chunk Streamer Utility
 * Permite renderizar respuestas de la IA en "chunks" de información progresivos
 * y mostrar etapas de procesamiento en vivo, evitando mostrar el texto de golpe.
 */

export const PROCESSING_STAGES = {
  es: [
    '🛰️ Consultando catálogo de microgravedad NASA PSI...',
    '🔬 Analizando variables de combustión y límites térmicos...',
    '📊 Correlacionando experimentos de referencia (BRE, BASS, FLEX, SoFIE)...',
    '⚡ Sintetizando evidencia científica y preparando respuesta...',
  ],
  en: [
    '🛰️ Querying NASA PSI microgravity catalog...',
    '🔬 Analyzing combustion variables and thermal limits...',
    '📊 Correlating reference trials (BRE, BASS, FLEX, SoFIE)...',
    '⚡ Synthesizing scientific evidence and preparing response...',
  ],
};

/**
 * Divide un texto markdown en fragmentos (chunks) naturales de información:
 * - Respeta filas completas de tablas Markdown para evitar parpadeos visuales
 * - Respeta encabezados y citas
 * - Para texto continuo y listas, divide en frases de 2 a 4 palabras
 *   haciendo pausas naturales en signos de puntuación (. , : ; ! ?)
 */
export function splitTextIntoChunks(text) {
  if (!text) return [];

  const lines = text.split('\n');
  const chunks = [];

  for (let l = 0; l < lines.length; l++) {
    const line = lines[l];
    const isLastLine = l === lines.length - 1;
    const lineSuffix = isLastLine ? '' : '\n';

    const trimmed = line.trim();

    // Mantener filas de tabla completas como un solo chunk para que no se deformen
    if (trimmed.startsWith('|') && trimmed.endsWith('|')) {
      chunks.push(line + lineSuffix);
      continue;
    }

    // Encabezados o citas
    if (trimmed.startsWith('#') || trimmed.startsWith('>')) {
      chunks.push(line + lineSuffix);
      continue;
    }

    // Líneas vacías
    if (!trimmed) {
      chunks.push(lineSuffix);
      continue;
    }

    // Texto continuo o items de lista: fragmentar por palabras/frases
    const words = line.match(/\S+\s*/g) || [line];
    let buffer = '';
    let wordCount = 0;

    for (let w = 0; w < words.length; w++) {
      buffer += words[w];
      wordCount++;

      const isLastWord = w === words.length - 1;
      const wordTrim = words[w].trim();
      const hasPausePunctuation = /[.,:;!?]$/.test(wordTrim);

      // Emitir chunk cada 2-4 palabras, o al encontrar puntuación fuerte, o al final de la línea
      if (wordCount >= 3 || hasPausePunctuation || isLastWord) {
        if (isLastWord) {
          chunks.push(buffer + lineSuffix);
        } else {
          chunks.push(buffer);
        }
        buffer = '';
        wordCount = 0;
      }
    }

    if (buffer) {
      chunks.push(buffer + lineSuffix);
    }
  }

  return chunks;
}

/**
 * Transmite los chunks de manera progresiva con temporización fluida.
 * Retorna un controlador para cancelar o mostrar todo de inmediato (fastForward).
 */
export function streamChunks(chunks, { onChunk, onComplete, chunkDelay = 28 }) {
  if (!chunks || chunks.length === 0) {
    if (onComplete) onComplete('');
    return { abort: () => {}, fastForward: () => {} };
  }

  let index = 0;
  let accumulated = '';
  let timerId = null;
  let isDone = false;

  const fullText = chunks.join('');

  const step = () => {
    if (isDone) return;

    if (index >= chunks.length) {
      isDone = true;
      if (onComplete) onComplete(fullText);
      return;
    }

    const currentChunk = chunks[index];
    accumulated += currentChunk;
    index++;

    if (onChunk) {
      onChunk(accumulated, currentChunk, index / chunks.length);
    }

    if (index >= chunks.length) {
      isDone = true;
      if (onComplete) onComplete(fullText);
      return;
    }

    // Pausa dinámica: un poco más prolongada en pausas de puntuación para ritmo humano/IA
    const trimmed = currentChunk.trim();
    let delay = chunkDelay;
    if (/[.!?]$/.test(trimmed)) {
      delay = chunkDelay + 70;
    } else if (/[,;:]$/.test(trimmed) || currentChunk.endsWith('\n')) {
      delay = chunkDelay + 40;
    }

    timerId = setTimeout(step, delay);
  };

  // Iniciar primer paso
  timerId = setTimeout(step, 10);

  return {
    abort: () => {
      isDone = true;
      if (timerId) clearTimeout(timerId);
    },
    fastForward: () => {
      isDone = true;
      if (timerId) clearTimeout(timerId);
      if (onChunk) onChunk(fullText, '', 1);
      if (onComplete) onComplete(fullText);
    },
  };
}
