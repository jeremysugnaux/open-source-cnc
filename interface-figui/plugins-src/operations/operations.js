// Plugin FigUI « Opérations » : un formulaire écrit un programme simple, sans logiciel de FAO.
// « Voir » l'enregistre sur la carte SD et l'ouvre dans la vue principale de FigUI. Le plugin ne
// lance jamais rien : c'est « Démarrer », dans FigUI, puis le bouton bleu.

import { OPERATIONS } from '../../../interface/public/operations.js';
import { MATIERES, calculer } from '../../../interface/public/calcul.js';
import { ecrire, mesurer } from './programme.js';

const $ = (id) => document.getElementById(id);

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
});

// ---------------------------------------------------------------- réglages
const reglages = { operation: 'surfacage', outil: { diametre: 6, dents: 2, matiere: 'mdf' }, valeurs: {}, attendre: true };
const CLES_COUPE = ['profondeur', 'passe', 'recouvrement', 'surepaisseur', 'debourrage', 'approche', 'securite', 'vitesse', 'avance', 'plongee'];
let machine = null;
let programme = null; // { texte, resume }, null si un réglage est impossible
let ouvert = null;    // dernier programme envoyé dans FigUI
let envoi = false;

const op = () => OPERATIONS[reglages.operation];
const valeurs = () => (reglages.valeurs[reglages.operation] ??= {});
const valeur = (c) => valeurs()[c.cle] ?? c.defaut;
const visible = (c) => !c.si || c.si.split(' ').includes(valeurs().motif ?? op().champs.find((x) => x.cle === 'motif')?.defaut);

let minuterie = null;
function enregistrer() {
  clearTimeout(minuterie);
  minuterie = setTimeout(() => appeler('setLocalState', { data: reglages }).catch(() => {}), 300);
}

// ---------------------------------------------------------------- formulaire
function champ(c) {
  const label = document.createElement('label');
  label.append(c.label + (c.unite ? ` (${c.unite})` : ''));
  let entree;
  if (c.choix) {
    entree = document.createElement('select');
    entree.append(...Object.entries(c.choix).map(([v, t]) => new Option(t, v)));
  } else entree = Object.assign(document.createElement('input'), c.texte ? { type: 'text' } : { type: 'number', step: 'any' });
  if (c.choix || c.texte) label.className = 'large';
  entree.value = valeur(c);
  entree.oninput = () => {
    valeurs()[c.cle] = c.choix || c.texte ? entree.value : entree.valueAsNumber;
    if (c.cle === 'motif') dessinerFormulaire(); // d'autres champs apparaissent
    maj();
  };
  label.append(entree);
  return label;
}

function dessinerFormulaire() {
  const champs = op().champs.filter(visible);
  const coupe = (c) => CLES_COUPE.includes(c.cle);
  const focus = document.activeElement?.closest('#forme') && 'motif';
  $('forme').replaceChildren(...champs.filter((c) => !coupe(c)).map(champ));
  $('coupe').replaceChildren(...champs.filter(coupe).map(champ));
  $('aide').textContent = op().aide;
  if (focus) $('forme').querySelector('select')?.focus();
}

// ---------------------------------------------------------------- programme et aperçu
const occupee = () => Boolean(machine?.sdFilename) || !/^(Idle|Alarm)/.test(machine?.state ?? '');
// Zéro pièce en coordonnées machine. Inconnu tant que l'origine n'est pas faite.
const wco = () => (machine && !/^(Unknown|Alarm)/.test(machine.state)
  ? { x: machine.mpos.x - machine.wpos.x, y: machine.mpos.y - machine.wpos.y, z: machine.mpos.z - machine.wpos.z } : null);

function calculerProgramme() {
  const p = {};
  for (const c of op().champs) {
    p[c.cle] = valeur(c);
    if (visible(c) && !c.choix && !c.texte && !Number.isFinite(p[c.cle])) throw new Error(`Nombre manquant : ${c.label}`);
  }
  for (const c of ['nx', 'ny', 'n']) if (c in p && !(Number.isInteger(p[c]) && p[c] >= 1 && p[c] <= 500)) throw new Error('Nombre de trous : un entier entre 1 et 500');
  if ('recouvrement' in p && !(p.recouvrement >= 5 && p.recouvrement <= 100)) throw new Error('Pas latéral entre 5 et 100 % du diamètre');
  if ('passe' in p && !(p.passe >= 0.01)) throw new Error('Passe max : au moins 0,01 mm');
  if (!(reglages.outil.diametre > 0)) throw new Error('Diamètre de la fraise manquant');
  return ecrire(reglages.operation, p, { diametre: reglages.outil.diametre }, { attendre: reglages.attendre });
}

const svg = (nom, attributs) => {
  const e = document.createElementNS('http://www.w3.org/2000/svg', nom);
  for (const [k, v] of Object.entries(attributs)) e.setAttribute(k, v);
  return e;
};

function dessinerApercu({ segs, min, max }) {
  const x0 = Math.min(min.x, 0), x1 = Math.max(max.x, 0), y0 = Math.min(min.y, 0), y1 = Math.max(max.y, 0);
  const marge = Math.max(x1 - x0, y1 - y0, 10) * 0.06, axe = marge * 2;
  const chemin = (rapide) => {
    let d = '', x, y;
    for (const s of segs) {
      if (s.rapide !== rapide) continue;
      if (s.de.x !== x || s.de.y !== y) d += `M${s.de.x.toFixed(3)} ${(-s.de.y).toFixed(3)}`;
      d += `L${s.a.x.toFixed(3)} ${(-s.a.y).toFixed(3)}`;
      x = s.a.x; y = s.a.y;
    }
    return d;
  };
  $('apercu').setAttribute('viewBox', `${x0 - marge} ${-y1 - marge} ${x1 - x0 + 2 * marge} ${y1 - y0 + 2 * marge}`);
  $('apercu').replaceChildren(
    svg('path', { class: 'rapide', d: chemin(true) }), svg('path', { class: 'coupe', d: chemin(false) }),
    svg('path', { class: 'axeX', d: `M0 0H${axe}` }), svg('path', { class: 'axeY', d: `M0 0V${-axe}` }));
}

function dire(texte, classe = '') {
  $('etat').className = classe;
  $('etat').textContent = texte;
}

function maj() {
  enregistrer();
  try {
    programme = calculerProgramme();
  } catch (e) {
    programme = null;
    $('apercu').replaceChildren();
    dire(e.message, 'erreur');
    $('voir').disabled = true;
    return;
  }
  mesure = null;
  dessinerApercu(mesurer(programme.texte, null));
  majEtat();
}

let mesure = null; // { cle, dehors } : refaite seulement si le programme ou le zéro pièce change
function majEtat() {
  $('voir').disabled = envoi || !programme || !machine || occupee();
  if (!programme || envoi) return;
  const w = wco(), cle = JSON.stringify(w);
  if (mesure?.cle !== cle) mesure = { cle, dehors: mesurer(programme.texte, w).dehors };
  if (mesure.dehors.length) dire(`Sort de la course : ${mesure.dehors.map((d) => `${d.axe}${d.sens} de ${d.de.toFixed(1)} mm`).join(', ')}. Déplace le zéro pièce ou change les cotes.`, 'attention');
  else if (ouvert === programme.texte) dire(occupee() ? 'Programme en cours.' : 'Ouvert à droite. Vérifie le parcours, puis « Démarrer ».');
  else if (!machine || machine.state === 'Unknown') dire('Pas de liaison avec la machine.', 'attention');
  else if (occupee()) dire('Attends la fin du mouvement pour enregistrer.');
  else if (!w) dire(`${programme.resume}. Course pas contrôlée : fais « Origine » d’abord.`, 'attention');
  else if (reglages.operation === 'texte' && reglages.outil.diametre > (valeurs().hauteur ?? 8) / 5) dire('Lettres illisibles avec une fraise plate de ce diamètre. Prends une fraise en V, ou des lettres plus hautes.', 'attention');
  else dire(programme.resume);
}

function recevoir(s) {
  machine = s;
  majEtat();
}

async function voir() {
  const { texte } = programme;
  const chemin = `/sd/op_${reglages.operation.toLowerCase()}.nc`;
  envoi = true;
  majEtat();
  dire('Enregistrement sur la carte SD…');
  try {
    await appeler('writeFile', { path: chemin, content: texte, fs: 'sd' });
    await appeler('openFile', { path: chemin });
    ouvert = texte;
    envoi = false;
    majEtat();
  } catch (e) {
    envoi = false;
    majEtat();
    dire(`Pas enregistré : ${e.message}`, 'erreur');
  }
}

// ---------------------------------------------------------------- vitesses conseillées
function proposer() {
  const o = reglages.outil;
  const fine = ['texte', 'chanfrein', 'filetage'].includes(reglages.operation); // la passe reste au choix
  const r = calculer({ diametre: o.diametre, dents: o.dents, matiere: o.matiere, passe: ['surfacage', 'contour'].includes(reglages.operation) ? 'detourage' : 'rainure' });
  if (!r) return;
  Object.assign(valeurs(), { vitesse: r.rpm, avance: r.avance, plongee: r.plongee });
  // une passe plus petite que le conseil est gardée
  const passe = op().champs.find((c) => c.cle === 'passe');
  if (passe && !fine) valeurs().passe = Math.min(valeur(passe) || r.ap, r.ap);
  $('conseil').hidden = false;
  $('conseil').textContent = [`Point de départ prudent : ${r.rpm} tr/min, ${r.avance} mm/min${fine ? '' : `, passe de ${r.ap} mm au plus`}.`, r.conseil, ...r.notes].join(' ');
  dessinerFormulaire();
  maj();
}

// ---------------------------------------------------------------- démarrage
async function demarrer() {
  const garde = await appeler('getLocalState').catch(() => null);
  if (garde) {
    Object.assign(reglages.outil, garde.outil);
    reglages.valeurs = garde.valeurs ?? {};
    reglages.attendre = garde.attendre ?? true;
    if (OPERATIONS[garde.operation]) reglages.operation = garde.operation;
  }
  $('operation').append(...Object.entries(OPERATIONS).map(([cle, o]) => new Option(o.nom, cle)));
  $('operation').value = reglages.operation;
  $('operation').onchange = () => { reglages.operation = $('operation').value; $('conseil').hidden = true; dessinerFormulaire(); maj(); };
  $('outil').querySelector('select').append(...Object.entries(MATIERES).map(([cle, m]) => new Option(m.nom, cle)));
  for (const e of $('outil').querySelectorAll('[data-cle]')) {
    e.value = reglages.outil[e.dataset.cle];
    e.oninput = () => { reglages.outil[e.dataset.cle] = e.type === 'number' ? e.valueAsNumber : e.value; $('conseil').hidden = true; maj(); };
  }
  $('calculer').onclick = proposer;
  $('attendre').checked = reglages.attendre;
  $('attendre').onchange = () => { reglages.attendre = $('attendre').checked; maj(); };
  $('voir').onclick = voir;
  dessinerFormulaire();
  maj();
  recevoir(await appeler('getStatus').catch(() => null));
  await appeler('subscribe', { event: 'status' }).catch(() => {});
}
demarrer();
