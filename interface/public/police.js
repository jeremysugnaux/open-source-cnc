// Police « à un trait » pour la gravure : chaque caractère est fait de traits (polylignes),
// la fraise suit le trait au lieu de vider l'intérieur d'une lettre.
// Grille : 4 de large, 6 de haut (hauteur des majuscules), ligne de base à y = 0.
// Pour ajouter un caractère : une chaîne de traits séparés par « | », chaque trait = points « x,y ».

const GLYPHES = {
  A: '0,0 0,4 2,6 4,4 4,0|0,3 4,3',
  B: '0,0 0,6 3,6 4,5 4,4 3,3 0,3|3,3 4,2 4,1 3,0 0,0',
  C: '4,5 3,6 1,6 0,5 0,1 1,0 3,0 4,1',
  D: '0,0 0,6 2,6 4,4 4,2 2,0 0,0',
  E: '4,6 0,6 0,0 4,0|0,3 3,3',
  F: '4,6 0,6 0,0|0,3 3,3',
  G: '4,5 3,6 1,6 0,5 0,1 1,0 3,0 4,1 4,3 2,3',
  H: '0,0 0,6|4,0 4,6|0,3 4,3',
  I: '1,6 3,6|2,6 2,0|1,0 3,0',
  J: '4,6 4,1 3,0 1,0 0,1',
  K: '0,0 0,6|4,6 0,2|1,3 4,0',
  L: '0,6 0,0 4,0',
  M: '0,0 0,6 2,3 4,6 4,0',
  N: '0,0 0,6 4,0 4,6',
  O: '1,0 0,1 0,5 1,6 3,6 4,5 4,1 3,0 1,0',
  P: '0,0 0,6 3,6 4,5 4,4 3,3 0,3',
  Q: '1,0 0,1 0,5 1,6 3,6 4,5 4,1 3,0 1,0|2,2 4,0',
  R: '0,0 0,6 3,6 4,5 4,4 3,3 0,3|2,3 4,0',
  S: '4,5 3,6 1,6 0,5 0,4 1,3 3,3 4,2 4,1 3,0 1,0 0,1',
  T: '0,6 4,6|2,6 2,0',
  U: '0,6 0,1 1,0 3,0 4,1 4,6',
  V: '0,6 2,0 4,6',
  W: '0,6 1,0 2,3 3,0 4,6',
  X: '0,0 4,6|0,6 4,0',
  Y: '0,6 2,3 4,6|2,3 2,0',
  Z: '0,6 4,6 0,0 4,0',
  0: '1,0 0,1 0,5 1,6 3,6 4,5 4,1 3,0 1,0|0,1 4,5',
  1: '1,5 2,6 2,0|1,0 3,0',
  2: '0,5 1,6 3,6 4,5 4,4 0,0 4,0',
  3: '0,5 1,6 3,6 4,5 4,4 3,3 2,3|3,3 4,2 4,1 3,0 1,0 0,1',
  4: '3,0 3,6 0,2 4,2',
  5: '4,6 0,6 0,3 3,3 4,2 4,1 3,0 0,0',
  6: '4,5 3,6 1,6 0,5 0,1 1,0 3,0 4,1 4,2 3,3 0,3',
  7: '0,6 4,6 1,0',
  8: '1,3 0,4 0,5 1,6 3,6 4,5 4,4 3,3 1,3 0,2 0,1 1,0 3,0 4,1 4,2 3,3',
  9: '0,1 1,0 3,0 4,1 4,5 3,6 1,6 0,5 0,4 1,3 4,3',
  '-': '1,3 3,3',
  '+': '2,1 2,5|0,3 4,3',
  '=': '0,2 4,2|0,4 4,4',
  '.': '2,0 2,0.4',
  ',': '2,0.4 1.5,-1',
  ':': '2,1 2,1.4|2,4 2,4.4',
  '/': '0,0 4,6',
  '(': '3,6 2,5 2,1 3,0',
  ')': '1,6 2,5 2,1 1,0',
  '°': '1,5 1,6 2,6 2,5 1,5',
  "'": '2,6 2,4.5',
  '#': '1,0 1,6|3,0 3,6|0,2 4,2|0,4 4,4',
  '&': '4,0 1,4 1,5 2,6 3,5 3,4 0,2 0,1 1,0 2,0 4,2',
  '?': '0,5 1,6 3,6 4,5 4,4 2,3 2,2|2,0 2,0.4',
  '!': '2,6 2,2|2,0 2,0.4',
  'Ø': '1,0 0,1 0,5 1,6 3,6 4,5 4,1 3,0 1,0|0,0 4,6',
  ' ': '',
};

export const LARGEUR = 4;   // largeur d'un caractère (unités de la grille)
export const HAUTEUR = 6;   // hauteur des majuscules
export const AVANCE = 6;    // largeur + espace entre deux caractères

// Majuscules, accents enlevés (é → E), caractères inconnus remplacés par une espace
export function normaliser(texte) {
  return String(texte).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toUpperCase()
    .split('').map((c) => (c in GLYPHES ? c : ' ')).join('');
}

// Traits d'un caractère : [[ [x, y], … ], …]
export function traits(c) {
  const g = GLYPHES[c] || '';
  return g ? g.split('|').map((t) => t.trim().split(/\s+/).map((p) => p.split(',').map(Number))) : [];
}
