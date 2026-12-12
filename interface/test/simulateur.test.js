// Test de bout en bout avec le simulateur : lance le serveur, se connecte comme la page,
// fait les 4 palpages sur la pièce virtuelle et vérifie les zéros obtenus.
// Lancement : npm test
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import WebSocket from 'ws';

const ICI = path.dirname(fileURLToPath(import.meta.url));
const PORT = 8123;
const serveur = spawn(process.execPath, [path.join(ICI, '..', 'server.js')], { env: { ...process.env, PORT } });
const attendre = (ms) => new Promise((r) => setTimeout(r, ms));
await attendre(600);

const ws = new WebSocket(`ws://127.0.0.1:${PORT}`);
await new Promise((r) => ws.on('open', r));
let etat = null;
const resultats = [];
ws.on('message', (d) => {
  const m = JSON.parse(d);
  if (m.type === 'etat') etat = m;
  if (m.type === 'palpageResultat') resultats.push(m);
  if (m.type === 'console' && m.sens === 'err') console.log('  [console]', m.texte);
});
const envoyer = (m) => ws.send(JSON.stringify(m));
async function attendreQue(cond, ms = 60000) {
  const t0 = Date.now();
  while (!cond()) { if (Date.now() - t0 > ms) throw new Error('délai dépassé'); await attendre(50); }
}
const wco = () => ({ x: etat.machine.mpos.x - etat.machine.wpos.x, y: etat.machine.mpos.y - etat.machine.wpos.y, z: etat.machine.mpos.z - etat.machine.wpos.z });
const aller = async (x, y, z) => {
  envoyer({ type: 'commande', ligne: 'G53 G0 Z-5' });
  envoyer({ type: 'commande', ligne: `G53 G0 X${x} Y${y}` });
  envoyer({ type: 'commande', ligne: `G53 G0 Z${z}` });
  await attendre(300);
  await attendreQue(() => etat.machine.etat === 'Idle' && Math.abs(etat.machine.mpos.z - z) < 1e-3);
};
const palper = async (routine, reglages) => {
  const n = resultats.length;
  envoyer({ type: 'palpage', routine, reglages });
  // Les routines tournent en temps réel (touches lentes à 30 mm/min) : le centre de trou dure ~65 s.
  await attendreQue(() => resultats.length > n, 180000);
  await attendre(400);
  return resultats[n];
};

let echecs = 0;
const verifier = (nom, obtenu, attendu, tol = 0.01) => {
  const ok = Math.abs(obtenu - attendu) <= tol;
  if (!ok) echecs++;
  console.log(`${ok ? 'OK ' : 'ÉCHEC'} ${nom} : ${obtenu.toFixed(3)} (attendu ${attendu})`);
};

try {
  envoyer({ type: 'connecter', port: 'simulateur' });
  await attendreQue(() => etat?.machine.etat === 'Alarm');
  envoyer({ type: 'commande', ligne: '$H' });
  await attendreQue(() => etat.machine.etat === 'Idle');

  // Overrides (réglages en direct)
  envoyer({ type: 'override', quoi: 'avance', valeur: 137 });
  envoyer({ type: 'override', quoi: 'broche', valeur: 64 });
  envoyer({ type: 'override', quoi: 'rapide', valeur: 25 });
  await attendre(500);
  verifier('override avance', etat.machine.ov.avance, 137, 0);
  verifier('override broche', etat.machine.ov.broche, 64, 0);
  verifier('override rapides', etat.machine.ov.rapide, 25, 0);
  for (const quoi of ['avance', 'broche', 'rapide']) envoyer({ type: 'override', quoi, valeur: 100 });

  // Jog et zéro manuel
  envoyer({ type: 'jog', axe: 'X', distance: -10, avance: 3000 });
  await attendre(400);
  await attendreQue(() => etat.machine.etat === 'Idle');
  verifier('jog X-10', etat.machine.mpos.x, -10);
  envoyer({ type: 'zero', axes: 'XYZ' });
  await attendre(400);
  verifier('zéro manuel X', etat.machine.wpos.x, 0);

  await aller(-300, -300, -65);
  let r = await palper('zeroZPlaque', { epaisseurPlaque: 0 });
  console.log('  ', r.texte);
  verifier('plaque : Z', wco().z, -70);

  await aller(-440, -340, -60);
  r = await palper('coin', { coin: 'AG' });
  console.log('  ', r.texte);
  verifier('coin AG : X', wco().x, -450); verifier('coin AG : Y', wco().y, -350); verifier('coin AG : Z', wco().z, -70);

  await aller(-260, -210, -60);
  r = await palper('coin', { coin: 'RD' });
  console.log('  ', r.texte);
  verifier('coin RD : X', wco().x, -250); verifier('coin RD : Y', wco().y, -200);

  await aller(-347, -272, -80);
  r = await palper('centreTrou', {});
  console.log('  ', r.texte);
  verifier('trou : X', wco().x, -350); verifier('trou : Y', wco().y, -275);

  await aller(-148, -102, -75);
  r = await palper('centreBossage', { diametre: 40, descente: 10 });
  console.log('  ', r.texte);
  verifier('bossage : X', wco().x, -150); verifier('bossage : Y', wco().y, -100);

  // Palpage dans le vide : doit échouer proprement (ALARM:5)
  await aller(-600, -450, -60);
  r = await palper('zeroZPlaque', { epaisseurPlaque: 0, course: 10 });
  console.log('  ', r.texte);
  if (r.ok || etat.machine.etat !== 'Alarm') { echecs++; console.log('ÉCHEC palpage dans le vide non détecté'); } else console.log('OK  palpage dans le vide -> alarme');

  // Programme G-code
  envoyer({ type: 'commande', ligne: '$X' });
  await attendre(300);
  envoyer({ type: 'commande', ligne: 'G53 G0 X-100 Y-100 Z-10' });
  envoyer({ type: 'zero', axes: 'XYZ' });
  await attendre(300);
  await attendreQue(() => etat.machine.etat === 'Idle');
  envoyer({ type: 'charger', nom: 'carre.nc', gcode: 'G21 G90\nG0 Z5\nG0 X0 Y0\nG1 Z-1 F300\nG1 X20 F1500\nG1 Y20\nG1 X0\nG1 Y0\nG0 Z5\nM5' });
  await attendre(200);
  envoyer({ type: 'demarrer' });
  await attendre(300);
  await attendreQue(() => !etat.travail.enCours && etat.machine.etat === 'Idle');
  verifier('programme : lignes faites', etat.travail.faites, 10, 0);
} catch (e) {
  echecs++;
  console.log('ÉCHEC', e.message);
}
ws.close();
serveur.kill();
console.log(echecs ? `${echecs} échec(s)` : 'Tous les tests passent');
process.exit(echecs ? 1 : 0);
