// Script de la page. Il parle au serveur Node par WebSocket :
//   on envoie des messages { type: 'jog', ... }, le serveur renvoie { type: 'etat' | 'console' | ... }

import { montrer } from './disposition.js'; // en premier : range les panneaux
import { Vue3D } from './vue3d.js';
import { analyser } from './gcode.js';
import { initAtelier, majOutils, majEtatAtelier } from './atelier.js';
import { initArmoire, majArmoire, resumeArmoire } from './armoire.js';
import { initSimulation, majSimulation, programmeSimulation, outilSimulation, brutSimulation, peutDemarrer } from './simulation.js';
import { initListing, chargerListing, majListing } from './listing.js';

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => [...document.querySelectorAll(sel)];

let ws;
let etat = null;
const vue = new Vue3D($('#vue3d'));
let ongletPalpage = 'zeroZPlaque';
let coin = 'AG';

// ---------------------------------------------------------------- connexion au serveur
function ouvrirWebSocket() {
  ws = new WebSocket(`ws://${location.host}`);
  ws.onopen = () => { envoyer({ type: 'ports' }); envoyer({ type: 'reglagesPalpage' }); };
  ws.onclose = () => { $('#badge').textContent = 'Serveur arrêté'; setTimeout(ouvrirWebSocket, 2000); };
  ws.onmessage = (e) => {
    const m = JSON.parse(e.data);
    if (m.type === 'etat') afficherEtat(m);
    else if (m.type === 'console') ajouterConsole(m.sens, m.texte);
    else if (m.type === 'ports') afficherPorts(m.liste);
    else if (m.type === 'reglagesPalpage') remplirReglages(m.reglages);
    else if (m.type === 'outils') { majOutils(m); outilSimulation(m); }
    else if (m.type === 'programme') {
      // Programme chargé sur le serveur (par cet onglet ou un autre) : on affiche toujours celui-là
      $('#nomFichier').textContent = m.nom;
      vue.majProgramme(analyser(m.gcode));
      chargerListing(m.gcode, m.nom);
      programmeSimulation(m.gcode);
    }
    else if (m.type === 'palpageResultat') {
      const r = $('#resultatPalpage');
      r.textContent = m.texte;
      r.className = `resultat ${m.ok ? 'ok' : 'ko'}`;
    }
  };
}
const envoyer = (m) => ws?.readyState === 1 && ws.send(JSON.stringify(m));

function afficherPorts(liste) {
  const choix = $('#port').value;
  $('#port').innerHTML = liste.map((p) => `<option value="${p.chemin}">${p.nom}</option>`).join('');
  if (liste.some((p) => p.chemin === choix)) $('#port').value = choix;
}

// ---------------------------------------------------------------- affichage de l'état
function afficherEtat(e) {
  etat = e;
  const m = e.machine;
  const badge = $('#badge');
  badge.textContent = e.routine ? `Palpage…` : m.etat;
  badge.className = `badge ${m.etat.split(':')[0]}`;
  $('#avertissement').hidden = !e.connecte || e.port === 'simulateur';

  for (const a of ['x', 'y', 'z']) {
    $(`#w${a}`).textContent = m.wpos[a].toFixed(3);
    $(`#m${a}`).textContent = m.mpos[a].toFixed(3);
  }
  $('#avance').textContent = Math.round(m.avance);
  $('#vitesseBroche').textContent = Math.round(m.broche);
  $('#voyantPalpeur').classList.toggle('allume', (m.entrees || '').includes('P'));

  $('#connecter').textContent = e.connecte ? 'Déconnecter' : 'Connecter';
  $('#port').disabled = e.connecte;

  const t = e.travail;
  $('#progression').max = Math.max(t.total, 1);
  $('#progression').value = t.faites;
  $('#texteProgression').textContent = t.total
    ? `${t.faites} / ${t.total} lignes${t.erreur ? ` · ${t.erreur}` : ''}`
    : '';

  // Boutons actifs selon la situation
  const libre = e.connecte && !t.enCours && !e.routine;
  const pret = libre && m.etat === 'Idle';
  for (const b of $$('[data-jog], [data-zero], #leverZ, #allerZero, #brocheMarche, #brocheArret, #formCommande button')) b.disabled = !libre;
  $('#lancerPalpage').disabled = !pret;
  $('#arreterPalpage').disabled = !e.routine;
  $('#demarrer').disabled = !pret || !t.total;
  $('#pause').disabled = !t.enCours || t.enPause;
  $('#reprendre').disabled = !t.enPause;
  $('#arreter').disabled = !t.enCours;
  for (const id of ['#deverrouiller', '#origine', '#reset', '#stopJog']) $(id).disabled = !e.connecte;

  vue.majPosition(m.mpos, m.wpos);
  vue.majUsinage(m, t);
  vue.majAvancement(t.enCours || t.faites ? t.faites : 0);
  vue.majSimulateur(e.scene);
  majEtatAtelier(e);
  majArmoire(e);
  majListing(e);
  majSimulation(e);
  majBandeau(e);

  // Overrides : on n'écrase pas le curseur pendant que l'utilisateur le tient
  for (const [cle, id] of [['avance', 'ovAvance'], ['broche', 'ovBroche']]) {
    const v = m.ov?.[cle] ?? 100;
    const curseur = $(`#${id}`);
    if (Date.now() - Number(curseur.dataset.touche || 0) < 1000) continue; // l'utilisateur vient de le bouger
    curseur.value = v;
    $(`#${id}Val`).textContent = `${v} %`;
  }
  for (const b of $$('[data-rapide]')) b.classList.toggle('actif', Number(b.dataset.rapide) === (m.ov?.rapide ?? 100));
  for (const b of $$('#overrides input, #overrides button')) b.disabled = !e.connecte;
}

// Bandeau du haut et barre du bas
function majBandeau(e) {
  const m = e.machine, t = e.travail;
  $('#bandeauProgramme').textContent = t.nom || '—';
  $('#bandeauLigne').textContent = t.total ? `${t.faites} / ${t.total}` : '—';
  $('#bandeauBroche').textContent = Math.round(m.broche);
  const enPause = m.etat.startsWith('Hold') || m.etat.startsWith('Door');
  $('#bandeauPause').textContent = enPause ? '▶ Reprendre' : '❚❚ Pause';
  $('#bandeauPause').disabled = !e.connecte;
  $('#bandeauArret').disabled = !e.connecte;

  const sim = e.port === 'simulateur';
  $('#voyantConnexion').className = `voyant ${e.connecte ? (sim ? 'orange' : 'vert') : 'rouge'}`;
  $('#texteConnexion').textContent = e.connecte ? (sim ? 'Simulateur (aucune machine)' : `Machine sur ${e.port}`) : 'Déconnecté';
  const pins = m.entrees || '';
  $('#voyantPalpeurPied').className = `voyant ${pins.includes('P') ? 'orange' : e.connecte ? 'vert' : ''}`;
  const fdc = [...'XYZ'].filter((a) => pins.includes(a)).join(' ');
  $('#voyantFdc').className = `voyant ${fdc ? 'rouge' : e.connecte ? 'vert' : ''}`;
  $('#texteFdc').textContent = fdc;
  const armoire = resumeArmoire(e);
  $('#voyantArmoire').className = `voyant ${armoire.couleur}`;
  $('#texteArmoire').textContent = armoire.texte;
  $('#piedOv').textContent = `Avance ${m.ov?.avance ?? 100} % · Broche ${m.ov?.broche ?? 100} % · Rapides ${m.ov?.rapide ?? 100} %`;
}

$('#piedVerif').onclick = () => montrer('carteSimulation');
$('#piedArmoire').onclick = () => montrer('carteArmoire');
$('#bandeauPause').onclick = () => {
  const enPause = /^(Hold|Door)/.test(etat?.machine.etat || '');
  envoyer({ type: 'tempsReel', cmd: enPause ? 'reprise' : 'pause' });
};
$('#bandeauArret').onclick = () => envoyer({ type: 'arreter' });

function ajouterConsole(sens, texte) {
  const c = $('#console');
  const ligne = document.createElement('div');
  ligne.className = sens;
  ligne.textContent = (sens === 'out' ? '> ' : '') + texte;
  c.appendChild(ligne);
  while (c.childElementCount > 500) c.firstChild.remove();
  c.scrollTop = c.scrollHeight;
}

// ---------------------------------------------------------------- en-tête
$('#rafraichir').onclick = () => envoyer({ type: 'ports' });
$('#connecter').onclick = () => {
  if (etat?.connecte) return envoyer({ type: 'deconnecter' });
  const port = $('#port').value;
  if (port !== 'simulateur' && !confirm(`Connecter la machine RÉELLE sur ${port} ?\nVérifie que la zone de travail est dégagée.`)) return;
  envoyer({ type: 'connecter', port });
};
$('#deverrouiller').onclick = () => envoyer({ type: 'commande', ligne: '$X' });
$('#origine').onclick = () => envoyer({ type: 'commande', ligne: '$H' });
$('#reset').onclick = () => envoyer({ type: 'tempsReel', cmd: 'reset' });

// ---------------------------------------------------------------- position et jog
for (const b of $$('[data-zero]')) b.onclick = () => envoyer({ type: 'zero', axes: b.dataset.zero });
$('#leverZ').onclick = () => envoyer({ type: 'commande', ligne: 'G53 G0 Z-5' });
$('#allerZero').onclick = () => envoyer({ type: 'commande', ligne: 'G90 G0 X0 Y0' });

const continu = () => $('#pas').value === 'continu';

// Jog par pas : un clic = un déplacement de la valeur du pas
function jog(axe, sens) {
  const distance = sens * Number($('#pas').value);
  envoyer({ type: 'jog', axe, distance, avance: Number($('#avanceJog').value) });
}

// Jog continu : l'axe bouge tant que le bouton (ou la touche) est tenu.
// Pendant l'appui, on envoie un « maintien » toutes les 150 ms : si la page se fige ou si
// la liaison tombe, le serveur arrête le jog tout seul au bout de 0,5 s.
let jogTenu = null; // { axe, sens, minuterie }
function debutJogContinu(axe, sens) {
  if (jogTenu) finJogContinu();
  envoyer({ type: 'jogContinu', axe, sens, avance: Number($('#avanceJog').value) });
  jogTenu = { axe, sens, minuterie: setInterval(() => envoyer({ type: 'jogContinuMaintien' }), 150) };
}
function finJogContinu() {
  if (!jogTenu) return;
  clearInterval(jogTenu.minuterie);
  jogTenu = null;
  envoyer({ type: 'jogContinuStop' });
}

for (const b of $$('[data-jog]')) {
  const axe = b.dataset.jog[0], sens = b.dataset.jog[1] === '+' ? 1 : -1;
  b.onclick = () => { if (!continu()) jog(axe, sens); };
  b.onpointerdown = (e) => {
    if (!continu() || b.disabled) return;
    b.setPointerCapture(e.pointerId); // on reçoit le relâchement même si le doigt glisse hors du bouton
    debutJogContinu(axe, sens);
  };
  b.onpointerup = b.onpointercancel = b.onlostpointercapture = () => finJogContinu();
}
$('#stopJog').onclick = () => { finJogContinu(); envoyer({ type: 'tempsReel', cmd: 'annulerJog' }); };
window.addEventListener('blur', finJogContinu);
document.addEventListener('visibilitychange', () => { if (document.hidden) finJogContinu(); });

const TOUCHES = { ArrowLeft: ['X', -1], ArrowRight: ['X', 1], ArrowUp: ['Y', 1], ArrowDown: ['Y', -1], PageUp: ['Z', 1], PageDown: ['Z', -1] };
document.addEventListener('keydown', (e) => {
  if (['INPUT', 'SELECT', 'TEXTAREA'].includes(document.activeElement.tagName)) return;
  if (e.key === 'Escape') { finJogContinu(); envoyer({ type: 'tempsReel', cmd: 'annulerJog' }); return; }
  if (!etat?.connecte || etat.travail.enCours || etat.routine) return;
  const t = TOUCHES[e.key];
  if (!t) return;
  e.preventDefault();
  if (!continu()) return jog(...t);
  if (e.repeat) return; // la touche reste enfoncée : le jog continue déjà
  debutJogContinu(...t);
});
document.addEventListener('keyup', (e) => {
  const t = TOUCHES[e.key];
  if (t && jogTenu && jogTenu.axe === t[0] && jogTenu.sens === t[1]) finJogContinu();
});

// ---------------------------------------------------------------- broche
$('#brocheMarche').onclick = () => envoyer({ type: 'broche', marche: true, vitesse: Number($('#consigneBroche').value) });
$('#brocheArret').onclick = () => envoyer({ type: 'broche', marche: false });

// ---------------------------------------------------------------- palpage
for (const b of $$('[data-onglet]')) {
  b.onclick = () => {
    ongletPalpage = b.dataset.onglet;
    for (const x of $$('[data-onglet]')) x.classList.toggle('actif', x === b);
    for (const p of $$('[data-panneau]')) p.hidden = p.dataset.panneau !== ongletPalpage;
    $('#resultatPalpage').textContent = '';
  };
}
for (const b of $$('[data-coin]')) {
  b.onclick = () => {
    coin = b.dataset.coin;
    for (const x of $$('[data-coin]')) x.classList.toggle('actif', x === b);
  };
}

const CLE_REGLAGES = 'cnc.reglagesPalpage';
function remplirReglages(defauts) {
  const sauves = JSON.parse(localStorage.getItem(CLE_REGLAGES) || '{}');
  for (const champ of $$('[data-reglage]')) {
    const cle = champ.dataset.reglage;
    champ.value = sauves[cle] ?? defauts[cle];
    champ.onchange = () => {
      const r = JSON.parse(localStorage.getItem(CLE_REGLAGES) || '{}');
      r[cle] = Number(champ.value);
      localStorage.setItem(CLE_REGLAGES, JSON.stringify(r)); // retenu pour la prochaine fois
    };
  }
}

$('#lancerPalpage').onclick = () => {
  const reglages = { coin };
  for (const champ of $$('[data-reglage]')) reglages[champ.dataset.reglage] = Number(champ.value);
  $('#resultatPalpage').textContent = 'Palpage en cours…';
  $('#resultatPalpage').className = 'resultat';
  envoyer({ type: 'palpage', routine: ongletPalpage, reglages });
};
$('#arreterPalpage').onclick = () => envoyer({ type: 'arreter' });

// ---------------------------------------------------------------- G-code
$('#fichier').onchange = async (e) => {
  const fichier = e.target.files[0];
  if (!fichier) return;
  chargerProgramme(fichier.name, await fichier.text());
};

// Charge un programme (fichier ou opération générée) : vue 3D + envoi au serveur
function chargerProgramme(nom, texte) {
  $('#nomFichier').textContent = nom;
  vue.majProgramme(analyser(texte));
  montrer('carte3d');
  vue.vue('programme');
  envoyer({ type: 'charger', nom, gcode: texte });
}
initAtelier({ envoyer, charger: chargerProgramme });
initArmoire({ envoyer });
initListing({ envoyer, charger: chargerProgramme });
initSimulation({ envoyer, vue });
$('#demarrer').onclick = () => { if (peutDemarrer()) envoyer({ type: 'demarrer' }); };
$('#pause').onclick = () => envoyer({ type: 'pause' });
$('#reprendre').onclick = () => envoyer({ type: 'reprendre' });
$('#arreter').onclick = () => envoyer({ type: 'arreter' });

$('#formCommande').onsubmit = (e) => {
  e.preventDefault();
  envoyer({ type: 'commande', ligne: $('#commande').value });
  $('#commande').select();
};

// ---------------------------------------------------------------- réglages en direct
for (const [id, quoi] of [['ovAvance', 'avance'], ['ovBroche', 'broche']]) {
  const curseur = $(`#${id}`);
  let minuterie = null;
  curseur.oninput = () => {
    const valeur = Number(curseur.value);
    curseur.dataset.touche = Date.now(); // évite que l'affichage remette l'ancienne valeur
    $(`#${id}Val`).textContent = `${valeur} %`;
    clearTimeout(minuterie); // on envoie quand le curseur s'arrête 150 ms
    minuterie = setTimeout(() => envoyer({ type: 'override', quoi, valeur }), 150);
  };
}
for (const b of $$('[data-raz]')) b.onclick = (e) => { e.preventDefault(); envoyer({ type: 'override', quoi: b.dataset.raz, valeur: 100 }); };
for (const b of $$('[data-rapide]')) b.onclick = () => envoyer({ type: 'override', quoi: 'rapide', valeur: Number(b.dataset.rapide) });

// ---------------------------------------------------------------- vue 3D
for (const b of $$('[data-vue]')) b.onclick = () => vue.vue(b.dataset.vue);
$('#effacerTrace').onclick = () => vue.effacerTrace();
// Cases à cocher de la vue, gardées d'une fois à l'autre
for (const [id, cle, appliquer] of [
  ['#fraiseSeule', 'cnc.fraiseSeule', (oui) => vue.montrerFraiseSeule(oui)],
  ['#parcoursVisible', 'cnc.parcours', (oui) => vue.montrerParcours(oui)],
]) {
  const memo = localStorage.getItem(cle);
  if (memo !== null) $(id).checked = memo === '1';
  appliquer($(id).checked);
  $(id).onchange = () => {
    localStorage.setItem(cle, $(id).checked ? '1' : '0');
    appliquer($(id).checked);
    if (id === '#fraiseSeule') vue.vue($(id).checked ? 'programme' : 'iso');
  };
}

const CLE_BRUT = 'cnc.brut';
const brut = { visible: false, longueur: 100, largeur: 80, hauteur: 20, ...JSON.parse(localStorage.getItem(CLE_BRUT) || '{}') };
$('#brutVisible').checked = brut.visible;
$('#brutL').value = brut.longueur; $('#brutW').value = brut.largeur; $('#brutH').value = brut.hauteur;
function majBrut() {
  Object.assign(brut, { visible: $('#brutVisible').checked, longueur: Number($('#brutL').value), largeur: Number($('#brutW').value), hauteur: Number($('#brutH').value) });
  localStorage.setItem(CLE_BRUT, JSON.stringify(brut));
  vue.majBrut(brut);
  brutSimulation(brut);
}
for (const id of ['#brutVisible', '#brutL', '#brutW', '#brutH']) $(id).onchange = majBrut;
$('#brutNeuf').onclick = () => vue.majBrut(brut);
vue.majBrut(brut);
brutSimulation(brut);

ouvrirWebSocket();
