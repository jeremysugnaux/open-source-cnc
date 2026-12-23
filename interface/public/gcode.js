// Lecture du G-code pour l'affichage 3D.
// Les lignes sont nettoyées EXACTEMENT comme dans server.js, pour que le numéro
// de ligne d'un segment corresponde à l'avancement envoyé par le serveur.

export function nettoyer(texte) {
  return String(texte)
    .split(/\r?\n/)
    .map((l) => l.replace(/\(.*?\)/g, '').replace(/;.*$/, '').trim())
    .filter((l) => l && l !== '%');
}

// Numéro de ligne dans le fichier (à partir de 1) de chaque ligne gardée par nettoyer(), comme dans le listing
export function numerosFichier(texte) {
  return String(texte).split(/\r?\n/).flatMap((l, i) => (nettoyer(l).length ? [i + 1] : []));
}

// Renvoie une liste de segments { de, a, rapide, ligne } en coordonnées PIÈCE (mm).
// Gère G0/G1/G2/G3 (arcs en XY avec I/J ou R), G90/G91, G20/G21.
export function analyser(texte) {
  return lire(texte, null).segs;
}

// Version pour la vérification avant usinage : part de la position actuelle de la machine, suit aussi
// G53 (coordonnées machine) et G28 / G30 (retour à l'origine), et note si la broche tourne.
// Renvoie { segs, avis } ; avis = ce qui n'a pas pu être vérifié.
export function analyserComplet(texte, { wco, mpos }) {
  return lire(texte, { wco, mpos });
}

function lire(texte, machineA) {
  const lignes = nettoyer(texte);
  const numeros = machineA && numerosFichier(texte);
  const segs = [];
  const avis = [];
  const wco = machineA?.wco;
  let pos = machineA ? { x: machineA.mpos.x - wco.x, y: machineA.mpos.y - wco.y, z: machineA.mpos.z - wco.z } : { x: 0, y: 0, z: 0 };
  let absolu = true, mode = 0, pouces = false, broche = false, stop = false;

  lignes.forEach((brut, ligne) => {
    if (stop) return;
    const l = brut.toUpperCase();
    const mots = [...l.matchAll(/([A-Z])\s*([-+]?\d*\.?\d+)/g)].map((m) => [m[1], parseFloat(m[2])]);
    const cible = {};
    const arc = {};
    let machine = false, nonMouvement = false, retour = false;
    for (const [lettre, v] of mots) {
      if (lettre === 'G') {
        if ([0, 1, 2, 3].includes(v)) mode = v;
        else if (v === 90) absolu = true;
        else if (v === 91) absolu = false;
        else if (v === 20) pouces = true;
        else if (v === 21) pouces = false;
        else if (v === 53) machine = true;
        else if ([4, 10, 28, 30, 38.2, 38.3, 92].includes(v)) {
          nonMouvement = true;
          if (v === 28 || v === 30) retour = true;
          else if (v !== 4 && machineA) { stop = true; avis.push(`Ligne ${numeros[ligne]} : G${v} change le zéro ou palpe, la suite n'est pas vérifiée.`); }
        } else if ((v === 18 || v === 19) && machineA) avis.push(`Ligne ${numeros[ligne]} : arcs en plan G${v} non gérés.`);
      } else if (lettre === 'M') {
        if (v === 3 || v === 4) broche = true;
        else if (v === 5 || v === 2 || v === 30) broche = false;
        else if (v === 6 && machineA) avis.push(`Ligne ${numeros[ligne]} : changement d'outil (M6), tout est vérifié avec l'outil monté maintenant.`);
      } else if ('XYZ'.includes(lettre)) cible[lettre.toLowerCase()] = v * (pouces ? 25.4 : 1);
      else if ('IJR'.includes(lettre)) arc[lettre] = v * (pouces ? 25.4 : 1);
    }
    if (machineA && retour) {
      // point intermédiaire, puis zéro machine sur les axes cités (tous si aucun)
      const passage = { ...pos }, fin = { ...pos };
      for (const [a, v] of Object.entries(cible)) passage[a] = absolu ? v : pos[a] + v;
      Object.assign(fin, passage);
      for (const a of Object.keys(cible).length ? Object.keys(cible) : ['x', 'y', 'z']) fin[a] = -wco[a];
      segs.push({ de: pos, a: passage, rapide: true, ligne, broche }, { de: passage, a: fin, rapide: true, ligne, broche });
      pos = fin;
      return;
    }
    if (machineA && machine) for (const a of Object.keys(cible)) cible[a] -= wco[a];
    if ((machine && !machineA) || nonMouvement || !Object.keys(cible).length) return;

    const fin = { ...pos };
    for (const [a, v] of Object.entries(cible)) fin[a] = absolu || machine ? v : pos[a] + v;

    if (mode === 2 || mode === 3) {
      for (const p of pointsArc(pos, fin, arc, mode === 2)) { segs.push({ de: pos, a: p, rapide: false, ligne, broche }); pos = p; }
    } else {
      segs.push({ de: pos, a: fin, rapide: mode === 0, ligne, broche });
    }
    pos = fin;
  });
  return { segs, avis };
}

// Découpe un arc en petits segments (plan XY)
function pointsArc(de, a, arc, horaire) {
  let cx, cy;
  if (arc.R !== undefined) {
    const dx = a.x - de.x, dy = a.y - de.y, d = Math.hypot(dx, dy);
    const r = Math.abs(arc.R);
    const h = Math.sqrt(Math.max(r * r - (d * d) / 4, 0));
    let sens = horaire ? 1 : -1;
    if (arc.R < 0) sens = -sens; // R négatif = grand arc
    cx = de.x + dx / 2 + (sens * h * dy) / d;
    cy = de.y + dy / 2 - (sens * h * dx) / d;
  } else {
    cx = de.x + (arc.I || 0);
    cy = de.y + (arc.J || 0);
  }
  const r = Math.hypot(de.x - cx, de.y - cy);
  let a0 = Math.atan2(de.y - cy, de.x - cx);
  let a1 = Math.atan2(a.y - cy, a.x - cx);
  let balayage = a1 - a0;
  if (horaire && balayage >= -1e-9) balayage -= 2 * Math.PI;
  if (!horaire && balayage <= 1e-9) balayage += 2 * Math.PI;
  const n = Math.max(4, Math.ceil(Math.abs(balayage) * r / 0.5)); // ~0,5 mm par segment
  const pts = [];
  for (let i = 1; i <= n; i++) {
    const t = i / n, ang = a0 + balayage * t;
    pts.push(i === n ? { ...a } : { x: cx + r * Math.cos(ang), y: cy + r * Math.sin(ang), z: de.z + (a.z - de.z) * t });
  }
  return pts;
}
