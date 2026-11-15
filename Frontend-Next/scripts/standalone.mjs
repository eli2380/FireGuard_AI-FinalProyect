// Genera fireguard-standalone.html: un solo archivo con CSS, JS, datos, fuentes e imágenes incrustados.
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
const mime = { jpg: 'image/jpeg', png: 'image/png', woff2: 'font/woff2' };
let h = readFileSync('index.html', 'utf8');
h = h.replace(/<link rel="stylesheet" href="([^"]+)">/, (_, f) => `<style>${readFileSync(f, 'utf8')}</style>`);
h = h.replace(/<script src="([^"]+)"><\/script>/g, (_, f) => `<script>${readFileSync(f, 'utf8').replace(/<\/script/g, '<\\/script')}</script>`);
const cache = {};
h = h.replace(/(?:\.\.\/)?assets\/[\w./-]+\.(jpg|png|woff2)/g, (m, ext) => {
  const f = m.replace(/^\.\.\//, '');
  if (!existsSync(f)) return m;
  return cache[f] ??= `data:${mime[ext]};base64,${readFileSync(f).toString('base64')}`;
});
writeFileSync('fireguard-standalone.html', h);
console.log('fireguard-standalone.html:', (h.length / 1e6).toFixed(1), 'MB');
