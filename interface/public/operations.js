// Opérations simples sans logiciel de FAO : on remplit un formulaire, la page écrit le G-code.
// Toutes les cotes sont en coordonnées PIÈCE (mm), Z0 = dessus de la pièce.
// FluidNC ne connaît pas les cycles de perçage G81/G83 : on écrit les mouvements à la main.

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
};

// ---------------------------------------------------------------- outils internes
function diametre(outil) {
  const d = Number(outil?.diametre);
  if (!(d > 0)) throw new Error('Choisis un outil avec un diamètre dans la bibliothèque');
  return d;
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
    `(${op.nom} : ${resume})`,
    `(Outil : ${outil ? `T${outil.numero ?? '?'} ${outil.nom}` : '?'} — généré par l'interface CNC)`,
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
