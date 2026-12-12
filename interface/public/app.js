// Script de la page. Il parle au serveur Node par WebSocket :
//   on envoie des messages { type: 'jog', ... }, le serveur renvoie { type: 'etat' | 'console' | ... }

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => [...document.querySelectorAll(sel)];

let ws;
let etat = null;
let trajet = [];       // segments de l'aperçu G-code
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

  dessinerApercu();
}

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

function jog(axe, sens) {
  const distance = sens * Number($('#pas').value);
  envoyer({ type: 'jog', axe, distance, avance: Number($('#avanceJog').value) });
}
for (const b of $$('[data-jog]')) b.onclick = () => jog(b.dataset.jog[0], b.dataset.jog[1] === '+' ? 1 : -1);
$('#stopJog').onclick = () => envoyer({ type: 'tempsReel', cmd: 'annulerJog' });

document.addEventListener('keydown', (e) => {
  if (['INPUT', 'SELECT', 'TEXTAREA'].includes(document.activeElement.tagName)) return;
  if (!etat?.connecte || etat.travail.enCours || etat.routine) return;
  const touches = { ArrowLeft: ['X', -1], ArrowRight: ['X', 1], ArrowUp: ['Y', 1], ArrowDown: ['Y', -1], PageUp: ['Z', 1], PageDown: ['Z', -1] };
  const t = touches[e.key];
  if (t) { e.preventDefault(); jog(...t); }
  if (e.key === 'Escape') envoyer({ type: 'tempsReel', cmd: 'annulerJog' });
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
  const texte = await fichier.text();
  $('#nomFichier').textContent = fichier.name;
  trajet = analyserTrajet(texte);
  envoyer({ type: 'charger', nom: fichier.name, gcode: texte });
  dessinerApercu();
};
$('#demarrer').onclick = () => envoyer({ type: 'demarrer' });
$('#pause').onclick = () => envoyer({ type: 'pause' });
$('#reprendre').onclick = () => envoyer({ type: 'reprendre' });
$('#arreter').onclick = () => envoyer({ type: 'arreter' });

$('#formCommande').onsubmit = (e) => {
  e.preventDefault();
  envoyer({ type: 'commande', ligne: $('#commande').value });
  $('#commande').select();
};

// ---------------------------------------------------------------- aperçu (vue de dessus)
// Lecture simple : G0/G1 en lignes droites, G2/G3 dessinés par leur point d'arrivée.
function analyserTrajet(texte) {
  const segs = [];
  let pos = { x: 0, y: 0 }, absolu = true, mode = 0;
  for (const brut of texte.split(/\r?\n/)) {
    const l = brut.replace(/\(.*?\)/g, '').replace(/;.*$/, '').toUpperCase();
    const mots = [...l.matchAll(/([GXY])\s*([-+]?\d*\.?\d+)/g)];
    let fin = { ...pos }, bouge = false;
    for (const [, lettre, v] of mots) {
      const n = parseFloat(v);
      if (lettre === 'G') {
        if ([0, 1, 2, 3].includes(n)) mode = n;
        if (n === 90) absolu = true;
        if (n === 91) absolu = false;
      } else {
        const a = lettre.toLowerCase();
        fin[a] = absolu ? n : pos[a] + n;
        bouge = true;
      }
    }
    if (bouge) { segs.push({ de: pos, a: fin, rapide: mode === 0 }); pos = fin; }
  }
  return segs;
}

function dessinerApercu() {
  const cv = $('#apercu');
  const ctx = cv.getContext('2d');
  ctx.clearRect(0, 0, cv.width, cv.height);
  const outil = etat?.machine.wpos || { x: 0, y: 0 };

  const pts = trajet.flatMap((s) => [s.de, s.a]).concat([{ x: 0, y: 0 }, outil]);
  const minX = Math.min(...pts.map((p) => p.x)), maxX = Math.max(...pts.map((p) => p.x));
  const minY = Math.min(...pts.map((p) => p.y)), maxY = Math.max(...pts.map((p) => p.y));
  const marge = 20;
  const k = Math.min((cv.width - 2 * marge) / Math.max(maxX - minX, 1), (cv.height - 2 * marge) / Math.max(maxY - minY, 1));
  const px = (p) => [marge + (p.x - minX) * k, cv.height - marge - (p.y - minY) * k];

  // origine pièce
  ctx.strokeStyle = '#555'; ctx.lineWidth = 1;
  const [ox, oy] = px({ x: 0, y: 0 });
  ctx.beginPath(); ctx.moveTo(ox - 10, oy); ctx.lineTo(ox + 10, oy); ctx.moveTo(ox, oy - 10); ctx.lineTo(ox, oy + 10); ctx.stroke();

  const faits = etat?.travail.enCours || etat?.travail.faites ? etat.travail.faites : 0;
  const ratio = etat?.travail.total ? faits / etat.travail.total : 0;
  trajet.forEach((s, i) => {
    ctx.strokeStyle = s.rapide ? '#3b4450' : (i / trajet.length < ratio ? '#2fbf71' : '#3d8bfd');
    ctx.setLineDash(s.rapide ? [4, 4] : []);
    ctx.beginPath(); ctx.moveTo(...px(s.de)); ctx.lineTo(...px(s.a)); ctx.stroke();
  });
  ctx.setLineDash([]);

  // outil
  const [tx, ty] = px(outil);
  ctx.fillStyle = '#e5484d';
  ctx.beginPath(); ctx.arc(tx, ty, 5, 0, Math.PI * 2); ctx.fill();
}

ouvrirWebSocket();
dessinerApercu();
