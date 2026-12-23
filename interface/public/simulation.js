// Panneau « Simulation » : modèle 3D de la machine, brides, vérification du programme avant de lancer,
// et chocs en direct pendant les déplacements.

import { COURSE, TABLE_Z, calerModele, decalageOutil, translationGroupe } from './machine.js';
import { preparerMobiles, chocsPosition } from './collision.js';
import { analyserComplet, numerosFichier } from './gcode.js';
import { montrer } from './disposition.js';

const $ = (sel) => document.querySelector(sel);
const CLE_BRIDES = 'cnc.brides', CLE_MODELE = 'cnc.modele3d';
const CENTRE_MARTYR = { x: -265, y: -250 }; // milieu de la partie du martyr que l'outil atteint (machine)

let envoyer = () => {};
let vue = null;
let etat = null;
let gcode = '';
let numeros = [];           // bloc -> ligne du fichier, comme dans le panneau G-code
let outil = null;
let brut = { visible: false };
let brides = JSON.parse(localStorage.getItem(CLE_BRIDES) || '[]');
let calage = null;          // modèle calé dans le repère machine
let segs = [];              // déplacements du dernier calcul, pour le curseur
let resultat = null;        // { problemes, avis } du dernier calcul terminé, null si à refaire
let mobilesDirect = [];
let cleCalcul = '', demande = 0, minuterie = null;

const worker = new Worker('verif-worker.js', { type: 'module' });

export function initSimulation(options) {
  ({ envoyer, vue } = options);
  worker.onmessage = ({ data }) => {
    if (data.id !== demande) return; // réponse d'un ancien calcul
    resultat = { problemes: data.problemes || [], avis: resultatAvis, erreur: data.erreur };
    afficherResultat();
  };
  worker.onerror = () => { resultat = { problemes: [], avis: [], erreur: 'le calcul n’a pas pu démarrer' }; afficherResultat(); };

  // --- modèle 3D
  $('#modele3d').value = localStorage.getItem(CLE_MODELE) || 'auto';
  $('#modele3d').onchange = () => { localStorage.setItem(CLE_MODELE, $('#modele3d').value); choisirModele(); };
  $('#voirVisserie').onchange = () => vue.montrerVisserie($('#voirVisserie').checked);
  choisirModele();

  // --- brides
  $('#bridePlus').onclick = () => { brides.push({ x: 0, y: 0, l: 60, p: 30, h: 18 }); majBrides(true); };
  $('#bridesVider').onclick = () => { brides = []; majBrides(true); };
  $('#brides4').onclick = () => {
    // 15 mm de prise sur les bords gauche et droit du brut, 18 mm au-dessus de la pièce (vis comprise)
    const L = brut.longueur || 100, W = brut.largeur || 80;
    brides = [-15, L + 15].flatMap((x) => [0.2, 0.8].map((k) => ({ x, y: Math.round(W * k), l: 60, p: 30, h: 18 })));
    majBrides(true);
  };
  $('#tableBrides').onchange = (e) => {
    const { i, cle } = e.target.dataset;
    const v = Number(e.target.value);
    if (!Number.isFinite(v) || (['l', 'p'].includes(cle) && v <= 0)) return majBrides(true);
    brides[i][cle] = v;
    majBrides(false);
  };
  $('#tableBrides').onclick = (e) => { if (e.target.dataset.retirer) { brides.splice(Number(e.target.dataset.retirer), 1); majBrides(true); } };
  majBrides(true);

  // --- essai sur le simulateur
  $('#simVitesse').onchange = () => envoyer({ type: 'simVitesse', valeur: Number($('#simVitesse').value) });
  $('#poserBrut').onclick = () => {
    if (etat?.port !== 'simulateur') return;
    if (!brut.visible) $('#brutVisible').click();
    const z = TABLE_Z + brut.hauteur + decalageOutil(outil);
    envoyer({ type: 'commande', ligne: `G10 L2 P1 X${(CENTRE_MARTYR.x - brut.longueur / 2).toFixed(3)} Y${(CENTRE_MARTYR.y - brut.largeur / 2).toFixed(3)} Z${z.toFixed(3)}` });
  };

  // --- parcourir le programme / aller voir une alerte
  $('#verifCurseur').oninput = () => {
    if (!segs.length || machineOccupee()) return;
    let reste = (Number($('#verifCurseur').value) / 1000) * segs.total;
    const s = segs.find((x) => (reste -= x.longueur) <= 0) || segs.at(-1);
    const k = s.longueur ? Math.min(1, Math.max(0, 1 + reste / s.longueur)) : 1;
    const m = {};
    for (const a of ['x', 'y', 'z']) m[a] = s.de[a] + (s.a[a] - s.de[a]) * k + segs.wco[a];
    apercu(m, s.ligne);
  };
  $('#verifListe').onclick = (e) => {
    const p = resultat?.problemes[e.target.closest('li')?.dataset.i];
    if (!p || machineOccupee()) return;
    montrer('carte3d');
    apercu(p.mpos, p.ligne);
  };
  $('#verifRetour').onclick = () => apercu(null);
}

// ---------------------------------------------------------------- modèle 3D
async function choisirModele() {
  const choix = $('#modele3d').value;
  const existe = async (n) => (await fetch(`modele/machine_${n}.json`, { method: 'HEAD' })).ok;
  const info = $('#infoModele');
  info.textContent = 'Chargement du modèle…';
  try {
    const detaillee = choix !== 'legere' && await existe('detaillee');
    const nom = detaillee ? 'detaillee' : 'legere';
    const json = await (await fetch(`modele/machine_${nom}.json`)).json();
    calage = calerModele(json);
    await vue.chargerModele(choix === 'aucun' ? null : `modele/machine_${nom}.glb`, calage, { ombres: detaillee && choix !== 'aucun', fin: detaillee });
    info.textContent = choix === 'aucun' ? 'Machine cachée, mais toujours prise en compte dans la vérification.'
      : choix === 'detaillee' && !detaillee ? 'La version détaillée n’est pas installée sur cet appareil (voir README) : version légère affichée.'
        : detaillee ? 'Version détaillée.' : 'Version légère, sans visserie.';
    $('#voirVisserie').disabled = !detaillee;
  } catch (e) {
    info.textContent = `Modèle 3D non chargé : ${e.message}`;
  }
  planifier();
}

// ---------------------------------------------------------------- brides
function majBrides(refaireTable) {
  localStorage.setItem(CLE_BRIDES, JSON.stringify(brides));
  if (refaireTable) {
    $('#tableBrides tbody').innerHTML = brides.map((b, i) => `<tr>${['x', 'y', 'l', 'p', 'h'].map((c) => `<td><input type="number" step="1" data-i="${i}" data-cle="${c}" value="${Number(b[c])}"></td>`).join('')}<td><button data-retirer="${i}" title="Enlever">×</button></td></tr>`).join('');
    $('#tableBrides').hidden = !brides.length;
  }
  vue.majBrides(brides, wco().z);
  planifier();
}

// ---------------------------------------------------------------- données reçues
const wco = () => {
  const m = etat?.machine;
  return m ? { x: m.mpos.x - m.wpos.x, y: m.mpos.y - m.wpos.y, z: m.mpos.z - m.wpos.z } : { x: 0, y: 0, z: 0 };
};
const machineOccupee = () => Boolean(etat && (etat.travail.enCours || etat.routine || /^(Run|Jog)/.test(etat.machine.etat)));

export function programmeSimulation(texte) { gcode = texte; numeros = numerosFichier(texte); planifier(); }
export function brutSimulation(b) { brut = { ...b }; vue.montrerPieceTest(!brut.visible); planifier(); }
export function outilSimulation(m) {
  outil = m.liste.find((o) => o.id === m.actif) || null;
  vue.majOutil(outil);
  vue.majBrides(brides, wco().z);
  planifier();
}

let zBrides = null;
export function majSimulation(e) {
  etat = e;
  const sim = e.port === 'simulateur';
  $('#simOutils').hidden = !sim;
  $('#poserBrut').disabled = machineOccupee() || e.machine.etat !== 'Idle';
  if (sim && document.activeElement !== $('#simVitesse')) $('#simVitesse').value = String(e.simVitesse);
  const z = wco().z;
  if (z !== zBrides) { zBrides = z; vue.majBrides(brides, z); }
  if (machineOccupee()) { if (vue.apercuPos) apercu(null); } else planifier();
  majDirect(e);
}

// Obstacles en coordonnées machine. Le brut et les brides descendent jusqu'au plateau.
function volumes() {
  const w = wco(), dec = decalageOutil(outil), z0 = w.z - dec;
  const obstacles = brides.map((b, i) => ({
    nom: `la bride ${i + 1}`, bride: true,
    min: [w.x + b.x - b.l / 2, w.y + b.y - b.p / 2, TABLE_Z], max: [w.x + b.x + b.l / 2, w.y + b.y + b.p / 2, z0 + b.h],
  })).filter((o) => o.max[2] > o.min[2]);
  const s = etat?.scene;
  const cyl = (nom, c, extra) => ({ nom, ...extra, min: [c.cx - c.r, c.cy - c.r, c.z[0]], max: [c.cx + c.r, c.cy + c.r, c.z[1]] });
  if (s) {
    obstacles.push(cyl('le capteur d’outil', s.capteur, { palpable: true }));
    if (!brut.visible) {
      obstacles.push({ nom: 'la pièce de palpage', palpable: true, min: [s.bloc.x[0], s.bloc.y[0], s.bloc.z[0]], max: [s.bloc.x[1], s.bloc.y[1], s.bloc.z[1]] }, cyl('le bossage de palpage', s.bossage, { palpable: true }));
    }
  }
  const b = brut.visible && brut.longueur > 0 && brut.largeur > 0 && brut.hauteur > 0
    ? { min: [w.x, w.y, z0 - brut.hauteur], max: [w.x + brut.longueur, w.y + brut.largeur, z0] } : null;
  return { w, dec, z0, obstacles, brut: b };
}

// ---------------------------------------------------------------- vérification du programme
let resultatAvis = [];

function planifier() {
  if (!vue || !calage || machineOccupee()) return;
  const cle = JSON.stringify([gcode.length, etat?.connecte, etat?.machine.mpos, wco(), brut, brides, outil?.id, outil?.diametre, outil?.longueur_sortie, outil?.longueur_coupe, outil?.type, Boolean(etat?.scene), $('#modele3d').value]) + gcode;
  if (cle === cleCalcul) return;
  cleCalcul = cle;
  resultat = null;
  demande++; // un calcul déjà parti ne compte plus
  afficherResultat();
  clearTimeout(minuterie);
  minuterie = setTimeout(calculer, 300);
}

function calculer() {
  segs = []; resultatAvis = [];
  if (!gcode || !etat?.connecte) return afficherResultat();
  const v = volumes();
  const lu = analyserComplet(gcode, { wco: v.w, mpos: etat.machine.mpos });
  segs = lu.segs;
  segs.wco = v.w; segs.total = 0;
  for (const s of segs) segs.total += s.longueur = Math.hypot(s.a.x - s.de.x, s.a.y - s.de.y, s.a.z - s.de.z);
  resultatAvis = lu.avis;
  if (!v.brut) resultatAvis.push('Brut pas dessiné : coche « Brut » dans la vue 3D pour contrôler aussi la matière.');
  else {
    const ecart = v.brut.min[2] - TABLE_Z;
    if (Math.abs(ecart) > 1) resultatAvis.push(`Le dessous du brut est ${Math.abs(ecart).toFixed(1)} mm ${ecart > 0 ? 'au-dessus du' : 'dans le'} martyr : vérifie sa hauteur ou le zéro Z (normal si tu as une cale ou un étau).`);
  }
  worker.postMessage({ id: demande, segs: [...segs], wco: v.w, dec: v.dec, course: COURSE, outil, plateau: calage.plateau, pieces: calage.pieces, obstacles: v.obstacles, brut: v.brut });
}

function bilan() {
  if (!etat?.connecte) return ['', 'Connecte le simulateur (ou la machine) pour vérifier un programme.', ''];
  if (!gcode) return ['', 'Charge un programme : il sera vérifié tout seul.', ''];
  if (!resultat) return ['', 'Vérification en cours…', 'orange'];
  if (resultat.erreur) return ['ko', `Vérification impossible : ${resultat.erreur}`, 'rouge'];
  const graves = resultat.problemes.filter((p) => p.grave).length, autres = resultat.problemes.length - graves;
  if (graves) return ['ko', `${graves} problème${graves > 1 ? 's' : ''} à corriger avant de lancer`, 'rouge'];
  if (autres || resultat.avis.length) return ['attention', autres ? `Aucun choc, ${autres} point${autres > 1 ? 's' : ''} à regarder` : 'Aucun choc trouvé, mais lis les remarques', 'orange'];
  return ['ok', 'Aucun choc, tout reste dans les courses', 'vert'];
}

function afficherResultat() {
  const [classe, texte, couleur] = bilan();
  $('#verifResultat').className = `resultat ${classe}`;
  $('#verifResultat').textContent = texte;
  $('#voyantVerif').className = `voyant ${couleur}`;
  $('#texteVerif').textContent = resultat ? texte : 'Vérification';
  const element = (balise, contenu) => { const x = document.createElement(balise); x.textContent = contenu; return x; };
  $('#verifListe').replaceChildren(...(resultat?.problemes || []).map((p, i) => {
    const li = document.createElement('li');
    li.dataset.i = i;
    li.className = p.grave ? 'grave' : '';
    li.title = 'Voir la machine à cet endroit';
    li.append(element('b', p.titre), element('span', `${p.texte} Ligne ${numeros[p.ligne]}${p.nombre > 1 ? ` et ${p.nombre - 1} autre${p.nombre > 2 ? 's' : ''}` : ''}.`));
    return li;
  }));
  $('#verifAvis').replaceChildren(...(resultat?.avis || []).map((a) => element('li', a)));
}

// Demande confirmation si la vérification a trouvé un problème grave (ou n'est pas finie)
export function peutDemarrer() {
  const graves = resultat?.problemes.filter((p) => p.grave) || [];
  if (resultat && !resultat.erreur && !graves.length) return true;
  montrer('carteSimulation');
  return confirm(graves.length
    ? `La vérification a trouvé :\n${graves.slice(0, 5).map((p) => `• ${p.titre} (ligne ${numeros[p.ligne]})`).join('\n')}\n\nDémarrer quand même ?`
    : 'Le programme n’est pas vérifié. Démarrer quand même ?');
}

// ---------------------------------------------------------------- aperçu et chocs en direct
function apercu(mpos, ligne) {
  vue.apercu(mpos);
  $('#verifRetour').hidden = !mpos;
  $('#verifLigne').textContent = mpos ? `ligne ${numeros[ligne]}` : '—';
  majDirect(etat, mpos);
}

function majDirect(e, position = vue.apercuPos) {
  if (!calage || !e?.connecte) return vue?.majChocs([]);
  const v = volumes();
  mobilesDirect = preparerMobiles(calage.pieces, outil, v.dec);
  const m = position || e.machine.mpos;
  const bati = calage.pieces.filter((p) => p.groupe === '1_bati');
  const obstacles = v.brut ? [...v.obstacles, { nom: 'le brut', brut: true, ...v.brut }] : v.obstacles;
  const chocs = chocsPosition(m, mobilesDirect, obstacles, bati, TABLE_Z);
  vue.majChocs(chocs.flatMap(({ mobile, obstacle }) => {
    const t = translationGroupe(mobile.groupe, m);
    const b = mobile.min ? mobile : { min: [-mobile.cyl[0], -mobile.cyl[0], mobile.cyl[1]], max: [mobile.cyl[0], mobile.cyl[0], mobile.cyl[2]] };
    return [{ min: b.min.map((x, i) => x + t[i]), max: b.max.map((x, i) => x + t[i]) }, { min: obstacle.min, max: obstacle.max }];
  }));
  const texte = [...new Set(chocs.map((c) => `${c.mobile.nom} contre ${c.obstacle.nom}`))];
  $('#alerteChoc').hidden = !texte.length;
  $('#alerteChoc').textContent = texte.length ? `CHOC : ${texte.slice(0, 2).join(' · ')}${texte.length > 2 ? '…' : ''}` : '';
}
