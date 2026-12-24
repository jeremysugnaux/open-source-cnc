// Construit la page d'essai : un seul fichier HTML avec FigUI, le simulateur et nos plugins.
//   1. FigUI construit en français (demarrer.bat le fait, ou VITE_FIGUI_LOCALE=fr npm run build)
//   2. npm install dans ../plugins-src (pour esbuild)
//   3. node essai-en-ligne/construire.js [dossier de FigUI]     → essai-en-ligne/dist/index.html

import { execFileSync } from 'node:child_process';
import fs from 'node:fs/promises';
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ici = path.dirname(fileURLToPath(import.meta.url));
const racine = path.join(ici, '../..');
const figui = path.resolve(process.argv[2] ?? path.join(ici, '../figui'));
const { build } = createRequire(path.join(ici, '../plugins-src/package.json'))('esbuild');
const lire = (...p) => fs.readFile(path.join(...p), 'utf8');
const git = (dossier, ...args) => execFileSync('git', ['-C', dossier, ...args], { encoding: 'utf8' }).trim();
// Du code dans une balise <script> : « </script » et « <!-- » la fermeraient ou la casseraient
const enScript = (js) => js.replace(/<\/(?=script)/gi, '<\\/').replace(/<!--/g, '<\\!--');

// Un plugin s'affiche dans un cadre isolé, qui ne passe pas par notre faux serveur : ses scripts doivent être dans sa page
async function plugin(nom) {
  const dossier = path.join(ici, '../plugins', nom);
  let html = await lire(dossier, 'index.html');
  for (const [balise, src] of [...html.matchAll(/<script src="([^"]+)"><\/script>/g)]) {
    const js = enScript(await lire(dossier, src));
    html = html.replace(balise, () => `<script>${js}</script>`);
  }
  return { [`/sd/plugins/${nom}/index.html`]: html, [`/sd/plugins/${nom}/plugin.json`]: await lire(dossier, 'plugin.json'),
    [`/sd/plugins/${nom}/icon.png`]: await fs.readFile(path.join(dossier, 'icon.png')) };
}

const fichiers = { ...(await plugin('armoire')), ...(await plugin('operations')) };
for (const nom of ['test_bouton_depart.nc', 'test_gsender_usinage.nc', 'vcarve_rose_des_vents.nc']) {
  fichiers[`/sd/${nom}`] = await fs.readFile(path.join(racine, 'gcode_tests', nom));
}
const depart = Object.fromEntries(Object.entries(fichiers).map(([c, v]) => [c, Buffer.from(v).toString('base64')]));

const { outputFiles: [serveur] } = await build({
  entryPoints: [path.join(ici, 'page.js')], write: false, bundle: true, format: 'iife', target: 'es2022', charset: 'utf8',
  define: { 'process.env.SIM_ACCELERATION': '""' }, external: ['serialport'],
  plugins: [{ name: 'essai', setup(b) {
    b.onResolve({ filter: /^node:events$/ }, () => ({ path: path.join(ici, 'evenements.js') }));
    b.onResolve({ filter: /^fichiers-de-depart$/ }, (a) => ({ path: a.path, namespace: 'depart' }));
    b.onLoad({ filter: /.*/, namespace: 'depart' }, () => ({ contents: JSON.stringify(depart), loader: 'json' }));
  } }],
});

const page = await lire(figui, 'dist/index.html');
const actif = (motif) => { const m = motif.exec(page); if (!m) throw new Error(`FigUI a changé de forme : ${motif}`); return lire(figui, 'dist', m[1]); };
const js = await actif(/<script type="module"[^>]*src="\/([^"]+)"/);
const css = await actif(/<link rel="stylesheet"[^>]*href="\/([^"]+)"/);
const icone = (await fs.readFile(path.join(figui, 'dist/favicon.png'))).toString('base64');
const commit = git(figui, 'rev-parse', 'HEAD');
const bandeau = (await lire(ici, 'bandeau.html')).replaceAll('@@COMMIT@@', commit).replaceAll('@@COURT@@', commit.slice(0, 7))
  .replaceAll('@@BRANCHE@@', git(racine, 'rev-parse', '--abbrev-ref', 'HEAD'));

const html = `<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<title>Essai de l'interface CNC</title>
<meta name="claude:search" content="Page d'essai d'une interface de commande de CNC (FigUI pour FluidNC) en français, avec un simulateur de machine intégré. On y fait la prise d'origine, des déplacements, on ouvre un programme G-code en vue 2D ou 3D et on le lance. Contient les plugins Armoire et Opérations (surfaçage, poches, texte). Aussi : panneau de contrôle CNC, simulateur Grbl, WebUI.">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="icon" type="image/png" href="data:image/png;base64,${icone}">
<!-- FigUI, Copyright figamore et contributeurs, GNU GPL 3.0 : https://github.com/figamore/FigUI/tree/${commit} -->
<style>${css}</style>
</head>
<body>
<div id="root"></div>
${bandeau}
<script>${enScript(serveur.text)}</script>
<script type="module">${enScript(js)}</script>
</body>
</html>
`;
await fs.mkdir(path.join(ici, 'dist'), { recursive: true });
await fs.writeFile(path.join(ici, 'dist/index.html'), html);
await fs.copyFile(path.join(figui, 'LICENSE'), path.join(ici, 'dist/LICENSE-FigUI.txt'));
console.log(`essai-en-ligne/dist/index.html : ${Math.ceil(Buffer.byteLength(html) / 1024)} Ko`);
