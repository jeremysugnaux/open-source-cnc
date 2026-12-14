// Routines de palpage guidé.
// Chaque routine reçoit "m" (la machine) et "p" (les réglages venus de la page) :
//   await m.envoyer('G-code')   -> attend le "ok" ; renvoie { prb } après un G38
//   await m.position()          -> position machine actuelle { x, y, z } (après arrêt complet)
//   m.info('texte')             -> message dans la console de la page
// Toutes les positions calculées ici sont en coordonnées MACHINE.
// Le zéro pièce est écrit avec G10 L2 P1 (décalage G54 en coordonnées machine).

const f = (n) => Number(n).toFixed(3);

// Réglages par défaut (la page peut tous les remplacer)
export const REGLAGES = {
  diametreBille: 2,      // mm, bille du palpeur 3D
  epaisseurPlaque: 10,   // mm, plaque de palpage pour le zéro Z (touchplate)
  course: 20,            // mm, distance max de recherche
  avanceRapide: 200,     // mm/min, première approche
  avanceFine: 30,        // mm/min, deuxième touche (précise)
  recul: 2,              // mm, recul entre les deux touches
  avanceDeplacement: 800,// mm/min, déplacements protégés (G38.3)
  hauteur: 5,            // mm, hauteur de passage au-dessus de la surface
  profondeur: 3,         // mm, profondeur de touche sous le dessus (coin)
  distanceBord: 10,      // mm, distance approximative entre le palpeur et le bord (coin)
  diametre: 30,          // mm, diamètre approximatif (bossage)
  descente: 10,          // mm, descente depuis le départ pour toucher le bossage
  // Mesure de longueur d'outil
  zDepart: -5,           // mm machine, hauteur de départ au-dessus du capteur
  courseCapteur: 90,     // mm, descente max pour trouver le capteur
  avanceCapteur: 500,    // mm/min, première approche du capteur
};

// Touche dans une direction : approche rapide, recul, touche lente. Renvoie la coordonnée du contact.
async function palper(m, axe, sens, p, course = p.course) {
  await m.envoyer(`G38.2 G91 ${axe}${f(sens * course)} F${p.avanceRapide}`);
  await m.envoyer(`G91 G0 ${axe}${f(-sens * p.recul)}`);
  const { prb } = await m.envoyer(`G38.2 G91 ${axe}${f(sens * (p.recul + 1))} F${p.avanceFine}`);
  await m.envoyer(`G91 G0 ${axe}${f(-sens * p.recul)}`);
  await m.envoyer('G90');
  return prb[axe.toLowerCase()];
}

// Déplacement relatif qui s'arrête si le palpeur touche quelque chose en chemin
async function deplacerProtege(m, mouvement, p) {
  const mots = Object.entries(mouvement).map(([a, v]) => `${a}${f(v)}`).join(' ');
  const { prb } = await m.envoyer(`G38.3 G91 ${mots} F${p.avanceDeplacement}`);
  await m.envoyer('G90');
  if (prb?.touche) throw new Error('Contact inattendu pendant un déplacement : routine arrêtée. Vérifie la position de départ.');
}

const allerMachine = (m, axes) =>
  m.envoyer(`G53 G0 ${Object.entries(axes).map(([a, v]) => `${a}${f(v)}`).join(' ')}`);

// ---------------------------------------------------------------- Zéro Z avec la plaque
// Départ : outil quelques mm au-dessus de la plaque posée sur la pièce.
export async function zeroZPlaque(m, p) {
  const zContact = await palper(m, 'Z', -1, p);
  await m.envoyer(`G10 L2 P1 Z${f(zContact - p.epaisseurPlaque)}`);
  await m.envoyer(`G91 G0 Z${f(p.hauteur)}`);
  await m.envoyer('G90');
  return `Zéro Z fait (plaque ${p.epaisseurPlaque} mm). Enlève la plaque.`;
}

// ---------------------------------------------------------------- Coin extérieur (X, Y et Z)
// Départ : bille au-dessus de la pièce, à ~distanceBord mm à l'intérieur des deux bords du coin.
// coin : 'AG' avant-gauche, 'AD' avant-droit, 'RG' arrière-gauche, 'RD' arrière-droit
const COINS = { AG: [-1, -1], AD: [1, -1], RG: [-1, 1], RD: [1, 1] };

export async function coin(m, p) {
  const [sx, sy] = COINS[p.coin] || COINS.AG;
  const r = p.diametreBille / 2;
  const depart = await m.position();

  const zDessus = await palper(m, 'Z', -1, p);
  const zPassage = zDessus + p.hauteur;
  await allerMachine(m, { Z: zPassage });

  const bord = async (axe, s) => {
    await deplacerProtege(m, { [axe]: s * (p.distanceBord + r + 5) }, p);
    await deplacerProtege(m, { Z: -(p.hauteur + p.profondeur) }, p);
    const contact = await palper(m, axe, -s, p);
    await allerMachine(m, { Z: zPassage });
    await allerMachine(m, { X: depart.x, Y: depart.y });
    return contact - s * r; // bord de la pièce = centre de la bille décalé d'un rayon
  };
  const bx = await bord('X', sx);
  const by = await bord('Y', sy);

  await m.envoyer(`G10 L2 P1 X${f(bx)} Y${f(by)} Z${f(zDessus)}`);
  return `Zéro pièce sur le coin ${p.coin} : X, Y et Z faits.`;
}

// ---------------------------------------------------------------- Centre de trou
// Départ : bille dans le trou, à peu près au centre, sous le bord.
export async function centreTrou(m, p) {
  const r = p.diametreBille / 2;
  let pos = await m.position();
  const mesurer = async (axe) => {
    const plus = await palper(m, axe, 1, p);
    await allerMachine(m, { [axe]: pos[axe.toLowerCase()] });
    const moins = await palper(m, axe, -1, p);
    const centre = (plus + moins) / 2;
    await allerMachine(m, { [axe]: centre });
    pos = { ...pos, [axe.toLowerCase()]: centre };
    return { centre, diametre: plus - moins + 2 * r };
  };
  await mesurer('X');            // 1er passage : centre X approximatif
  const y = await mesurer('Y');  // Y mesuré sur le vrai diamètre
  const x = await mesurer('X');  // X refait au centre Y
  await m.envoyer(`G10 L2 P1 X${f(x.centre)} Y${f(y.centre)}`);
  return `Centre du trou : zéro X/Y fait. Diamètre mesuré X ${x.diametre.toFixed(3)} mm, Y ${y.diametre.toFixed(3)} mm.`;
}

// ---------------------------------------------------------------- Centre de bossage
// Départ : bille au-dessus du centre du bossage, assez haut pour le passer.
export async function centreBossage(m, p) {
  const r = p.diametreBille / 2;
  let pos = await m.position();
  const ecart = p.diametre / 2 + r + 5;
  const cote = async (axe, s) => {
    await deplacerProtege(m, { [axe]: s * ecart }, p);
    await deplacerProtege(m, { Z: -p.descente }, p);
    const contact = await palper(m, axe, -s, p, ecart);
    await allerMachine(m, { Z: pos.z });
    await allerMachine(m, { X: pos.x, Y: pos.y });
    return contact;
  };
  const mesurer = async (axe) => {
    const plus = await cote(axe, 1);
    const moins = await cote(axe, -1);
    const centre = (plus + moins) / 2;
    pos = { ...pos, [axe.toLowerCase()]: centre };
    await allerMachine(m, { X: pos.x, Y: pos.y });
    return { centre, diametre: plus - moins - 2 * r };
  };
  await mesurer('X');
  const y = await mesurer('Y');
  const x = await mesurer('X');
  await m.envoyer(`G10 L2 P1 X${f(x.centre)} Y${f(y.centre)}`);
  return `Centre du bossage : zéro X/Y fait. Diamètre mesuré X ${x.diametre.toFixed(3)} mm, Y ${y.diametre.toFixed(3)} mm.`;
}

export const ROUTINES = { zeroZPlaque, coin, centreTrou, centreBossage };

// ---------------------------------------------------------------- Longueur d'outil (capteur fixe)
// Monte Z, va au-dessus du capteur, palpe vers le bas, remonte. Renvoie le Z machine du contact.
// La comparaison avec l'outil de référence est faite dans server.js.
export async function mesureOutil(m, p) {
  await allerMachine(m, { Z: p.zDepart });
  await allerMachine(m, { X: p.capteurX, Y: p.capteurY });
  const z = await palper(m, 'Z', -1, { ...p, avanceRapide: p.avanceCapteur }, p.courseCapteur);
  await allerMachine(m, { Z: p.zDepart });
  return z;
}
