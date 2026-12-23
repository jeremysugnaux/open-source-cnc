// Affiche le brut en train d'être usiné : une grille dont la hauteur est lue dans une texture (carte de hauteurs).

import * as THREE from 'three';

const BOIS = 0xb98a52, COUPE = 0xa87644, FOND = 0x4a2810; // surface d'origine, usinée, et usinée profond

export function creerMatiere(m) {
  const { nx, ny, dx, dy, b } = m, [L, W] = b.max, bas = b.min[2];
  const texture = new THREE.DataTexture(m.h, nx, ny, THREE.RedFormat, THREE.FloatType);
  texture.needsUpdate = true;

  // position = x, y, et 1 si le sommet suit la carte de hauteurs (0 = dessous du brut) ; uv = case lue
  const pos = [], uv = [], idx = [];
  const sommet = (i, j, haut) => {
    pos.push(i === 0 ? 0 : i === nx - 1 ? L : (i + 0.5) * dx, j === 0 ? 0 : j === ny - 1 ? W : (j + 0.5) * dy, haut);
    uv.push((i + 0.5) / nx, (j + 0.5) / ny);
    return pos.length / 3 - 1;
  };
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) sommet(i, j, 1);
  for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    const a = j * nx + i;
    idx.push(a, a + 1, a + nx + 1, a, a + nx + 1, a + nx);
  }
  // les quatre côtés
  const tour = [];
  for (let i = 0; i < nx - 1; i++) tour.push([i, 0]);
  for (let j = 0; j < ny - 1; j++) tour.push([nx - 1, j]);
  for (let i = nx - 1; i > 0; i--) tour.push([i, ny - 1]);
  for (let j = ny - 1; j > 0; j--) tour.push([0, j]);
  const dessous = tour.map(([i, j]) => sommet(i, j, 0));
  tour.forEach(([i, j], k) => {
    const s = (k + 1) % tour.length, h0 = j * nx + i, h1 = tour[s][1] * nx + tour[s][0];
    idx.push(dessous[k], dessous[s], h1, dessous[k], h1, h0);
  });

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(new THREE.BufferAttribute(new Uint32Array(idx), 1));

  // flatShading : les normales sont calculées par la carte graphique, rien à refaire quand la matière change
  const mat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.85, flatShading: true, side: THREE.DoubleSide });
  mat.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { carte: { value: texture }, bas: { value: bas }, bois: { value: new THREE.Color(BOIS) }, coupe: { value: new THREE.Color(COUPE) }, fond: { value: new THREE.Color(FOND) } });
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nuniform sampler2D carte; uniform float bas; varying float vHaut;')
      .replace('#include <begin_vertex>', 'vHaut = texture2D(carte, uv).r;\nvec3 transformed = vec3(position.xy, position.z > 0.5 ? vHaut : bas);');
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform vec3 bois; uniform vec3 coupe; uniform vec3 fond; varying float vHaut;')
      .replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb = vHaut < -0.01 ? mix(coupe, fond, clamp(-vHaut / 9.0, 0.0, 0.85)) : bois; // plus foncé en profondeur : le relief se lit mieux');
  };
  const maille = new THREE.Mesh(geo, mat);
  maille.frustumCulled = false; // les hauteurs ne sont connues que de la carte graphique
  maille.receiveShadow = true;
  return {
    objet: maille,
    actualiser() { texture.needsUpdate = true; },
    liberer() { geo.dispose(); mat.dispose(); texture.dispose(); },
  };
}
