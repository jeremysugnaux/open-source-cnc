// Enlèvement de matière en direct : creuse le brut le long du chemin suivi par la pointe de l'outil.
// Tout est en coordonnées pièce (dessus du brut = Z0). Pas de Three.js ici : l'affichage est dans matiere3d.js.

import { Matiere, profil } from './collision.js';

// Finesse de la matière : un PC (8 cœurs et plus) supporte bien plus de cases que le Raspberry Pi
const CASES_MAX = (globalThis.navigator?.hardwareConcurrency || 4) >= 8 ? 650000 : 250000;
const TOLERANCE = 0.1; // mm : la position reçue est « sur » un segment du programme

export class Usinage {
  constructor() { this.segs = []; this.matiere = null; this.outil(null); this.programme([]); }

  // Brut neuf, ou null
  brut(b) {
    const bon = b && b.longueur > 0 && b.largeur > 0 && b.hauteur > 0;
    // maille de 0,25 mm, plus grosse sur les grandes pièces (CASES_MAX au plus)
    this.matiere = bon ? new Matiere({ min: [0, 0, -b.hauteur], max: [b.longueur, b.largeur, 0] }, 0, 0, Math.max(0.25, Math.sqrt((b.longueur * b.largeur) / CASES_MAX))) : null;
  }

  outil(o) {
    this.rayon = (o?.diametre || 6) / 2;
    this.forme = profil(o, this.rayon);
    this.coupe = o?.type !== 'palpeur';
  }

  programme(segs) { this.segs = segs; this.i = 0; this.t = 0; this.suivi = false; }

  // Nouvelle position reçue. Entre deux positions l'outil a pu tourner un coin ou un arc :
  // pendant un programme on suit donc ses segments, sinon une ligne droite. Renvoie vrai si la matière a changé.
  avancer(pos, travail, etatMachine, wco) {
    const p = [pos.x, pos.y, pos.z];
    if (travail.enCours && !this.enCours && this.enCours !== undefined) {
      // départ, éventuellement à une ligne choisie : rien avant cette ligne n'est usiné
      const i = this.segs.findIndex((s) => s.ligne >= travail.faites);
      this.i = i < 0 ? this.segs.length : i; this.t = 0;
    }
    this.enCours = travail.enCours;
    this.suivi = travail.enCours || (this.suivi && /^(Run|Hold)/.test(etatMachine));
    // zéro pièce déplacé : le saut des coordonnées n'est pas un mouvement
    const saut = this.wco && ['x', 'y', 'z'].some((a) => Math.abs(wco[a] - this.wco[a]) > 0.01);
    this.wco = { ...wco };
    const avant = saut ? null : this.derniere;
    this.derniere = p;
    const arrivee = this.suivi && this.#chercher(p, travail.faites + 2);
    let change = false;
    if (arrivee) {
      const [i, t] = arrivee;
      for (let k = this.i; k <= i; k++) {
        const { de, a } = this.segs[k], t0 = k === this.i ? this.t : 0, t1 = k === i ? t : 1;
        const point = (u) => [de.x + (a.x - de.x) * u, de.y + (a.y - de.y) * u, de.z + (a.z - de.z) * u];
        change = this.creuser(point(t0), point(t1)) || change;
      }
      this.i = i; this.t = t;
    } else if (avant) change = this.creuser(avant, p);
    return change;
  }

  // Premier endroit du programme, après le dernier connu, où passe le point p
  #chercher(p, ligneMax) {
    for (let k = this.i; k < this.segs.length && this.segs[k].ligne <= ligneMax; k++) {
      const { de, a } = this.segs[k];
      const d = [a.x - de.x, a.y - de.y, a.z - de.z], l2 = d[0] ** 2 + d[1] ** 2 + d[2] ** 2;
      let t = l2 ? ((p[0] - de.x) * d[0] + (p[1] - de.y) * d[1] + (p[2] - de.z) * d[2]) / l2 : 1;
      t = Math.min(1, Math.max(k === this.i ? this.t : 0, t));
      if (Math.hypot(de.x + d[0] * t - p[0], de.y + d[1] * t - p[1], de.z + d[2] * t - p[2]) < TOLERANCE) return [k, t];
    }
    return null;
  }

  creuser(p, q) {
    const m = this.matiere;
    if (!m || !this.coupe || (p[2] >= 0 && q[2] >= 0)) return false;
    let change = false;
    m.longer(p, q, this.rayon, Math.max(m.pas, this.rayon / 8), (x, y, z) => {
      m.disque(x, y, this.rayon, (i, r) => {
        const h = Math.max(z + this.forme(r), m.b.min[2]);
        if (h < m.h[i]) { m.h[i] = h; change = true; }
      });
    });
    return change;
  }
}
