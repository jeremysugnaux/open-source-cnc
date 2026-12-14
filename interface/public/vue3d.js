// Vue 3D de la machine avec Three.js.
// Tout est dessiné en coordonnées MACHINE (mm), Z vers le haut.
// Le programme (en coordonnées pièce) est décalé par le zéro pièce (WCO).

import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const COURSE = { x: [-700, 0], y: [-520, 0], z: [-100, 0] };
const TABLE_Z = COURSE.z[0] - 5; // dessus du plateau, un peu sous la course mini
const COULEURS = { rapide: 0x4a5566, coupe: 0x3d8bfd, fait: 0x2fbf71, trace: 0xe5484d };

export class Vue3D {
  constructor(conteneur) {
    this.conteneur = conteneur;
    this.wco = { x: 0, y: 0, z: 0 };
    this.segments = [];
    this.faites = -1;

    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color(0x0e1014);
    this.camera = new THREE.PerspectiveCamera(40, 1, 1, 10000);
    this.camera.up.set(0, 0, 1);
    this.rendu = new THREE.WebGLRenderer({ antialias: true });
    this.rendu.setPixelRatio(window.devicePixelRatio);
    conteneur.appendChild(this.rendu.domElement);
    this.controles = new OrbitControls(this.camera, this.rendu.domElement);
    this.controles.enableDamping = true;

    this.scene.add(new THREE.AmbientLight(0xffffff, 0.7));
    const soleil = new THREE.DirectionalLight(0xffffff, 1.2);
    soleil.position.set(-200, -600, 800);
    this.scene.add(soleil);

    this.#machine();
    this.groupeProgramme = new THREE.Group();   // parcours, décalé par le WCO
    this.groupePiece = new THREE.Group();       // brut (coordonnées pièce)
    this.groupeSimulateur = new THREE.Group();  // pièce virtuelle du simulateur
    this.scene.add(this.groupeProgramme, this.groupePiece, this.groupeSimulateur);
    this.#origine();
    this.#outil();
    this.#trace();

    new ResizeObserver(() => this.#redimensionner()).observe(conteneur);
    this.#redimensionner();
    this.vue('iso');
    const boucle = () => { this.controles.update(); this.rendu.render(this.scene, this.camera); requestAnimationFrame(boucle); };
    boucle();
  }

  // ------------------------------------------------------------ décor fixe
  #machine() {
    const [x0, x1] = COURSE.x, [y0, y1] = COURSE.y, [z0, z1] = COURSE.z;
    // plateau
    const plateau = new THREE.Mesh(
      new THREE.BoxGeometry(x1 - x0 + 80, y1 - y0 + 80, 18),
      new THREE.MeshLambertMaterial({ color: 0x3a3227 }),
    );
    plateau.position.set((x0 + x1) / 2, (y0 + y1) / 2, TABLE_Z - 9);
    this.scene.add(plateau);
    // grille tous les 50 mm
    const grille = new THREE.GridHelper(Math.max(x1 - x0, y1 - y0), Math.max(x1 - x0, y1 - y0) / 50, 0x55504a, 0x46413b);
    grille.rotation.x = Math.PI / 2;
    grille.position.set((x0 + x1) / 2, (y0 + y1) / 2, TABLE_Z + 0.2);
    this.scene.add(grille);
    // volume de travail (fil de fer)
    const boite = new THREE.Box3(new THREE.Vector3(x0, y0, z0), new THREE.Vector3(x1, y1, z1));
    this.scene.add(new THREE.Box3Helper(boite, 0x30363f));
  }

  #origine() {
    // repère du zéro pièce : X rouge, Y vert, Z bleu
    this.repere = new THREE.AxesHelper(40);
    this.scene.add(this.repere);
  }

  #outil() {
    this.outil = new THREE.Group();
    const fraise = new THREE.Mesh(new THREE.CylinderGeometry(3, 3, 25, 24), new THREE.MeshLambertMaterial({ color: 0xd0d4da }));
    fraise.rotation.x = Math.PI / 2;
    fraise.position.z = 12.5;
    const pince = new THREE.Mesh(new THREE.CylinderGeometry(10, 6, 20, 24), new THREE.MeshLambertMaterial({ color: 0x8a9099 }));
    pince.rotation.x = Math.PI / 2;
    pince.position.z = 35;
    const broche = new THREE.Mesh(new THREE.CylinderGeometry(40, 40, 120, 32), new THREE.MeshLambertMaterial({ color: 0x2b3a4f, transparent: true, opacity: 0.85 }));
    broche.rotation.x = Math.PI / 2;
    broche.position.z = 105;
    this.outil.add(fraise, pince, broche);
    this.scene.add(this.outil);
  }

  #trace() {
    this.maxTrace = 20000;
    this.traceN = 0;
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(this.maxTrace * 3), 3));
    geo.setDrawRange(0, 0);
    this.traceLigne = new THREE.Line(geo, new THREE.LineBasicMaterial({ color: COULEURS.trace, depthTest: false, transparent: true }));
    this.traceLigne.renderOrder = 11;
    this.traceLigne.frustumCulled = false;
    this.scene.add(this.traceLigne);
  }

  #redimensionner() {
    const l = this.conteneur.clientWidth, h = this.conteneur.clientHeight;
    if (!l || !h) return;
    this.rendu.setSize(l, h);
    this.camera.aspect = l / h;
    this.camera.updateProjectionMatrix();
  }

  // ------------------------------------------------------------ API
  // Position machine de la pointe d'outil + décalage pièce
  majPosition(mpos, wpos) {
    this.outil.position.set(mpos.x, mpos.y, mpos.z);
    const wco = { x: mpos.x - wpos.x, y: mpos.y - wpos.y, z: mpos.z - wpos.z };
    if (Math.abs(wco.x - this.wco.x) + Math.abs(wco.y - this.wco.y) + Math.abs(wco.z - this.wco.z) > 1e-4) {
      this.wco = wco;
      for (const g of [this.groupeProgramme, this.groupePiece, this.repere]) g.position.set(wco.x, wco.y, wco.z);
    }
    // trace : on ajoute un point quand l'outil a bougé
    const attr = this.traceLigne.geometry.attributes.position;
    const n = this.traceN;
    if (n > 0) {
      const dx = attr.getX(n - 1) - mpos.x, dy = attr.getY(n - 1) - mpos.y, dz = attr.getZ(n - 1) - mpos.z;
      if (Math.hypot(dx, dy, dz) < 0.05) return;
    }
    if (n >= this.maxTrace) {
      attr.array.copyWithin(0, 3 * (this.maxTrace / 2)); // on garde la 2e moitié
      this.traceN = this.maxTrace / 2;
    }
    attr.setXYZ(this.traceN++, mpos.x, mpos.y, mpos.z);
    attr.needsUpdate = true;
    this.traceLigne.geometry.setDrawRange(0, this.traceN);
  }

  effacerTrace() {
    this.traceN = 0;
    this.traceLigne.geometry.setDrawRange(0, 0);
  }

  // Segments du programme (voir gcode.js)
  majProgramme(segments) {
    this.segments = segments;
    this.groupeProgramme.clear();
    if (!segments.length) return;
    const pos = new Float32Array(segments.length * 6);
    segments.forEach((s, i) => pos.set([s.de.x, s.de.y, s.de.z, s.a.x, s.a.y, s.a.z], i * 6));
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    geo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(segments.length * 6), 3));
    // depthTest false : le parcours reste visible même à l'intérieur du brut
    this.lignes = new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ vertexColors: true, depthTest: false, transparent: true }));
    this.lignes.renderOrder = 10;
    this.groupeProgramme.add(this.lignes);
    this.faites = -1;
    this.majAvancement(0);
  }

  // Colore en vert les lignes déjà exécutées
  majAvancement(faites) {
    if (!this.lignes || faites === this.faites) return;
    this.faites = faites;
    const c = this.lignes.geometry.attributes.color;
    const couleur = new THREE.Color();
    this.segments.forEach((s, i) => {
      couleur.set(s.ligne < faites ? COULEURS.fait : s.rapide ? COULEURS.rapide : COULEURS.coupe);
      c.setXYZ(2 * i, couleur.r, couleur.g, couleur.b);
      c.setXYZ(2 * i + 1, couleur.r, couleur.g, couleur.b);
    });
    c.needsUpdate = true;
  }

  // Brut posé sous le zéro pièce : X 0..longueur, Y 0..largeur, Z -hauteur..0
  majBrut(brut) {
    this.groupePiece.clear();
    if (!brut?.visible || !(brut.longueur > 0 && brut.largeur > 0 && brut.hauteur > 0)) return;
    const m = new THREE.Mesh(
      new THREE.BoxGeometry(brut.longueur, brut.largeur, brut.hauteur),
      new THREE.MeshLambertMaterial({ color: 0xb89a6a, transparent: true, opacity: 0.35, depthWrite: false }),
    );
    m.position.set(brut.longueur / 2, brut.largeur / 2, -brut.hauteur / 2);
    this.groupePiece.add(m, new THREE.LineSegments(new THREE.EdgesGeometry(m.geometry), new THREE.LineBasicMaterial({ color: 0xb89a6a })));
    this.groupePiece.children[1].position.copy(m.position);
  }

  // Pièce virtuelle du simulateur (null pour la cacher)
  majSimulateur(scene) {
    if (JSON.stringify(scene) === this.sceneSim) return;
    this.sceneSim = JSON.stringify(scene);
    this.groupeSimulateur.clear();
    if (!scene) return;
    const mat = new THREE.MeshLambertMaterial({ color: 0x9aa3ad });
    const b = scene.bloc;
    // Bloc percé : on extrude un rectangle avec un trou rond
    const forme = new THREE.Shape();
    forme.moveTo(b.x[0], b.y[0]); forme.lineTo(b.x[1], b.y[0]); forme.lineTo(b.x[1], b.y[1]); forme.lineTo(b.x[0], b.y[1]);
    const trou = new THREE.Path();
    trou.absarc(scene.trou.cx, scene.trou.cy, scene.trou.r, 0, Math.PI * 2, true);
    forme.holes.push(trou);
    const bloc = new THREE.Mesh(new THREE.ExtrudeGeometry(forme, { depth: b.z[1] - b.z[0], bevelEnabled: false, curveSegments: 48 }), mat);
    bloc.position.z = b.z[0];
    const c = scene.bossage;
    const boss = new THREE.Mesh(new THREE.CylinderGeometry(c.r, c.r, c.z[1] - c.z[0], 48), mat);
    boss.rotation.x = Math.PI / 2;
    boss.position.set(c.cx, c.cy, (c.z[0] + c.z[1]) / 2);
    this.groupeSimulateur.add(bloc, boss);
    if (scene.capteur) {
      const k = scene.capteur;
      const capteur = new THREE.Mesh(new THREE.CylinderGeometry(k.r, k.r, k.z[1] - k.z[0], 32), new THREE.MeshLambertMaterial({ color: 0xd4a017 }));
      capteur.rotation.x = Math.PI / 2;
      capteur.position.set(k.cx, k.cy, (k.z[0] + k.z[1]) / 2);
      this.groupeSimulateur.add(capteur);
    }
  }

  // Points de vue : 'dessus', 'face', 'iso', 'programme' (cadre le programme)
  vue(nom) {
    let centre = new THREE.Vector3(-350, -260, -60);
    let taille = 800;
    if (nom === 'programme' && this.lignes) {
      const boite = new THREE.Box3().setFromObject(this.groupeProgramme);
      boite.getCenter(centre);
      taille = Math.max(boite.getSize(new THREE.Vector3()).length() * 1.4, 50);
      nom = 'iso';
    }
    const d = taille * (nom === 'dessus' ? 1.2 : 0.85);
    const positions = {
      dessus: [0, -0.001, 1],
      face: [0, -1, 0.15],
      iso: [0.55, -0.9, 0.75],
    };
    const [px, py, pz] = positions[nom] || positions.iso;
    this.camera.position.set(centre.x + px * d, centre.y + py * d, centre.z + pz * d);
    this.controles.target.copy(centre);
    this.controles.update();
  }
}
