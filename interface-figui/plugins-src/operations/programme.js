// Programme complet autour d'une opération de l'interface maison (interface/public/operations.js).

import { OPERATIONS } from '../../../interface/public/operations.js';
import { analyser } from '../../../interface/public/gcode.js';
import { COURSE } from '../../../interface/public/machine.js';

// Hauteur de voyage, en coordonnées machine : presque en haut de l'axe Z, pour passer au-dessus des brides
export const Z_VOYAGE = -5;

const commentaire = (t) => String(t).normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[()]/g, ' ').replace(/×/g, 'x').replace(/Ø/g, 'D').replace(/[^ -~]/g, ' ').replace(/ +/g, ' ').trim();

// { texte, resume } ; lève une erreur lisible si un réglage est impossible
export function ecrire(cle, p, outil, { attendre = true } = {}) {
  const op = OPERATIONS[cle];
  if (!(p.securite > 0)) throw new Error('Hauteur de sécurité > 0 attendue');
  if (!(p.avance > 0 && p.plongee > 0)) throw new Error('Avances > 0 attendues');
  if (!(p.vitesse >= 6000 && p.vitesse <= 24000)) throw new Error('Vitesse broche entre 6000 et 24000 tr/min');
  const { lignes, resume } = op.generer(p, outil);
  const texte = [
    `(${commentaire(`${op.nom} : ${resume}`)})`,
    `(Outil : D${outil.diametre} mm)`,
    'G21 G90 G17 G94 G54',
    // la broche ne démarre qu'après le bouton : on est debout devant la machine
    ...(attendre ? [`(MSG, Verifie la piece et la fraise D${outil.diametre}, puis appuie sur le bouton bleu)`, 'M0'] : []),
    `G53 G0 Z${Z_VOYAGE}`,
    `M3 S${Math.round(p.vitesse)}`,
    'G4 P3',
    ...lignes,
    'M5',
    `G53 G0 Z${Z_VOYAGE}`,
    'M30',
    '',
  ].join('\n');
  return { texte, resume };
}

// Segments à dessiner, place prise, et axes qui sortent de la course avec ce zéro pièce (wco, null = inconnu)
export function mesurer(texte, wco) {
  const segs = analyser(texte).filter((s) => s.de.x !== s.a.x || s.de.y !== s.a.y || s.de.z !== s.a.z);
  const min = { x: Infinity, y: Infinity, z: Infinity }, max = { x: -Infinity, y: -Infinity, z: -Infinity };
  for (const s of segs) for (const a of ['x', 'y', 'z']) { min[a] = Math.min(min[a], s.a[a]); max[a] = Math.max(max[a], s.a[a]); }
  const dehors = [];
  if (wco && segs.length) for (const a of ['x', 'y', 'z']) {
    const [bas, haut] = COURSE[a];
    if (min[a] + wco[a] < bas - 1e-6) dehors.push({ axe: a.toUpperCase(), sens: '−', de: bas - min[a] - wco[a] });
    if (max[a] + wco[a] > haut + 1e-6) dehors.push({ axe: a.toUpperCase(), sens: '+', de: max[a] + wco[a] - haut });
  }
  return { segs, min, max, dehors };
}
