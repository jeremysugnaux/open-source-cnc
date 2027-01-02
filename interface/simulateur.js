// Simulateur FluidNC / Grbl très simplifié.
// Il se comporte comme un port série : on lui écrit du texte (write) et il
// répond ligne par ligne (événement 'line'). Aucune machine réelle n'est touchée.
//
// Ce qu'il sait faire :
//  - démarrage en Alarme (comme une machine avec prise d'origine), $H et $X
//  - G0 / G1 / G2 / G3 (arcs et hélices en plan XY, découpés en segments), G90 / G91, G20 / G21
//  - G92, G10 L20 P0/P1 (zéro pièce), G53 (coordonnées machine)
//  - jog $J=..., annulation du jog (0x85)
//  - broche M3 / M4 / M5 avec S
//  - temps réel : ? (état), ! (pause), ~ (reprise), Ctrl-X (reset)
//  - overrides avance (0x90-0x94), rapides (0x95-0x97), broche (0x99-0x9D)
//  - G28 / G30 : retour au zéro machine (par le point intermédiaire)
//  - limites logicielles sur la course de la machine (COURSE, dans public/machine.js)
//  - palpage G38.2 / G38.3 sur une pièce virtuelle (voir SCENE plus bas)
//  - G4 (attente de fin de mouvement), G10 L2 (décalage en coordonnées machine)
//  - entrées de l'armoire (méthode entree()) : AU / K1 sur reset_pin (IN8) et sélecteur
//    broche S3 sur safety_door_pin (IN9), rapportées dans Pn: avec le palpeur (P)

import { EventEmitter } from 'node:events';
import { COURSE, TABLE_Z, SORTIE_REFERENCE } from './public/machine.js';
export { COURSE };

const VITESSE_RAPIDE = 5000; // mm/min pour G0
const TAMPON = 16;            // nombre de mouvements que le "planificateur" accepte
const PAS_MS = 20;            // pas de simulation

// ---- Pièce virtuelle pour tester le palpage (coordonnées MACHINE, en mm) ----
// Le palpeur est simulé comme une bille de Ø 2 mm : la position rapportée est
// le bas de la bille (pointe de l'outil). Il n'y a pas de plaque de palpage :
// pour tester le zéro Z, mets l'épaisseur de plaque à 0.
export const SCENE = {
  rayonBille: 1,
  // Bloc 200 x 150 posé sur la table, avec un trou débouchant Ø 30 au centre
  bloc: { x: [-450, -250], y: [-350, -200], z: [TABLE_Z, -70] },
  trou: { cx: -350, cy: -275, r: 15 },
  // Bossage cylindrique Ø 40, dessus à Z -80
  bossage: { cx: -150, cy: -100, r: 20, z: [TABLE_Z, -80] },
  // Capteur d'outil fixe (tool setter) Ø 20, dessus à Z -60
  capteur: { cx: -480, cy: -480, r: 10, z: [TABLE_Z, -60] },
  // Longueur de l'outil de référence : un outil plus long touche plus haut
  longueurReference: SORTIE_REFERENCE,
};

// Distance signée au solide (négative = dedans)
function distanceBoite(p, b) {
  const q = ['x', 'y', 'z'].map((a) => Math.max(b[a][0] - p[a], p[a] - b[a][1]));
  const dehors = Math.hypot(...q.map((v) => Math.max(v, 0)));
  return dehors + Math.min(Math.max(...q), 0);
}
function distanceCylindre(p, c) {
  const dr = Math.hypot(p.x - c.cx, p.y - c.cy) - c.r;
  const dz = c.z ? Math.max(c.z[0] - p.z, p.z - c.z[1]) : -Infinity;
  return Math.min(Math.max(dr, dz), 0) + Math.hypot(Math.max(dr, 0), Math.max(dz, 0));
}
function distanceScene(p) {
  const bloc = Math.max(distanceBoite(p, SCENE.bloc), -distanceCylindre(p, SCENE.trou));
  return Math.min(bloc, distanceCylindre(p, SCENE.bossage), distanceCylindre(p, SCENE.capteur));
}
// La bille touche si son centre (pointe + rayon en Z) est à moins d'un rayon du solide
// decalage = longueur de l'outil monté - longueur de référence (la pointe est plus bas)
// Arc G2 (horaire) / G3 dans le plan XY, avec I/J (centre relatif) ou R, Z interpolé (hélice).
// Renvoie la liste des points (~0,5 mm d'écart), ou null si l'arc est incohérent.
function pointsArc(de, a, arc, horaire) {
  let cx, cy;
  if (arc.R !== undefined) {
    const dx = a.x - de.x, dy = a.y - de.y, d = Math.hypot(dx, dy);
    const r = Math.abs(arc.R);
    if (d < 1e-9 || r < d / 2 - 1e-3) return null; // R ne permet pas le cercle complet
    const h = Math.sqrt(Math.max(r * r - (d * d) / 4, 0));
    let sens = horaire ? 1 : -1;
    if (arc.R < 0) sens = -sens; // R négatif = grand arc
    cx = de.x + dx / 2 + (sens * h * dy) / d;
    cy = de.y + dy / 2 - (sens * h * dx) / d;
  } else {
    if (arc.I === undefined && arc.J === undefined) return null;
    cx = de.x + (arc.I || 0);
    cy = de.y + (arc.J || 0);
  }
  const r = Math.hypot(de.x - cx, de.y - cy);
  if (r < 1e-6 || Math.abs(Math.hypot(a.x - cx, a.y - cy) - r) > 0.005 + r * 0.001) return null;
  const a0 = Math.atan2(de.y - cy, de.x - cx);
  let balayage = Math.atan2(a.y - cy, a.x - cx) - a0;
  if (horaire && balayage >= -1e-9) balayage -= 2 * Math.PI; // départ = arrivée : cercle complet
  if (!horaire && balayage <= 1e-9) balayage += 2 * Math.PI;
  const n = Math.max(4, Math.ceil((Math.abs(balayage) * r) / 0.5));
  const pts = [];
  for (let i = 1; i <= n; i++) {
    const t = i / n, ang = a0 + balayage * t;
    pts.push(i === n ? { ...a } : { x: cx + r * Math.cos(ang), y: cy + r * Math.sin(ang), z: de.z + (a.z - de.z) * t });
  }
  return pts;
}

function enContact(pointe, decalage = 0) {
  const r = SCENE.rayonBille;
  return distanceScene({ x: pointe.x, y: pointe.y, z: pointe.z - decalage + r }) <= r;
}

export class Simulateur extends EventEmitter {
  constructor() {
    super();
    this.mpos = { x: 0, y: 0, z: 0 };
    this.wco = { x: 0, y: 0, z: 0 };     // décalage pièce (G54)
    this.g92 = { x: 0, y: 0, z: 0 };
    this.absolu = true;
    this.pouces = false;
    this.avance = 500;                   // F courant, mm/min
    this.modeMvt = 0;                    // 0 = G0, 1 = G1, 2 = G2, 3 = G3
    this.broche = { s: 0, on: false, sens: 'M3' };
    // SIM_SANS_ORIGINE=1 : machine sans capteurs, prête dès l'allumage (pas de prise d'origine)
    this.etat = process.env.SIM_SANS_ORIGINE ? 'Idle' : 'Alarm';
    this.params = new Map();             // paramètres nommés #<_nom>, en mémoire vive comme dans FluidNC
    this.enPause = false;
    this.file = [];                      // mouvements en attente
    this.mvt = null;                     // mouvement en cours
    this.lignesEnAttente = [];           // lignes reçues mais pas encore acceptées (tampon plein)
    this.reste = '';
    this.timer = null;
    this.acceleration = Number(process.env.SIM_ACCELERATION) || 1; // 10 = dix fois plus vite que la vraie machine
    this.ov = { f: 100, r: 100, s: 100 }; // overrides en %
    this.decalageOutil = 0;               // longueur outil - longueur de référence (mm)
    this.attente = null;                 // G38 ou G4 : le "ok" est envoyé à la fin du mouvement
    // Entrées câblées de l'armoire (voir electronique/commande_marche_arret.md)
    this.au = false;     // IN8 ouvert : AU enfoncé ou K1 retombé (Arrêt S2, pas encore de Marche)
    this.porte = false;  // IN9 ouvert : sélecteur S3 sur OUTIL
    this.door = false;   // état « Door » de FluidNC : reste vrai jusqu'à la reprise (~) porte fermée
  }

  // Simule une entrée câblée (bouton de l'interface, en mode simulateur seulement)
  entree(nom, actif) {
    if (nom === 'au') {
      if (actif === this.au) return;
      this.au = actif;
      if (actif) {
        // reset_pin : comme un Ctrl-X. K1 retombe aussi : moteurs sans couple, position perdue → Alarme
        const enMouvement = this.mvt && !this.enPause;
        this.#reset();
        this.etat = 'Alarm';
        if (enMouvement) this.#dire('ALARM:3');
        this.#dire('[MSG:INFO: Reset pin actif (AU ou puissance coupée)]');
      }
    } else if (nom === 'porte') {
      if (actif === this.porte) return;
      this.porte = actif;
      if (actif && this.etat !== 'Alarm') {
        if (this.etat === 'Jog') this.#annulerJog();
        this.door = true; // avance en pause, broche arrêtée
        this.#dire('[MSG:INFO: Safety door ouverte (S3 sur OUTIL)]');
      }
    }
  }

  ouvrir() {
    this.timer = setInterval(() => this.#tick(), PAS_MS);
    setTimeout(() => {
      this.#dire('');
      this.#dire("Grbl 3.9 [FluidNC v3.9 (simulateur) '$' for help]");
      this.#dire('[MSG:INFO: Simulateur prêt, aucune machine réelle connectée]');
      this.#dire('[MSG:INFO: Pièce virtuelle : bloc X-450..-250 Y-350..-200 dessus Z-70, trou Ø30 en X-350 Y-275, bossage Ø40 en X-150 Y-100 dessus Z-80, capteur d\'outil Ø20 en X-480 Y-480 dessus Z-60 (coordonnées machine)]');
      this.#dire("[MSG:'$H'|'$X' to unlock]");
    }, 100);
  }

  fermer() {
    clearInterval(this.timer);
    this.timer = null;
  }

  // Le serveur écrit ici comme sur un port série.
  write(texte) {
    for (const c of texte) {
      const code = c.charCodeAt(0);
      if (c === '?') { this.#rapport(); continue; }
      if (c === '!') { this.#pause(); continue; }
      if (c === '~') { this.#reprise(); continue; }
      if (code === 0x18) { this.#reset(); continue; }
      if (code === 0x85) { this.#annulerJog(); continue; }
      if (code >= 0x80) { this.#override(code); continue; }
      if (c === '\n') {
        const ligne = this.reste.replace(/\r/g, '').trim();
        this.reste = '';
        this.lignesEnAttente.push(ligne);
        this.#accepterLignes();
      } else {
        this.reste += c;
      }
    }
  }

  #dire(ligne) { this.emit('line', ligne); }

  // ---- temps réel ----
  #rapport() {
    const f = (n) => n.toFixed(3);
    const m = this.mpos;
    // dans le simulateur, l'arrêt est instantané
    const etat = this.door ? `Door:${this.porte ? 1 : 0}` : this.enPause ? 'Hold:0' : this.etat;
    const vitesse = this.mvt && !this.enPause && !this.door ? this.#vitesse(this.mvt) : 0;
    const brocheOn = this.broche.on && !this.door && !this.au;
    const s = brocheOn ? Math.round(this.broche.s * this.ov.s / 100) : 0;
    let r = `<${etat}|MPos:${f(m.x)},${f(m.y)},${f(m.z)}|FS:${Math.round(vitesse)},${s}`;
    r += `|WCO:${f(this.wco.x + this.g92.x)},${f(this.wco.y + this.g92.y)},${f(this.wco.z + this.g92.z)}`;
    r += `|Ov:${this.ov.f},${this.ov.r},${this.ov.s}`;
    if (brocheOn) r += `|A:${this.broche.sens === 'M4' ? 'C' : 'S'}`;
    const pn = (enContact(this.mpos, this.decalageOutil) ? 'P' : '') + (this.porte ? 'D' : '') + (this.au ? 'R' : '');
    if (pn) r += `|Pn:${pn}`;
    r += '>';
    this.#dire(r);
  }

  #override(code) {
    const borne = (v) => Math.min(200, Math.max(10, v));
    const o = this.ov;
    switch (code) {
      case 0x90: o.f = 100; break;
      case 0x91: o.f = borne(o.f + 10); break;
      case 0x92: o.f = borne(o.f - 10); break;
      case 0x93: o.f = borne(o.f + 1); break;
      case 0x94: o.f = borne(o.f - 1); break;
      case 0x95: o.r = 100; break;
      case 0x96: o.r = 50; break;
      case 0x97: o.r = 25; break;
      case 0x99: o.s = 100; break;
      case 0x9a: o.s = borne(o.s + 10); break;
      case 0x9b: o.s = borne(o.s - 10); break;
      case 0x9c: o.s = borne(o.s + 1); break;
      case 0x9d: o.s = borne(o.s - 1); break;
      default: break; // autres codes ignorés
    }
  }

  // Vitesse réelle d'un mouvement, overrides compris (les jogs et palpages n'en tiennent pas compte)
  #vitesse(m) {
    if (m.jog || m.palpage) return m.f;
    return m.f * (m.rapide ? this.ov.r : this.ov.f) / 100;
  }

  #pause() {
    if (this.etat === 'Run' || this.etat === 'Jog' || this.file.length) this.enPause = true;
  }

  #reprise() {
    if (this.door) {
      if (this.porte) return; // S3 encore sur OUTIL : FluidNC ne reprend pas
      this.door = false;      // la broche se rallume (elle était restée « on » dans le modal)
      return;
    }
    if (this.enPause) this.enPause = false;
  }

  #reset() {
    const enMouvement = this.mvt && !this.enPause;
    this.file = [];
    this.mvt = null;
    this.lignesEnAttente = [];
    this.attente = null;
    this.enPause = false;
    this.broche.on = false;
    this.door = this.porte; // S3 toujours sur OUTIL : on reste en « Door »
    this.absolu = true;
    this.modeMvt = 0;
    // Un reset pendant un mouvement fait perdre la position : la vraie machine passe en Alarme.
    if (enMouvement || this.etat === 'Alarm') this.etat = 'Alarm';
    else this.etat = 'Idle';
    this.#dire('');
    this.#dire("Grbl 3.9 [FluidNC v3.9 (simulateur) '$' for help]");
    if (this.etat === 'Alarm') this.#dire("[MSG:'$H'|'$X' to unlock]");
  }

  #annulerJog() {
    if (this.etat !== 'Jog') return;
    this.file = this.file.filter((m) => !m.jog);
    if (this.mvt?.jog) this.mvt = null;
    this.etat = 'Idle';
  }

  // ---- lignes ----
  #accepterLignes() {
    while (this.lignesEnAttente.length && this.file.length < TAMPON && !this.attente) {
      const ligne = this.lignesEnAttente.shift();
      const r = this.#executer(ligne);
      if (r !== null) this.#dire(r); // null = réponse différée (palpage, G4)
    }
  }

  #executer(brut) {
    // (MSG, texte) : FluidNC renvoie le texte aux interfaces
    const message = brut.match(/\(MSG,(.*?)\)/i);
    if (message) this.#dire(`[MSG:INFO: MSG,${message[1]}]`);
    const ligne = brut.replace(/\(.*?\)/g, '').replace(/;.*$/, '').trim().toUpperCase();
    if (!ligne) return 'ok';

    if (ligne.startsWith('$')) return this.#commandeDollar(ligne);
    if (this.etat === 'Alarm') return 'error:9'; // G-code bloqué en alarme
    const param = ligne.match(/^#<(_\w+)>=([-+]?\d*\.?\d+)$/);
    if (param) { this.params.set(param[1], parseFloat(param[2])); return 'ok'; }
    // M0 : finit les mouvements, puis pause jusqu'à la reprise (~, ou bouton câblé sur cycle_start_pin).
    // Comme dans FluidNC, le « ok » n'arrive qu'après la reprise.
    if (/M0*(?![\d.])/.test(ligne)) {
      const reste = ligne.replace(/M0*(?![\d.])/, '').trim();
      const r = reste ? this.#gcode(reste, false) : 'ok';
      if (r !== 'ok') return r;
      this.attente = { type: 'M0', arretee: false };
      return null;
    }
    return this.#gcode(ligne, false);
  }

  #commandeDollar(l) {
    if ((l === '$X' || l === '$H' || l.startsWith('$J=')) && this.au) {
      this.#dire('[MSG:ERR: Reset pin actif : relâcher l\'AU et appuyer sur Marche]');
      return 'error:9';
    }
    if (l === '$X') {
      this.etat = 'Idle';
      this.door = this.porte;
      this.#dire('[MSG:Caution: Unlocked]');
      return 'ok';
    }
    if (l === '$H') {
      // Prise d'origine : on va en 0,0,0 machine (instantané dans le simulateur)
      this.file = []; this.mvt = null;
      this.etat = 'Home'; this.#rapport();
      this.mpos = { x: 0, y: 0, z: 0 };
      this.etat = 'Idle';
      this.door = this.porte;
      this.#dire('[MSG:INFO: Homing done]');
      return 'ok';
    }
    if (l.startsWith('$J=')) {
      if (this.etat === 'Alarm') return 'error:9';
      if ((this.etat !== 'Idle' && this.etat !== 'Jog') || this.door || this.enPause) return 'error:8';
      return this.#gcode(l.slice(3), true);
    }
    // Commande propre au simulateur : monter un outil de longueur L (mm sortie de pince)
    const outil = l.match(/^\$SIM\/OUTIL=([-+]?\d*\.?\d+)$/);
    if (outil) {
      this.decalageOutil = parseFloat(outil[1]) - SCENE.longueurReference;
      this.#dire(`[MSG:INFO: Simulateur : outil de ${parseFloat(outil[1])} mm monté]`);
      return 'ok';
    }
    // Commande propre au simulateur : couper puis rallumer la carte (les zéros restent, pas la position)
    if (l === '$SIM/REDEMARRER') {
      this.#reset();
      this.params.clear();
      this.mpos = { x: 0, y: 0, z: 0 };
      this.g92 = { x: 0, y: 0, z: 0 };
      this.etat = process.env.SIM_SANS_ORIGINE ? 'Idle' : 'Alarm';
      return 'ok';
    }
    if (l === '$#') {
      const v = (o) => ['x', 'y', 'z'].map((a) => o[a].toFixed(3)).join(',');
      this.#dire(`[G54:${v(this.wco)}]`);
      for (const n of ['G55', 'G56', 'G57', 'G58', 'G59', 'G28', 'G30']) this.#dire(`[${n}:0.000,0.000,0.000]`);
      this.#dire(`[G92:${v(this.g92)}]`);
      return 'ok';
    }
    if (l === '$PARAMETERS/LIST' || l === '$PL') {
      this.#dire(this.params.size ? 'Named Parameters' : '[MSG:INFO: No named parameters defined]');
      for (const [nom, n] of this.params) this.#dire(`[MSG:INFO: ${nom} = ${Number(n.toPrecision(6))}]`);
      this.#dire('[MSG:INFO: No active jobs - no local parameters]');
      return 'ok';
    }
    if (l === '$I') { this.#dire('[VER:3.9 FluidNC simulateur:]'); return 'ok'; }
    if (l === '$G') {
      this.#dire(`[GC:G${this.modeMvt} G54 G17 ${this.pouces ? 'G20' : 'G21'} ${this.absolu ? 'G90' : 'G91'} G94 ${this.broche.on ? this.broche.sens : 'M5'} M9 T0 F${this.avance} S${this.broche.s}]`);
      return 'ok';
    }
    if (l === '$$' || l.startsWith('$')) return 'ok';
    return 'error:3';
  }

  #gcode(ligne, jog) {
    const mots = [...ligne.matchAll(/([A-Z])\s*([-+]?\d*\.?\d+)/g)].map((m) => [m[1], parseFloat(m[2])]);
    if (!mots.length) return 'error:1';

    let absolu = this.absolu;
    let machine = false, retour = false;
    let g10 = false, g92 = false, p = 0, l = 0, palpage = null, g4 = false;
    let modeMvt = this.modeMvt;
    let pouces = this.pouces;
    const cible = {};
    const arc = {};
    let f = null;

    for (const [lettre, v] of mots) {
      switch (lettre) {
        case 'G':
          if (v === 0 || v === 1) modeMvt = v;
          else if (v === 2 || v === 3) modeMvt = v; // arcs (plan XY), découpés en petits segments
          else if (v === 90) absolu = true;
          else if (v === 91) absolu = false;
          else if (v === 20) pouces = true;
          else if (v === 21) pouces = false;
          else if (v === 53) machine = true;
          else if (v === 28 || v === 30) retour = true;
          else if (v === 10) g10 = true;
          else if (v === 4) g4 = true;
          else if (v === 38.2 || v === 38.3) palpage = v;
          else if (v === 38.4 || v === 38.5) return 'error:20'; // non simulé
          else if (v === 92) g92 = true;
          else if (v === 92.1) { this.g92 = { x: 0, y: 0, z: 0 }; }
          break;
        case 'X': case 'Y': case 'Z': cible[lettre.toLowerCase()] = v * (pouces ? 25.4 : 1); break;
        case 'F': f = v * (pouces ? 25.4 : 1); break;
        case 'S': this.broche.s = v; break;
        case 'P': p = v; break;
        case 'L': l = v; break;
        case 'I': case 'J': case 'R': arc[lettre] = v * (pouces ? 25.4 : 1); break;
        case 'M':
          if (v === 3 || v === 4) { this.broche.on = true; this.broche.sens = v === 3 ? 'M3' : 'M4'; }
          else if (v === 5) this.broche.on = false;
          else if (v === 2 || v === 30) { this.broche.on = false; }
          break;
        default: break; // L, I, J, K, T... ignorés
      }
    }

    // Les jogs ne modifient pas l'état modal de la machine.
    if (!jog) { this.absolu = absolu; this.pouces = pouces; this.modeMvt = modeMvt; if (f !== null) this.avance = f; }

    const offset = (a) => this.wco[a] + this.g92[a];

    if (g4) {
      // la pause dure P secondes (divisées par l'accélération du simulateur), après la fin des mouvements
      this.attente = { type: 'G4', duree: (p * 1000) / this.acceleration, debut: null };
      return null;
    }
    if (g10) {
      if (p !== 0 && p !== 1) return 'ok'; // seul G54 est simulé
      if (l === 20) for (const a of Object.keys(cible)) this.wco[a] = this.#posFin()[a] - this.g92[a] - cible[a];
      else if (l === 2) for (const a of Object.keys(cible)) this.wco[a] = cible[a];
      else return 'error:20';
      return 'ok';
    }
    if (g92) {
      for (const a of Object.keys(cible)) this.g92[a] = this.#posFin()[a] - this.wco[a] - cible[a];
      return 'ok';
    }
    if (retour) {
      // G28 / G30 : passe par le point donné, puis va au zéro machine sur les axes cités (tous si aucun)
      if (jog) return 'error:20';
      const passage = this.#posFin();
      for (const a of Object.keys(cible)) passage[a] = absolu ? cible[a] + offset(a) : passage[a] + cible[a];
      if (['x', 'y', 'z'].some((a) => passage[a] < COURSE[a][0] - 1e-6 || passage[a] > COURSE[a][1] + 1e-6)) return 'error:15';
      const fin = { ...passage };
      for (const a of Object.keys(cible).length ? Object.keys(cible) : ['x', 'y', 'z']) fin[a] = 0;
      for (const q of [passage, fin]) this.file.push({ fin: q, f: VITESSE_RAPIDE, rapide: true });
      if (this.etat === 'Idle') this.etat = 'Run';
      return 'ok';
    }
    if (!Object.keys(cible).length) return 'ok';

    const depart = this.#posFin();
    const fin = { ...depart };
    for (const a of Object.keys(cible)) {
      if (machine) fin[a] = cible[a];
      else if (absolu) fin[a] = cible[a] + offset(a);
      else fin[a] = depart[a] + cible[a];
    }

    // Arc G2/G3 : on le découpe en petits segments (et on vérifie la course sur tout l'arc)
    const arcEnCours = !jog && !palpage && (modeMvt === 2 || modeMvt === 3);
    let points = [fin];
    if (arcEnCours) {
      points = pointsArc(depart, fin, arc, modeMvt === 2);
      if (!points) return 'error:33'; // arc invalide (rayon ou centre incohérent)
    }

    for (const a of ['x', 'y', 'z']) {
      const sort = points.some((q) => q[a] < COURSE[a][0] - 1e-6 || q[a] > COURSE[a][1] + 1e-6);
      if (sort) {
        if (jog) return 'error:15'; // jog hors course : refusé
        this.etat = 'Alarm';
        this.file = []; this.mvt = null;
        this.#dire('ALARM:2');
        return 'error:2'; // limite logicielle
      }
    }

    const vitesse = jog ? (f ?? this.avance) : (modeMvt === 0 ? VITESSE_RAPIDE : this.avance);
    if (!vitesse) return 'error:22';

    if (palpage) {
      if (f === null) return 'error:22'; // G38 demande un F explicite dans ce simulateur
      if (enContact(depart, this.decalageOutil)) {
        this.etat = 'Alarm';
        this.#dire('ALARM:4'); // palpeur déjà en contact au départ
        return null;
      }
      const contact = this.#chercherContact(depart, fin);
      this.file.push({ fin: contact || fin, f, palpage: { type: palpage, touche: !!contact } });
      this.attente = { type: 'G38' };
      if (this.etat === 'Idle') this.etat = 'Run';
      return null;
    }
    for (const q of points) this.file.push({ fin: q, f: vitesse, jog, rapide: !jog && modeMvt === 0 });
    if (this.etat === 'Idle') this.etat = jog ? 'Jog' : 'Run';
    return 'ok';
  }

  // Premier point de contact sur le segment depart -> fin (ou null)
  #chercherContact(depart, fin) {
    const d = { x: fin.x - depart.x, y: fin.y - depart.y, z: fin.z - depart.z };
    const longueur = Math.hypot(d.x, d.y, d.z);
    const n = Math.max(1, Math.ceil(longueur / 0.05));
    const point = (t) => ({ x: depart.x + d.x * t, y: depart.y + d.y * t, z: depart.z + d.z * t });
    let avant = 0;
    for (let i = 1; i <= n; i++) {
      const t = i / n;
      if (enContact(point(t), this.decalageOutil)) {
        let a = avant, b = t; // affinage par dichotomie
        for (let k = 0; k < 30; k++) { const m = (a + b) / 2; if (enContact(point(m), this.decalageOutil)) b = m; else a = m; }
        return point(b);
      }
      avant = t;
    }
    return null;
  }

  #finMouvement(m) {
    if (!m.palpage) return;
    const f = (n) => n.toFixed(3);
    const p = this.mpos;
    this.attente = null;
    if (!m.palpage.touche && m.palpage.type === 38.2) {
      this.file = [];
      this.etat = 'Alarm';
      this.#dire('ALARM:5'); // pas de contact sur toute la course
      return;
    }
    this.#dire(`[PRB:${f(p.x)},${f(p.y)},${f(p.z)}:${m.palpage.touche ? 1 : 0}]`);
    this.#dire('ok');
  }

  // Position où sera la machine à la fin des mouvements déjà acceptés
  #posFin() {
    if (this.file.length) return { ...this.file[this.file.length - 1].fin };
    if (this.mvt) return { ...this.mvt.fin };
    return { ...this.mpos };
  }

  #tick() {
    if (this.enPause || this.door) return;
    // SIM_ACCELERATION=10 : le simulateur va 10 fois plus vite (utilisé par npm test)
    let temps = (PAS_MS / 60000) * this.acceleration; // minutes
    while (temps > 0) {
      if (!this.mvt) {
        this.mvt = this.file.shift() || null;
        if (!this.mvt && this.attente?.type === 'G4') {
          this.attente.debut ??= Date.now();
          if (Date.now() - this.attente.debut < this.attente.duree) return; // pause en cours
          this.attente = null; this.#dire('ok');
        }
        if (!this.mvt && this.attente?.type === 'M0') {
          if (!this.attente.arretee) { this.attente.arretee = this.enPause = true; return; }
          this.attente = null; this.#dire('ok'); // reprise demandée
        }
        this.#accepterLignes();
        if (!this.mvt) this.mvt = this.file.shift() || null; // lignes acceptées après un G4
        if (!this.mvt) {
          if (this.etat === 'Run' || this.etat === 'Jog') this.etat = 'Idle';
          return;
        }
      }
      const d = { x: this.mvt.fin.x - this.mpos.x, y: this.mvt.fin.y - this.mpos.y, z: this.mvt.fin.z - this.mpos.z };
      const dist = Math.hypot(d.x, d.y, d.z);
      const v = this.#vitesse(this.mvt);
      const possible = v * temps;
      if (dist <= possible) {
        this.mpos = { ...this.mvt.fin };
        temps -= dist / v;
        const fini = this.mvt;
        this.mvt = null;
        this.#finMouvement(fini);
      } else {
        const k = possible / dist;
        this.mpos.x += d.x * k; this.mpos.y += d.y * k; this.mpos.z += d.z * k;
        temps = 0;
      }
    }
  }
}
