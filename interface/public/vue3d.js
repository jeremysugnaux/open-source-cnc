// Vue 3D de la machine avec Three.js.
// Tout est dessiné en coordonnées MACHINE (mm), Z vers le haut.
// Le programme (en coordonnées pièce) est décalé par le zéro pièce (WCO).

import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { hauteurPointe } from './collision.js';
import { Usinage } from './usinage.js';
import { creerMatiere } from './matiere3d.js';
import { creerCoupe } from './fraise3d.js';
import { creerFilet } from './visbilles.js';
import { COURSE, TABLE_Z, angleVis, decalageOutil, translationGroupe } from './machine.js';

// La fraise tourne au ralenti : à 10 000 tr/min on ne verrait qu'un flou
const TOURS_FRAISE = 1.5; // tours par seconde à l'écran

const COULEURS = { rapide: 0x4a5566, coupe: 0x3d8bfd, fait: 0x2fbf71, trace: 0xe5484d };

export class Vue3D {
  constructor(conteneur) {
    this.conteneur = conteneur;
    this.wco = { x: 0, y: 0, z: 0 };
    this.segments = [];
    this.faites = -1;
    this.dec = 0;            // décalage de la pointe selon la longueur de l'outil monté
    this.aRedessiner = true; // on ne redessine que si quelque chose a changé
    this.affiche = { x: 0, y: 0, z: 0 };  // position dessinée (glisse vers la position reçue)
    this.groupes = {};       // groupes mobiles du modèle 3D
    this.blocDeplacable = false;
    this.blocPos = null;     // position du bloc (zéro pièce) pendant qu'on le déplace
    this.usinage = new Usinage();
    this.fraiseSeule = false;

    this.scene = new THREE.Scene();
    this.decor = new THREE.Group();  // plateau et martyr
    this.scene.add(this.decor);
    this.scene.background = new THREE.Color(0x0e1014);
    this.camera = new THREE.PerspectiveCamera(40, 1, 1, 10000);
    this.camera.up.set(0, 0, 1);
    this.rendu = new THREE.WebGLRenderer({ antialias: true });
    this.rendu.setPixelRatio(window.devicePixelRatio);
    conteneur.appendChild(this.rendu.domElement);
    this.controles = new OrbitControls(this.camera, this.rendu.domElement);
    this.controles.enableDamping = true;
    this.controles.addEventListener('change', () => { this.aRedessiner = true; }); // caméra bougée (souris ou boutons de vue)

    this.scene.add(new THREE.AmbientLight(0xffffff, 0.35));
    const soleil = new THREE.DirectionalLight(0xffffff, 1.6);
    soleil.position.set(-700, -1100, 1100);
    soleil.target.position.set(-260, -300, 0);
    Object.assign(soleil.shadow.camera, { left: -800, right: 800, top: 800, bottom: -800, near: 100, far: 3500 });
    soleil.shadow.mapSize.set(4096, 4096);
    soleil.shadow.bias = -0.0005; soleil.shadow.normalBias = 1.5;
    this.soleil = soleil;
    this.scene.add(soleil, soleil.target);
    // reflets doux pour l'alu et l'acier
    const pmrem = new THREE.PMREMGenerator(this.rendu);
    this.scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    this.scene.environmentIntensity = 0.55;
    pmrem.dispose();

    this.#machine();
    this.groupeBrides = new THREE.Group();
    this.groupeChocs = new THREE.Group();
    this.scene.add(this.groupeBrides, this.groupeChocs);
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
    const boucle = () => {
      const tourne = this.#tournerFraise();
      const bouge = this.#animer() || tourne;
      this.controles.update();
      if (bouge || this.aRedessiner) { this.aRedessiner = false; this.rendu.render(this.scene, this.camera); }
      requestAnimationFrame(boucle);
    };
    boucle();
  }

  // ------------------------------------------------------------ décor fixe
  #machine() {
    // volume atteint par la pointe de l'outil (fil de fer)
    const [x, y, z] = [COURSE.x, COURSE.y, COURSE.z];
    this.volume = new THREE.Box3Helper(new THREE.Box3(new THREE.Vector3(x[0], y[0], z[0]), new THREE.Vector3(x[1], y[1], z[1])), 0x3d5f8f);
    this.scene.add(this.volume);
  }

  // Plateau (base MDF + martyr), aux cotes de mecanique/martyr/
  #plateau(plaques) {
    for (const [i, p] of plaques.entries()) {
      const t = p.max.map((v, k) => v - p.min[k]);
      const m = new THREE.Mesh(new THREE.BoxGeometry(...t), new THREE.MeshStandardMaterial({ color: i ? 0x8a6f4d : 0xb39768, roughness: 0.95 }));
      m.position.set(...p.min.map((v, k) => v + t[k] / 2));
      m.receiveShadow = true;
      this.decor.add(m);
    }
    // quadrillage tous les 50 mm sur le martyr
    const { min, max } = plaques[0], pts = [], zg = max[2] + 0.2;
    for (let gx = min[0]; gx <= max[0] + 0.1; gx += 50) pts.push(gx, min[1], zg, gx, max[1], zg);
    for (let gy = min[1]; gy <= max[1] + 0.1; gy += 50) pts.push(min[0], gy, zg, max[0], gy, zg);
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
    this.decor.add(new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ color: 0x6b5433 })));
  }

  // Charge le modèle de la machine. calage = calerModele(json) de machine.js. url null = pas de modèle.
  async chargerModele(url, calage, { ombres = false, fin = false } = {}) {
    const demande = this.demandeModele = Symbol('modele');
    const gltf = url && await new GLTFLoader().loadAsync(url);
    if (demande !== this.demandeModele) return; // un autre choix a été fait entre-temps
    if (this.modele) {
      this.scene.remove(this.modele);
      this.modele.traverse((o) => { o.geometry?.dispose(); o.material?.dispose(); });
      this.modele = null;
    }
    if (!this.plateauPose) { this.plateauPose = true; this.#plateau(calage.plateau); }
    this.groupes = {};
    this.vis = [];
    this.calage = calage;
    this.rendu.shadowMap.enabled = this.soleil.castShadow = ombres;
    if (gltf) {
      this.modele = gltf.scene;
      this.modele.position.set(...calage.origine.map((v) => -v));
      for (const g of [...this.modele.children]) this.groupes[g.name] = g;
      this.#visBilles(calage.vis, fin);
      this.modele.traverse((o) => { if (o.isMesh) o.castShadow = o.receiveShadow = ombres; });
      this.scene.add(this.modele);
      this.montrerVisserie(this.visserie ?? true);
    }
    this.#montrerMachine();
    this.scene.traverse((o) => { if (o.material) o.material.needsUpdate = true; }); // ombres activées ou non
    this.#placer(this.affiche);
  }

  // Vis à billes : un pivot sur l'axe de chaque vis, avec le filet et tout ce que le moteur entraîne
  #visBilles(liste, fin) {
    for (const [nom, v] of Object.entries(liste)) {
      const k = 'XYZ'.indexOf(nom[0]), groupe = this.groupes[v.groupe];
      if (!groupe) continue;
      const pivot = new THREE.Group();
      pivot.position.set(...v.min.map((x, i) => (i === k ? x : (x + v.max[i]) / 2)));
      const filet = creerFilet(v.max[k] - v.min[k], fin);
      if (k === 0) filet.rotation.y = Math.PI / 2; else if (k === 1) filet.rotation.x = -Math.PI / 2; // dessiné le long de Z
      pivot.add(filet);
      for (const o of groupe.children.filter((x) => x.name.startsWith(`tourne_${nom.replace(' ', '_')}_`))) {
        o.position.sub(pivot.position);
        pivot.add(o);
      }
      groupe.add(pivot);
      this.vis.push({ nom, axe: 'xyz'[k], pivot });
    }
  }

  // Comme dans une CAO : seulement la fraise, la pièce, les brides et le parcours
  montrerFraiseSeule(oui) {
    this.fraiseSeule = oui;
    this.#montrerMachine();
  }

  #montrerMachine() {
    const oui = !this.fraiseSeule;
    if (this.modele) this.modele.visible = oui;
    this.broche.visible = oui && !this.modele;
    this.decor.visible = this.volume.visible = this.groupeSimulateur.visible = oui;
    this.aRedessiner = true;
  }

  montrerParcours(oui) {
    this.groupeProgramme.visible = this.traceLigne.visible = oui;
    this.aRedessiner = true;
  }

  montrerVisserie(oui) {
    this.visserie = oui;
    this.modele?.traverse((o) => { if (o.name.startsWith('visserie')) o.visible = oui; });
    this.aRedessiner = true;
  }

  #origine() {
    // repère du zéro pièce : X rouge, Y vert, Z bleu
    this.repere = new THREE.AxesHelper(40);
    this.scene.add(this.repere);
  }

  // this.outil suit la position machine : la pince est toujours à +30 mm, la pointe dépend de la longueur sortie
  #outil() {
    this.outil = new THREE.Group();
    this.broche = new THREE.Group(); // broche simple, montrée seulement sans le modèle 3D
    const pince = new THREE.Mesh(new THREE.CylinderGeometry(16, 16, 20, 32), new THREE.MeshStandardMaterial({ color: 0x8a9099, roughness: 0.5 }));
    pince.rotation.x = Math.PI / 2;
    pince.position.z = 40;
    const corps = new THREE.Mesh(new THREE.BoxGeometry(90, 90, 220), new THREE.MeshStandardMaterial({ color: 0x2b3a4f, transparent: true, opacity: 0.85 }));
    corps.position.z = 190;
    this.broche.add(pince, corps);
    this.outil.add(this.broche);
    this.scene.add(this.outil);
    this.majOutil(null);
  }

  // Fraise de la bibliothèque : diamètre, longueur sortie, longueur utile et forme du bout
  majOutil(o) {
    const cle = JSON.stringify([o?.type, o?.diametre, o?.longueur_sortie, o?.longueur_coupe, o?.dents, o?.angle]);
    if (cle === this.cleOutil) return;
    this.cleOutil = cle;
    this.dec = decalageOutil(o);
    this.usinage.outil(o);
    if (this.fraise) { this.outil.remove(this.fraise); this.fraise.traverse((x) => { x.geometry?.dispose(); x.material?.dispose(); }); }
    this.fraise = new THREE.Group();
    const r = (o?.diametre || 6) / 2, sortie = 30 + this.dec;
    const utile = Math.min(o?.longueur_coupe > 0 ? o.longueur_coupe : sortie * 0.7, sortie);
    const bout = Math.min({ hemispherique: r, chanfrein: hauteurPointe(o, r), gravure: hauteurPointe(o, r), foret: r * 0.6, palpeur: 2 * r }[o?.type] ?? 0, sortie);
    const ajouter = (geo, z, couleur) => {
      const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: couleur, metalness: 0.5, roughness: 0.35 }));
      m.rotation.x = Math.PI / 2;
      m.position.z = z;
      this.fraise.add(m);
    };
    const cylindre = (z0, z1, rayon, couleur) => z1 - z0 > 1e-3 && ajouter(new THREE.CylinderGeometry(rayon, rayon, z1 - z0, 32), (z0 + z1) / 2, couleur);
    if (o?.type === 'palpeur') {
      ajouter(new THREE.SphereGeometry(r, 24, 16), r, 0xc03030);
      cylindre(r, Math.min(15, sortie), Math.max(r * 0.6, 0.4), 0xd0d4da);
      cylindre(Math.min(15, sortie), sortie, 10, 0x3a4048);
    } else {
      this.fraise.add(creerCoupe(o, Math.max(utile, bout), bout)); // doré : partie qui coupe
      cylindre(Math.max(utile, bout), sortie, r, 0xd0d4da);     // gris : queue
    }
    this.fraise.position.z = -this.dec;
    this.outil.add(this.fraise);
    this.#placerPiece();
    this.aRedessiner = true;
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
    this.aRedessiner = true;
  }

  // Le programme et le brut suivent le zéro pièce, ramené à la pointe de l'outil monté
  #placerPiece() {
    const w = this.blocPos || this.wco;
    for (const g of [this.groupeProgramme, this.groupePiece, this.repere, this.groupeBrides]) g?.position.set(w.x, w.y, w.z - this.dec);
    this.aRedessiner = true;
  }

  // Dessine le bloc (et le programme) à un autre zéro pièce { x, y, z }, null = le vrai
  placerBloc(pos) {
    this.blocPos = pos;
    this.#placerPiece();
  }

  // Le bloc se prend et se glisse à la souris quand blocDeplacable est vrai.
  // limiter(x, y) corrige le coin avant gauche, fin(x, y) est appelé au lâcher.
  surDeplacementBloc({ limiter, fin }) {
    const toile = this.rendu.domElement, rayon = new THREE.Raycaster(), touche = new THREE.Vector3();
    let prise = null;
    const viser = (e) => {
      const r = toile.getBoundingClientRect();
      rayon.setFromCamera(new THREE.Vector2(((e.clientX - r.left) / r.width) * 2 - 1, 1 - ((e.clientY - r.top) / r.height) * 2), this.camera);
      return rayon.ray;
    };
    const surBloc = (e) => {
      const b = this.usinage.matiere?.b, p = this.groupePiece.position;
      if (!this.blocDeplacable || !b) return null;
      return viser(e).intersectBox(new THREE.Box3(new THREE.Vector3(...b.min).add(p), new THREE.Vector3(...b.max).add(p)), touche);
    };
    toile.addEventListener('pointerdown', (e) => {
      if (e.button !== 0 || !surBloc(e)) return;
      e.stopImmediatePropagation(); // la caméra ne tourne pas
      toile.setPointerCapture(e.pointerId);
      const p = this.groupePiece.position;
      prise = { plan: new THREE.Plane(new THREE.Vector3(0, 0, 1), -touche.z), dx: touche.x - p.x, dy: touche.y - p.y, z: p.z + this.dec };
      toile.style.cursor = 'grabbing';
    }, { capture: true });
    toile.addEventListener('pointermove', (e) => {
      if (!prise) { toile.style.cursor = !e.buttons && surBloc(e) ? 'grab' : ''; return; }
      e.stopImmediatePropagation();
      if (!viser(e).intersectPlane(prise.plan, touche)) return;
      const [x, y] = limiter(touche.x - prise.dx, touche.y - prise.dy);
      prise.bouge = true;
      this.placerBloc({ x, y, z: prise.z });
    }, { capture: true });
    const lacher = (e) => {
      if (!prise) return;
      e.stopImmediatePropagation();
      const { bouge } = prise;
      prise = null;
      toile.style.cursor = '';
      if (bouge) fin(this.blocPos.x, this.blocPos.y);
    };
    toile.addEventListener('pointerup', lacher, { capture: true });
    toile.addEventListener('pointercancel', lacher, { capture: true });
  }

  // Place prise par la coupe du programme, depuis le zéro pièce. null s'il ne coupe rien.
  etendueCoupe() {
    if (this.etendue !== undefined) return this.etendue;
    let e = null;
    const r = this.usinage.rayon;
    for (const s of this.segments) for (const p of [s.de, s.a]) {
      if (s.rapide || p.z >= 0) continue;
      e ||= { x: 0, y: 0, profondeur: 0 };
      e.x = Math.max(e.x, p.x + r); e.y = Math.max(e.y, p.y + r); e.profondeur = Math.max(e.profondeur, -p.z);
    }
    return (this.etendue = e);
  }

  // Dessine la machine à une position machine donnée
  #placer(m) {
    this.outil.position.set(m.x, m.y, m.z);
    for (const [nom, g] of Object.entries(this.groupes)) {
      const t = translationGroupe(nom, m), d = translationGroupe(nom, this.calage.depart);
      g.position.set(t[0] + d[0], t[1] + d[1], t[2] + d[2]);
    }
    for (const v of this.vis || []) v.pivot.rotation[v.axe] = angleVis(v.nom, m) % (2 * Math.PI);
    this.aRedessiner = true;
  }

  // Sens horaire vu de dessus (M3), tant que la broche tourne
  #tournerFraise() {
    const t = performance.now(), dt = Math.min(0.1, (t - (this.tFraise || t)) / 1000);
    this.tFraise = t;
    if (!this.brocheTourne || this.apercuPos) return false;
    this.fraise.rotation.z = (this.fraise.rotation.z - 2 * Math.PI * TOURS_FRAISE * dt) % (2 * Math.PI);
    return true;
  }

  // Entre deux positions reçues, la machine glisse au lieu de sauter
  #animer() {
    if (this.apercuPos || !this.trajet) return false;
    const t = Math.min(1, (performance.now() - this.trajet.debut) / this.trajet.duree);
    for (const a of ['x', 'y', 'z']) this.affiche[a] = this.trajet.de[a] + (this.trajet.vers[a] - this.trajet.de[a]) * t;
    if (t >= 1) this.trajet = null;
    this.#placer(this.affiche);
    return true;
  }

  // ------------------------------------------------------------ API
  // Position machine de la pointe d'outil + décalage pièce
  majPosition(mpos, wpos) {
    const vers = this.trajet?.vers ?? this.affiche;
    if (vers.x !== mpos.x || vers.y !== mpos.y || vers.z !== mpos.z) {
      const maintenant = performance.now();
      const duree = Math.min(300, Math.max(40, maintenant - (this.dernierePos || 0)));
      this.trajet = { de: { ...this.affiche }, vers: { ...mpos }, debut: maintenant, duree };
    }
    this.dernierePos = performance.now();
    const wco = { x: mpos.x - wpos.x, y: mpos.y - wpos.y, z: mpos.z - wpos.z };
    if (Math.abs(wco.x - this.wco.x) + Math.abs(wco.y - this.wco.y) + Math.abs(wco.z - this.wco.z) > 1e-4) {
      this.wco = wco;
      this.#placerPiece();
      this.aRedessiner = true;
    }
    mpos = { ...mpos, z: mpos.z - this.dec }; // la trace est celle de la pointe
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
    this.aRedessiner = true;
  }

  // Montre la machine à une autre position (curseur, alerte) sans rien déplacer. null = retour à la vraie position
  apercu(mpos) {
    this.apercuPos = mpos;
    this.#placer(mpos || this.affiche);
  }

  // Brides, en coordonnées pièce : { x, y, l, p, h } ; elles descendent jusqu'au plateau
  majBrides(brides, wcoZ) {
    this.groupeBrides.clear();
    for (const b of brides) {
      const bas = TABLE_Z - (wcoZ - this.dec), haut = b.h;
      if (haut <= bas) continue;
      const m = new THREE.Mesh(new THREE.BoxGeometry(b.l, b.p, haut - bas), new THREE.MeshStandardMaterial({ color: 0xd4691e, roughness: 0.6 }));
      m.position.set(b.x, b.y, (haut + bas) / 2);
      m.castShadow = m.receiveShadow = true;
      this.groupeBrides.add(m);
    }
    this.aRedessiner = true;
  }

  // Encadre en rouge les pièces qui se touchent : liste de { min, max } en coordonnées machine
  majChocs(boites) {
    const cle = JSON.stringify(boites);
    if (cle === this.cleChocs) return;
    this.cleChocs = cle;
    this.groupeChocs.clear();
    for (const b of boites) {
      const t = b.max.map((v, k) => v - b.min[k] + 2);
      const m = new THREE.Mesh(new THREE.BoxGeometry(...t), new THREE.MeshBasicMaterial({ color: 0xff2020, transparent: true, opacity: 0.4, depthTest: false }));
      m.position.set(...b.min.map((v, k) => (v + b.max[k]) / 2));
      m.renderOrder = 12;
      this.groupeChocs.add(m);
    }
    this.aRedessiner = true;
  }

  // Enlève la matière traversée par l'outil depuis la position précédente
  majUsinage(machine, travail) {
    const { mpos: m, wpos: w } = machine;
    this.brocheTourne = machine.broche > 0 && this.usinage.coupe; // un palpeur ne tourne pas
    if (this.usinage.avancer(w, travail, machine.etat, { x: m.x - w.x, y: m.y - w.y, z: m.z - w.z })) {
      this.matiere?.actualiser();
      this.aRedessiner = true;
    }
  }

  effacerTrace() {
    this.aRedessiner = true;
    this.traceN = 0;
    this.traceLigne.geometry.setDrawRange(0, 0);
  }

  // Segments du programme (voir gcode.js)
  majProgramme(segments) {
    this.segments = segments;
    this.usinage.programme(segments);
    this.etendue = undefined;
    this.groupeProgramme.clear();
    this.aRedessiner = true;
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
    this.aRedessiner = true;
  }

  // Brut neuf posé sous le zéro pièce : X 0..longueur, Y 0..largeur, Z -hauteur..0
  majBrut(brut) {
    this.matiere?.liberer();
    this.matiere = null;
    this.groupePiece.clear();
    this.aRedessiner = true;
    this.usinage.brut(brut?.visible ? brut : null);
    if (!this.usinage.matiere) return;
    this.matiere = creerMatiere(this.usinage.matiere);
    this.groupePiece.add(this.matiere.objet);
  }

  // Pièce virtuelle du simulateur (null pour la cacher)
  majSimulateur(scene) {
    if (JSON.stringify(scene) === this.sceneSim) return;
    this.sceneSim = JSON.stringify(scene);
    this.groupeSimulateur.clear();
    this.aRedessiner = true;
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
    this.pieceTest = [bloc, boss];
    for (const m of this.pieceTest) m.visible = this.pieceTestVisible ?? true;
    this.groupeSimulateur.add(bloc, boss);
    if (scene.capteur) {
      const k = scene.capteur;
      const capteur = new THREE.Mesh(new THREE.CylinderGeometry(k.r, k.r, k.z[1] - k.z[0], 32), new THREE.MeshLambertMaterial({ color: 0xd4a017 }));
      capteur.rotation.x = Math.PI / 2;
      capteur.position.set(k.cx, k.cy, (k.z[0] + k.z[1]) / 2);
      this.groupeSimulateur.add(capteur);
    }
  }

  // La pièce de palpage du simulateur gêne quand on essaie un vrai programme : on peut la cacher
  montrerPieceTest(oui) {
    this.pieceTestVisible = oui;
    for (const m of this.pieceTest || []) m.visible = oui;
    this.aRedessiner = true;
  }

  // Points de vue : 'dessus', 'face', 'iso', 'programme' (cadre le programme)
  vue(nom) {
    let centre = new THREE.Vector3(-265, -290, -50);
    let taille = 1550;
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
