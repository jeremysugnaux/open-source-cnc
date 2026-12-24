// Construit dist/ (à copier dans /plugins/machine3d de la carte SD) : npm install, puis npm run build:machine3d, dans plugins-src.
// Mis de côté le 24 décembre 2026 : essayé sur le simulateur, pas installé.
//
// Un plugin FigUI est une page isolée : pas de modules ES, pas de fetch() vers la carte SD. Tout doit
// donc arriver par des balises <script> classiques : le code (Three.js compris) dans machine3d.js, et
// le modèle 3D, compressé puis écrit en base64, dans modele.js.

import { build } from 'esbuild';
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { gzipSync } from 'node:zlib';

const ici = path.dirname(fileURLToPath(import.meta.url));
const interfaceMaison = path.join(ici, '../../../interface/public');
const sortie = path.join(ici, 'dist');
const commun = { bundle: true, format: 'iife', minify: true, target: 'es2022', write: false, nodePaths: [path.join(ici, '../node_modules')] };

const worker = await build({ ...commun, entryPoints: [path.join(interfaceMaison, 'verif-worker.js')] });
const page = await build({
  ...commun,
  entryPoints: [path.join(ici, 'machine3d.js')],
  legalComments: 'eof',
  plugins: [{
    name: 'verif-worker', // import code from 'texte:verif-worker' = le calcul des chocs, en texte
    setup(b) {
      b.onResolve({ filter: /^texte:verif-worker$/ }, (a) => ({ path: a.path, namespace: 'texte' }));
      b.onLoad({ filter: /.*/, namespace: 'texte' }, () => ({ contents: worker.outputFiles[0].text, loader: 'text' }));
    },
  }],
});
const glb = gzipSync(await fs.readFile(path.join(interfaceMaison, 'modele/machine_legere.glb')), { level: 9 });
const json = JSON.stringify(JSON.parse(await fs.readFile(path.join(interfaceMaison, 'modele/machine_legere.json'), 'utf8')));

await fs.mkdir(sortie, { recursive: true });
await fs.writeFile(path.join(sortie, 'machine3d.js'), page.outputFiles[0].contents);
await fs.writeFile(path.join(sortie, 'modele.js'), `globalThis.MODELE={json:${json},glb:"${glb.toString('base64')}"};\n`);
for (const f of ['index.html', 'plugin.json', 'icon.png']) await fs.copyFile(path.join(ici, f), path.join(sortie, f));
await fs.copyFile(path.join(ici, '../node_modules/three/LICENSE'), path.join(sortie, 'LICENCE-THREE.txt'));

let total = 0;
for (const f of await fs.readdir(sortie)) {
  const { size } = await fs.stat(path.join(sortie, f));
  total += size;
  console.log(`${String(Math.ceil(size / 1024)).padStart(6)} Ko  ${f}`);
}
console.log(`${String(Math.ceil(total / 1024)).padStart(6)} Ko  au total`);
