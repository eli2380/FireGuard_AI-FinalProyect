// Genera js/experiments.data.js a partir de data/experiments.json (para abrir sin servidor, file://).
import { readFileSync, writeFileSync } from 'node:fs';
writeFileSync('js/experiments.data.js', 'window.FG_DATA=' + JSON.stringify(JSON.parse(readFileSync('data/experiments.json', 'utf8'))) + ';\n');
console.log('js/experiments.data.js actualizado');
