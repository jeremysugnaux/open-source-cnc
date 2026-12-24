// Filet des vis à billes SFU1605 : Ø16, pas de 5 mm à droite, gorge ronde pour des billes de 3,175 mm.

import * as THREE from 'three';
import { PAS_VIS } from './machine.js';

const RAYON = 7.9, DEMI_GORGE = 1.75, FOND = 1.3; // mm

// Tige filetée le long de Z, de 0 à longueur. fin = plus de facettes (PC)
export function creerFilet(longueur, fin) {
  const secteurs = fin ? 28 : 14;
  // profil sur un pas : [avance, rayon, gorge ?]
  const profil = [[0, RAYON, 0]];
  const n = fin ? 6 : 4;
  for (let i = 0; i <= n; i++) {
    const u = -1 + (2 * i) / n;
    profil.push([PAS_VIS / 2 + u * DEMI_GORGE, RAYON - FOND * Math.sqrt(1 - u * u), i > 0 && i < n ? 1 : 0]);
  }
  const pos = [], coul = [], idx = [];
  const colonnes = [];
  const clair = new THREE.Color(0xc4c9cf), sombre = new THREE.Color(0x555b63);
  // une colonne par (tour, point du profil) ; chaque colonne est une hélice d'un tour
  for (let k = -1; k * PAS_VIS < longueur; k++) for (const p of profil) colonnes.push([k * PAS_VIS + p[0], p[1], p[2]]);
  for (const [z0, r, gorge] of colonnes) {
    for (let s = 0; s <= secteurs; s++) {
      const a = (2 * Math.PI * s) / secteurs, c = gorge ? sombre : clair;
      pos.push(r * Math.cos(a), r * Math.sin(a), Math.min(longueur, Math.max(0, z0 + (s / secteurs) * PAS_VIS)));
      coul.push(c.r, c.g, c.b);
    }
  }
  const l = secteurs + 1;
  for (let c = 0; c < colonnes.length - 1; c++) for (let s = 0; s < secteurs; s++) {
    const a = c * l + s, zs = [a, a + 1, a + l, a + l + 1].map((i) => pos[3 * i + 2]);
    if (Math.max(...zs) - Math.min(...zs) < 1e-6) continue; // hors de la tige
    idx.push(a, a + 1, a + l + 1, a, a + l + 1, a + l);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(coul, 3));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  const acier = new THREE.MeshStandardMaterial({ vertexColors: true, metalness: 0.65, roughness: 0.3 });
  const tige = new THREE.Mesh(geo, acier);
  // bouts fermés
  for (const z of [0, longueur]) {
    const bout = new THREE.Mesh(new THREE.CircleGeometry(RAYON - 0.3, secteurs), new THREE.MeshStandardMaterial({ color: 0xaab0b7, metalness: 0.65, roughness: 0.4, side: THREE.DoubleSide }));
    bout.position.z = z;
    tige.add(bout);
  }
  return tige;
}
