// Géométrie de la machine, partagée par le serveur (simulateur, jog continu) et par la page (vue 3D, collisions).
// Repère machine : X vers la droite (le long du portique), Y vers l'arrière (le long des rails de 900),
// Z vers le haut. Après « Origine », la machine est en X0 Y0 Z0 : à droite, à l'arrière, en haut.
//
// >>> À remplacer par les vraies courses mesurées à la mise en service (guide de montage § 12.5). <<<
// Butée à butée dans le modèle 3D : X 557, Y 759, Z 152. On garde moins, par prudence :
//   X 520 et Y 700 = surface utile annoncée par le manuel ;
//   Z 120 = la pointe d'un outil sorti de 30 mm peut entrer de 5 mm dans le martyr.
export const COURSE = { x: [-520, 0], y: [-700, 0], z: [-120, 0] };

export const RECUL_ORIGINE = 3;       // mm entre la butée mécanique et le zéro machine (capteur + pulloff)
export const SORTIE_REFERENCE = 30;   // mm : la position machine Z est la pointe d'un outil sorti de 30 mm

// Plateau (mecanique/martyr/) dans le repère du STEP : origine au centre du bâti, sous les profilés
const PLATEAU_STEP = [
  { nom: 'martyr', min: [-300, -272.5, 58], max: [300, 272.5, 70] },
  { nom: 'base MDF', min: [-307.5, -447.5, 40], max: [307.5, 447.5, 58] },
];
export const PAS_VIS = 5;             // mm par tour : vis à billes SFU1605, pas à droite
const AXE_VIS = { X: 'x', Y: 'y', Z: 'z' };

// Angle (radians) d'une vis à billes (« X », « Y D », « Y G » ou « Z ») pour une position machine :
// l'écrou ne tourne pas, il avance de 5 mm par tour
export const angleVis = (nom, m) => (-2 * Math.PI * m[AXE_VIS[nom[0]]]) / PAS_VIS;

export const TABLE_Z = -114.8;        // dessus du martyr en Z machine (contrôlé par test/collision.test.js)

// Décalage de la pointe selon l'outil monté : plus long que la référence = pointe plus bas
export const decalageOutil = (outil) => (outil?.longueur_sortie > 0 ? outil.longueur_sortie - SORTIE_REFERENCE : 0);

// Position d'un groupe mobile du modèle pour une position machine donnée
export function translationGroupe(groupe, m) {
  if (groupe === '4_chariot_Z') return [m.x, m.y, m.z];
  if (groupe === '3_chariot_X') return [m.x, m.y, 0];
  if (groupe === '2_portique') return [0, m.y, 0];
  return [0, 0, 0];
}

// Cale le modèle (fichier .json à côté du .glb) dans le repère machine.
// Le STEP est exporté au milieu des courses : on calcule où est chaque pièce quand la machine est en 0, 0, 0.
export function calerModele(modele) {
  const axes = ['x', 'y', 'z'];
  const versOrigine = axes.map((a) => modele.butees[a][1] - RECUL_ORIGINE); // milieu de course -> zéro machine
  const origine = axes.map((a, i) => modele.pointe[i] + versOrigine[i] + (i === 2 ? modele.sortieOutil - SORTIE_REFERENCE : 0));
  const depart = { x: versOrigine[0], y: versOrigine[1], z: versOrigine[2] };
  const deplacer = (b, t = [0, 0, 0]) => ({
    ...b,
    min: b.min.map((v, i) => v + t[i] - origine[i]),
    max: b.max.map((v, i) => v + t[i] - origine[i]),
  });
  return {
    origine, depart,
    vis: modele.vis || {}, // dans le repère du STEP, comme le .glb
    pieces: modele.boites.map((b) => deplacer(b, translationGroupe(b.groupe, depart))), // à la position 0, 0, 0
    plateau: PLATEAU_STEP.map((b) => deplacer(b)),
  };
}
