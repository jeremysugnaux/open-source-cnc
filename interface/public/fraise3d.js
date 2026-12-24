// Partie coupante d'une fraise : goujures en hélice à droite, bout plat, rond ou en pointe.

import * as THREE from 'three';

// Le long de Z, de 0 (bout) à longueur. o = outil de la bibliothèque, bout = hauteur du bout non plat
export function creerCoupe(o, longueur, bout) {
  const r = (o?.diametre || 6) / 2;
  const dents = Math.min(8, Math.max(1, Math.round(o?.dents) || 2));
  const parDent = 14, n = parDent * dents;
  const enveloppe = (z) => {
    if (z >= bout) return r;
    return Math.max(0.03, o.type === 'hemispherique' ? Math.sqrt(Math.max(r * r - (r - z) ** 2, 0)) : (r * z) / bout);
  };
  // rayon (1 = arête de coupe) entre une dent et la suivante : dos de la dent, goujure, puis arête suivante
  const creux = dents === 1 ? 0.35 : 0.5;
  const section = (f) => (f < 0.35 ? 1 - 0.08 * f : creux + (0.97 - creux) * Math.abs(Math.cos(Math.PI * Math.min(1, (f - 0.35) / 0.6))) ** 1.5);
  const zs = [];
  for (let k = 0; k < 8 && bout; k++) zs.push((bout * k) / 8);
  const pas = Math.max(r / 5, longueur / 120);
  for (let z = bout; z < longueur; z += pas) zs.push(z);
  zs.push(longueur);

  const pos = [], idx = [];
  for (const z of zs) for (let s = 0; s <= n; s++) {
    const f = (s % parDent) / parDent, a = (2 * Math.PI * s) / n + (z * Math.tan(Math.PI / 6)) / r; // hélice à 30°
    const R = enveloppe(z) * (s === n ? 1 : section(f));
    pos.push(R * Math.cos(a), R * Math.sin(a), z);
  }
  const l = n + 1;
  for (let k = 0; k < zs.length - 1; k++) for (let s = 0; s < n; s++) {
    const a = k * l + s;
    idx.push(a, a + 1, a + l + 1, a, a + l + 1, a + l);
  }
  for (const [k, z] of [[0, 0], [zs.length - 1, longueur]]) { // dessous et dessus
    const c = pos.length / 3;
    pos.push(0, 0, z);
    for (let s = 0; s < n; s++) idx.push(c, k * l + s, k * l + s + 1);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setIndex(idx);
  return new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: 0xf2b84b, metalness: 0.55, roughness: 0.3, flatShading: true, side: THREE.DoubleSide }));
}
