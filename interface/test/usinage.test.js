// Vérifie l'enlèvement de matière (sans serveur, sans navigateur).
// Lancement : node --test test/usinage.test.js
import test from 'node:test';
import assert from 'node:assert/strict';
import { Usinage } from '../public/usinage.js';
import { analyser } from '../public/gcode.js';

const FRAISE = { type: 'plate', diametre: 6 };
const WCO = { x: -300, y: -300, z: -90 };
const xyz = (x, y, z) => ({ x, y, z });

function preparer(gcode, outil = FRAISE) {
  const u = new Usinage();
  u.brut({ longueur: 100, largeur: 80, hauteur: 20 });
  u.outil(outil);
  const segs = gcode ? analyser(gcode) : [];
  u.programme(segs);
  const repos = { enCours: false, faites: 0 };
  u.avancer(xyz(0, 0, 50), repos, 'Idle', WCO);
  return { u, segs };
}
const hauteur = (u, x, y) => { const m = u.matiere; return m.h[Math.floor(y / m.dy) * m.nx + Math.floor(x / m.dx)]; };
const proche = (a, b) => assert.ok(Math.abs(a - b) < 0.05, `${a} au lieu de ${b}`);

test('déplacement à la main : ligne droite, largeur de la fraise, rien au-dessus de la pièce', () => {
  const { u } = preparer();
  const repos = { enCours: false, faites: 0 };
  assert.equal(u.avancer(xyz(10, 40, 5), repos, 'Jog', WCO), false);
  u.avancer(xyz(10, 40, -2), repos, 'Jog', WCO);
  assert.equal(u.avancer(xyz(60, 40, -2), repos, 'Jog', WCO), true);
  proche(hauteur(u, 35, 40), -2); proche(hauteur(u, 35, 42.5), -2); proche(hauteur(u, 35, 43.5), 0); proche(hauteur(u, 70, 40), 0);
});

test('positions espacées : les coins et les arcs du programme sont suivis', () => {
  const { u } = preparer('G21 G90\nG0 Z5\nG0 X20 Y20\nG1 Z-1 F200\nG1 X60 Y20\nG1 X60 Y60\nG0 Z5\nG0 X30 Y50\nG1 Z-1\nG2 X30 Y50 I10 J0\nG0 Z5\nG0 X0 Y0');
  const t = { enCours: true, faites: 0 };
  u.avancer(xyz(0, 0, 5), t, 'Run', WCO);
  t.faites = 5; u.avancer(xyz(30, 20, -1), t, 'Run', WCO);
  t.faites = 6; u.avancer(xyz(60, 50, -1), t, 'Run', WCO);   // le coin X60 Y20 n'a pas été reçu
  proche(hauteur(u, 60, 20), -1); proche(hauteur(u, 45, 35), 0);
  t.faites = 12; u.avancer(xyz(15, 25, 5), t, 'Run', WCO);     // le cercle entier non plus
  proche(hauteur(u, 40, 40), -1); proche(hauteur(u, 40, 50), 0);
});

test('départ à une ligne choisie : les lignes sautées ne sont pas usinées', () => {
  const { u } = preparer('G21 G90\nG0 Z5\nG0 X10 Y10\nG1 Z-1 F200\nG1 X50 Y10\nG0 Z5\nG0 X10 Y60\nG1 Z-1\nG1 X50 Y60\nG0 Z5');
  const t = { enCours: true, faites: 6 };
  u.avancer(xyz(50, 10, 5), t, 'Run', WCO);
  t.faites = 9; u.avancer(xyz(50, 60, -1), t, 'Run', WCO);
  proche(hauteur(u, 30, 60), -1); proche(hauteur(u, 30, 10), 0);
});

test('changer le zéro pièce ne creuse rien', () => {
  const { u } = preparer();
  const repos = { enCours: false, faites: 0 };
  u.avancer(xyz(10, 40, -2), repos, 'Idle', WCO);
  assert.equal(u.avancer(xyz(80, 40, -2), repos, 'Idle', { ...WCO, x: -370 }), false);
});

test('forme du bout : fraise à chanfrein et palpeur', () => {
  const repos = { enCours: false, faites: 0 };
  const { u } = preparer(null, { type: 'chanfrein', diametre: 10 });
  u.avancer(xyz(20, 40, -3), repos, 'Jog', WCO); u.avancer(xyz(60, 40, -3), repos, 'Jog', WCO);
  assert.ok(Math.abs(hauteur(u, 40, 42) + 1) < 0.3); proche(hauteur(u, 40, 44), 0);
  const v = preparer(null, { type: 'gravure', diametre: 12.7, angle: 60 }).u; // 60° : 2 mm de côté = 3,46 mm de haut
  v.avancer(xyz(20, 40, -5), repos, 'Jog', WCO); v.avancer(xyz(60, 40, -5), repos, 'Jog', WCO);
  assert.ok(Math.abs(hauteur(v, 40, 42) + 1.54) < 0.45); proche(hauteur(v, 40, 43.3), 0);
  const p = preparer(null, { type: 'palpeur', diametre: 2 }).u;
  assert.equal(p.avancer(xyz(20, 40, -3), repos, 'Jog', WCO), false);
});
