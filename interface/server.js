// Serveur de l'interface CNC.
// - sert la page web (dossier public/)
// - fait le pont WebSocket <-> FluidNC (port série USB) ou <-> simulateur intégré
// - envoie le G-code ligne par ligne (attend "ok" avant la ligne suivante)
//
// Lancement : npm start, puis ouvrir http://localhost:8000

import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { WebSocketServer } from 'ws';
import { Simulateur, SCENE, COURSE } from './simulateur.js';
import { ROUTINES, REGLAGES, mesureOutil } from './palpage.js';
import { Outils } from './outils.js';
import { Bouton } from './bouton.js';

const outils = await new Outils().ouvrir();
if (outils.erreur) console.log(outils.erreur);

const ICI = path.dirname(fileURLToPath(import.meta.url));
const PORT_WEB = Number(process.env.PORT) || 8000;
// Par défaut, la page n'est visible que sur ce PC. Sur le Pi : HOST=0.0.0.0 npm start
const HOTE = process.env.HOST || '127.0.0.1';
const SIMULATEUR = 'simulateur';

// ---------------------------------------------------------------- page web
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.svg': 'image/svg+xml', '.ico': 'image/x-icon', '.json': 'application/json; charset=utf-8', '.glb': 'model/gltf-binary' };

const serveurHttp = http.createServer((req, res) => {
  const url = decodeURIComponent(req.url.split('?')[0]);
  // /vendor/<module>/... = bibliothèques installées par npm (pas besoin d'Internet)
  const vendor = url.match(/^\/vendor\/(three|dockview-core)\/(.*)$/);
  const [base, relatif] = vendor
    ? [path.join(ICI, 'node_modules', vendor[1]), vendor[2]]
    : [path.join(ICI, 'public'), url === '/' ? 'index.html' : url];
  const fichier = path.normalize(path.join(base, relatif));
  if (!fichier.startsWith(base)) { res.writeHead(403); return res.end(); }
  fs.readFile(fichier, (err, data) => {
    if (err) { res.writeHead(404); return res.end('Introuvable'); }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(fichier)] || 'application/octet-stream' });
    res.end(data);
  });
});

// ---------------------------------------------------------------- état
const etat = {
  connecte: false,
  port: null,
  machine: { etat: 'Déconnecté', mpos: { x: 0, y: 0, z: 0 }, wpos: { x: 0, y: 0, z: 0 }, avance: 0, broche: 0, entrees: '', ov: { avance: 100, rapide: 100, broche: 100 } },
  travail: { nom: null, total: 0, envoyees: 0, faites: 0, enCours: false, enPause: false, erreur: null },
  bouton: { etat: 'absent', detail: '', appuye: false }, // bouton Pause / Reprise du pupitre (S5)
  alarme: null,            // dernière alarme { code, texte } (effacée quand la machine repasse en Idle)
  routine: null,           // nom de la routine de palpage en cours
  simVitesse: null,        // accélération du simulateur (null = machine réelle)
  scene: null,             // pièce virtuelle (simulateur seulement), pour la vue 3D
  outilActif: outils.reglage('outilActif'),  // id de l'outil monté
  capteur: outils.reglage('capteur'),        // { capteurX, capteurY } en coordonnées machine
  referenceLongueur: null, // { z, wcoZ, outil } : mesure de l'outil qui a fait le zéro Z
};
// Première utilisation : on considère que le 1er outil de la bibliothèque est monté
if (!outils.lire(etat.outilActif) && outils.liste().length) etat.outilActif = outils.liste()[0].id;
let wco = { x: 0, y: 0, z: 0 };
let lien = null;           // simulateur ou port série
let lignesTravail = [];    // G-code chargé
let programmeCharge = null; // { nom, gcode } tel que reçu, renvoyé à chaque onglet
let fileManuelle = [];     // commandes à envoyer : { texte, ok, ko, discret }
let ligneEnAttente = null; // ligne envoyée, on attend ok / error
let dernierPRB = null;     // dernier résultat de palpage [PRB:...]
let attenteRapport = [];   // fonctions à appeler au prochain rapport d'état
let minuterieEtat = null;
let arretDemande = null;
let preambule = [];       // lignes de remise en place avant un départ au milieu du programme

// ---------------------------------------------------------------- WebSocket
const wss = new WebSocketServer({ server: serveurHttp });

function diffuser(msg) {
  const texte = JSON.stringify(msg);
  for (const c of wss.clients) if (c.readyState === 1) c.send(texte);
}
const console_ = (sens, texte) => diffuser({ type: 'console', sens, texte });
const envoyerEtat = () => diffuser({ type: 'etat', ...etat });

wss.on('connection', (ws) => {
  ws.send(JSON.stringify({ type: 'etat', ...etat }));
  ws.send(JSON.stringify(messageOutils()));
  if (programmeCharge) ws.send(JSON.stringify({ type: 'programme', ...programmeCharge }));
  ws.on('message', async (brut) => {
    let m;
    try { m = JSON.parse(brut); } catch { return; }
    try { await traiter(m, ws); } catch (e) { console_('err', `Erreur : ${e.message}`); }
  });
});

async function traiter(m, ws) {
  switch (m.type) {
    case 'ports': return ws.send(JSON.stringify({ type: 'ports', liste: await listerPorts() }));
    case 'connecter': return connecter(m.port, m.vitesse);
    case 'deconnecter': return deconnecter();
    case 'commande': return commandeManuelle(m.ligne);
    case 'tempsReel': return tempsReel(m.cmd);
    case 'jog': {
      const axe = String(m.axe).toUpperCase();
      if (!'XYZ'.includes(axe) || !Number.isFinite(m.distance) || !(m.avance > 0)) return;
      return commandeManuelle(`$J=G91 G21 ${axe}${m.distance} F${m.avance}`);
    }
    case 'jogContinu': return jogContinu(m.axe, m.sens, m.avance);
    case 'jogContinuMaintien': return maintenirJog();
    case 'jogContinuStop': return arreterJogContinu();
    case 'boutonSim':
      // Bouton Pause / Reprise simulé (panneau Armoire), seulement avec le simulateur
      if (etat.port === SIMULATEUR) bouton.front(!!m.appui);
      return;
    case 'simVitesse':
      if (lien?.sim && m.valeur >= 0.1 && m.valeur <= 100) { lien.sim.acceleration = m.valeur; etat.simVitesse = m.valeur; envoyerEtat(); }
      return;
    case 'simEntree':
      // Boutons « simuler » du panneau Armoire : seulement avec le simulateur
      if (lien?.sim && ['au', 'porte', 'defaut'].includes(m.entree)) lien.sim.entree(m.entree, !!m.actif);
      return;
    case 'zero': {
      const axes = String(m.axes || 'XYZ').toUpperCase().split('').filter((a) => 'XYZ'.includes(a));
      if (axes.length) return commandeManuelle(`G10 L20 P1 ${axes.map((a) => `${a}0`).join(' ')}`);
      return;
    }
    case 'broche':
      if (m.marche) return commandeManuelle(`M3 S${Math.max(0, Math.round(m.vitesse || 0))}`);
      return commandeManuelle('M5');
    case 'charger': return charger(m.nom, m.gcode);
    case 'demarrer': return demarrer(m.ligneDepart);
    case 'pause': return tempsReel('pause');
    case 'reprendre': return tempsReel('reprise');
    case 'arreter': return arreter();
    case 'outilEnregistrer': {
      const o = outils.enregistrer(m.outil || {});
      diffuserOutils();
      return ws.send(JSON.stringify({ type: 'outilEnregistre', outil: o }));
    }
    case 'outilSupprimer':
      if (Number(m.id) === Number(etat.outilActif)) return console_('err', "On ne supprime pas l'outil monté");
      outils.supprimer(m.id);
      return diffuserOutils();
    case 'outilActif': return changerOutil(m.id);
    case 'capteurIci': {
      if (!etat.connecte) return console_('err', 'Pas connecté');
      etat.capteur = { capteurX: etat.machine.mpos.x, capteurY: etat.machine.mpos.y };
      outils.ecrireReglage('capteur', etat.capteur);
      console_('info', `Position du capteur enregistrée : X ${etat.capteur.capteurX.toFixed(3)} Y ${etat.capteur.capteurY.toFixed(3)} (machine)`);
      envoyerEtat();
      return diffuserOutils();
    }
    case 'mesurerOutil': return mesurerOutil();
    case 'override': return override(m.quoi, m.valeur);
    case 'palpage': return lancerRoutine(m.routine, m.reglages);
    case 'reglagesPalpage': return ws.send(JSON.stringify({ type: 'reglagesPalpage', reglages: REGLAGES }));
  }
}

// ---------------------------------------------------------------- connexion
async function chargerSerialPort() {
  try { return await import('serialport'); } catch { return null; }
}

async function listerPorts() {
  const liste = [{ chemin: SIMULATEUR, nom: 'Simulateur (sans machine)' }];
  const sp = await chargerSerialPort();
  if (sp) {
    try {
      for (const p of await sp.SerialPort.list()) {
        liste.push({ chemin: p.path, nom: `${p.path}${p.manufacturer ? ` (${p.manufacturer})` : ''}` });
      }
    } catch (e) {
      console_('err', `Impossible de lister les ports USB : ${e.message}`);
    }
  }
  return liste;
}

async function connecter(port, vitesse = 115200) {
  if (etat.connecte) await deconnecter();
  if (port === SIMULATEUR) {
    const sim = new Simulateur();
    sim.on('line', recevoir);
    sim.ouvrir();
    lien = { sim, ecrire: (t) => sim.write(t), fermer: () => sim.fermer() };
  } else {
    const sp = await chargerSerialPort();
    if (!sp) throw new Error('module serialport absent : relancer "npm install"');
    const serie = new sp.SerialPort({ path: port, baudRate: Number(vitesse) || 115200, autoOpen: false });
    await new Promise((ok, ko) => serie.open((e) => (e ? ko(e) : ok())));
    const lecteur = serie.pipe(new sp.ReadlineParser({ delimiter: '\n' }));
    lecteur.on('data', (l) => recevoir(l.replace(/\r$/, '')));
    serie.on('close', () => { if (lien?.serie === serie) nettoyer('Port fermé'); });
    serie.on('error', (e) => console_('err', `Port série : ${e.message}`));
    // latin1 : les commandes temps réel (0x85, 0x90…) doivent partir en un seul octet, pas en UTF-8
    lien = { serie, ecrire: (t) => serie.write(Buffer.from(t, 'latin1')), fermer: () => serie.close() };
  }
  etat.connecte = true;
  etat.port = port;
  etat.referenceLongueur = null;
  etat.scene = port === SIMULATEUR ? SCENE : null;
  etat.simVitesse = lien.sim?.acceleration ?? null;
  etat.machine.etat = 'Connexion…';
  viderFile('Reconnexion');
  // simulateur : état demandé plus souvent, la vue 3D suit mieux (rien ne passe par un câble)
  minuterieEtat = setInterval(() => lien?.ecrire('?'), port === SIMULATEUR ? 50 : 200);
  console_('info', `Connecté ${port === SIMULATEUR ? 'au simulateur' : `à ${port}`}`);
  envoyerEtat();
  // Dans le simulateur, on monte un outil de la longueur enregistrée dans la bibliothèque
  if (port === SIMULATEUR) setTimeout(() => simulerOutil(), 300);
}

async function deconnecter() {
  if (!lien) return;
  try { lien.fermer(); } catch { /* déjà fermé */ }
  nettoyer('Déconnecté');
}

function nettoyer(raison) {
  clearInterval(minuterieEtat);
  lien = null;
  etat.connecte = false;
  etat.port = null;
  etat.scene = null;
  etat.simVitesse = null;
  etat.machine.etat = 'Déconnecté';
  etat.travail.enCours = false;
  etat.travail.enPause = false;
  viderFile('Déconnecté');
  console_('info', raison);
  envoyerEtat();
}

// ---------------------------------------------------------------- codes d'erreur
const GUIDE_MARCHE = 'Appuie sur Marche (S1), attends que les moteurs soient prêts, puis « Reset », puis « Origine ». Après un vrai défaut moteur : Arrêt, Marche, Reset, Origine';
// Explications en français des codes Grbl/FluidNC les plus courants.
const ERREURS = {
  1: 'commande G-code mal écrite (lettre attendue)',
  2: 'valeur manquante ou mal écrite',
  3: 'commande $ inconnue',
  8: 'commande refusée : la machine doit être à l\'arrêt (Idle)',
  9: 'G-code bloqué : la machine est en alarme. Clique d\'abord « Origine » ($H) ou « $X »',
  15: 'déplacement refusé : il sortirait de la course de la machine. Après « Origine », la machine est dans le coin X+ Y+ Z+ (0, 0, 0) : on ne peut aller qu\'en X−, Y− et Z−. Près d\'un bord, prends un pas plus petit',
  20: 'commande G-code non prise en charge',
  22: 'avance (F) manquante',
  33: 'arc G2/G3 impossible : le centre (I/J) ou le rayon (R) ne correspond pas aux points de départ et d\'arrivée',
};
const ALARMES = {
  1: 'fin de course touché : la position est perdue, refaire « Origine »',
  2: 'mouvement hors de la course de la machine (limite logicielle). Vérifie le zéro pièce : les cotes du programme partent du zéro pièce, et s\'il est resté à l\'origine machine (coin X+ Y+), tout X ou Y positif sort de la course. Fais le zéro sur la pièce, puis « Origine » ou « $X » pour débloquer',
  3: 'reset pendant un mouvement : la position est peut-être perdue, refaire « Origine »',
  4: 'palpeur déjà en contact avant le palpage',
  5: 'palpage sans contact sur toute la course de recherche',
  8: 'prise d\'origine ratée : fin de course non relâché',
  9: 'prise d\'origine ratée : fin de course non trouvé',
};
function expliquer(ligne) {
  // error:9 avec le 36 V coupé ou l'AU ouvert : ce n'est pas une panne, c'est l'ordre de démarrage
  if (/^error:9\b/i.test(ligne) && /[FR]/.test(etat.machine.entrees || '')) {
    return `${ligne} (refusé : ${/F/.test(etat.machine.entrees) ? '36 V coupé ou alarme d\'un driver moteur' : 'AU enfoncé ou K1 retombé'}. ${GUIDE_MARCHE})`;
  }
  let m = /^error:(\d+)/i.exec(ligne);
  if (m && ERREURS[m[1]]) return `${ligne} (${ERREURS[m[1]]})`;
  m = /^ALARM:(\d+)/i.exec(ligne);
  if (m && ALARMES[m[1]]) return `${ligne} (${ALARMES[m[1]]})`;
  return ligne;
}

// ---------------------------------------------------------------- réception
function recevoir(ligne) {
  if (ligne.startsWith('<')) return lireRapport(ligne);
  if (ligne === 'ok' || ligne.startsWith('error')) return reponse(ligne);
  if (ligne.startsWith('[PRB:')) {
    const [xyz, touche] = ligne.slice(5, -1).split(':');
    const [x, y, z] = xyz.split(',').map(Number);
    dernierPRB = { x, y, z, touche: touche === '1' };
  }
  if (ligne.trim()) console_(ligne.startsWith('ALARM') ? 'err' : 'in', expliquer(ligne));
  if (ligne.startsWith('ALARM')) {
    const code = Number(ligne.split(':')[1]);
    etat.alarme = { code, texte: expliquer(ligne) };
    etat.travail.enCours = false;
    viderFile(`Alarme (${ligne})`);
    envoyerEtat();
  }
}

// Annule tout ce qui attend une réponse (alarme, reset, déconnexion)
function viderFile(raison) {
  preambule = [];
  const enAttente = [ligneEnAttente, ...fileManuelle].filter(Boolean);
  ligneEnAttente = null;
  fileManuelle = [];
  for (const l of enAttente) l.ko?.(new Error(raison));
}

function lireRapport(ligne) {
  const champs = ligne.slice(1, -1).split('|');
  const m = etat.machine;
  m.etat = champs[0];
  const xyz = (t) => { const [x, y, z] = t.split(',').map(Number); return { x, y, z: z ?? 0 }; };
  let wpos = null;
  m.entrees = '';
  for (const c of champs.slice(1)) {
    const [cle, val] = c.split(':');
    if (cle === 'MPos') m.mpos = xyz(val);
    else if (cle === 'WPos') wpos = xyz(val);
    else if (cle === 'WCO') wco = xyz(val);
    else if (cle === 'Ov') { const [a, r, b] = val.split(',').map(Number); m.ov = { avance: a, rapide: r, broche: b }; }
    else if (cle === 'Pn') m.entrees = val; // P = palpeur, X/Y/Z = fins de course
    else if (cle === 'FS') { const [f, s] = val.split(',').map(Number); m.avance = f; m.broche = s; }
  }
  // FluidNC envoie soit MPos soit WPos : on calcule l'autre avec le décalage WCO.
  if (wpos) m.mpos = { x: wpos.x + wco.x, y: wpos.y + wco.y, z: wpos.z + wco.z };
  m.wpos = { x: m.mpos.x - wco.x, y: m.mpos.y - wco.y, z: m.mpos.z - wco.z };

  etat.travail.enPause = m.etat.startsWith('Hold') || m.etat.startsWith('Door');
  if (m.etat === 'Idle') etat.alarme = null;
  if (arretDemande && (m.etat === 'Hold:0' || m.etat === 'Idle' || m.etat.startsWith('Door'))) finirArret();
  compterUsage();
  const a = attenteRapport; attenteRapport = [];
  for (const fn of a) fn();
  envoyerEtat();
}

function reponse(ligne) {
  const envoyee = ligneEnAttente;
  ligneEnAttente = null;
  const t = etat.travail;
  if (envoyee?.travail) {
    if (!envoyee.preambule) t.faites++;
    if (ligne.startsWith('error')) {
      preambule = [];
      t.erreur = `Ligne ${envoyee.numero} « ${envoyee.texte} » : ${expliquer(ligne)}`;
      t.enCours = false;
      console_('err', `Travail arrêté. ${t.erreur}`);
    } else if (t.faites >= t.total) {
      t.enCours = false;
      console_('info', `Travail « ${t.nom} » terminé`);
    }
  } else if (envoyee) {
    if (!envoyee.discret || ligne !== 'ok') console_(ligne === 'ok' ? 'ok' : 'err', expliquer(ligne));
    if (ligne === 'ok') envoyee.ok?.({ prb: dernierPRB });
    else envoyee.ko?.(new Error(`« ${envoyee.texte} » : ${expliquer(ligne)}`));
  }
  envoyerEtat();
  envoyerSuivante();
}

// ---------------------------------------------------------------- envoi
function envoyerSuivante() {
  if (!lien || ligneEnAttente) return;
  if (fileManuelle.length) {
    ligneEnAttente = fileManuelle.shift();
    const texte = ligneEnAttente.texte;
    if (/^G38/i.test(texte)) dernierPRB = null;
    console_('out', texte);
    return lien.ecrire(texte + '\n');
  }
  const t = etat.travail;
  if (t.enCours && preambule.length) {
    const texte = preambule.shift();
    ligneEnAttente = { texte, travail: true, preambule: true, numero: "de remise en place" };
    console_('out', texte);
    return lien.ecrire(texte + '\n');
  }
  if (t.enCours && t.envoyees < t.total) {
    const texte = lignesTravail[t.envoyees];
    ligneEnAttente = { texte, travail: true, numero: t.envoyees + 1 };
    t.envoyees++;
    lien.ecrire(texte + '\n');
  }
}

// Envoie une ligne et renvoie une promesse résolue au "ok" (rejetée sur error / alarme)
function envoyer(texte, discret = false) {
  return new Promise((ok, ko) => {
    if (!lien) return ko(new Error('Pas connecté'));
    fileManuelle.push({ texte, ok, ko, discret });
    envoyerSuivante();
  });
}

function commandeManuelle(ligne) {
  if (!etat.connecte) return console_('err', 'Pas connecté');
  const texte = String(ligne ?? '').trim();
  if (!texte) return;
  if (etat.travail.enCours) return console_('err', 'Un travail est en cours : commande refusée');
  if (etat.routine) return console_('err', 'Un palpage est en cours : commande refusée');
  envoyer(texte).catch(() => { /* l'erreur est déjà affichée dans la console */ });
}

// ---------------------------------------------------------------- bibliothèque d'outils
function messageOutils() {
  return { type: 'outils', liste: outils.liste(), actif: etat.outilActif, capteur: etat.capteur, erreur: outils.erreur };
}
const diffuserOutils = () => diffuser(messageOutils());

function changerOutil(id) {
  const o = outils.lire(id);
  if (!o) return console_('err', 'Outil introuvable');
  if (etat.travail.enCours || etat.routine) return console_('err', 'La machine est occupée');
  etat.outilActif = o.id;
  outils.ecrireReglage('outilActif', o.id);
  console_('info', `Outil monté : T${o.numero ?? '?'} ${o.nom}. Pense à mesurer sa longueur (ou refaire le zéro Z).`);
  simulerOutil();
  envoyerEtat();
  diffuserOutils();
}

// Simulateur seulement : la longueur de l'outil change le Z de contact
function simulerOutil() {
  const o = outils.lire(etat.outilActif);
  if (etat.port === SIMULATEUR && o?.longueur_sortie > 0) envoyer(`$SIM/OUTIL=${o.longueur_sortie}`, true).catch(() => {});
}

// Temps de broche : on ajoute à l'outil monté le temps passé broche allumée
let dernierComptage = Date.now();
let minutesAEnregistrer = 0;
function compterUsage() {
  const maintenant = Date.now();
  const dt = Math.min(maintenant - dernierComptage, 2000);
  dernierComptage = maintenant;
  if (etat.machine.broche > 0 && etat.outilActif) minutesAEnregistrer += dt / 60000;
  if (minutesAEnregistrer > 0.25 || (minutesAEnregistrer > 0 && etat.machine.broche === 0)) {
    outils.ajouterUsage(etat.outilActif, minutesAEnregistrer);
    minutesAEnregistrer = 0;
    diffuserOutils();
  }
}

// ---------------------------------------------------------------- palpage guidé
const machinePourRoutines = {
  envoyer: (texte) => envoyer(texte, true),
  info: (texte) => console_('info', texte),
  // Attend la fin des mouvements (G4 P0) puis un rapport d'état frais
  async position() {
    await envoyer('G4 P0', true);
    await new Promise((ok) => attenteRapport.push(ok));
    await new Promise((ok) => attenteRapport.push(ok));
    return { ...etat.machine.mpos };
  },
};

async function lancerRoutine(nom, reglages) {
  const routine = ROUTINES[nom];
  if (!routine) return console_('err', `Routine inconnue : ${nom}`);
  return executerRoutine(nom, reglages, (p) => routine(machinePourRoutines, p));
}

// Mesure de longueur d'outil sur le capteur fixe.
// 1re mesure après le zéro Z = référence. Mesures suivantes (après changement d'outil) :
// la différence de Z au capteur corrige le zéro Z pièce, sans retoucher la pièce.
function mesurerOutil() {
  if (!etat.capteur) return console_('err', "Enregistre d'abord la position du capteur (va au-dessus avec le jog, puis « Capteur ici »)");
  return executerRoutine('mesureOutil', etat.capteur, async (p) => {
    const z = await mesureOutil(machinePourRoutines, p);
    await machinePourRoutines.position(); // rapport frais pour avoir le WCO actuel
    const wcoZ = wco.z;
    outils.noterMesure(etat.outilActif, z);
    diffuserOutils();
    const ref = etat.referenceLongueur;
    if (ref && Math.abs(ref.wcoZ - wcoZ) < 0.001) {
      const delta = z - ref.z;
      const nouveau = wcoZ + delta;
      await envoyer(`G10 L2 P1 Z${nouveau.toFixed(3)}`, true);
      etat.referenceLongueur = { z, wcoZ: nouveau, outil: etat.outilActif };
      return `Outil mesuré (Z capteur ${z.toFixed(3)}) : zéro Z corrigé de ${delta >= 0 ? '+' : ''}${delta.toFixed(3)} mm. Le Z0 pièce est conservé.`;
    }
    etat.referenceLongueur = { z, wcoZ, outil: etat.outilActif };
    return `Référence prise (Z capteur ${z.toFixed(3)}). Après chaque changement d'outil, remesure : le zéro Z sera corrigé tout seul.`;
  });
}

async function executerRoutine(nom, reglages, fn) {
  if (!etat.connecte) return console_('err', 'Pas connecté');
  if (etat.travail.enCours || etat.routine) return console_('err', 'La machine est occupée');
  if (etat.machine.etat !== 'Idle') return console_('err', `La machine doit être en Idle (état actuel : ${etat.machine.etat})`);

  // On garde seulement des nombres positifs pour les réglages numériques
  const p = { ...REGLAGES };
  for (const [cle, v] of Object.entries(reglages || {})) {
    if (cle === 'coin') p.coin = String(v);
    else if (cle === 'capteurX' || cle === 'capteurY') p[cle] = Number(v);
    else if (cle in REGLAGES && Number.isFinite(Number(v)) && (Number(v) >= 0 || cle === 'zDepart')) p[cle] = Number(v);
  }

  etat.routine = nom;
  envoyerEtat();
  console_('info', `Palpage « ${nom} » : début`);
  try {
    await envoyer('G21 G90', true);
    const resultat = await fn(p);
    console_('info', resultat);
    diffuser({ type: 'palpageResultat', ok: true, texte: resultat });
  } catch (e) {
    console_('err', `Palpage interrompu : ${e.message}`);
    diffuser({ type: 'palpageResultat', ok: false, texte: e.message });
  } finally {
    etat.routine = null;
    envoyerEtat();
  }
}

function tempsReel(cmd) {
  if (!lien) return;
  const codes = { pause: '!', reprise: '~', reset: '\x18', annulerJog: '\x85' };
  if (!codes[cmd]) return;
  lien.ecrire(codes[cmd]);
  if (cmd === 'reset') { viderFile('Reset'); etat.travail.enCours = false; envoyerEtat(); }
}

// ---------------------------------------------------------------- overrides (réglages en direct)
// Grbl / FluidNC ne savent que "remettre à 100 %", "+/-10 %" et "+/-1 %" (commandes temps réel).
// On calcule la suite de commandes pour atteindre la valeur demandée.
const OVERRIDES = {
  avance: { min: 10, max: 200, raz: 0x90, p10: 0x91, m10: 0x92, p1: 0x93, m1: 0x94 },
  broche: { min: 10, max: 200, raz: 0x99, p10: 0x9a, m10: 0x9b, p1: 0x9c, m1: 0x9d },
};
const RAPIDES = { 100: 0x95, 50: 0x96, 25: 0x97 };

function override(quoi, valeur) {
  if (!lien) return;
  if (quoi === 'rapide') {
    const code = RAPIDES[Number(valeur)];
    if (code) lien.ecrire(String.fromCharCode(code));
    return;
  }
  const o = OVERRIDES[quoi];
  if (!o) return;
  const cible = Math.min(o.max, Math.max(o.min, Math.round(Number(valeur) || 100)));
  const codes = [o.raz];
  let ecart = cible - 100;
  while (ecart >= 10) { codes.push(o.p10); ecart -= 10; }
  while (ecart <= -10) { codes.push(o.m10); ecart += 10; }
  while (ecart > 0) { codes.push(o.p1); ecart--; }
  while (ecart < 0) { codes.push(o.m1); ecart++; }
  lien.ecrire(String.fromCharCode(...codes));
}

// ---------------------------------------------------------------- travail G-code
function nettoyerGcode(texte) {
  return String(texte)
    .split(/\r?\n/)
    .map((l) => l.replace(/\(.*?\)/g, '').replace(/;.*$/, '').trim())
    .filter((l) => l && l !== '%');
}

function charger(nom, gcode) {
  if (etat.travail.enCours) return console_('err', 'Impossible de charger pendant un travail');
  const ancien = programmeCharge;
  lignesTravail = nettoyerGcode(gcode);
  etat.travail = { nom, total: lignesTravail.length, envoyees: 0, faites: 0, enCours: false, enPause: false, erreur: null };
  programmeCharge = { nom, gcode: String(gcode) };
  console_('info', `Fichier « ${nom} » chargé : ${lignesTravail.length} lignes${ancien ? ` (remplace « ${ancien.nom} »)` : ''}`);
  // Tous les onglets ouverts affichent le programme vraiment chargé (vue 3D comprise)
  diffuser({ type: 'programme', ...programmeCharge });
  envoyerEtat();
}

function demarrer(ligneDepart = 0) {
  const t = etat.travail;
  if (!etat.connecte) return console_('err', 'Pas connecté');
  if (!t.total) return console_('err', 'Aucun fichier chargé');
  if (t.enCours) return;
  if (etat.routine) return console_('err', 'Un palpage est en cours');
  if (etat.machine.etat !== 'Idle') return console_('err', `La machine doit être en Idle (état actuel : ${etat.machine.etat})`);
  const k = Math.round(Number(ligneDepart) || 0);
  preambule = [];
  if (k > 0) {
    if (k >= t.total) return console_('err', 'Ligne de départ après la fin du programme');
    const r = preparerReprise(lignesTravail, k);
    if (r.erreur) return console_('err', `Départ à la ligne impossible : ${r.erreur}`);
    preambule = r.lignes;
    console_('info', `Départ au bloc ${k + 1} : remise en place (${preambule.join(' · ')})`);
  }
  Object.assign(t, { envoyees: k, faites: k, enCours: true, enPause: false, erreur: null });
  console_('info', `Démarrage de « ${t.nom} »${k ? ` au bloc ${k + 1}` : ''}`);
  envoyerEtat();
  envoyerSuivante();
}

// Départ au milieu d'un programme : on relit les blocs d'avant pour retrouver l'état de la machine
// (unités, mode de mouvement, avance, broche, position), puis on prépare une remise en place sûre :
// Z en haut, X/Y au-dessus du point de reprise, broche lancée, descente lente, reprise du mode.
// Refusé si le début du programme utilise des choses qu'on ne sait pas rejouer sans risque.
function preparerReprise(lignes, k) {
  let mode = 0, pouces = false, f = null, s = 0, broche = 'M5';
  const pos = { X: null, Y: null, Z: null };
  for (const l of lignes.slice(0, k)) {
    const u = l.toUpperCase();
    const mots = [...u.matchAll(/([A-Z])\s*([-+]?\d*\.?\d+)/g)].map((m) => [m[1], parseFloat(m[2])]);
    let g53 = false;
    for (const [lettre, v] of mots) {
      if (lettre === 'G') {
        if ([0, 1, 2, 3].includes(v)) mode = v;
        else if (v === 20) pouces = true;
        else if (v === 21) pouces = false;
        else if (v === 91) return { erreur: 'le programme utilise des coordonnées relatives (G91) avant ce bloc' };
        else if (v === 92 || v === 10) return { erreur: `le programme change le zéro pièce (G${v}) avant ce bloc` };
        else if (v === 53) g53 = true;
        else if (v >= 38 && v < 39) return { erreur: 'le programme fait un palpage (G38) avant ce bloc' };
      } else if (lettre === 'F') f = v;
      else if (lettre === 'S') s = v;
      else if (lettre === 'M') {
        if (v === 3 || v === 4) broche = `M${v}`;
        else if (v === 5) broche = 'M5';
        else if (v === 6) return { erreur: 'changement d’outil (M6) avant ce bloc : monte le bon outil et coupe le programme à la main' };
      }
    }
    if (!g53) for (const [lettre, v] of mots) if (lettre in pos) pos[lettre] = v;
  }
  if (pos.X === null || pos.Y === null) return { erreur: 'position X/Y inconnue avant ce bloc' };
  const unite = pouces ? 'G20' : 'G21';
  const lignesPrep = [`${unite} G90 G17`, 'G53 G0 Z-5', `G0 X${pos.X} Y${pos.Y}`];
  if (broche !== 'M5') lignesPrep.push(`${broche} S${s}`, 'G4 P4'); // 4 s pour que la broche prenne sa vitesse
  if (pos.Z !== null) {
    const approche = pouces ? 0.1 : 2;
    const fDescente = Math.min(f || 300, pouces ? 12 : 300);
    lignesPrep.push(`G0 Z${+(pos.Z + approche).toFixed(4)}`, `G1 Z${pos.Z} F${fDescente}`);
  }
  lignesPrep.push(`G${mode}${f ? ` F${f}` : ''}`);
  return { lignes: lignesPrep };
}

// Arrêt propre : pause d'abord (la machine ralentit sans perdre ses pas), puis reset.
function arreter() {
  if (!lien) return;
  lien.ecrire('!');
  arretDemande = setTimeout(finirArret, 2000);
}

// ---------------------------------------------------------------- bouton Pause / Reprise (S5)
// Appui court pendant l'usinage = pause. En pause : tenir 1 s = reprise. Autres états : rien.
const bouton = new Bouton();
const MAINTIEN_REPRISE_MS = 1000;
let minuterieReprise = null;
const enPauseReprenable = (e) => e.startsWith('Hold') || e === 'Door:0';

bouton.on('change', () => {
  etat.bouton = { etat: bouton.etat, detail: bouton.detail, appuye: bouton.appuye };
  envoyerEtat();
});
bouton.on('appui', () => {
  if (!etat.connecte) return;
  const e = etat.machine.etat;
  if (e === 'Run') {
    tempsReel('pause');
    console_('info', 'Bouton Pause / Reprise : pause');
  } else if (enPauseReprenable(e)) {
    console_('info', 'Bouton Pause / Reprise : tiens 1 s pour reprendre');
    clearTimeout(minuterieReprise);
    minuterieReprise = setTimeout(() => {
      if (!bouton.appuye || !enPauseReprenable(etat.machine.etat)) return;
      tempsReel('reprise');
      console_('info', 'Bouton Pause / Reprise : reprise');
    }, MAINTIEN_REPRISE_MS);
  }
});
bouton.on('relache', () => clearTimeout(minuterieReprise));
bouton.demarrer();

// ---------------------------------------------------------------- jog continu
// Bouton ou touche enfoncé : on envoie UN jog jusqu'au bout de la course (coordonnées machine),
// puis on l'annule (0x85) au relâchement. Sécurité : la page envoie un « maintien » toutes les
// 150 ms ; sans maintien pendant 500 ms (onglet fermé, Wi-Fi coupé…), le serveur arrête le jog.
const MARGE_COURSE = 0.5; // mm avant le bout de la course
let minuterieJog = null;
let jogActif = false;

function jogContinu(axe, sens, avance) {
  axe = String(axe).toUpperCase();
  if (!'XYZ'.includes(axe) || ![1, -1].includes(sens) || !(avance > 0)) return;
  if (!etat.connecte) return console_('err', 'Pas connecté');
  if (etat.machine.etat !== 'Idle' && etat.machine.etat !== 'Jog') return console_('err', 'Jog continu : la machine doit être à l\'arrêt (Idle)');
  const a = axe.toLowerCase();
  const cible = sens > 0 ? COURSE[a][1] - MARGE_COURSE : COURSE[a][0] + MARGE_COURSE;
  const pos = etat.machine.mpos[a];
  if ((sens > 0 && pos >= cible) || (sens < 0 && pos <= cible)) return console_('info', `${axe} déjà au bout de la course`);
  if (etat.travail.enCours || etat.routine) return console_('err', 'La machine est occupée');
  maintenirJog();
  jogActif = true;
  // Si le bouton est relâché avant que FluidNC ait accepté la ligne, on annule à nouveau au « ok »
  envoyer(`$J=G53 G90 G21 ${axe}${cible.toFixed(3)} F${Math.round(avance)}`)
    .then(() => { if (!jogActif) tempsReel('annulerJog'); })
    .catch(() => { /* erreur déjà affichée */ });
}

function maintenirJog() {
  clearTimeout(minuterieJog);
  minuterieJog = setTimeout(() => { console_('info', 'Jog continu arrêté (plus de signal de la page)'); arreterJogContinu(); }, 500);
}

function arreterJogContinu() {
  clearTimeout(minuterieJog);
  minuterieJog = null;
  jogActif = false;
  // Jog pas encore envoyé : on le retire de la file
  const restants = fileManuelle.filter((l) => l.texte.startsWith('$J=G53'));
  fileManuelle = fileManuelle.filter((l) => !restants.includes(l));
  for (const l of restants) l.ko?.(new Error('Jog annulé'));
  tempsReel('annulerJog');
}

function finirArret() {
  clearTimeout(arretDemande);
  arretDemande = null;
  if (!lien) return;
  lien.ecrire('\x18');
  viderFile('Arrêt demandé');
  etat.travail.enCours = false;
  etat.travail.enPause = false;
  console_('info', 'Travail arrêté');
  envoyerEtat();
}

serveurHttp.listen(PORT_WEB, HOTE, () => {
  console.log(`Interface CNC prête : http://${HOTE === '0.0.0.0' ? 'localhost' : HOTE}:${PORT_WEB}`);
  console.log('Ctrl+C pour arrêter.');
});
