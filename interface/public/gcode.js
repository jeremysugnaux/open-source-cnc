// Lecture du G-code pour l'affichage 3D.
// Les lignes sont nettoyées EXACTEMENT comme dans server.js, pour que le numéro
// de ligne d'un segment corresponde à l'avancement envoyé par le serveur.

export function nettoyer(texte) {
  return String(texte)
    .split(/\r?\n/)
    .map((l) => l.replace(/\(.*?\)/g, '').replace(/;.*$/, '').trim())
    .filter((l) => l && l !== '%');
}

// Renvoie une liste de segments { de, a, rapide, ligne } en coordonnées PIÈCE (mm).
// Gère G0/G1/G2/G3 (arcs en XY avec I/J ou R), G90/G91, G20/G21.
export function analyser(texte) {
  const lignes = nettoyer(texte);
  const segs = [];
  let pos = { x: 0, y: 0, z: 0 };
  let absolu = true, mode = 0, pouces = false;

  lignes.forEach((brut, ligne) => {
    const l = brut.toUpperCase();
    const mots = [...l.matchAll(/([A-Z])\s*([-+]?\d*\.?\d+)/g)].map((m) => [m[1], parseFloat(m[2])]);
    const cible = {};
    const arc = {};
    let machine = false, nonMouvement = false;
    for (const [lettre, v] of mots) {
      if (lettre === 'G') {
        if ([0, 1, 2, 3].includes(v)) mode = v;
        else if (v === 90) absolu = true;
        else if (v === 91) absolu = false;
        else if (v === 20) pouces = true;
        else if (v === 21) pouces = false;
        else if (v === 53) machine = true;
        else if ([4, 10, 28, 30, 38.2, 38.3, 92].includes(v)) nonMouvement = true;
      } else if ('XYZ'.includes(lettre)) cible[lettre.toLowerCase()] = v * (pouces ? 25.4 : 1);
      else if ('IJR'.includes(lettre)) arc[lettre] = v * (pouces ? 25.4 : 1);
    }
    if (machine || nonMouvement || !Object.keys(cible).length) return;

    const fin = { ...pos };
    for (const [a, v] of Object.entries(cible)) fin[a] = absolu ? v : pos[a] + v;

    if (mode === 2 || mode === 3) {
      for (const p of pointsArc(pos, fin, arc, mode === 2)) { segs.push({ de: pos, a: p, rapide: false, ligne }); pos = p; }
    } else {
      segs.push({ de: pos, a: fin, rapide: mode === 0, ligne });
    }
    pos = fin;
  });
  return segs;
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
