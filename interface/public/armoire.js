// Panneau « Armoire » : ce que la PiBot voit de l'armoire électrique, d'après le schéma (QET rév. G).
// FluidNC ne voit que ses entrées, rapportées dans le champ Pn: de l'état :
//   R = reset_pin  (IN8) : S0 21-22 (AU) en série avec K1 23-24 → ouvert = AU enfoncé OU K1 retombé
//   D = safety_door_pin (IN9) : S3-2 → ouvert = sélecteur broche S3 sur OUTIL
//   F = fault_pin (IN10) : alarmes des 4 drivers iCL57 en série → ouvert = 36 V coupé ou driver en défaut
//   P = palpeur B7 · X/Y/Z = capteurs de fin de course
// Le reste de l'armoire (thermostat B8 + ventilateur E1, défaut du variateur, alim 36 V) n'est relié à rien
// côté PiBot : le panneau le dit au lieu d'inventer un état.

const $ = (sel) => document.querySelector(sel);

// Une ligne du tableau : [id, nom, repère schéma]
const LIGNES = [
  ['liaison', 'Liaison PiBot', 'USB'],
  ['puissance', 'Puissance moteurs + broche', 'S0 · K1 → IN8'],
  ['drivers', 'Drivers moteurs', 'alarmes iCL57 → IN10'],
  ['selecteur', 'Sélecteur broche', 'S3-2 → IN9'],
  ['broche', 'Broche', 'relais FOR + 0-10 V'],
  ['bouton', 'Bouton Pause / Reprise', 'S5 → GPIO27 du Pi'],
  ['palpeur', 'Palpeur', 'B7'],
  ['fdc', 'Fins de course', 'B1…B6'],
  ['fluidnc', 'FluidNC', ''],
];

let envoyer = () => {};

export function initArmoire(options) {
  envoyer = options.envoyer;
  $('#tableArmoire tbody').innerHTML = LIGNES.map(([id, nom, rep]) => `
    <tr id="arm-${id}">
      <td><i class="point"></i></td>
      <td>${nom}<br><span class="petit">${rep}</span></td>
      <td class="valeur"></td>
      <td class="petit aide"></td>
    </tr>`).join('');
  $('#simAU').onchange = (e) => envoyer({ type: 'simEntree', entree: 'au', actif: e.target.checked });
  $('#simDefaut').onchange = (e) => envoyer({ type: 'simEntree', entree: 'defaut', actif: e.target.checked });
  $('#simPorte').onchange = (e) => envoyer({ type: 'simEntree', entree: 'porte', actif: e.target.checked });
  // bouton simulé : on envoie l'appui et le relâchement (le maintien de 1 s compte)
  const b = $('#simBouton');
  b.onpointerdown = (e) => { b.setPointerCapture(e.pointerId); envoyer({ type: 'boutonSim', appui: true }); };
  b.onpointerup = b.onpointercancel = () => envoyer({ type: 'boutonSim', appui: false });
}

function ligne(id, couleur, valeur, aide = '') {
  const tr = $(`#arm-${id}`);
  tr.querySelector('.point').className = `point ${couleur}`;
  tr.querySelector('.valeur').textContent = valeur;
  tr.querySelector('.aide').textContent = aide;
}

// Résumé pour la barre du bas : { couleur, texte }
export function resumeArmoire(e) {
  if (!e.connecte) return { couleur: '', texte: 'Armoire' };
  const pins = e.machine.entrees || '';
  if (pins.includes('R') || pins.includes('F')) return { couleur: 'rouge', texte: 'Armoire : appuie sur Marche, puis Reset' };
  if (pins.includes('D')) return { couleur: 'orange', texte: 'Armoire : S3 sur OUTIL' };
  return { couleur: 'vert', texte: 'Armoire OK' };
}

export function majArmoire(e) {
  const m = e.machine;
  const pins = m.entrees || '';
  const sim = e.port === 'simulateur';
  $('#simulerEntrees').hidden = !(e.connecte && sim);

  if (!e.connecte) {
    ligne('liaison', 'rouge', 'Déconnecté', 'Clique « Connecter ». Si Q0 ou F1 est coupé, la PiBot n’a plus de 24 V : la liaison tombe aussi.');
    for (const [id] of LIGNES.slice(1)) ligne(id, '', '—');
    return;
  }
  ligne('liaison', sim ? 'orange' : 'vert', sim ? 'Simulateur' : `Machine sur ${e.port}`, sim ? 'Aucune machine réelle. Les cases ci-dessous simulent les entrées câblées.' : '');

  const GUIDE = 'Appuie sur Marche (S1), attends que les moteurs soient prêts, puis « Reset », puis « Origine ».';
  // IN10 : alarmes des drivers. Avant Marche, le 36 V est coupé : c'est normal.
  if (pins.includes('F')) {
    ligne('drivers', 'rouge', pins.includes('R') ? '36 V coupé' : 'Alarme',
      pins.includes('R') ? GUIDE : 'Un driver est en défaut (ou le 36 V a sauté). Arrêt (S2), Marche (S1), puis « Reset » et « Origine ». Si ça revient : regarde la LED du driver.');
  } else {
    ligne('drivers', 'vert', 'Prêts', '');
  }

  // IN8 : AU + K1 en série. On ne peut pas savoir lequel des deux est ouvert.
  if (pins.includes('R')) {
    ligne('puissance', 'rouge', 'Coupée',
      'AU enfoncé ou K1 retombé (Arrêt S2, ou Marche pas encore appuyé). Relâche l’AU, appuie sur Marche (S1), puis « Origine ».');
  } else {
    ligne('puissance', 'vert', 'Sous tension', 'AU relâché et K1 collé : moteurs (36 V) et variateur alimentés.');
  }

  // IN9 : S3-2
  if (pins.includes('D')) {
    ligne('selecteur', 'orange', 'OUTIL', 'Broche bloquée en dur, programme en pause. Change la fraise, puis S3 sur USINAGE et « Reprendre ».');
  } else if (m.etat.startsWith('Door')) {
    ligne('selecteur', 'orange', 'USINAGE (à reprendre)', 'S3 est revenu sur USINAGE : clique « Reprendre » pour rallumer la broche et continuer.');
  } else {
    ligne('selecteur', 'vert', 'USINAGE', 'Broche autorisée.');
  }

  // Broche : on ne connaît que la consigne envoyée par la PiBot
  if (m.broche > 0) ligne('broche', 'orange', `Commandée : ${Math.round(m.broche)} tr/min`, 'Consigne de la PiBot. Le variateur ne renvoie ni vitesse réelle ni défaut.');
  else ligne('broche', '', 'Arrêtée', 'Consigne 0. Le variateur ne renvoie ni vitesse réelle ni défaut.');

  const bt = e.bouton || {};
  if (bt.etat === 'pret' || (sim && bt.appuye)) {
    ligne('bouton', bt.appuye ? 'orange' : 'vert', bt.appuye ? 'Appuyé' : 'Prêt', 'Appui court pendant l’usinage = pause. En pause, tenir 1 s = reprise.');
  } else if (bt.etat === 'erreur') {
    ligne('bouton', 'rouge', 'Pas lu', bt.detail);
  } else {
    ligne('bouton', '', 'Non branché', `${bt.detail || 'pas de GPIO'}${sim ? ' : utilise le bouton simulé ci-dessous.' : ''}`);
  }

  ligne('palpeur', pins.includes('P') ? 'orange' : 'vert', pins.includes('P') ? 'Touché' : 'Libre', pins.includes('P') ? 'Contact fermé. Si personne ne touche la bille : pince de la plaque sur la fraise ?' : '');

  const fdc = [...'XYZ'].filter((a) => pins.includes(a));
  ligne('fdc', fdc.length ? 'rouge' : 'vert', fdc.length ? `Actif : ${fdc.join(' ')}` : 'Aucun actif',
    fdc.length ? 'Un capteur est déclenché : éloigne l’axe avec le jog après « Déverrouiller ».' : '');

  const etatFluid = m.etat.split(':')[0];
  const couleur = { Idle: 'vert', Run: 'vert', Jog: 'vert', Alarm: 'rouge' }[etatFluid] || 'orange';
  let aide = e.alarme ? e.alarme.texte : etatFluid === 'Alarm' ? 'Alarme : « Origine » ($H) ou « Déverrouiller » ($X) une fois la cause réglée.' : '';
  // Alarme avec 36 V coupé / AU : c'est l'ordre de démarrage normal, pas une panne
  if (etatFluid === 'Alarm' && /[FR]/.test(pins)) aide = `Normal avant la mise en marche. ${GUIDE}`;
  ligne('fluidnc', couleur, m.etat, aide);

  // Cases du simulateur : on ne les écrase pas pendant qu'on clique
  $('#simAU').checked = pins.includes('R');
  $('#simPorte').checked = pins.includes('D');
  $('#simDefaut').checked = pins.includes('F');
}
