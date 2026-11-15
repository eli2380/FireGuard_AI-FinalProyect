// Copia el sitio estático a /dist (no requiere bundler: es HTML + CSS + JS + imágenes).
import { cpSync, rmSync, mkdirSync } from 'node:fs';
rmSync('dist', { recursive: true, force: true });
mkdirSync('dist', { recursive: true });
for (const p of ['index.html', 'css', 'js', 'assets', 'data']) cpSync(p, `dist/${p}`, { recursive: true });
console.log('Listo: carpeta dist/ generada.');
