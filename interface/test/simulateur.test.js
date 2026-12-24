// Test de bout en bout avec le simulateur : lance le serveur, se connecte comme la page,
// fait les 4 palpages sur la pièce virtuelle et vérifie les zéros obtenus.
// Lancement : npm test
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import WebSocket from 'ws';
import { programme, OPERATIONS } from '../public/operations.js';
import { calculer } from '../public/calcul.js';

const ICI = path.dirname(fileURLToPath(import.meta.url));
const PORT = 8123;
// Base d'outils en mémoire : le test ne touche pas à ta vraie bibliothèque
const serveur = spawn(process.execPath, ['--disable-warning=ExperimentalWarning', path.join(ICI, '..', 'server.js')], { env: { ...process.env, PORT, CNC_BASE: ':memory:', SIM_ACCELERATION: 10 } });
const attendre = (ms) => new Promise((r) => setTimeout(r, ms));
await attendre(600);

const ws = new WebSocket(`ws://127.0.0.1:${PORT}`);
await new Promise((r) => ws.on('open', r));
let etat = null;
let outils = null;
const resultats = [];
ws.on('message', (d) => {
  const m = JSON.parse(d);
  if (m.type === 'etat') etat = m;
  if (m.type === 'outils') outils = m;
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

  // ---------------- Jog continu : bouge tant qu'on maintient, s'arrête au relâchement
  {
    const x0 = etat.machine.mpos.x;
    envoyer({ type: 'jogContinu', axe: 'X', sens: -1, avance: 600 });
    const maintien = setInterval(() => envoyer({ type: 'jogContinuMaintien' }), 150);
    await attendre(700);
    clearInterval(maintien);
    envoyer({ type: 'jogContinuStop' });
    await attendre(300);
    await attendreQue(() => etat.machine.etat === 'Idle');
    const x1 = etat.machine.mpos.x;
    // 600 mm/min × 10 (simulateur accéléré) ≈ 100 mm/s : ~70 mm en 0,7 s, et pas jusqu'au bout (−699,5)
    const ok = x1 < x0 - 20 && x1 > -699;
    if (!ok) echecs++;
    console.log(`${ok ? 'OK ' : 'ÉCHEC'} jog continu : X ${x0.toFixed(1)} → ${x1.toFixed(1)}`);
    await attendre(500);
    const ok2 = Math.abs(etat.machine.mpos.x - x1) < 1e-6;
    if (!ok2) echecs++;
    console.log(`${ok2 ? 'OK ' : 'ÉCHEC'} jog continu arrêté au relâchement`);

    // Sans maintien (page figée), le serveur arrête tout seul au bout de 0,5 s
    envoyer({ type: 'jogContinu', axe: 'Y', sens: -1, avance: 600 });
    await attendre(1200);
    await attendreQue(() => etat.machine.etat === 'Idle');
    const y = etat.machine.mpos.y;
    const ok3 = y < -10 && y > -200;
    if (!ok3) echecs++;
    console.log(`${ok3 ? 'OK ' : 'ÉCHEC'} jog continu sans maintien arrêté seul : Y ${y.toFixed(1)}`);
    envoyer({ type: 'commande', ligne: `G53 G0 X${x0} Y0` });
    await attendre(300);
    await attendreQue(() => etat.machine.etat === 'Idle');
  }

  // ---------------- Bouton Pause / Reprise (S5) simulé
  {
    envoyer({ type: 'charger', nom: 'long.nc', gcode: 'G21 G90\nG1 X-50 F300\nG1 X0\nG1 X-50\nG1 X0' });
    await attendre(200);
    envoyer({ type: 'demarrer' });
    await attendre(300);
    const appui = async (ms) => { envoyer({ type: 'boutonSim', appui: true }); await attendre(ms); envoyer({ type: 'boutonSim', appui: false }); await attendre(300); };
    await appui(150);
    let ok = etat.machine.etat.startsWith('Hold');
    if (!ok) echecs++;
    console.log(`${ok ? 'OK ' : 'ÉCHEC'} bouton : appui court pendant l'usinage = pause (${etat.machine.etat})`);
    await appui(300);
    ok = etat.machine.etat.startsWith('Hold');
    if (!ok) echecs++;
    console.log(`${ok ? 'OK ' : 'ÉCHEC'} bouton : appui court en pause = pas de reprise (${etat.machine.etat})`);
    await appui(1300);
    ok = etat.machine.etat === 'Run';
    if (!ok) echecs++;
    console.log(`${ok ? 'OK ' : 'ÉCHEC'} bouton : tenu 1 s en pause = reprise (${etat.machine.etat})`);
    envoyer({ type: 'arreter' });
    await attendre(300);
    await attendreQue(() => !etat.travail.enCours && etat.machine.etat === 'Idle');
    envoyer({ type: 'commande', ligne: 'G53 G0 X-10 Y0 Z0' });
    await attendre(300);
    await attendreQue(() => etat.machine.etat === 'Idle');
    envoyer({ type: 'zero', axes: 'XYZ' });
    await attendre(300);
  }

  // ---------------- Armoire : AU / K1 (IN8 → Pn:R) et sélecteur S3 (IN9 → Pn:D)
  {
    envoyer({ type: 'broche', marche: true, vitesse: 12000 });
    await attendre(400);
    verifier('armoire : broche commandée', etat.machine.broche, 12000, 0);
    envoyer({ type: 'simEntree', entree: 'porte', actif: true });
    await attendre(400);
    let ok = etat.machine.entrees.includes('D') && etat.machine.etat === 'Door:1' && etat.machine.broche === 0;
    if (!ok) echecs++;
    console.log(`${ok ? 'OK ' : 'ÉCHEC'} S3 sur OUTIL : ${etat.machine.etat}, Pn ${etat.machine.entrees}, broche ${etat.machine.broche}`);
    envoyer({ type: 'tempsReel', cmd: 'reprise' }); // refusé tant que S3 est sur OUTIL
    await attendre(300);
    ok = etat.machine.etat === 'Door:1';
    if (!ok) echecs++;
    console.log(`${ok ? 'OK ' : 'ÉCHEC'} reprise refusée sur OUTIL`);
    envoyer({ type: 'simEntree', entree: 'porte', actif: false });
    await attendre(300);
    ok = etat.machine.etat === 'Door:0';
    envoyer({ type: 'tempsReel', cmd: 'reprise' });
    await attendre(400);
    ok = ok && etat.machine.etat === 'Idle' && etat.machine.broche === 12000;
    if (!ok) echecs++;
    console.log(`${ok ? 'OK ' : 'ÉCHEC'} S3 sur USINAGE + reprise : ${etat.machine.etat}, broche ${etat.machine.broche}`);
    envoyer({ type: 'broche', marche: false });

    envoyer({ type: 'simEntree', entree: 'au', actif: true });
    await attendre(400);
    ok = etat.machine.entrees.includes('R') && etat.machine.etat === 'Alarm';
    if (!ok) echecs++;
    console.log(`${ok ? 'OK ' : 'ÉCHEC'} AU / K1 ouvert : ${etat.machine.etat}, Pn ${etat.machine.entrees}`);
    envoyer({ type: 'simEntree', entree: 'au', actif: false });
    envoyer({ type: 'commande', ligne: '$H' });
    await attendre(300);
    await attendreQue(() => etat.machine.etat === 'Idle');
    ok = !etat.machine.entrees.includes('R');
    if (!ok) echecs++;
    console.log(`${ok ? 'OK ' : 'ÉCHEC'} AU relâché + origine : ${etat.machine.etat}`);

    // fault_pin (IN10) : 36 V coupé / défaut driver → alarme, $H refusé avec explication, puis Marche + Reset + Origine
    const erreurs = [];
    const ecoute = (d) => { const m = JSON.parse(d); if (m.type === 'console' && m.sens === 'err') erreurs.push(m.texte); };
    ws.on('message', ecoute);
    envoyer({ type: 'simEntree', entree: 'defaut', actif: true });
    await attendre(400);
    envoyer({ type: 'commande', ligne: '$H' });
    await attendre(400);
    ok = etat.machine.entrees.includes('F') && etat.machine.etat === 'Alarm' && erreurs.some((t) => /error:9.*Marche/.test(t));
    if (!ok) echecs++;
    console.log(`${ok ? 'OK ' : 'ÉCHEC'} défaut driver : ${etat.machine.etat}, Pn ${etat.machine.entrees}, ${erreurs.at(-1) || 'pas d\'explication'}`);
    ws.off('message', ecoute);
    envoyer({ type: 'simEntree', entree: 'defaut', actif: false });
    envoyer({ type: 'tempsReel', cmd: 'reset' });
    await attendre(300);
    envoyer({ type: 'commande', ligne: '$H' });
    await attendre(300);
    await attendreQue(() => etat.machine.etat === 'Idle');
    console.log('OK  défaut effacé : Marche, Reset, Origine');
    envoyer({ type: 'jog', axe: 'X', distance: -10, avance: 3000 });
    await attendre(400);
    await attendreQue(() => etat.machine.etat === 'Idle');
    envoyer({ type: 'zero', axes: 'XYZ' });
    await attendre(400);
  }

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
  await aller(-500, -600, -60);
  r = await palper('zeroZPlaque', { epaisseurPlaque: 0, course: 10 });
  console.log('  ', r.texte);
  if (r.ok || etat.machine.etat !== 'Alarm') { echecs++; console.log('ÉCHEC palpage dans le vide non détecté'); } else console.log('OK  palpage dans le vide -> alarme');

  // ---------------- Bibliothèque d'outils + longueur d'outil
  envoyer({ type: 'commande', ligne: '$X' });
  await attendre(200);
  await attendreQue(() => outils?.liste.length >= 5);
  verifier('bibliothèque : outils d’exemple', outils.liste.length, 5, 0);
  envoyer({ type: 'outilEnregistrer', outil: { numero: 7, nom: 'Test longue', type: 'plate', diametre: 4, dents: 2, longueur_sortie: 40 } });
  await attendreQue(() => outils.liste.length === 6);
  const longue = outils.liste.find((o) => o.numero === 7);
  const courte = outils.liste.find((o) => o.numero === 1); // sortie 30 = longueur de référence du simulateur
  envoyer({ type: 'outilActif', id: courte.id });
  await attendreQue(() => outils.actif === courte.id);
  // zéro Z sur le bloc avec l'outil court
  await aller(-300, -300, -65);
  await palper('zeroZPlaque', { epaisseurPlaque: 0 });
  verifier('outil court : zéro Z', wco().z, -70);
  // capteur
  await aller(-480, -480, -5);
  envoyer({ type: 'capteurIci' });
  await attendreQue(() => etat.capteur);
  envoyer({ type: 'mesurerOutil' });
  let n = resultats.length;
  await attendreQue(() => resultats.length > n);
  console.log('  ', resultats[n].texte);
  verifier('référence : Z capteur', etat.referenceLongueur.z, -60);
  // changement d'outil : 10 mm plus long
  envoyer({ type: 'outilActif', id: longue.id });
  await attendre(500);
  n = resultats.length;
  envoyer({ type: 'mesurerOutil' });
  await attendreQue(() => resultats.length > n);
  await attendre(400);
  console.log('  ', resultats[n].texte);
  verifier('outil long : zéro Z corrigé', wco().z, -60);
  // contrôle : la pointe de l'outil long touche le bloc à Z pièce 0
  await aller(-300, -300, -50);
  n = resultats.length;
  envoyer({ type: 'palpage', routine: 'zeroZPlaque', reglages: { epaisseurPlaque: 0 } });
  // on ne garde pas ce zéro : on lit juste le contact
  await attendreQue(() => resultats.length > n);
  await attendre(400);
  verifier('outil long : contact sur le bloc (Z machine)', wco().z, -60);

  // ---------------- Calculateur
  const c = calculer({ diametre: 6, dents: 1, matiere: 'alu', passe: 'detourage' });
  verifier('calcul alu Ø6 1 dent : tr/min', c.rpm, 13300, 0);
  const gros = calculer({ diametre: 25, dents: 2, matiere: 'alu', passe: 'detourage' });
  verifier('calcul Ø25 : minimum variateur', gros.rpm, 6000, 0);
  const vite = calculer({ diametre: 6, dents: 3, matiere: 'mdf', passe: 'rainure' });
  verifier('calcul : avance bornée à la machine', vite.avance, 3000, 0);
  const impose = calculer({ diametre: 6, dents: 1, matiere: 'alu', passe: 'rainure', vitesse: 10000 });
  verifier('calcul : vitesse imposée', impose.rpm, 10000, 0);
  if (!(c.avance > 200 && c.avance < 600)) { echecs++; console.log('ÉCHEC avance alu', c.avance); } else console.log(`OK  calcul alu Ø6 : ${c.avance} mm/min, ap ${c.ap}, ae ${c.ae}, ${c.puissance} kW`);

  // ---------------- Opérations : chaque opération doit tourner jusqu'au bout sur le simulateur
  envoyer({ type: 'outilActif', id: courte.id });
  await attendre(300);
  envoyer({ type: 'commande', ligne: 'G53 G0 Z-5' });
  envoyer({ type: 'commande', ligne: 'G10 L2 P1 X-500 Y-650 Z-30' }); // zone libre de la table
  await attendre(400);
  await attendreQue(() => etat.machine.etat === 'Idle');
  for (const [cle, op] of Object.entries(OPERATIONS)) {
    const p = Object.fromEntries(op.champs.map((ch) => [ch.cle, ch.defaut]));
    const texte = programme(cle, p, { numero: 1, nom: 'Fraise Ø6', diametre: cle === 'filetage' ? 6 : 6 });
    envoyer({ type: 'charger', nom: `${cle}.nc`, gcode: texte });
    await attendre(200);
    envoyer({ type: 'override', quoi: 'avance', valeur: 200 });
    envoyer({ type: 'override', quoi: 'rapide', valeur: 100 });
    envoyer({ type: 'demarrer' });
    await attendre(300);
    // On note jusqu'où l'outil va en X (pièce) : les arcs doivent vraiment tourner
    let xMin = Infinity;
    await attendreQue(() => { xMin = Math.min(xMin, etat.machine.wpos.x); return !etat.travail.enCours && etat.machine.etat === 'Idle'; }, 240000);
    const t = etat.travail;
    let ok = !t.erreur && t.faites === t.total;
    if (cle === 'filetage') {
      // taraudage M10, fraise Ø6 : rayon 2 autour de X50 -> l'outil passe en X48 (sans arcs, il resterait en X52).
      // Les positions sont échantillonnées toutes les 200 ms : marge large.
      const tourne = xMin < p.cx - 1;
      if (!tourne) { ok = false; console.log(`ÉCHEC filetage : l'outil ne tourne pas (X mini ${xMin.toFixed(2)})`); }
    }
    if (!ok) echecs++;
    console.log(`${ok ? 'OK ' : 'ÉCHEC'} opération ${op.nom} : ${t.faites}/${t.total} lignes${t.erreur ? ` (${t.erreur})` : ''}`);
  }
  envoyer({ type: 'override', quoi: 'avance', valeur: 100 });

  // Programme G-code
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

  // Départ au milieu : bloc 7 (« G1 X0 ») du carré, broche relancée, X/Y/Z remis en place
  envoyer({ type: 'charger', nom: 'carre2.nc', gcode: 'G21 G90\nM3 S10000\nG0 Z5\nG0 X0 Y0\nG1 Z-1 F300\nG1 X20 F1500\nG1 Y20\nG1 X0\nG1 Y0\nG0 Z5\nM5' });
  await attendre(200);
  let zMin = Infinity, brocheVue = 0;
  envoyer({ type: 'demarrer', ligneDepart: 6 });
  await attendre(300);
  await attendreQue(() => {
    zMin = Math.min(zMin, etat.machine.wpos.z); brocheVue = Math.max(brocheVue, etat.machine.broche);
    return !etat.travail.enCours && etat.machine.etat === 'Idle';
  });
  verifier('départ à la ligne : blocs faits', etat.travail.faites, 11, 0);
  verifier('départ à la ligne : descente au Z de reprise', zMin, -1, 0.05);
  verifier('départ à la ligne : broche relancée', brocheVue, 10000, 0);
  verifier('départ à la ligne : fin en Y', etat.machine.wpos.y, 0);
} catch (e) {
  echecs++;
  console.log('ÉCHEC', e.message);
}
ws.close();
serveur.kill();
console.log(echecs ? `${echecs} échec(s)` : 'Tous les tests passent');
process.exit(echecs ? 1 : 0);
