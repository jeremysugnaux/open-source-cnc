// Vérification d'un programme avant de le lancer : fins de course, chocs, rapides dans la matière.
// Calcul pur (ni page, ni Three.js) : utilisé par verif-worker.js et par test/collision.test.js.
//
// Tout est en coordonnées machine, en mm. Principe :
//  - les pièces de la machine, les brides et le brut sont des boîtes droites (un peu plus grosses que la
//    vraie forme : une alerte peut être un peu trop prudente) ; l'outil, l'écrou de pince et le nez de
//    broche sont de vrais cylindres ;
//  - chaque déplacement est testé en entier, pas seulement à ses deux bouts ;
//  - la matière du brut est une carte de hauteurs que les passes creusent. Un rapide dans une poche déjà
//    usinée est donc accepté, un rapide dans de la matière restante est signalé.

import { translationGroupe } from './machine.js';

const EPS = 0.05;          // mm : poser ou affleurer n'est pas un choc
const MARGE = 2;           // mm : en dessous, « passe très près »
const RAYON_ECROU = 16, RAYON_NEZ = 26;

// Partie [t0, t1] du segment pendant laquelle les hauteurs se recouvrent (null si jamais)
function recouvrementZ(p, q, bas, haut, b0, b1) {
  let t0 = 0, t1 = 1;
  const dz = q[2] - p[2];
  // il faut : z + haut > b0  et  z + bas < b1
  for (const [a, k] of [[p[2] + haut - b0, dz], [b1 - p[2] - bas, -dz]]) { // a + k·t > 0
    if (Math.abs(k) < 1e-9) { if (a <= 0) return null; continue; }
    const t = -a / k;
    if (k > 0) t0 = Math.max(t0, t); else t1 = Math.min(t1, t);
  }
  return t0 < t1 || (t0 === t1 && dz === 0) ? [t0, t1] : null;
}

// Le segment 2D a→b coupe-t-il le rectangle ? (Liang-Barsky)
function coupeRectangle(ax, ay, bx, by, x0, y0, x1, y1) {
  let t0 = 0, t1 = 1;
  for (const [d, lo, hi] of [[bx - ax, x0 - ax, x1 - ax], [by - ay, y0 - ay, y1 - ay]]) {
    if (Math.abs(d) < 1e-12) { if (lo >= 0 || hi <= 0) return false; continue; }
    const u = lo / d, v = hi / d;
    t0 = Math.max(t0, Math.min(u, v)); t1 = Math.min(t1, Math.max(u, v));
    if (t0 >= t1) return false;
  }
  return true;
}
function distancePointSegment(px, py, ax, ay, bx, by) {
  const dx = bx - ax, dy = by - ay, l2 = dx * dx + dy * dy;
  const t = l2 ? Math.max(0, Math.min(1, ((px - ax) * dx + (py - ay) * dy) / l2)) : 0;
  return Math.hypot(px - ax - dx * t, py - ay - dy * t);
}

// Cylindre vertical (rayon, de bas à haut au-dessus de sa référence) déplacé de p à q contre une boîte
export function cylindreTouche(p, q, rayon, bas, haut, boite) {
  const t = recouvrementZ(p, q, bas, haut, boite.min[2], boite.max[2]);
  if (!t) return false;
  const pt = (k, i) => p[i] + (q[i] - p[i]) * k;
  const [ax, ay, bx, by] = [pt(t[0], 0), pt(t[0], 1), pt(t[1], 0), pt(t[1], 1)];
  const [x0, y0] = boite.min, [x1, y1] = boite.max;
  // rectangle agrandi du rayon = deux rectangles en croix + quatre coins ronds
  return coupeRectangle(ax, ay, bx, by, x0 - rayon, y0, x1 + rayon, y1)
    || coupeRectangle(ax, ay, bx, by, x0, y0 - rayon, x1, y1 + rayon)
    || [[x0, y0], [x1, y0], [x0, y1], [x1, y1]].some(([x, y]) => distancePointSegment(x, y, ax, ay, bx, by) < rayon);
}

// Boîte déplacée de p à q (translations) contre une boîte fixe
export function boiteTouche(p, q, mobile, fixe, marge = 0) {
  const t = recouvrementZ(p, q, mobile.min[2] - marge, mobile.max[2] + marge, fixe.min[2], fixe.max[2]);
  if (!t) return false;
  const pt = (k, i) => p[i] + (q[i] - p[i]) * k;
  return coupeRectangle(pt(t[0], 0), pt(t[0], 1), pt(t[1], 0), pt(t[1], 1),
    fixe.min[0] - mobile.max[0] - marge, fixe.min[1] - mobile.max[1] - marge,
    fixe.max[0] - mobile.min[0] + marge, fixe.max[1] - mobile.min[1] + marge);
}

// Noms lisibles des pièces du modèle
export function nomPiece(n) {
  if (n.startsWith('broche_ecrou')) return 'l’écrou de pince';
  if (n.startsWith('broche_nez')) return 'le nez de broche';
  if (n.startsWith('broche')) return 'la broche';
  return n.replace(/ \(.*\)$/, '');
}

// Mobiles à surveiller. ref : 'outil' = suit la pointe, sinon suit son groupe.
export function preparerMobiles(pieces, outil, dec) {
  const mobiles = [{ nom: 'l’outil', groupe: '4_chariot_Z', cyl: [(outil?.diametre || 6) / 2, -dec, 30], outil: true }];
  for (const p of pieces) {
    if (p.groupe === '1_bati') continue;
    const m = { nom: nomPiece(p.nom), groupe: p.groupe, min: p.min, max: p.max };
    if (p.nom.startsWith('broche_ecrou')) m.cyl = [RAYON_ECROU, p.min[2], p.max[2]];
    if (p.nom.startsWith('broche_nez')) m.cyl = [RAYON_NEZ, p.min[2], p.max[2]];
    mobiles.push(m);
  }
  return mobiles;
}

const enTableau = (m) => [m.x, m.y, m.z];
function touche(mobile, a, b, boite, marge = 0) {
  const p = translationGroupe(mobile.groupe, a), q = translationGroupe(mobile.groupe, b);
  if (mobile.cyl) return cylindreTouche(p, q, mobile.cyl[0] - EPS + marge, mobile.cyl[1] + EPS - marge, mobile.cyl[2], boite);
  return boiteTouche(p, q, mobile, boite, marge - EPS);
}

// Pièces du bâti qu'un chariot peut rencontrer (les autres contacts, rails, écrous…, sont normaux)
function fixesPour(mobile, bati, table) {
  if (mobile.groupe !== '4_chariot_Z') return [];
  return bati.filter((b) => b.max[2] > table);
}

// Chocs à la position actuelle (jog, simulateur en marche, machine réelle). Pas de matière ici.
export function chocsPosition(mpos, mobiles, obstacles, bati, tableZ) {
  const res = [];
  for (const m of mobiles) {
    for (const o of [...obstacles, ...fixesPour(m, bati, tableZ)]) {
      if (m.outil && o.palpable) continue;     // toucher la pièce avec le palpeur est normal
      if (o.brut && m.outil) continue;         // l'outil est fait pour entrer dans le brut
      if (touche(m, mpos, mpos, o)) res.push({ mobile: m, obstacle: o });
    }
  }
  return res;
}

// Profil de l'outil : hauteur du tranchant à la distance r de l'axe
// Hauteur du cône d'une fraise en V, de la pointe au plein diamètre
export const hauteurPointe = (outil, rayon) => rayon / Math.tan(((outil?.angle > 0 && outil.angle < 180 ? outil.angle : 90) / 2) * (Math.PI / 180));

export function profil(outil, rayon) {
  switch (outil?.type) {
    case 'hemispherique': return (r) => rayon - Math.sqrt(Math.max(rayon * rayon - r * r, 0));
    case 'chanfrein': case 'gravure': { const pente = hauteurPointe(outil, 1); return (r) => r * pente; }
    case 'foret': return (r) => r * 0.6;                    // pointe à 118°
    default: return () => 0;
  }
}

export class Matiere {
  constructor(brut, rayon, longueur, pas = null) {
    this.b = brut;
    const l = brut.max[0] - brut.min[0], w = brut.max[1] - brut.min[1];
    // maille fine, mais au plus 400 000 cases et un temps de calcul raisonnable sur les longs programmes
    this.pas = pas ?? Math.max(0.25, Math.min(rayon / 4, 1), Math.sqrt((l * w) / 400000), Math.cbrt((longueur * Math.PI * rayon * rayon) / 1.5e8));
    this.nx = Math.max(1, Math.round(l / this.pas)); this.ny = Math.max(1, Math.round(w / this.pas));
    this.dx = l / this.nx; this.dy = w / this.ny;
    this.h = new Float32Array(this.nx * this.ny).fill(brut.max[2]);
  }

  // Applique fn(indice, distance à l'axe) aux cases sous un disque
  disque(x, y, r, fn) {
    const { nx, ny, dx, dy } = this, x0 = this.b.min[0], y0 = this.b.min[1];
    const i0 = Math.max(0, Math.ceil((x - r - x0) / dx - 0.5)), i1 = Math.min(nx - 1, Math.floor((x + r - x0) / dx - 0.5));
    const j0 = Math.max(0, Math.ceil((y - r - y0) / dy - 0.5)), j1 = Math.min(ny - 1, Math.floor((y + r - y0) / dy - 0.5));
    for (let j = j0; j <= j1; j++) {
      const ey = y0 + (j + 0.5) * dy - y;
      for (let i = i0; i <= i1; i++) {
        const d = Math.hypot(x0 + (i + 0.5) * dx - x, ey);
        if (d <= r) fn(j * nx + i, d);
      }
    }
  }

  // Parcourt un segment par petits pas, seulement là où il est au-dessus du brut
  longer(p, q, r, pas, fn) {
    const n = Math.max(1, Math.ceil(Math.hypot(q[0] - p[0], q[1] - p[1], q[2] - p[2]) / pas));
    const { min, max } = this.b;
    for (let k = 0; k <= n; k++) {
      const t = k / n, x = p[0] + (q[0] - p[0]) * t, y = p[1] + (q[1] - p[1]) * t, z = p[2] + (q[2] - p[2]) * t;
      if (z >= max[2] || x < min[0] - r || x > max[0] + r || y < min[1] - r || y > max[1] + r) continue;
      if (fn(x, y, z, t)) return;
    }
  }
}

/**
 * d = {
 *   segs       segments { de, a, rapide, ligne, broche } en coordonnées pièce (gcode.js, analyserComplet)
 *   wco        zéro pièce (machine), dec : décalage de la pointe selon l'outil
 *   course, outil, plateau, pieces (machine.js), obstacles [{ nom, min, max }], brut { min, max } ou null
 * }
 * Renvoie la liste des problèmes : { grave, titre, texte, ligne, nombre, mpos } dans l'ordre du programme.
 */
export function verifier(d) {
  const { segs, wco, dec, course, outil, plateau, pieces, brut } = d;
  const martyr = plateau[0];
  const bati = pieces.filter((p) => p.groupe === '1_bati');
  const mobiles = preparerMobiles(pieces, outil, dec);
  const obstacles = [...d.obstacles, ...(brut ? [{ nom: 'le brut', brut: true, ...brut }] : [])];
  const rayon = (outil?.diametre || 6) / 2;
  const problemes = new Map();
  const noter = (cle, grave, titre, texte, ligne, mpos, valeur = 0) => {
    const p = problemes.get(cle);
    if (!p) { problemes.set(cle, { grave, titre, texte, ligne, nombre: 1, mpos: { ...mpos }, valeur, derniere: ligne }); return; }
    if (p.derniere !== ligne) { p.nombre++; p.derniere = ligne; }
    if (valeur > p.valeur) Object.assign(p, { valeur, texte });
  };

  // Couples (mobile, obstacle) possibles : on écarte tout de suite les pièces qui restent toujours plus haut
  let zMin = 0, longueur = 0;
  for (const s of segs) {
    zMin = Math.min(zMin, s.de.z + wco.z, s.a.z + wco.z);
    if (!s.rapide) longueur += Math.hypot(s.a.x - s.de.x, s.a.y - s.de.y, s.a.z - s.de.z);
  }
  const couples = [];
  for (const m of mobiles) {
    const bas = (m.cyl ? m.cyl[1] : m.min[2]) + (m.groupe === '4_chariot_Z' ? zMin : 0);
    for (const o of [...obstacles, ...fixesPour(m, bati, martyr.max[2])]) {
      // outil, écrou et nez contre le brut : traités plus bas avec la matière restante
      if (o.brut && m.cyl) continue;
      if (bas - MARGE < o.max[2]) couples.push([m, o]);
    }
  }

  const matiere = brut && new Matiere(brut, rayon, longueur);
  const prof = profil(outil, rayon);
  const rTest = Math.max(rayon - (matiere?.pas || 0), 0.01);
  const ecrou = mobiles.find((m) => m.cyl?.[0] === RAYON_ECROU), nez = mobiles.find((m) => m.cyl?.[0] === RAYON_NEZ);

  for (const s of segs) {
    const a = { x: s.de.x + wco.x, y: s.de.y + wco.y, z: s.de.z + wco.z };
    const b = { x: s.a.x + wco.x, y: s.a.y + wco.y, z: s.a.z + wco.z };
    const l = s.ligne;

    // 1. Fins de course
    for (const axe of ['x', 'y', 'z']) {
      const [lo, hi] = course[axe];
      const trop = b[axe] < lo - 1e-6 ? lo - b[axe] : b[axe] > hi + 1e-6 ? b[axe] - hi : 0;
      if (trop) {
        const sens = b[axe] < lo ? '−' : '+';
        noter(`course${axe}${sens}`, true, `Sort de la course ${axe.toUpperCase()}${sens}`, `Dépasse de ${trop.toFixed(1)} mm : la machine s'arrêterait en alarme.`, l, b, trop);
      }
    }

    // 2. Plateau
    const p = [a.x, a.y, a.z - dec], q = [b.x, b.y, b.z - dec];
    for (const t of plateau) {
      if (!cylindreTouche(p, q, rayon, EPS, 30, t)) continue;
      const fond = t.max[2] - Math.min(p[2], q[2]);
      const epaisseur = t.max[2] - t.min[2];
      if (t === martyr) {
        const grave = fond > epaisseur - 1 || s.rapide;
        noter(grave ? 'martyrX' : 'martyr', grave, grave ? 'L’outil traverse le martyr' : 'L’outil entre dans le martyr',
          `${s.rapide ? 'En rapide, de' : 'De'} ${fond.toFixed(1)} mm (épaisseur ${epaisseur} mm).`, l, b, fond);
      } else if (fond > 0.5) noter('base', true, 'L’outil touche la base du plateau', `${fond.toFixed(1)} mm sous le dessus de la base MDF (vis et écrous dedans).`, l, b, fond);
    }

    // 3. Chocs avec les brides, le brut et le bâti
    for (const [m, o] of couples) {
      if (touche(m, a, b, o)) {
        const cle = `choc|${m.nom}|${o.nom}`;
        noter(cle, true, `Choc : ${m.nom} contre ${o.nom}`, s.rapide ? 'Pendant un déplacement rapide.' : 'Pendant l’usinage.', l, b);
      } else if (o.bride && touche(m, a, b, o, MARGE)) {
        noter(`pres|${m.nom}|${o.nom}`, false, `Très près : ${m.nom} et ${o.nom}`, `Moins de ${MARGE} mm.`, l, b);
      }
    }

    // 4. Matière
    if (!matiere) continue;
    const pas = matiere.pas;
    if (s.rapide) {
      matiere.longer(p, q, rayon, pas, (x, y, z) => {
        let trop = 0;
        matiere.disque(x, y, rTest, (i, r) => { trop = Math.max(trop, matiere.h[i] - z - prof(r)); });
        if (trop <= EPS) return false;
        noter('rapide', true, 'Déplacement rapide dans la matière', `Jusqu'à ${trop.toFixed(1)} mm de matière devant l'outil, en G0.`, l, { x, y, z: z + dec }, trop);
        return false;
      });
    } else {
      let enleve = false, fond = 0;
      matiere.longer(p, q, rayon, pas, (x, y, z) => {
        matiere.disque(x, y, rayon, (i, r) => {
          const hz = z + prof(r);
          if (matiere.h[i] > hz + 1e-4) { fond = Math.max(fond, matiere.h[i] - z); enleve ||= matiere.h[i] > hz + EPS; matiere.h[i] = hz; }
        });
        return false;
      });
      if (enleve && !s.broche) noter('broche', true, 'Usinage avec la broche arrêtée', 'Aucun M3 / M4 avant ce passage.', l, b);
      if (outil?.longueur_coupe > 0 && fond > outil.longueur_coupe + EPS) {
        noter('utile', false, 'Passe plus profonde que la longueur utile', `${fond.toFixed(1)} mm de matière pour ${outil.longueur_coupe} mm de tranchant : la queue frotte.`, l, b, fond);
      }
    }
    for (const m of [ecrou, nez]) {
      if (!m) continue;
      const base = m.cyl[1] + EPS;
      matiere.longer([a.x, a.y, a.z + base], [b.x, b.y, b.z + base], m.cyl[0], Math.max(pas, 2), (x, y, z) => {
        let choc = false;
        matiere.disque(x, y, m.cyl[0] - pas, (i) => { choc ||= matiere.h[i] > z; });
        if (choc) noter(`matiere|${m.nom}`, true, `Choc : ${m.nom} contre le brut`, 'Outil trop court, ou poche trop étroite pour cette profondeur.', l, { x, y, z: z - base });
        return choc;
      });
    }
  }
  for (const cle of [...problemes.keys()]) if (cle.startsWith('pres|') && problemes.has(cle.replace('pres', 'choc'))) problemes.delete(cle); // déjà signalé en rouge
  return [...problemes.values()].sort((x, y) => (y.grave - x.grave) || (x.ligne - y.ligne));
}
