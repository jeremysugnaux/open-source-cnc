// Nos corrections des textes français de FigUI : node corrections-figui/appliquer.mjs [dossier de FigUI]
// Si FigUI a changé un texte entre-temps, on garde le sien et on le signale.
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const ici = import.meta.dirname;
const fichier = join(process.argv[2] ?? join(ici, '..', 'figui'), 'locales', 'fr.json');
const corrections = JSON.parse(readFileSync(join(ici, 'fr.json'), 'utf8'));
let texte = readFileSync(fichier, 'utf8');
const actuels = JSON.parse(texte);
let faites = 0;
for (const [cle, { avant, apres }] of Object.entries(corrections)) {
  if (actuels[cle] === apres) continue;
  if (actuels[cle] !== avant) { console.log(`A revoir : ${cle} vaut maintenant « ${actuels[cle]} »`); continue; }
  const ligne = (v) => `${JSON.stringify(cle)}: ${JSON.stringify(v)}`;
  if (!texte.includes(ligne(avant))) throw new Error(`${cle} : ligne introuvable dans ${fichier}`);
  texte = texte.replace(ligne(avant), () => ligne(apres));
  faites++;
}
if (faites) writeFileSync(fichier, texte);
console.log(`Textes français de FigUI : ${faites} correction(s) appliquée(s).`);
