// Construit ../../plugins/operations : npm install, puis npm run build, dans plugins-src.
// Un plugin FigUI est une page isolée, sans modules ES : tout le code tient dans un seul script classique.

import { build } from 'esbuild';
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ici = path.dirname(fileURLToPath(import.meta.url));
const sortie = path.join(ici, '../../plugins/operations');
await fs.mkdir(sortie, { recursive: true });
await build({
  entryPoints: [path.join(ici, 'operations.js')],
  outfile: path.join(sortie, 'operations.js'),
  bundle: true, format: 'iife', target: 'es2022', charset: 'utf8',
  banner: { js: '// Fichier construit : modifier plugins-src/operations/, puis « npm run build ».' },
});
for (const f of ['index.html', 'plugin.json', 'icon.png']) await fs.copyFile(path.join(ici, f), path.join(sortie, f));
for (const f of await fs.readdir(sortie)) console.log(`${String(Math.ceil((await fs.stat(path.join(sortie, f))).size / 1024)).padStart(5)} Ko  ${f}`);
