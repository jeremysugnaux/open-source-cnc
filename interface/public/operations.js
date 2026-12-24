// Opérations simples sans logiciel de FAO : on remplit un formulaire, la page écrit le G-code.
// Toutes les cotes sont en coordonnées PIÈCE (mm), Z0 = dessus de la pièce.
// FluidNC ne connaît pas les cycles de perçage G81/G83 : on écrit les mouvements à la main.

import { normaliser, traits, LARGEUR, HAUTEUR, AVANCE } from './police.js';

const f = (n) => Number(n).toFixed(3).replace(/\.?0+$/, '') || '0';

// Champs communs à toutes les opérations
const COMMUNS = [
  { cle: 'securite', label: 'Hauteur de sécurité', unite: 'mm', defaut: 5 },
  { cle: 'vitesse', label: 'Vitesse broche', unite: 'tr/min', defaut: 18000, outil: 'vitesse_conseillee' },
  { cle: 'avance', label: 'Avance', unite: 'mm/min', defaut: 800, outil: 'avance_conseillee' },
  { cle: 'plongee', label: 'Avance de plongée', unite: 'mm/min', defaut: 250 },
];

export const OPERATIONS = {
  percage: {
    nom: 'Perçage',
    aide: 'Trous seuls, en grille ou en cercle. Avec un foret ou une fraise. Débourrage : remonte tous les « pas » pour vider les copeaux (0 = d’une traite).',
    champs: [
      { cle: 'motif', label: 'Motif', choix: { points: 'Liste de points', grille: 'Grille', cercle: 'Cercle de trous' }, defaut: 'grille' },
      { cle: 'points', label: 'Points X,Y ; X,Y …', texte: true, defaut: '10,10; 30,10', si: 'points' },
      { cle: 'x0', label: 'X départ', unite: 'mm', defaut: 10, si: 'grille' },
      { cle: 'y0', label: 'Y départ', unite: 'mm', defaut: 10, si: 'grille' },
      { cle: 'nx', label: 'Nombre en X', defaut: 3, si: 'grille' },
      { cle: 'ny', label: 'Nombre en Y', defaut: 2, si: 'grille' },
      { cle: 'px', label: 'Pas en X', unite: 'mm', defaut: 20, si: 'grille' },
      { cle: 'py', label: 'Pas en Y', unite: 'mm', defaut: 20, si: 'grille' },
      { cle: 'cx', label: 'Centre X', unite: 'mm', defaut: 50, si: 'cercle' },
      { cle: 'cy', label: 'Centre Y', unite: 'mm', defaut: 50, si: 'cercle' },
      { cle: 'rayon', label: 'Rayon', unite: 'mm', defaut: 30, si: 'cercle' },
      { cle: 'n', label: 'Nombre de trous', defaut: 6, si: 'cercle' },
      { cle: 'angle', label: 'Angle du 1er trou', unite: '°', defaut: 0, si: 'cercle' },
      { cle: 'profondeur', label: 'Profondeur', unite: 'mm', defaut: 5 },
      { cle: 'debourrage', label: 'Débourrage (pas)', unite: 'mm', defaut: 1.5 },
      { cle: 'approche', label: 'Plan d’approche', unite: 'mm', defaut: 1 },
      ...COMMUNS,
    ],
    generer(p) {
      const pts = [];
      if (p.motif === 'points') {
        for (const s of String(p.points).split(';')) {
          const [x, y] = s.split(',').map(Number);
          if (Number.isFinite(x) && Number.isFinite(y)) pts.push([x, y]);
        }
      } else if (p.motif === 'cercle') {
        for (let i = 0; i < p.n; i++) {
          const a = ((p.angle + (360 * i) / p.n) * Math.PI) / 180;
          pts.push([p.cx + p.rayon * Math.cos(a), p.cy + p.rayon * Math.sin(a)]);
        }
      } else {
        for (let j = 0; j < p.ny; j++) {
          const ligne = [];
          for (let i = 0; i < p.nx; i++) ligne.push([p.x0 + i * p.px, p.y0 + j * p.py]);
          pts.push(...(j % 2 ? ligne.reverse() : ligne)); // aller-retour pour raccourcir les trajets
        }
      }
      if (!pts.length) throw new Error('Aucun point');
      if (!(p.profondeur > 0)) throw new Error('Profondeur > 0 attendue');
      const g = [];
      for (const [x, y] of pts) {
        g.push(`G0 X${f(x)} Y${f(y)}`, `G0 Z${f(p.approche)}`);
        let z = 0;
        while (z > -p.profondeur + 1e-6) {
          z = p.debourrage > 0 ? Math.max(z - p.debourrage, -p.profondeur) : -p.profondeur;
          g.push(`G1 Z${f(z)} F${p.plongee}`);
          if (z > -p.profondeur + 1e-6) g.push(`G0 Z${f(p.approche)}`, `G0 Z${f(z + 0.3)}`); // remonte vider, redescend presque au fond
        }
        g.push(`G0 Z${f(p.securite)}`);
      }
      return { lignes: g, resume: `${pts.length} trou(s) de ${p.profondeur} mm` };
    },
  },

  surfacage: {
    nom: 'Surfaçage',
    aide: 'Aplanit le dessus d’une zone rectangulaire en allers-retours. Commence et finit hors de la pièce.',
    champs: [
      { cle: 'x0', label: 'X coin', unite: 'mm', defaut: 0 },
      { cle: 'y0', label: 'Y coin', unite: 'mm', defaut: 0 },
      { cle: 'longueur', label: 'Longueur X', unite: 'mm', defaut: 100 },
      { cle: 'largeur', label: 'Largeur Y', unite: 'mm', defaut: 60 },
      { cle: 'profondeur', label: 'Épaisseur à enlever', unite: 'mm', defaut: 0.5 },
      { cle: 'passe', label: 'Passe max', unite: 'mm', defaut: 0.5 },
      { cle: 'recouvrement', label: 'Pas latéral', unite: '% du Ø', defaut: 60 },
      ...COMMUNS,
    ],
    generer(p, outil) {
      const d = diametre(outil);
      const pas = (d * p.recouvrement) / 100;
      const xa = p.x0 - d / 2 - 2, xb = p.x0 + p.longueur + d / 2 + 2;
      const g = [];
      for (const z of niveaux(p.profondeur, p.passe)) {
        g.push(`G0 X${f(xa)} Y${f(p.y0)}`, `G0 Z${f(p.securite)}`, `G1 Z${f(z)} F${p.plongee}`);
        let y = p.y0, sens = 1;
        for (;;) {
          g.push(`G1 X${f(sens > 0 ? xb : xa)} Y${f(y)} F${p.avance}`);
          if (y >= p.y0 + p.largeur - 1e-6) break;
          y = Math.min(y + pas, p.y0 + p.largeur);
          g.push(`G1 Y${f(y)}`);
          sens = -sens;
        }
        g.push(`G0 Z${f(p.securite)}`);
      }
      return { lignes: g, resume: `Surfaçage ${p.longueur} × ${p.largeur}, ${p.profondeur} mm` };
    },
  },

  pocheRect: {
    nom: 'Poche rectangulaire',
    aide: 'Descente en hélice au centre, puis rectangles de l’intérieur vers l’extérieur. Coins de rayon = rayon de l’outil.',
    champs: [
      { cle: 'cx', label: 'Centre X', unite: 'mm', defaut: 50 },
      { cle: 'cy', label: 'Centre Y', unite: 'mm', defaut: 30 },
      { cle: 'longueur', label: 'Longueur X', unite: 'mm', defaut: 40 },
      { cle: 'largeur', label: 'Largeur Y', unite: 'mm', defaut: 25 },
      { cle: 'profondeur', label: 'Profondeur', unite: 'mm', defaut: 4 },
      { cle: 'passe', label: 'Passe max', unite: 'mm', defaut: 1 },
      { cle: 'recouvrement', label: 'Pas latéral', unite: '% du Ø', defaut: 40 },
      ...COMMUNS,
    ],
    generer(p, outil) {
      const d = diametre(outil);
      const hx = p.longueur / 2 - d / 2, hy = p.largeur / 2 - d / 2;
      if (hx <= 0 || hy <= 0) throw new Error('Outil trop gros pour cette poche');
      const pas = (d * p.recouvrement) / 100;
      const g = [];
      let zPrec = 0;
      g.push(`G0 X${f(p.cx)} Y${f(p.cy)}`, `G0 Z${f(p.securite)}`, `G0 Z0.5`);
      for (const z of niveaux(p.profondeur, p.passe)) {
        helice(g, p, Math.min(d * 0.3, hx, hy), zPrec, z);
        const n = Math.ceil(Math.max(hx, hy) / pas);
        for (let i = n; i >= 0; i--) {
          const ax = Math.max(hx - i * pas, 0), ay = Math.max(hy - i * pas, 0);
          g.push(`G1 X${f(p.cx + ax)} Y${f(p.cy - ay)} F${p.avance}`,
            `G1 Y${f(p.cy + ay)}`, `G1 X${f(p.cx - ax)}`, `G1 Y${f(p.cy - ay)}`, `G1 X${f(p.cx + ax)}`);
        }
        g.push(`G1 X${f(p.cx)} Y${f(p.cy)}`);
        zPrec = z;
      }
      g.push(`G0 Z${f(p.securite)}`);
      return { lignes: g, resume: `Poche ${p.longueur} × ${p.largeur} × ${p.profondeur}` };
    },
  },

  pocheRonde: {
    nom: 'Poche ronde / alésage',
    aide: 'Hélice au centre puis cercles concentriques jusqu’au diamètre. Avec une fraise plus petite que le trou.',
    champs: [
      { cle: 'cx', label: 'Centre X', unite: 'mm', defaut: 50 },
      { cle: 'cy', label: 'Centre Y', unite: 'mm', defaut: 30 },
      { cle: 'diametrePoche', label: 'Diamètre', unite: 'mm', defaut: 20 },
      { cle: 'profondeur', label: 'Profondeur', unite: 'mm', defaut: 4 },
      { cle: 'passe', label: 'Passe max', unite: 'mm', defaut: 1 },
      { cle: 'recouvrement', label: 'Pas latéral', unite: '% du Ø', defaut: 40 },
      ...COMMUNS,
    ],
    generer(p, outil) {
      const d = diametre(outil);
      const rMax = p.diametrePoche / 2 - d / 2;
      if (rMax <= 0) throw new Error('Outil trop gros pour ce diamètre');
      const pas = (d * p.recouvrement) / 100;
      const r0 = Math.min(d * 0.3, rMax);
      const g = [`G0 X${f(p.cx)} Y${f(p.cy)}`, `G0 Z${f(p.securite)}`, 'G0 Z0.5'];
      let zPrec = 0;
      for (const z of niveaux(p.profondeur, p.passe)) {
        helice(g, p, r0, zPrec, z);
        for (let r = r0; ; r = Math.min(r + pas, rMax)) {
          g.push(`G1 X${f(p.cx + r)} Y${f(p.cy)} F${p.avance}`, `G3 X${f(p.cx + r)} Y${f(p.cy)} I${f(-r)} J0`);
          if (r >= rMax - 1e-6) break;
        }
        g.push(`G1 X${f(p.cx)} Y${f(p.cy)}`);
        zPrec = z;
      }
      g.push(`G0 Z${f(p.securite)}`);
      return { lignes: g, resume: `Poche Ø${p.diametrePoche} × ${p.profondeur}` };
    },
  },

  filetage: {
    nom: 'Filetage à la fraise',
    aide: 'Avec une fraise à fileter (un seul profil). Intérieur : le trou doit être percé au Ø de perçage. Pas à droite, en avalant.',
    champs: [
      { cle: 'cx', label: 'Centre X', unite: 'mm', defaut: 50 },
      { cle: 'cy', label: 'Centre Y', unite: 'mm', defaut: 30 },
      { cle: 'sorte', label: 'Type', choix: { interieur: 'Taraudage (intérieur)', exterieur: 'Filetage (extérieur)' }, defaut: 'interieur' },
      { cle: 'nominal', label: 'Ø nominal (M…)', unite: 'mm', defaut: 10 },
      { cle: 'pas', label: 'Pas du filet', unite: 'mm', defaut: 1.5 },
      { cle: 'longueur', label: 'Longueur filetée', unite: 'mm', defaut: 8 },
      ...COMMUNS,
    ],
    generer(p, outil) {
      const d = diametre(outil);
      const interieur = p.sorte !== 'exterieur';
      const r = interieur ? (p.nominal - d) / 2 : (p.nominal + d) / 2;
      if (interieur && r <= 0.2) throw new Error('Fraise trop grosse pour ce taraudage');
      if (!(p.pas > 0 && p.longueur > 0)) throw new Error('Pas et longueur > 0 attendus');
      const tours = Math.ceil(p.longueur / p.pas);
      const g = [`G0 X${f(p.cx)} Y${f(p.cy)}`, `G0 Z${f(p.securite)}`];
      // L'avance au centre de l'outil est corrigée pour garder l'avance demandée au bord
      const avance = Math.round(interieur ? (p.avance * r * 2) / p.nominal : p.avance);
      if (interieur) {
        // Intérieur : on descend au fond au centre, on s'écarte, on remonte en G3 (filet à droite)
        const zFond = -p.longueur;
        g.push(`G1 Z${f(zFond)} F${p.plongee}`, `G1 X${f(p.cx + r)} F${Math.round(avance / 2)}`);
        let z = zFond;
        for (let i = 0; i < tours; i++) { z += p.pas; g.push(`G3 X${f(p.cx + r)} Y${f(p.cy)} Z${f(z)} I${f(-r)} J0 F${avance}`); }
        g.push(`G1 X${f(p.cx)} Y${f(p.cy)}`);
      } else {
        // Extérieur : on part du haut, hors de la pièce, et on descend en G2 (filet à droite)
        g.push(`G0 X${f(p.cx + r + d)} Y${f(p.cy)}`, `G1 Z0 F${p.plongee}`, `G1 X${f(p.cx + r)} F${Math.round(avance / 2)}`);
        let z = 0;
        for (let i = 0; i < tours; i++) { z -= p.pas; g.push(`G2 X${f(p.cx + r)} Y${f(p.cy)} Z${f(z)} I${f(-r)} J0 F${avance}`); }
        g.push(`G1 X${f(p.cx + r + d)}`);
      }
      g.push(`G0 Z${f(p.securite)}`);
      return { lignes: g, resume: `${interieur ? 'Taraudage' : 'Filetage'} M${p.nominal} × ${p.pas}, ${tours} tours` };
    },
  },

  rainure: {
    nom: 'Rainure',
    aide: 'Rainure de la largeur de la fraise, droite ou en arc. Descente en rampe en allers-retours (pas de plongée droite), puis une passe à plat au fond. Plus large que la fraise : utilise « Poche rectangulaire ».',
    champs: [
      { cle: 'motif', label: 'Forme', choix: { droite: 'Droite', arc: 'Arc de cercle' }, defaut: 'droite' },
      { cle: 'x1', label: 'X début', unite: 'mm', defaut: 10, si: 'droite' },
      { cle: 'y1', label: 'Y début', unite: 'mm', defaut: 10, si: 'droite' },
      { cle: 'x2', label: 'X fin', unite: 'mm', defaut: 60, si: 'droite' },
      { cle: 'y2', label: 'Y fin', unite: 'mm', defaut: 10, si: 'droite' },
      { cle: 'cx', label: 'Centre X', unite: 'mm', defaut: 50, si: 'arc' },
      { cle: 'cy', label: 'Centre Y', unite: 'mm', defaut: 30, si: 'arc' },
      { cle: 'rayon', label: 'Rayon (axe de la rainure)', unite: 'mm', defaut: 25, si: 'arc' },
      { cle: 'angle1', label: 'Angle début', unite: '°', defaut: 0, si: 'arc' },
      { cle: 'angle2', label: 'Angle fin (sens trigo)', unite: '°', defaut: 90, si: 'arc' },
      { cle: 'profondeur', label: 'Profondeur', unite: 'mm', defaut: 3 },
      { cle: 'passe', label: 'Passe max', unite: 'mm', defaut: 0.5 },
      ...COMMUNS,
    ],
    generer(p, outil) {
      diametre(outil);
      let A, B, aller, retour;
      if (p.motif === 'arc') {
        if (!(p.rayon > 0)) throw new Error('Rayon > 0 attendu');
        if (Math.abs(p.angle2 - p.angle1) < 0.01 || Math.abs(p.angle2 - p.angle1) >= 360) throw new Error('Angles : un arc de moins d’un tour');
        const pt = (a) => [p.cx + p.rayon * Math.cos((a * Math.PI) / 180), p.cy + p.rayon * Math.sin((a * Math.PI) / 180)];
        A = pt(p.angle1); B = pt(p.angle2);
        const trigo = p.angle2 > p.angle1; // A → B dans le sens trigo (G3) si angle2 > angle1
        const arc = (de, a, sensG, z) => `${sensG} X${f(a[0])} Y${f(a[1])}${z !== undefined ? ` Z${f(z)}` : ''} I${f(p.cx - de[0])} J${f(p.cy - de[1])}`;
        aller = (z) => arc(A, B, trigo ? 'G3' : 'G2', z);
        retour = (z) => arc(B, A, trigo ? 'G2' : 'G3', z);
      } else {
        A = [p.x1, p.y1]; B = [p.x2, p.y2];
        if (Math.hypot(B[0] - A[0], B[1] - A[1]) < 0.01) throw new Error('Début et fin confondus');
        aller = (z) => `G1 X${f(B[0])} Y${f(B[1])}${z !== undefined ? ` Z${f(z)}` : ''}`;
        retour = (z) => `G1 X${f(A[0])} Y${f(A[1])}${z !== undefined ? ` Z${f(z)}` : ''}`;
      }
      const g = [`G0 X${f(A[0])} Y${f(A[1])}`, `G0 Z${f(p.securite)}`, 'G0 Z0.5', `G1 Z0 F${p.plongee}`];
      let auBout = false; // false = outil en A
      for (const z of niveaux(p.profondeur, p.passe)) {
        g.push(`${auBout ? retour(z) : aller(z)} F${p.plongee}`); // rampe jusqu'à z
        auBout = !auBout;
      }
      // passe à plat au fond, aller et retour (nettoie la rampe)
      g.push(`${auBout ? retour() : aller()} F${p.avance}`);
      auBout = !auBout;
      g.push(auBout ? retour() : aller());
      g.push(`G0 Z${f(p.securite)}`);
      return { lignes: g, resume: `Rainure ${p.motif === 'arc' ? `en arc R${p.rayon}` : 'droite'}, ${p.profondeur} mm` };
    },
  },

  contour: {
    nom: 'Contour',
    aide: 'Détourage d’un rectangle (coins arrondis possibles) ou d’un cercle, à l’extérieur (garder la pièce) ou à l’intérieur (garder le trou). Le rayon de la fraise est compté. Descente en rampe sur le contour, passes successives, passe de finition.',
    champs: [
      { cle: 'motif', label: 'Forme', choix: { rectangle: 'Rectangle', cercle: 'Cercle' }, defaut: 'rectangle' },
      { cle: 'cote', label: 'Côté', choix: { exterieur: 'Extérieur (garder la pièce)', interieur: 'Intérieur (garder le trou)' }, defaut: 'exterieur' },
      { cle: 'x0', label: 'X coin', unite: 'mm', defaut: 0, si: 'rectangle' },
      { cle: 'y0', label: 'Y coin', unite: 'mm', defaut: 0, si: 'rectangle' },
      { cle: 'longueur', label: 'Longueur X', unite: 'mm', defaut: 60, si: 'rectangle' },
      { cle: 'largeur', label: 'Largeur Y', unite: 'mm', defaut: 40, si: 'rectangle' },
      { cle: 'rayonCoin', label: 'Rayon des coins', unite: 'mm', defaut: 3, si: 'rectangle' },
      { cle: 'cx', label: 'Centre X', unite: 'mm', defaut: 30, si: 'cercle' },
      { cle: 'cy', label: 'Centre Y', unite: 'mm', defaut: 20, si: 'cercle' },
      { cle: 'diametreForme', label: 'Diamètre', unite: 'mm', defaut: 40, si: 'cercle' },
      { cle: 'profondeur', label: 'Profondeur', unite: 'mm', defaut: 4 },
      { cle: 'passe', label: 'Passe max', unite: 'mm', defaut: 1 },
      { cle: 'surepaisseur', label: 'Surépaisseur de finition', unite: 'mm', defaut: 0.2 },
      ...COMMUNS,
    ],
    generer(p, outil) {
      const r = diametre(outil) / 2;
      const ext = p.cote !== 'interieur';
      const tours = p.surepaisseur > 0 ? [p.surepaisseur, 0] : [0];
      const g = [];
      // Avance en avalant (fraise qui tourne en M3) : extérieur en sens horaire, intérieur en sens trigo
      const chemin = (decal) => contourDecale(p, ext ? r + decal : -(r + decal), ext);
      const premier = chemin(tours[0]);
      g.push(`G0 X${f(premier.depart[0])} Y${f(premier.depart[1])}`, `G0 Z${f(p.securite)}`, 'G0 Z0.5', `G1 Z0 F${p.plongee}`);
      let zPrec = 0;
      tours.forEach((decal, i) => {
        const c = chemin(decal);
        if (i > 0) g.push(`G1 X${f(c.depart[0])} Y${f(c.depart[1])} F${p.avance}`, `G1 Z${f(zPrec)} F${p.plongee}`);
        const zs = i === 0 ? niveaux(p.profondeur, p.passe) : [-p.profondeur];
        let zCourant = i === 0 ? 0 : zPrec;
        for (const z of zs) {
          // un tour en rampe de zCourant à z, puis rien d'autre : le tour suivant continue
          g.push(...c.tour(zCourant, z, p.plongee));
          zCourant = z;
        }
        g.push(...c.tour(zCourant, zCourant, p.avance)); // dernier tour à plat
        zPrec = zCourant;
      });
      g.push(`G0 Z${f(p.securite)}`);
      return { lignes: g, resume: `Contour ${p.motif} ${ext ? 'extérieur' : 'intérieur'}, ${p.profondeur} mm` };
    },
  },

  chanfrein: {
    nom: 'Chanfrein',
    aide: 'Chanfrein sur l’arête du dessus avec une fraise à chanfreiner (V). La pointe descend un peu plus bas que le chanfrein pour ne pas couper avec la pointe fragile. Rectangle ou cercle extérieur (bord d’une pièce), ou trou (intérieur).',
    champs: [
      { cle: 'motif', label: 'Arête', choix: { rectangle: 'Rectangle extérieur', cercle: 'Cercle extérieur', trou: 'Trou (intérieur)' }, defaut: 'rectangle' },
      { cle: 'x0', label: 'X coin', unite: 'mm', defaut: 0, si: 'rectangle' },
      { cle: 'y0', label: 'Y coin', unite: 'mm', defaut: 0, si: 'rectangle' },
      { cle: 'longueur', label: 'Longueur X', unite: 'mm', defaut: 60, si: 'rectangle' },
      { cle: 'largeur', label: 'Largeur Y', unite: 'mm', defaut: 40, si: 'rectangle' },
      { cle: 'cx', label: 'Centre X', unite: 'mm', defaut: 30, si: 'cercle trou' },
      { cle: 'cy', label: 'Centre Y', unite: 'mm', defaut: 20, si: 'cercle trou' },
      { cle: 'diametreForme', label: 'Diamètre de l’arête', unite: 'mm', defaut: 20, si: 'cercle trou' },
      { cle: 'largeurChanfrein', label: 'Largeur du chanfrein', unite: 'mm', defaut: 0.5 },
      { cle: 'angleOutil', label: 'Angle de la fraise (total)', unite: '°', defaut: 90 },
      { cle: 'enfoncement', label: 'Pointe sous le chanfrein', unite: 'mm', defaut: 0.3 },
      ...COMMUNS,
    ],
    generer(p, outil) {
      const demi = ((p.angleOutil || 90) / 2) * Math.PI / 180;
      if (!(p.largeurChanfrein > 0)) throw new Error('Largeur du chanfrein > 0 attendue');
      // Pointe à la profondeur h ; à la surface, le cône a un rayon h·tan(demi-angle).
      // L'arête doit être coupée à « largeur » du bord : centre décalé de (h·tan − largeur) hors de la matière.
      const h = p.largeurChanfrein / Math.tan(demi) + p.enfoncement;
      const decal = h * Math.tan(demi) - p.largeurChanfrein; // = enfoncement · tan(demi-angle)
      const rOutil = Number(outil?.diametre) / 2;
      if (rOutil > 0 && h * Math.tan(demi) > rOutil) throw new Error(`Chanfrein trop large pour cette fraise (Ø${outil.diametre})`);
      const g = [];
      let c;
      if (p.motif === 'rectangle') c = contourDecale({ ...p, motif: 'rectangle', rayonCoin: 0 }, decal, true);
      else if (p.motif === 'cercle') c = contourDecale({ ...p, motif: 'cercle' }, decal, true);
      else {
        if (p.diametreForme / 2 - decal <= 0.1) throw new Error('Trou trop petit');
        c = contourDecale({ ...p, motif: 'cercle' }, -decal, false);
      }
      g.push(`G0 X${f(c.depart[0])} Y${f(c.depart[1])}`, `G0 Z${f(p.securite)}`, 'G0 Z0.5', `G1 Z${f(-h)} F${p.plongee}`);
      g.push(...c.tour(-h, -h, p.avance));
      g.push(`G0 Z${f(p.securite)}`);
      return { lignes: g, resume: `Chanfrein ${p.largeurChanfrein} mm, pointe à ${f(h)} mm` };
    },
  },

  texte: {
    nom: 'Gravure de texte',
    aide: 'Texte en police à un trait (majuscules, chiffres, quelques signes ; accents enlevés). En ligne droite ou en arc. Avec une fraise à graver (V) ou une petite fraise. X/Y = point de départ de la ligne de base (ou centre de l’arc).',
    champs: [
      { cle: 'texte', label: 'Texte', texte: true, defaut: 'CNC TEYS' },
      { cle: 'motif', label: 'Disposition', choix: { ligne: 'Ligne droite', arc: 'En arc (dessus d’un cercle)' }, defaut: 'ligne' },
      { cle: 'x0', label: 'X début', unite: 'mm', defaut: 10, si: 'ligne' },
      { cle: 'y0', label: 'Y ligne de base', unite: 'mm', defaut: 10, si: 'ligne' },
      { cle: 'alignement', label: 'Alignement', choix: { gauche: 'À gauche de X', centre: 'Centré sur X' }, defaut: 'gauche', si: 'ligne' },
      { cle: 'angle', label: 'Rotation', unite: '°', defaut: 0, si: 'ligne' },
      { cle: 'cx', label: 'Centre X', unite: 'mm', defaut: 50, si: 'arc' },
      { cle: 'cy', label: 'Centre Y', unite: 'mm', defaut: 30, si: 'arc' },
      { cle: 'rayon', label: 'Rayon (ligne de base)', unite: 'mm', defaut: 25, si: 'arc' },
      { cle: 'angleCentre', label: 'Milieu du texte à', unite: '°', defaut: 90, si: 'arc' },
      { cle: 'hauteur', label: 'Hauteur des lettres', unite: 'mm', defaut: 8 },
      { cle: 'espacement', label: 'Espacement', unite: '% hauteur', defaut: 100 },
      { cle: 'profondeur', label: 'Profondeur', unite: 'mm', defaut: 0.3 },
      { cle: 'passe', label: 'Passe max', unite: 'mm', defaut: 0.3 },
      ...COMMUNS,
    ],
    generer(p) {
      const txt = normaliser(p.texte);
      if (!txt.trim()) throw new Error('Texte vide');
      if (!(p.hauteur > 0)) throw new Error('Hauteur > 0 attendue');
      const k = p.hauteur / HAUTEUR;
      const pasCar = (LARGEUR + (AVANCE - LARGEUR) * (p.espacement / 100)) * k; // mm entre deux débuts de lettre
      const longueur = txt.length * pasCar - (AVANCE - LARGEUR) * (p.espacement / 100) * k;
      // (u, v) : u le long de la ligne de base, v vers le haut → X, Y pièce
      let placer;
      if (p.motif === 'arc') {
        if (!(p.rayon > p.hauteur)) throw new Error('Rayon plus grand que la hauteur des lettres attendu');
        const a0 = (p.angleCentre * Math.PI) / 180 + longueur / 2 / p.rayon;
        placer = (u, v) => { const a = a0 - u / p.rayon, r = p.rayon + v; return [p.cx + r * Math.cos(a), p.cy + r * Math.sin(a)]; };
      } else {
        const rot = (p.angle * Math.PI) / 180, du = p.alignement === 'centre' ? -longueur / 2 : 0;
        placer = (u, v) => [p.x0 + (u + du) * Math.cos(rot) - v * Math.sin(rot), p.y0 + (u + du) * Math.sin(rot) + v * Math.cos(rot)];
      }
      const traitsPieces = [];
      [...txt].forEach((c, i) => {
        for (const t of traits(c)) traitsPieces.push(t.map(([x, y]) => placer(i * pasCar + x * k, y * k)));
      });
      const g = [];
      for (const z of niveaux(p.profondeur, p.passe)) {
        for (const t of traitsPieces) {
          g.push(`G0 X${f(t[0][0])} Y${f(t[0][1])}`, 'G0 Z0.5', `G1 Z${f(z)} F${p.plongee}`);
          g.push(...t.slice(1).map(([x, y], j) => `G1 X${f(x)} Y${f(y)}${j === 0 ? ` F${p.avance}` : ''}`));
          g.push('G0 Z0.5');
        }
      }
      g.push(`G0 Z${f(p.securite)}`);
      return { lignes: g, resume: `Texte « ${txt.trim()} », hauteur ${p.hauteur} mm, ${p.profondeur} mm` };
    },
  },
};

// ---------------------------------------------------------------- outils internes
function diametre(outil) {
  const d = Number(outil?.diametre);
  if (!(d > 0)) throw new Error('Choisis un outil avec un diamètre dans la bibliothèque');
  return d;
}

// Contour fermé décalé de « decal » mm vers l'extérieur (négatif = vers l'intérieur).
// p.motif = 'rectangle' (x0, y0, longueur, largeur, rayonCoin) ou 'cercle' (cx, cy, diametreForme).
// horaire = true : sens horaire (G2). Renvoie { depart, tour(zDe, zA, avance) } :
// tour() fait un tour complet en descendant régulièrement de zDe à zA (rampe), retour au départ.
function contourDecale(p, decal, horaire) {
  if (p.motif === 'cercle') {
    const R = p.diametreForme / 2 + decal;
    if (!(R > 0.05)) throw new Error('Cercle trop petit pour cette fraise');
    const depart = [p.cx + R, p.cy];
    return {
      depart,
      tour: (zDe, zA, F) => {
        const g = [];
        // deux demi-cercles (plus sûr qu'un cercle complet sur toutes les commandes)
        const zm = (zDe + zA) / 2;
        const G = horaire ? 'G2' : 'G3';
        g.push(`${G} X${f(p.cx - R)} Y${f(p.cy)}${zDe !== zA ? ` Z${f(zm)}` : ''} I${f(-R)} J0 F${F}`);
        g.push(`${G} X${f(depart[0])} Y${f(depart[1])}${zDe !== zA ? ` Z${f(zA)}` : ''} I${f(R)} J0`);
        return g;
      },
    };
  }
  if (!(p.longueur > 0 && p.largeur > 0)) throw new Error('Longueur et largeur > 0 attendues');
  const xa = p.x0 - decal, xb = p.x0 + p.longueur + decal, ya = p.y0 - decal, yb = p.y0 + p.largeur + decal;
  if (xb - xa < 0.1 || yb - ya < 0.1) throw new Error('Rectangle trop petit pour cette fraise');
  const R = Math.min(Math.max((p.rayonCoin || 0) + decal, 0), (xb - xa) / 2, (yb - ya) / 2);
  // Segments en sens horaire, en partant du bas du côté gauche
  const segs = [];
  const ligne = (de, a) => segs.push({ de, a, long: Math.hypot(a[0] - de[0], a[1] - de[1]) });
  const arc = (de, a, c) => R > 1e-6 && segs.push({ de, a, c, long: (Math.PI * R) / 2 });
  const P = { g1: [xa, ya + R], g2: [xa, yb - R], h1: [xa + R, yb], h2: [xb - R, yb], d1: [xb, yb - R], d2: [xb, ya + R], b1: [xb - R, ya], b2: [xa + R, ya] };
  ligne(P.g1, P.g2); arc(P.g2, P.h1, [xa + R, yb - R]);
  ligne(P.h1, P.h2); arc(P.h2, P.d1, [xb - R, yb - R]);
  ligne(P.d1, P.d2); arc(P.d2, P.b1, [xb - R, ya + R]);
  ligne(P.b1, P.b2); arc(P.b2, P.g1, [xa + R, ya + R]);
  const parcours = horaire ? segs : segs.slice().reverse().map((s) => ({ ...s, de: s.a, a: s.de }));
  const total = parcours.reduce((n, s) => n + s.long, 0);
  return {
    depart: parcours[0].de,
    tour: (zDe, zA, F) => {
      const g = [];
      let fait = 0;
      parcours.forEach((s, i) => {
        fait += s.long;
        const z = zDe !== zA ? ` Z${f(zDe + ((zA - zDe) * fait) / total)}` : '';
        const fin = `X${f(s.a[0])} Y${f(s.a[1])}${z}`;
        const av = i === 0 ? ` F${F}` : '';
        if (s.c) g.push(`${horaire ? 'G2' : 'G3'} ${fin} I${f(s.c[0] - s.de[0])} J${f(s.c[1] - s.de[1])}${av}`);
        else g.push(`G1 ${fin}${av}`);
      });
      return g;
    },
  };
}

// Profondeurs successives : -passe, -2×passe… jusqu'à -profondeur
function niveaux(profondeur, passe) {
  if (!(profondeur > 0)) throw new Error('Profondeur > 0 attendue');
  const n = Math.max(1, Math.ceil(profondeur / Math.max(passe, 0.01)));
  return Array.from({ length: n }, (_, i) => -Math.min(profondeur, ((i + 1) * profondeur) / n));
}

// Descente en hélice (≈ 3°) autour du centre, de zDe à zA
function helice(g, p, r, zDe, zA) {
  if (r < 0.2) { g.push(`G1 Z${f(zA)} F${p.plongee}`); return; }
  const parTour = Math.max(0.05, 2 * Math.PI * r * Math.tan((3 * Math.PI) / 180));
  g.push(`G1 X${f(p.cx + r)} Y${f(p.cy)} F${p.plongee}`);
  let z = zDe;
  while (z > zA + 1e-6) {
    z = Math.max(z - parTour, zA);
    g.push(`G3 X${f(p.cx + r)} Y${f(p.cy)} Z${f(z)} I${f(-r)} J0 F${p.plongee}`);
  }
  g.push(`G3 X${f(p.cx + r)} Y${f(p.cy)} I${f(-r)} J0`); // un tour à plat pour nettoyer le fond
  g.push(`G1 X${f(p.cx)} Y${f(p.cy)}`);
}

// Programme complet : en-tête, broche, opération, fin
export function programme(cle, p, outil) {
  const op = OPERATIONS[cle];
  const { lignes, resume } = op.generer(p, outil);
  return [
    `(${op.nom} : ${String(resume).replace(/[()]/g, ' ')})`, // pas de parenthèse dans un commentaire G-code
    `(Outil : ${outil ? `T${outil.numero ?? '?'} ${String(outil.nom).replace(/[()]/g, ' ')}` : '?'} — généré par l'interface CNC)`,
    'G21 G90 G17 G94',
    `G0 Z${f(p.securite)}`,
    `M3 S${Math.round(p.vitesse)}`,
    'G4 P2',
    ...lignes,
    `G0 Z${f(p.securite)}`,
    'M5',
    '',
  ].join('\n');
}
