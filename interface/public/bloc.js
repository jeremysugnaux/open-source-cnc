// Bloc de matière : bouton « Ajouter un bloc » dans la vue 3D, trois cotes, déplacement à la souris.
// Sur le simulateur, le bloc est posé sur le martyr et le zéro pièce est mis tout seul à son coin avant gauche, dessus.
// Sur la vraie machine, on ne touche JAMAIS au zéro pièce ici : il se fait en palpant.

import { TABLE_Z } from './machine.js';

const $ = (sel) => document.querySelector(sel);
const CLE = 'cnc.brut';
const CENTRE = { x: -265, y: -250 }; // milieu de la partie du martyr que l'outil atteint (machine)

const DEGAGEMENT = 10; // mm à garder entre le dessus du bloc et la fraise relevée

const bloc = { visible: false, longueur: 100, largeur: 80, hauteur: 20, x: null, y: null, ...JSON.parse(localStorage.getItem(CLE) || '{}') };
let envoyer = () => {}, vue = null, change = () => {};
let etat = null;
let ouvert = false;
let attente = null;     // position demandée, pas encore confirmée : { x, y, z, envoi }
let programmeUsine = null;

export function initBloc(options) {
  ({ envoyer, vue, change } = options);
  $('#blocAjouter').onclick = () => {
    adapterAuProgramme();
    bloc.visible = true;
    ouvert = true;
    enregistrer();
    centrer();
  };
  $('#blocModifier').onclick = () => { ouvert = true; afficher(); };
  $('#blocFermer').onclick = () => { ouvert = false; afficher(); };
  $('#blocRetirer').onclick = () => { bloc.visible = ouvert = false; attente = null; vue.placerBloc(null); enregistrer(); };
  $('#blocCentrer').onclick = centrer;
  $('#blocNeuf').onclick = () => vue.majBrut(bloc);
  $('#blocProgramme').onclick = () => { if (adapterAuProgramme()) { enregistrer(); poser(bloc.x, bloc.y); } };
  for (const [id, cle] of [['#brutL', 'longueur'], ['#brutW', 'largeur'], ['#brutH', 'hauteur']]) {
    $(id).onchange = () => {
      const v = Number($(id).value);
      if (v > 0) bloc[cle] = v;
      enregistrer();
      poser(bloc.x, bloc.y); // reste posé sur le martyr si l'épaisseur change
    };
  }
  vue.surDeplacementBloc({ limiter, fin: poser });
  enregistrer();
}

function enregistrer() {
  localStorage.setItem(CLE, JSON.stringify(bloc));
  vue.majBrut(bloc);
  change(bloc);
  afficher();
}

const simulateur = () => etat?.port === 'simulateur' || !etat?.connecte;
const epaisseurMax = () => Math.floor(-TABLE_Z - vue.dec - DEGAGEMENT); // selon la longueur de l'outil monté
const libre = () => simulateur() && !etat?.travail.enCours && !etat?.routine && (!etat?.connecte || etat.machine.etat === 'Idle');

function afficher() {
  $('#blocAjouter').hidden = bloc.visible;
  $('#blocModifier').hidden = !bloc.visible || ouvert;
  $('#blocModifier').textContent = `Bloc ${bloc.longueur} × ${bloc.largeur} × ${bloc.hauteur} mm`;
  $('#blocPanneau').hidden = !bloc.visible || !ouvert;
  for (const [id, cle] of [['#brutL', 'longueur'], ['#brutW', 'largeur'], ['#brutH', 'hauteur']]) if (document.activeElement !== $(id)) $(id).value = bloc[cle];
  $('#blocProgramme').hidden = !vue.etendueCoupe();
  $('#blocCentrer').hidden = !simulateur();
  for (const id of ['#blocCentrer', '#blocProgramme', '#brutL', '#brutW', '#brutH', '#blocNeuf', '#blocRetirer']) $(id).disabled = Boolean(etat?.travail.enCours);
  const tropHaut = bloc.hauteur > epaisseurMax();
  $('#blocAide').classList.toggle('alerte', tropHaut);
  $('#blocModifier').classList.toggle('alerte', tropHaut);
  $('#blocAide').textContent = tropHaut ? `Trop épais : la fraise ne passe plus au-dessus. Maximum ${epaisseurMax()} mm avec cet outil.`
    : !simulateur() ? 'Vraie machine : le bloc est dessiné au zéro pièce. Pour le placer, palpe la pièce.'
    : etat?.machine.etat === 'Alarm' ? 'Clique d’abord sur « Origine », en haut.'
    : libre() ? 'Glisse le bloc avec la souris pour le déplacer.' : 'Le bloc se déplace quand la machine est arrêtée.';
  vue.blocDeplacable = bloc.visible && ouvert && libre();
}

// Assez grand pour tout ce que le programme coupe, avec 5 mm autour. Faux s'il n'y a pas de programme.
function adapterAuProgramme() {
  const e = vue.etendueCoupe();
  if (!e) return false;
  const arrondi = (v) => Math.max(10, Math.ceil((v + 5) / 5) * 5);
  Object.assign(bloc, { longueur: arrondi(e.x), largeur: arrondi(e.y), hauteur: Math.max(bloc.hauteur, Math.ceil(e.profondeur + 2)) });
  return true;
}

function centrer() { poser(CENTRE.x - bloc.longueur / 2, CENTRE.y - bloc.largeur / 2); }

// Coin avant gauche : au pas de 5 mm, sans dépasser du martyr
function limiter(x, y) {
  const m = vue.calage?.plateau[0];
  const borne = (v, taille, k) => {
    v = Math.round(v / 5) * 5;
    if (!m) return v;
    const lo = m.min[k], hi = m.max[k] - taille;
    return hi < lo ? (lo + hi) / 2 : Math.min(hi, Math.max(lo, v));
  };
  return [borne(x, bloc.longueur, 0), borne(y, bloc.largeur, 1)];
}

function poser(x, y) {
  if (!simulateur() || x === null || x === undefined) return;
  [bloc.x, bloc.y] = limiter(x, y);
  localStorage.setItem(CLE, JSON.stringify(bloc));
  attente = { x: bloc.x, y: bloc.y, z: TABLE_Z + bloc.hauteur + vue.dec, envoi: null };
  vue.placerBloc(attente);
  envoyerPosition();
}

function envoyerPosition() {
  if (!attente || attente.envoi || !etat?.connecte || !libre()) return;
  attente.envoi = performance.now();
  envoyer({ type: 'commande', ligne: `G10 L2 P1 X${attente.x.toFixed(3)} Y${attente.y.toFixed(3)} Z${attente.z.toFixed(3)}` });
}

export function majBloc(e) {
  const arrive = e.connecte && !etat?.connecte;
  etat = e;
  const { mpos: m, wpos: w } = e.machine;
  if (e.connecte && e.port !== 'simulateur') { if (attente) { attente = null; vue.placerBloc(null); } } // jamais sur la vraie machine
  else if (attente?.envoi) {
    // confirmé par la machine, ou refusé : dans les deux cas on montre la position réelle
    const fait = ['x', 'y', 'z'].every((a) => Math.abs(m[a] - w[a] - attente[a]) < 0.01);
    if (fait || performance.now() - attente.envoi > 2000) { attente = null; vue.placerBloc(null); }
  } else if (attente) envoyerPosition();
  else if (arrive && bloc.visible && ['x', 'y', 'z'].every((a) => Math.abs(m[a] - w[a]) < 0.01)) {
    // simulateur tout neuf, sans zéro pièce : on repose le bloc où il était
    if (bloc.x === null) centrer(); else poser(bloc.x, bloc.y);
  }
  afficher();
}

export function programmeBloc() { afficher(); }

// Relancer le même programme sur le simulateur : on repart d'un bloc neuf
export function blocAvantDepart(programme) {
  if (etat?.port !== 'simulateur' || !bloc.visible) return;
  if (programme === programmeUsine) vue.majBrut(bloc);
  programmeUsine = programme;
}
