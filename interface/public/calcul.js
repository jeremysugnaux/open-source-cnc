// Calculateur d'avances et de vitesses pour la broche 2,2 kW (air, 24 000 tr/min).
// Les valeurs sont des POINTS DE DÉPART prudents pour une CNC de hobby en profilés alu,
// avec des fraises carbure. Écoute la machine et ajuste avec les curseurs « réglages en direct ».

export const BROCHE = {
  max: 24000,       // tr/min
  min: 8000,        // tr/min, en dessous une broche à air chauffe et perd trop de couple
  puissance: 2.2,   // kW à la vitesse max ; en dessous, la puissance baisse à peu près comme la vitesse
};

// vc : vitesse de coupe (m/min) · fz : avance par dent = coef × Ø (mm), bornée
// kc : effort spécifique de coupe (N/mm²) pour estimer la puissance
// ap/ae : profondeur et largeur de passe en fraction du Ø (rainure pleine / détourage)
export const MATIERES = {
  alu:        { nom: 'Aluminium (6082, 5083…)', vc: 250, fz: [0.004, 0.008, 0.06], kc: 700, rainure: 0.25, detourage: { ap: 1.0, ae: 0.15 }, conseil: '1 ou 2 dents, lubrifier (alcool / huile de coupe), évacuer les copeaux à l’air.' },
  laiton:     { nom: 'Laiton', vc: 150, fz: [0.003, 0.006, 0.04], kc: 780, rainure: 0.2, detourage: { ap: 0.8, ae: 0.1 }, conseil: 'Fraise sans angle de coupe positif si possible, à sec.' },
  bois_dur:   { nom: 'Bois dur (chêne, hêtre…)', vc: 500, fz: [0.01, 0.02, 0.15], kc: 60, rainure: 0.5, detourage: { ap: 1.5, ae: 0.3 }, conseil: 'Fraise à copeaux montants pour les rainures, descendants pour un beau dessus.' },
  bois_tendre:{ nom: 'Bois tendre (sapin, pin)', vc: 600, fz: [0.012, 0.025, 0.2], kc: 40, rainure: 0.6, detourage: { ap: 2, ae: 0.35 }, conseil: 'Avancer vite pour ne pas brûler.' },
  mdf:        { nom: 'MDF / contreplaqué', vc: 600, fz: [0.012, 0.025, 0.2], kc: 45, rainure: 0.5, detourage: { ap: 1.5, ae: 0.3 }, conseil: 'Aspirer la poussière (MDF très fine).' },
  pmma:       { nom: 'Plexiglas (PMMA coulé)', vc: 300, fz: [0.008, 0.015, 0.1], kc: 120, rainure: 0.3, detourage: { ap: 1, ae: 0.2 }, conseil: 'Fraise 1 dent polie, éviter de fondre : avance franche, pas de frottement.' },
  pehd:       { nom: 'Plastiques tendres (PEHD, POM)', vc: 350, fz: [0.01, 0.02, 0.15], kc: 100, rainure: 0.4, detourage: { ap: 1.2, ae: 0.25 }, conseil: 'Fraise 1 dent, copeaux montants.' },
};

// type de passe : 'rainure' (pleine largeur) ou 'detourage' (passe latérale légère)
export function calculer({ diametre, dents, matiere, passe = 'detourage' }) {
  const m = MATIERES[matiere];
  const d = Number(diametre), z = Math.max(1, Number(dents) || 1);
  if (!m || !(d > 0)) return null;
  const notes = [];

  let rpm = (m.vc * 1000) / (Math.PI * d);
  if (rpm > BROCHE.max) { rpm = BROCHE.max; notes.push('Vitesse limitée par la broche (24 000 tr/min) : petit outil, c’est normal.'); }
  if (rpm < BROCHE.min) { rpm = BROCHE.min; notes.push('Vitesse remontée au minimum conseillé de la broche (8 000 tr/min).'); }
  rpm = Math.round(rpm / 100) * 100;

  const [k, fzMin, fzMax] = m.fz;
  let fz = Math.min(fzMax, Math.max(fzMin, k * d));
  if (d < 2) { fz *= 0.6; notes.push('Outil < 2 mm : avance réduite, il casse vite.'); }

  let ap, ae;
  if (passe === 'rainure') { ap = m.rainure * d; ae = d; fz *= 0.8; }
  else { ap = m.detourage.ap * d; ae = m.detourage.ae * d; }

  let avance = Math.round(rpm * z * fz);
  const plongee = Math.round(avance * 0.3);

  // Puissance de coupe estimée : P (kW) = ap × ae × Vf × kc / 60 000 000
  let puissance = (ap * ae * avance * m.kc) / 6e7;
  const dispo = BROCHE.puissance * rpm / BROCHE.max;
  // On garde une marge : pas plus de 60 % de la puissance dispo
  if (puissance > dispo * 0.6) {
    const k2 = (dispo * 0.6) / puissance;
    ap *= k2; puissance *= k2;
    notes.push('Profondeur de passe réduite pour rester sous 60 % de la puissance de la broche.');
  }
  // Rigidité de la machine : on évite les passes trop profondes en alu
  if (matiere === 'alu' && ap > 1.5 * d) { ap = 1.5 * d; }

  return {
    rpm, fz: Number(fz.toFixed(4)), avance, plongee,
    ap: Number(ap.toFixed(2)), ae: Number(ae.toFixed(2)),
    puissance: Number(puissance.toFixed(2)), puissanceDispo: Number(dispo.toFixed(2)),
    debitCopeaux: Number(((ap * ae * avance) / 1000).toFixed(1)), // cm³/min
    conseil: m.conseil, notes,
  };
}
