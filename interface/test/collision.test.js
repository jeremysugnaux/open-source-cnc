// Vérifie le calage du modèle 3D et la détection de collision (sans serveur, sans navigateur).
// Lancement : node --test test/collision.test.js
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { COURSE, TABLE_Z, RECUL_ORIGINE, PAS_VIS, angleVis, calerModele, decalageOutil } from '../public/machine.js';
import { verifier, cylindreTouche, boiteTouche, chocsPosition, preparerMobiles } from '../public/collision.js';
import { analyserComplet } from '../public/gcode.js';

const modele = JSON.parse(fs.readFileSync(new URL('../public/modele/machine_legere.json', import.meta.url)));
const calage = calerModele(modele);
const FRAISE = { type: 'plate', diametre: 6, longueur_coupe: 22, longueur_sortie: 30 };
const PIECE = { x: -350, y: -300 }; // coin avant gauche du brut, machine

// Brut 100 × 80 × 20 posé sur le martyr, zéro au coin avant gauche, dessus = Z0
function lancer(gcode, { outil = FRAISE, brides = [], brut = [100, 80, 20], decalage = {} } = {}) {
  const dec = decalageOutil(outil);
  const z0 = TABLE_Z + brut[2];
  const wco = { x: PIECE.x, y: PIECE.y, z: z0 + dec, ...decalage };
  const { segs, avis } = analyserComplet(gcode, { wco, mpos: { x: 0, y: 0, z: 0 } });
  const obstacles = brides.map((b, i) => ({ nom: `bride ${i + 1}`, bride: true, min: [wco.x + b[0], wco.y + b[1], TABLE_Z], max: [wco.x + b[2], wco.y + b[3], z0 + b[4]] }));
  const problemes = verifier({ segs, wco, dec, course: COURSE, outil, plateau: calage.plateau, pieces: calage.pieces, obstacles, brut: { min: [wco.x, wco.y, TABLE_Z], max: [wco.x + brut[0], wco.y + brut[1], z0] } });
  return { problemes, avis, titres: problemes.map((p) => p.titre) };
}
const DEBUT = 'G21 G90\nM3 S12000\nG0 Z5\nG0 X-10 Y40\n';

test('le modèle est calé : plateau, courses, pointe', () => {
  assert.ok(Math.abs(calage.plateau[0].max[2] - TABLE_Z) < 0.05, `martyr à ${calage.plateau[0].max[2]}`);
  for (const a of ['x', 'y', 'z']) {
    const mecanique = modele.butees[a][1] - modele.butees[a][0] - RECUL_ORIGINE;
    assert.ok(-COURSE[a][0] < mecanique, `course ${a} : ${-COURSE[a][0]} doit rester sous ${mecanique}`);
  }
  // en 0,0,0 l'écrou de pince est 30 mm au-dessus de la pointe et centré dessus
  const ecrou = calage.pieces.find((p) => p.nom.startsWith('broche_ecrou'));
  assert.ok(Math.abs(ecrou.min[2] - 30) < 0.05);
  assert.ok(Math.abs(ecrou.min[0] + ecrou.max[0]) < 0.1 && Math.abs(ecrou.min[1] + ecrou.max[1]) < 0.1);
});

test('aucun choc avec le bâti dans toute la course, Z en haut', () => {
  const mobiles = preparerMobiles(calage.pieces, FRAISE, 0), bati = calage.pieces.filter((p) => p.groupe === '1_bati');
  for (let x = COURSE.x[0]; x <= 0; x += 20) for (let y = COURSE.y[0]; y <= 0; y += 20) {
    assert.deepEqual(chocsPosition({ x, y, z: 0 }, mobiles, [], bati, TABLE_Z).map((c) => `${c.mobile.nom} / ${c.obstacle.nom}`), [], `X${x} Y${y}`);
  }
});

test('géométrie : cylindre et boîte contre boîte', () => {
  const b = { min: [0, 0, 0], max: [10, 10, 10] };
  assert.equal(cylindreTouche([-20, 5, 5], [30, 5, 5], 3, 0, 20, b), true, 'traverse');
  assert.equal(cylindreTouche([-20, 5, 10.1], [30, 5, 10.1], 3, 0, 20, b), false, 'passe au-dessus');
  assert.equal(cylindreTouche([-20, 13.1, 5], [30, 13.1, 5], 3, 0, 20, b), false, 'passe à côté');
  assert.equal(cylindreTouche([12.5, 12.5, 5], [12.5, 12.5, 5], 3, 0, 20, b), false, 'coin rond');
  assert.equal(cylindreTouche([12, 12, 5], [12, 12, 5], 3, 0, 20, b), true, 'coin touché');
  assert.equal(cylindreTouche([-20, 5, 30], [5, 5, 5], 3, 0, 20, b), true, 'plongée en biais');
  assert.equal(cylindreTouche([-20, 5, 5], [30, 5, 60], 3, 0, 20, b), false, 'remonte assez tôt');
  const m = { min: [-1, -1, -1], max: [1, 1, 1] };
  assert.equal(boiteTouche([-20, 5, 5], [30, 5, 5], m, b), true);
  assert.equal(boiteTouche([-20, 12, 5], [30, 12, 5], m, b), false);
  assert.equal(boiteTouche([5, 5, 30], [5, 5, 10.5], m, b), true);
});

test('programme propre : rainure puis rapide dans la rainure déjà faite', () => {
  const { problemes, avis } = lancer(`${DEBUT}G1 Z-5 F300\nG1 X110 F800\nG0 X-10\nG0 Z5\nG53 G0 Z-5\nM5`);
  assert.deepEqual(problemes, []); assert.deepEqual(avis, []);
});
test('rapide dans la matière', () => {
  const { problemes } = lancer(`${DEBUT}G0 Z-5\nG0 X50\nG0 Z5`);
  assert.equal(problemes[0].titre, 'Déplacement rapide dans la matière');
  assert.equal(problemes[0].ligne, 5);
});
test('broche arrêtée', () => assert.deepEqual(lancer('G21 G90\nG0 Z5\nG0 X-10 Y40\nG1 Z-2 F300\nG1 X50').titres, ['Usinage avec la broche arrêtée']));
test('bride : outil dedans, puis bride évitée en montant', () => {
  const bride = [[-40, 25, 15, 55, 18]];
  assert.ok(lancer(`${DEBUT}G1 Z-1 F300\nG1 X50`, { brides: bride }).titres.includes('Choc : l’outil contre bride 1'));
  const haut = 'G21 G90\nM3 S12000\nG0 Z25\nG0 X50 Y10\nG0 Z2\nG1 Z-1 F300\nG1 X80\nG0 Z25';
  assert.deepEqual(lancer(haut, { brides: bride }).titres, []);
});
test('pince contre une bride alors que la fraise passe à côté', () => {
  // fraise à 10 mm du bord de la bride : l'écrou (rayon 16) la touche en descendant
  const { titres } = lancer('G21 G90\nM3 S12000\nG0 Z40\nG0 X50 Y40\nG1 Z-15 F300', { brides: [[60, 30, 90, 50, 18]] });
  assert.ok(titres.some((t) => t.startsWith('Choc : l’écrou de pince contre bride')), titres.join());
});
test('courses, martyr, longueur utile', () => {
  assert.ok(lancer(`${DEBUT}G1 X400 F800`).titres.includes('Sort de la course X+'));
  assert.ok(lancer(`${DEBUT}G1 Z-24 F300`).titres.includes('L’outil entre dans le martyr'));
  assert.ok(lancer(`${DEBUT}G1 Z-10 F300\nG1 X50`, { outil: { ...FRAISE, longueur_coupe: 8 } }).titres.includes('Passe plus profonde que la longueur utile'));
});
test('outil court : l’écrou touche le brut ; outil long : non', () => {
  const g = `${DEBUT}G1 Z-18 F300\nG1 X50`;
  assert.ok(lancer(g, { outil: { ...FRAISE, longueur_sortie: 15 } }).titres.includes('Choc : l’écrou de pince contre le brut'));
  assert.deepEqual(lancer(g, { outil: { ...FRAISE, longueur_sortie: 40 } }).titres, []);
});
test('G28 G91 Z0 (Fusion) remonte, G92 est signalé', () => {
  assert.deepEqual(lancer(`${DEBUT}G1 Z-5 F300\nG1 X50\nG28 G91 Z0\nG90\nG0 X90 Y70`).problemes, []);
  assert.equal(lancer(`${DEBUT}G92 X0`).avis.length, 1);
});

test('vis à billes : un tour pour 5 mm, l’écrou reste dans le filet', () => {
  assert.deepEqual(Object.keys(calage.vis).sort(), ['X', 'Y D', 'Y G', 'Z']);
  assert.ok(Math.abs(angleVis('Y D', { x: 0, y: -5, z: 0 }) - 2 * Math.PI) < 1e-9);
  // filet à droite : à un angle fixe, il avance de pas × angle / 2π dans le sens opposé à la rotation de la vis
  const m = { x: 12, y: 0, z: 0 };
  assert.ok(Math.abs((-angleVis('X', m) / (2 * Math.PI)) * PAS_VIS - 12) < 1e-9);
});
