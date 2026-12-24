// Plugin FigUI « Machine 3D » : la vue 3D et le contrôle des chocs de ../../../interface, dans FigUI.
// Pendant un mouvement, FluidNC ne donne plus aucun fichier : le modèle et le programme sont donc lus
// avant de lancer, et tout le reste vient des rapports de position.
// Ce plugin n'envoie jamais de commande de mouvement.

import * as THREE from 'three';
import { Vue3D } from '../../../interface/public/vue3d.js';
import { COURSE, TABLE_Z, calerModele, decalageOutil, translationGroupe } from '../../../interface/public/machine.js';
import { preparerMobiles, chocsPosition } from '../../../interface/public/collision.js';
import { analyser, analyserComplet, nettoyer, numerosFichier } from '../../../interface/public/gcode.js';
import codeWorker from 'texte:verif-worker';

const $ = (id) => document.getElementById(id);
const debut = performance.now();

// ---------------------------------------------------------------- échanges avec FigUI
let numero = 0;
const attentes = new Map();
function appeler(method, params = {}) {
  return new Promise((ok, ko) => {
    const id = String(++numero);
    attentes.set(id, { ok, ko });
    parent.postMessage({ type: 'fluid-request', id, method, params }, '*');
  });
}
window.addEventListener('message', (e) => {
  if (e.source !== parent) return;
  if (e.data?.type === 'fluid-response') {
    const a = attentes.get(e.data.id);
    attentes.delete(e.data.id);
    if (e.data.error) a?.ko(new Error(e.data.error)); else a?.ok(e.data.result);
  } else if (e.data?.type === 'fluid-event' && e.data.event === 'status') recevoir(e.data.data);
  else if (e.data?.type === 'fluid-theme') requestAnimationFrame(couleurFond);
});

// ---------------------------------------------------------------- état du plugin
const reglages = {
  outil: { type: 'plate', diametre: 6, longueur_sortie: 30, longueur_coupe: 20, dents: 2, angle: 60 },
  brut: { longueur: 200, largeur: 150, hauteur: 18, visible: false },
  brides: false,
};
let vue = null;
let calage = null;
let etat = null;            // dernier état reçu de FigUI
let programme = null;       // { chemin, texte, numeros, fins }
let resultat = null;        // { problemes, avis, erreur }
let avisLecture = [];
let demande = 0, cleCalcul = '', minuterie = null;

const connu = () => Boolean(etat && etat.state !== 'Unknown');
const enCours = () => Boolean(etat?.sdFilename);
const occupee = () => enCours() || /^(Run|Jog|Home|Hold|Door)/.test(etat?.state ?? '');
const wco = () => (etat ? { x: etat.mpos.x - etat.wpos.x, y: etat.mpos.y - etat.wpos.y, z: etat.mpos.z - etat.wpos.z } : { x: 0, y: 0, z: 0 });

function message(texte) {
  $('message').hidden = !texte;
  $('message').textContent = texte || '';
}

function couleurFond() {
  const c = getComputedStyle(document.documentElement).getPropertyValue('--bg').trim();
  if (!vue || !c) return;
  vue.scene.background = new THREE.Color().setStyle(c);
  vue.aRedessiner = true;
}

// ---------------------------------------------------------------- modèle 3D
const chargerScript = (src) => new Promise((ok, ko) => {
  const s = Object.assign(document.createElement('script'), { src });
  s.onload = ok;
  s.onerror = () => ko(new Error('la carte ne donne pas de fichier pendant un mouvement'));
  document.head.append(s);
});

async function chargerMachine() {
  await chargerScript('modele.js');
  const { json, glb } = globalThis.MODELE;
  delete globalThis.MODELE;
  const octets = Uint8Array.from(atob(glb), (c) => c.charCodeAt(0));
  const clair = await new Response(new Blob([octets]).stream().pipeThrough(new DecompressionStream('gzip'))).blob();
  const url = URL.createObjectURL(clair);
  calage = calerModele(json);
  try { await vue.chargerModele(url, calage); } finally { URL.revokeObjectURL(url); }
}

// ---------------------------------------------------------------- programme
async function listerProgrammes() {
  const garde = $('programme').value;
  const { files } = await appeler('listFiles', { path: '/sd', fs: 'sd' });
  const noms = files.filter((f) => !f.isDir && /\.(nc|gcode|ngc|tap|cnc|gc)$/i.test(f.name)).map((f) => f.name).sort((a, b) => a.localeCompare(b, 'fr'));
  $('programme').replaceChildren(new Option('Choisir un programme…', ''), ...noms.map((n) => new Option(n, `/sd/${n}`)));
  $('programme').value = noms.includes(garde.slice(4)) ? garde : '';
}

let lecture = 0;
async function ouvrir(chemin, { dansFigUI = false } = {}) {
  const moi = ++lecture;
  if (!chemin) return poser(null);
  message('Lecture du programme…');
  try {
    const texte = await appeler('readFile', { path: chemin, fs: chemin.startsWith('/sd/') ? 'sd' : 'local', fresh: true });
    if (moi !== lecture) return;
    poser({ chemin, texte });
    message('');
    if (dansFigUI) appeler('openFile', { path: chemin }).catch(() => {}); // « Démarrer » est prêt dans FigUI
  } catch {
    if (moi !== lecture) return;
    poser(null);
    message('Programme non lu : la carte ne donne pas de fichier pendant un mouvement. La machine reste suivie, sans le parcours.');
  }
}

function poser(p) {
  programme = p;
  if (p) {
    p.numeros = numerosFichier(p.texte);
    // fin de chaque ligne gardée, en part du fichier : FluidNC donne l'avancement en % du fichier lu
    p.fins = [];
    let position = 0;
    for (const l of p.texte.split('\n')) {
      position += l.length + 1;
      if (nettoyer(l).length) p.fins.push(position / p.texte.length);
    }
    if ([...$('programme').options].some((o) => o.value === p.chemin)) $('programme').value = p.chemin;
  }
  vue.majProgramme(p ? analyser(p.texte) : []);
  if (p) vue.vue('programme');
  brutNeuf();
  resultat = null; // l'ancien résultat ne vaut plus, même si la machine est occupée
  cleCalcul = '';
  demande++;
  afficherResultat();
  planifier();
}

// Nombre de lignes déjà lues par FluidNC (il lit un peu en avance sur l'outil)
function lignesLues(pourcent) {
  const part = pourcent / 100 + 1e-4, { fins } = programme;
  let a = 0, b = fins.length;
  while (a < b) { const m = (a + b) >> 1; if (fins[m] <= part) a = m + 1; else b = m; }
  return a;
}

// ---------------------------------------------------------------- outil, bloc, brides
const brides = () => {
  if (!reglages.brides) return [];
  // 15 mm de prise sur les bords gauche et droit, 18 mm au-dessus de la pièce (vis comprise)
  const { longueur: L, largeur: W } = reglages.brut;
  return [-15, L + 15].flatMap((x) => [0.2, 0.8].map((k) => ({ x, y: Math.round(W * k), l: 60, p: 30, h: 18 })));
};
function brutNeuf() { vue.majBrut(reglages.brut); }
let zBrides = null;
function majBrides() { zBrides = wco().z; vue.majBrides(brides(), zBrides); }

function enregistrer() { appeler('setLocalState', { data: reglages }).catch(() => {}); }

function lierChamps(id, cible, change) {
  const champs = [...$(id).querySelectorAll('[data-cle]')];
  for (const c of champs) {
    c.value = cible[c.dataset.cle];
    c.onchange = () => {
      const nombre = c.type === 'number';
      const v = nombre ? Number(c.value) : c.value;
      if (nombre && !(v >= Number(c.min) && v <= Number(c.max || Infinity))) { c.value = cible[c.dataset.cle]; return; }
      cible[c.dataset.cle] = v;
      change();
      enregistrer();
      planifier();
    };
  }
}

function preparerReglages() {
  const outilChange = () => {
    $('champAngle').hidden = reglages.outil.type !== 'gravure';
    vue.majOutil(reglages.outil);
    majBrides();
  };
  lierChamps('outil', reglages.outil, outilChange);
  lierChamps('brut', reglages.brut, () => { brutNeuf(); majBrides(); });
  $('avecBrut').checked = reglages.brut.visible;
  $('avecBrides').checked = reglages.brides;
  $('avecBrut').onchange = () => { reglages.brut.visible = $('avecBrut').checked; brutNeuf(); enregistrer(); planifier(); };
  $('avecBrides').onchange = () => { reglages.brides = $('avecBrides').checked; majBrides(); enregistrer(); planifier(); };
  $('neuf').onclick = brutNeuf;
  outilChange();
  brutNeuf();
}

// ---------------------------------------------------------------- vérification avant de lancer
function volumes() {
  const w = wco(), dec = decalageOutil(reglages.outil), z0 = w.z - dec, b = reglages.brut;
  const obstacles = brides().map((o, i) => ({
    nom: `la bride ${i + 1}`, bride: true,
    min: [w.x + o.x - o.l / 2, w.y + o.y - o.p / 2, TABLE_Z], max: [w.x + o.x + o.l / 2, w.y + o.y + o.p / 2, z0 + o.h],
  })).filter((o) => o.max[2] > o.min[2]);
  const brut = b.visible ? { min: [w.x, w.y, z0 - b.hauteur], max: [w.x + b.longueur, w.y + b.largeur, z0] } : null;
  return { w, dec, obstacles, brut };
}

const worker = new Worker(URL.createObjectURL(new Blob([codeWorker], { type: 'text/javascript' })));
worker.onmessage = ({ data }) => {
  if (data.id !== demande) return; // réponse d'un ancien calcul
  resultat = { problemes: data.problemes || [], avis: avisLecture, erreur: data.erreur };
  afficherResultat();
};
worker.onerror = () => { resultat = { problemes: [], avis: [], erreur: 'le calcul n’a pas pu démarrer' }; afficherResultat(); };

function planifier() {
  if (!calage || occupee()) return;
  const cle = JSON.stringify([programme?.chemin, connu(), etat?.mpos, wco(), reglages]) + (programme?.texte ?? '');
  if (cle === cleCalcul) return;
  cleCalcul = cle;
  resultat = null;
  demande++; // un calcul déjà parti ne compte plus
  if (vue.apercuPos) apercu(null);
  afficherResultat();
  clearTimeout(minuterie);
  minuterie = setTimeout(calculer, 300);
}

function calculer() {
  if (!programme || !connu()) return;
  const v = volumes();
  const lu = analyserComplet(programme.texte, { wco: v.w, mpos: etat.mpos });
  avisLecture = lu.avis;
  if (etat.state === 'Alarm') avisLecture.push('La machine est en alarme : fais « Origine » d’abord, sinon les positions ne veulent rien dire.');
  if (!v.brut) avisLecture.push('Pas de bloc : coche « Montrer le bloc » pour contrôler aussi la matière.');
  else {
    const ecart = v.brut.min[2] - TABLE_Z;
    if (Math.abs(ecart) > 1) avisLecture.push(`Le dessous du bloc est ${Math.abs(ecart).toFixed(1)} mm ${ecart > 0 ? 'au-dessus du' : 'dans le'} martyr : vérifie sa hauteur ou le zéro Z (normal avec une cale ou un étau).`);
  }
  worker.postMessage({ id: demande, segs: lu.segs, wco: v.w, dec: v.dec, course: COURSE, outil: reglages.outil, plateau: calage.plateau, pieces: calage.pieces, obstacles: v.obstacles, brut: v.brut });
}

function bilan() {
  if (!programme) return ['', 'Choisis un programme pour le vérifier'];
  if (!connu()) return ['', 'Pas de liaison avec la machine'];
  if (!resultat) return ['attention', enCours() ? 'Programme pas vérifié avant le départ' : 'Vérification en cours…'];
  if (resultat.erreur) return ['ko', `Vérification impossible : ${resultat.erreur}`];
  const graves = resultat.problemes.filter((p) => p.grave).length, autres = resultat.problemes.length - graves;
  if (graves) return ['ko', `${graves} problème${graves > 1 ? 's' : ''} à corriger avant de lancer`];
  if (autres) return ['attention', `Aucun choc, ${autres} point${autres > 1 ? 's' : ''} à regarder`];
  if (resultat.avis.length) return ['attention', 'Aucun choc trouvé, mais lis les remarques'];
  return ['ok', 'Aucun choc, tout reste dans les courses'];
}

function afficherResultat() {
  const [classe, texte] = bilan();
  $('bilan').className = classe;
  $('bilan').textContent = texte;
  $('problemes').replaceChildren(...(resultat?.problemes ?? []).map((p) => {
    const li = document.createElement('li'), b = document.createElement('button');
    b.className = p.grave ? 'grave' : '';
    b.append(Object.assign(document.createElement('b'), { textContent: p.titre }), document.createElement('br'),
      `${p.texte} Ligne ${programme.numeros[p.ligne]}${p.nombre > 1 ? ` et ${p.nombre - 1} autre${p.nombre > 2 ? 's' : ''}` : ''}.`);
    b.onclick = () => { if (!occupee()) apercu(p.mpos); };
    li.append(b);
    return li;
  }));
  $('avis').replaceChildren(...(resultat?.avis ?? []).map((a) => Object.assign(document.createElement('li'), { textContent: a })));
}

// ---------------------------------------------------------------- position en direct
function apercu(mpos) {
  vue.apercu(mpos);
  $('retour').hidden = !mpos;
  majChocs();
}

function majChocs() {
  if (!calage || !connu()) { vue.majChocs([]); $('choc').hidden = true; return; }
  const v = volumes(), m = vue.apercuPos || etat.mpos;
  const mobiles = preparerMobiles(calage.pieces, reglages.outil, v.dec);
  const bati = calage.pieces.filter((p) => p.groupe === '1_bati');
  const obstacles = v.brut ? [...v.obstacles, { nom: 'le bloc', brut: true, ...v.brut }] : v.obstacles;
  const chocs = chocsPosition(m, mobiles, obstacles, bati, TABLE_Z);
  vue.majChocs(chocs.flatMap(({ mobile, obstacle }) => {
    const t = translationGroupe(mobile.groupe, m);
    const b = mobile.min ? mobile : { min: [-mobile.cyl[0], -mobile.cyl[0], mobile.cyl[1]], max: [mobile.cyl[0], mobile.cyl[0], mobile.cyl[2]] };
    return [{ min: b.min.map((x, i) => x + t[i]), max: b.max.map((x, i) => x + t[i]) }, { min: obstacle.min, max: obstacle.max }];
  }));
  const texte = [...new Set(chocs.map((c) => `${c.mobile.nom} contre ${c.obstacle.nom}`))];
  $('choc').hidden = !texte.length;
  $('choc').textContent = texte.length ? `Choc : ${texte.slice(0, 2).join(', ')}${texte.length > 2 ? '…' : ''}` : '';
}

let fichierLance = null;
function recevoir(s) {
  etat = s;
  if (!vue || !calage) return;
  if (!connu()) return majChocs();
  if (enCours()) {
    const chemin = s.sdFilename.startsWith('/') ? s.sdFilename : `/${s.sdFilename}`;
    if (chemin !== fichierLance) {
      fichierLance = chemin;
      if (vue.apercuPos) apercu(null);
      if (programme?.chemin !== chemin) ouvrir(chemin); // lancé sans passer par ici
    }
  } else fichierLance = null;

  vue.majPosition(s.mpos, s.wpos);
  const suivi = enCours() && Boolean(programme) && programme.chemin === fichierLance;
  vue.majUsinage({ mpos: s.mpos, wpos: s.wpos, broche: s.spindle, etat: s.state }, { enCours: suivi, faites: suivi ? lignesLues(s.sdPercent ?? 0) : 0 });
  // en vert : ce que l'outil a vraiment parcouru, pas ce que la carte a lu d'avance
  if (suivi) vue.majAvancement(vue.segments[vue.usinage.i]?.ligne ?? 0);
  if (wco().z !== zBrides) majBrides();
  planifier();
  majChocs();
}

// ---------------------------------------------------------------- démarrage
async function demarrer() {
  try { vue = new Vue3D($('scene')); } catch { return message('Ce navigateur n’affiche pas la 3D (WebGL absent).'); }
  couleurFond();
  const garde = await appeler('getLocalState').catch(() => null);
  for (const c of ['outil', 'brut']) Object.assign(reglages[c], garde?.[c]);
  reglages.brides = garde?.brides ?? false;
  preparerReglages();

  $('vues').onclick = (e) => { if (e.target.dataset.vue) vue.vue(e.target.dataset.vue); };
  $('programme').onchange = () => ouvrir($('programme').value, { dansFigUI: true });
  $('relire').onclick = async () => {
    try { await listerProgrammes(); if ($('programme').value) await ouvrir($('programme').value); } catch { message('La carte SD ne répond pas. Réessaie quand la machine est à l’arrêt.'); }
  };
  $('retour').onclick = () => apercu(null);
  $('fraiseSeule').onchange = () => vue.montrerFraiseSeule($('fraiseSeule').checked);
  $('parcours').onchange = () => vue.montrerParcours($('parcours').checked);
  $('effacer').onclick = () => vue.effacerTrace();

  try {
    await chargerMachine();
    message('');
    $('duree').textContent = `Machine affichée en ${((performance.now() - debut) / 1000).toFixed(1)} s.`;
  } catch (e) {
    return message(`Machine non chargée : ${e.message}. Ferme cette fenêtre et rouvre-la à l’arrêt.`);
  }
  vue.vue('iso');
  etat = await appeler('getStatus').catch(() => null);
  await appeler('subscribe', { event: 'status' });
  if (etat) recevoir(etat);
  if (!occupee()) await listerProgrammes().catch(() => message('La carte SD ne répond pas : « Actualiser » pour réessayer.'));
}
demarrer();
