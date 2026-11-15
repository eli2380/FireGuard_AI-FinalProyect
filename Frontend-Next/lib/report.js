// Informe imprimible (Guardar como PDF) construido solo con el último análisis real de la sesión.
const esc = (s) => String(s ?? '—').replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[c]);
const NAME = { sust: 'Sostenida', inest: 'Inestable', out: 'Extinguida' };

export function reportHTML(s) {
  const v = s.vars || {}, pr = s.pred || {};
  const tag = (c, t) => `<span style="background:${c};color:#fff;border-radius:6px;padding:2px 8px;font-size:11px;font-weight:700">${t}</span>`;
  const pred = pr.status === 'ok'
    ? ['sust', 'inest', 'out'].map((k) => `${NAME[k]} ${Math.round(pr.p[k] * 100)} %`).join(' · ') + ` — confianza ${pr.conf} % (${esc(pr.label)}). ${esc(pr.note)}`
    : 'Sin predicción: ' + esc(pr.reason);
  return `<!doctype html><meta charset="utf-8"><title>FIREGUARD AI · Informe</title><body style="font:14px/1.55 system-ui;max-width:780px;margin:0 auto;padding:36px;color:#1b1c3a">
<div style="background:linear-gradient(135deg,#1b1c3a,#3a2a6a);color:#fff;border-radius:16px;padding:24px"><small style="letter-spacing:2px;color:#ffb27a">FIREGUARD AI · NASA SPACE APPS 2026</small><h1 style="margin:6px 0 0">Informe de evidencia</h1><small>${new Date().toLocaleString()}</small></div>
<h3>Escenario</h3><p>${esc(s.scenario)}</p>
<p>Combustible: <b>${esc(v.fuel)}</b> · O₂: <b>${esc(v.o)} %</b> · Presión: <b>${esc(v.p)} atm</b> · Gravedad: <b>${esc(v.g)} g</b> · Flujo: <b>${esc(v.flow)} cm/s</b></p>
<h3>${tag('#ff7a2e', 'OBSERVADO')} Experimentos usados</h3><ul>${(s.near || []).map((e) => `<li><b>${esc(e.name)}</b> · O₂ ${esc(e.o2)} · P ${esc(e.p)} atm · <a href="${esc(e.src)}">fuente</a></li>`).join('') || '<li>Ninguno: datos experimentales insuficientes.</li>'}</ul>
<h3>${tag('#665fad', 'INFERIDO')} Respuesta</h3><p>${esc(s.resultText)}</p>
<h3>${tag('#b07aff', 'PREDICHO')} Tendencia</h3><p>${pred}</p>
<h3>${tag('#6b6d85', 'DESCONOCIDO')} Límites</h3><p>${esc(s.reason)}. Similitud por reglas sin validar; no es una recomendación operativa.</p></body>`;
}

export function openReport() {
  let s = null;
  try { s = JSON.parse(sessionStorage.getItem('fg_last_analysis')); } catch (e) { /* sin sesión */ }
  if (!s) return false;
  const w = window.open('', '_blank');
  if (!w) return false;
  w.document.write(reportHTML(s)); w.document.close();
  setTimeout(() => w.print(), 400);
  return true;
}