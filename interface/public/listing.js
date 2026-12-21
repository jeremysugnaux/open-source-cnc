// Panneau « G-code » : le programme chargé, ligne par ligne, comme l'écran programme d'une
// commande numérique. La ligne en cours est surlignée et la liste défile toute seule.
//
// Le serveur compte les lignes « utiles » (sans commentaires ni lignes vides, voir nettoyerGcode
// dans server.js). Ici on affiche le fichier d'origine, commentaires compris, et on fait la
// correspondance entre les deux numérotations.
//
// La liste n'affiche que les lignes visibles (un programme peut faire 100 000 lignes).

const $ = (sel) => document.querySelector(sel);
const HAUTEUR = 20; // px par ligne, doit correspondre à .ligneGcode dans style.css

let lignes = [];        // texte d'origine
let utile = [];         // index d'origine de la k-ième ligne utile
let rangUtile = [];     // pour chaque ligne d'origine : son rang utile (ou -1)
let enCours = -1;       // index d'origine de la ligne en cours
let faites = 0;         // nombre de lignes utiles terminées
let dernierDefilementManuel = 0;
let zone, contenu;
let selection = -1;     // index d'origine de la ligne cliquée (pour « Démarrer à la ligne »)
let texteCharge = '';
let nomCharge = 'programme.nc';
let occupe = false;     // un programme tourne : pas d'édition, pas de départ à la ligne
let options = {};

const nettoyer = (l) => l.replace(/\(.*?\)/g, '').replace(/;.*$/, '').trim();

export function initListing(opts) {
  options = opts; // { charger(nom, texte), envoyer(msg) }
  zone = $('#listeGcode');
  contenu = document.createElement('div');
  contenu.className = 'contenuGcode';
  zone.appendChild(contenu);
  zone.addEventListener('scroll', dessiner);
  // Molette ou glisser : on laisse l'utilisateur regarder ailleurs pendant 5 s
  for (const ev of ['wheel', 'touchmove', 'mousedown']) zone.addEventListener(ev, () => { dernierDefilementManuel = Date.now(); }, { passive: true });
  new ResizeObserver(dessiner).observe(zone);
  $('#suivreLigne').onclick = () => { dernierDefilementManuel = 0; suivre(true); };
  contenu.addEventListener('click', (e) => {
    const div = e.target.closest('.ligneGcode');
    if (!div) return;
    selection = Number(div.dataset.i);
    dessiner();
    majBoutons();
  });

  // Édition
  $('#modifierGcode').onclick = () => {
    if (occupe) return;
    $('#texteGcode').value = texteCharge;
    $('#listeGcode').hidden = true;
    $('#editeurGcode').hidden = false;
    majBoutons();
    // place le curseur sur la ligne sélectionnée
    if (selection >= 0) {
      const pos = lignes.slice(0, selection).reduce((n, l) => n + l.length + 1, 0);
      const t = $('#texteGcode');
      t.focus();
      t.setSelectionRange(pos, pos);
      t.scrollTop = Math.max(0, selection * 18 - t.clientHeight / 3);
    }
  };
  $('#annulerGcode').onclick = fermerEditeur;
  $('#appliquerGcode').onclick = () => {
    if (occupe) return;
    const nom = /modifié/.test(nomCharge) ? nomCharge : nomCharge.replace(/(\.[^.]*)?$/, ' (modifié)$1');
    options.charger(nom, $('#texteGcode').value);
    fermerEditeur();
  };
  $('#telechargerGcode').onclick = () => {
    const lien = document.createElement('a');
    lien.href = URL.createObjectURL(new Blob([$('#texteGcode').value], { type: 'text/plain' }));
    lien.download = nomCharge.replace(/ \(modifié\)/, '');
    lien.click();
    URL.revokeObjectURL(lien.href);
  };

  // Départ au milieu du programme
  $('#departLigne').onclick = () => {
    const k = rangDepuis(selection);
    if (k < 0 || occupe) return;
    const ok = confirm(`Démarrer au bloc de la ligne ${utile[k] + 1} ?\n\n`
      + "La machine va : monter Z en haut, aller en X/Y au-dessus du point de reprise, lancer la broche si elle tournait à cet endroit, descendre lentement, puis continuer le programme.\n\n"
      + "Vérifie avant : le bon outil est monté, le zéro pièce n'a pas changé, rien ne gêne entre le haut et la pièce. Main sur l'arrêt d'urgence.");
    if (ok) options.envoyer({ type: 'demarrer', ligneDepart: k });
  };
  majBoutons();
}

function fermerEditeur() {
  $('#editeurGcode').hidden = true;
  $('#listeGcode').hidden = false;
  majBoutons();
  dessiner();
}

// Rang utile de la ligne d'origine i (si c'est un commentaire : la ligne utile suivante)
function rangDepuis(i) {
  if (i < 0) return -1;
  for (let j = i; j < lignes.length; j++) if (rangUtile[j] >= 0) return rangUtile[j];
  return -1;
}

function majBoutons() {
  const edition = !$('#editeurGcode').hidden;
  $('#modifierGcode').disabled = occupe || edition || !options.charger;
  $('#appliquerGcode').disabled = occupe;
  $('#departLigne').disabled = occupe || edition || !options.pret || rangDepuis(selection) <= 0;
  $('#departLigne').textContent = selection >= 0 ? `Démarrer à la ligne ${selection + 1}` : 'Démarrer à la ligne…';
}

export function chargerListing(texte, nom) {
  texteCharge = String(texte);
  if (nom) nomCharge = nom;
  selection = -1;
  lignes = String(texte).split(/\r?\n/);
  if (lignes.length && lignes[lignes.length - 1] === '') lignes.pop();
  utile = []; rangUtile = new Array(lignes.length).fill(-1);
  lignes.forEach((l, i) => {
    const n = nettoyer(l);
    if (n && n !== '%') { rangUtile[i] = utile.length; utile.push(i); }
  });
  enCours = -1; faites = 0;
  contenu.style.height = `${lignes.length * HAUTEUR}px`;
  zone.scrollTop = 0;
  dessiner();
  majBoutons();
}

// e = état complet envoyé par le serveur
export function majListing(e) {
  const t = e.travail;
  occupe = t.enCours || !!e.routine;
  options.pret = e.connecte && e.machine.etat === 'Idle' && !occupe;
  if (occupe && !$('#editeurGcode').hidden) fermerEditeur(); // un programme démarre : on referme l'éditeur
  majBoutons();
  if (!lignes.length) return;
  faites = t.faites;
  // La ligne en cours : la dernière acceptée par FluidNC pendant l'usinage
  // (FluidNC répond « ok » quand la ligne entre dans sa file : le mouvement réel a un peu de retard).
  const k = t.enCours || t.faites ? Math.min(Math.max(t.faites - 1, 0), utile.length - 1) : -1;
  const nouveau = k >= 0 ? utile[k] : -1;
  $('#infoGcode').textContent = t.total
    ? `Ligne ${nouveau >= 0 ? nouveau + 1 : '—'} / ${lignes.length} · ${t.faites} / ${t.total} blocs faits${t.erreur ? ' · arrêté sur erreur' : ''}`
    : '';
  if (nouveau !== enCours) { enCours = nouveau; suivre(false); dessiner(); }
}

function suivre(force) {
  if (enCours < 0) return;
  if (!force && Date.now() - dernierDefilementManuel < 5000) return;
  // la ligne en cours au tiers de la hauteur, comme sur une commande numérique
  zone.scrollTop = Math.max(0, enCours * HAUTEUR - zone.clientHeight / 3);
}

function dessiner() {
  if (!contenu) return;
  const debut = Math.max(0, Math.floor(zone.scrollTop / HAUTEUR) - 5);
  const fin = Math.min(lignes.length, Math.ceil((zone.scrollTop + zone.clientHeight) / HAUTEUR) + 5);
  const largeurNum = String(lignes.length).length;
  const frag = document.createDocumentFragment();
  for (let i = debut; i < fin; i++) {
    const div = document.createElement('div');
    const rang = rangUtile[i];
    let classe = 'ligneGcode';
    if (i === enCours) classe += ' enCours';
    else if (rang >= 0 && rang < faites - 1) classe += ' faite';
    if (i === selection) classe += ' selection';
    if (rang < 0) classe += ' commentaire';
    div.className = classe;
    div.style.top = `${i * HAUTEUR}px`;
    div.dataset.i = i;
    const num = document.createElement('span');
    num.className = 'num';
    num.textContent = String(i + 1).padStart(largeurNum, ' ');
    const code = document.createElement('span');
    code.textContent = lignes[i];
    div.append(num, code);
    frag.appendChild(div);
  }
  contenu.replaceChildren(frag);
}
