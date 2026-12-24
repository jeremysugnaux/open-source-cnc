// Liaison avec FluidNC : port USB, ou simulateur de l'interface maison (../../interface/simulateur.js).
//
// FluidNC répond « ok » ou « error:N » à chaque ligne, dans l'ordre. Plusieurs pages (et le programme
// en cours) partagent un seul câble : on envoie donc une ligne à la fois, et la réponse repart vers
// celui qui l'a demandée. Les commandes temps réel (un octet : pause, reprise, reset…) passent devant.
//
// C'est aussi ici que tourne un programme lancé depuis « Fichiers » ($SD/Run=...) : il continue même si
// la page est fermée.

import { EventEmitter } from 'node:events';
import { Simulateur } from '../../interface/simulateur.js';
import { reponseSimulateur } from './reponses-simulateur.js';

export const SIMULATEUR = 'simulateur';

// Codes temps réel de FluidNC acceptés depuis la page
const TEMPS_REEL = new Set([0x18, 0x21, 0x7e, 0x84, 0x85, 0x90, 0x91, 0x92, 0x93, 0x94, 0x95, 0x96, 0x97,
  0x99, 0x9a, 0x9b, 0x9c, 0x9d, 0x9e, 0xa0, 0xa1]);
// Lignes qui ne font que lire : permises même quand la machine travaille pour quelqu'un d'autre
const LECTURE = /^(\$(\$|#|G|I|A|S|SS|CD|RI|N)?|\[ESP(400|800)\].*)$/i;
// Lignes qui changent l'état modal (broche, arrosage, outil, unités, repère…)
const MODAL = /[MT]\d|G(?:1[789]|2[01]|5[4-9]|9[0134])(?!\d)/i;
const OCCUPEE = ['Run', 'Hold', 'Home', 'Door'];

const RAPPORT_USB_MS = 200;
const RAPPORT_SIMULATEUR_MS = 100;
const ARRET_MAX_MS = 800;        // pause d'abord, puis reset au plus tard après ce délai
const ATTENTE_ACCUEIL_MS = 1500; // après un reset, on attend le message d'accueil avant d'envoyer
const REPONSE_APRES_ALARME_MS = 1000;
const RECONNEXION_MS = 2000;
const MODES_MIN_MS = 500;

async function chargerSerialPort() {
  try { return await import('serialport'); } catch { return null; }
}

export async function listerPorts() {
  const liste = [{ chemin: SIMULATEUR, nom: 'Simulateur (sans machine)' }];
  const sp = await chargerSerialPort();
  if (!sp) return liste;
  try {
    for (const p of await sp.SerialPort.list()) {
      liste.push({ chemin: p.path, nom: `${p.path}${p.manufacturer ? ` (${p.manufacturer})` : ''}` });
    }
  } catch { /* pas de liste des ports sur ce système */ }
  return liste;
}

// Événements : 'ligne' (texte, source ou null = pour tout le monde), 'rapport' (texte), 'etat', 'coupure'
export class Liaison extends EventEmitter {
  port = null;         // port choisi
  connecte = false;
  erreur = null;
  etatMachine = 'Unknown';
  entrees = '';        // champ Pn: du dernier rapport
  travail = null;      // programme lancé depuis « Fichiers »
  #lien = null;
  #file = [];
  #attente = null;     // ligne envoyée, on attend sa réponse
  #pilote = null;      // dernière page qui a envoyé autre chose qu'une lecture
  #rapports = null;
  #reconnexion = null;
  #arret = null;
  #accueil = null;     // reset envoyé, message d'accueil pas encore reçu
  #delaiAlarme = null;
  #modesChanges = false; // état modal à renvoyer aux pages
  #modesLe = 0;
  #broche = '';        // champ A: du dernier rapport

  get simulation() { return this.port === SIMULATEUR; }
  get simulateur() { return this.#lien?.sim ?? null; }

  // ------------------------------------------------------------ connexion
  async connecter(port) {
    this.deconnecter();
    this.port = port;
    this.erreur = null;
    try {
      await this.#ouvrir(port);
    } catch (e) {
      this.erreur = e.message;
      this.#replanifier();
      this.emit('etat');
      throw e;
    }
  }

  async #ouvrir(port) {
    let lien;
    if (port === SIMULATEUR) {
      const sim = new Simulateur();
      sim.on('line', (l) => { if (this.#lien?.sim === sim) this.#recevoir(l); });
      lien = { sim, ecrire: (t) => sim.write(t), fermer: () => sim.fermer() };
      sim.ouvrir();
    } else {
      const sp = await chargerSerialPort();
      if (!sp) throw new Error('module serialport absent : relancer « npm install » dans interface-figui/serveur');
      const serie = new sp.SerialPort({ path: port, baudRate: 115200, autoOpen: false });
      await new Promise((ok, ko) => serie.open((e) => (e ? ko(e) : ok())));
      if (this.port !== port || this.#lien) { serie.close(); return; } // on a changé de port entre-temps
      const lecteur = serie.pipe(new sp.ReadlineParser({ delimiter: '\n' }));
      lecteur.on('data', (l) => { if (this.#lien?.serie === serie) this.#recevoir(String(l).replace(/\r$/, '')); });
      serie.on('error', (e) => { this.erreur = e.message; });
      serie.on('close', () => { if (this.#lien?.serie === serie) this.#coupure(); });
      // latin1 : un code temps réel (0x85…) doit partir en un seul octet, pas en UTF-8
      lien = { serie, ecrire: (t) => serie.write(Buffer.from(t, 'latin1')), fermer: () => serie.close() };
    }
    this.#lien = lien;
    this.connecte = true;
    this.erreur = null;
    clearInterval(this.#rapports);
    this.#rapports = setInterval(() => this.#lien?.ecrire('?'), this.simulation ? RAPPORT_SIMULATEUR_MS : RAPPORT_USB_MS);
    this.emit('etat');
  }

  deconnecter() {
    clearTimeout(this.#reconnexion);
    const lien = this.#lien;
    this.port = null;
    if (!lien) return;
    this.#nettoyer();
    try { lien.fermer(); } catch { /* déjà fermé */ }
    this.emit('coupure');
    this.emit('etat');
  }

  // Câble débranché ou PiBot éteinte : on réessaie tout seul sur le même port
  #coupure() {
    this.#nettoyer();
    this.erreur ??= 'port fermé';
    this.emit('coupure');
    this.emit('etat');
    this.#replanifier();
  }

  #replanifier() {
    clearTimeout(this.#reconnexion);
    const port = this.port;
    if (!port) return;
    this.#reconnexion = setTimeout(async () => {
      if (this.port !== port || this.#lien) return;
      try { await this.#ouvrir(port); } catch (e) { this.erreur = e.message; this.#replanifier(); }
    }, RECONNEXION_MS);
    this.#reconnexion.unref?.();
  }

  #nettoyer() {
    clearInterval(this.#rapports);
    clearTimeout(this.#arret);
    clearTimeout(this.#accueil);
    this.#arret = this.#accueil = null;
    this.#lien = null;
    this.connecte = false;
    this.etatMachine = 'Unknown';
    this.entrees = '';
    this.#pilote = null;
    this.#vider(null);
  }

  // ------------------------------------------------------------ envoi
  // source : la page (ou la requête) qui envoie. fin(reponse) reçoit « ok », « error:N » ou null (abandon).
  // collecte(ligne) : reçoit les lignes de réponse au lieu de les envoyer aux pages.
  envoyer(texte, { source = null, fin = () => {}, collecte = null } = {}) {
    const ligne = String(texte).trim();
    if (/^\$CNC\//i.test(ligne)) {
      // Commandes de la passerelle elle-même (plugin Armoire), sans rapport avec FluidNC
      const local = () => { this.emit('passerelle', { ligne, repondre: (r) => this.#rendre({ collecte, source }, r), fin }); return undefined; };
      if (collecte) return void local(); // par HTTP : tout de suite, même si FluidNC est occupé
      this.#file.push({ source, fin, collecte, local });
      return this.#suivante();
    }
    const refus = (message, code = 'error:8') => {
      const texteRefus = `[MSG:ERR: ${message}]`;
      if (collecte) { collecte(texteRefus); return void fin(code); } // par HTTP : tout de suite, sans attendre la file
      this.#file.push({ source, fin, collecte, local: () => { this.#rendre({ collecte, source }, texteRefus); return code; } });
      this.#suivante();
    };
    if (!this.connecte) return refus('Pas de liaison avec la machine');

    const lecture = LECTURE.test(ligne);
    if (!lecture && this.travail) return refus('Un programme est en cours : commande refusée');
    if (!lecture && OCCUPEE.includes(this.etatMachine) && this.#pilote && this.#pilote !== source) {
      return refus('La machine est pilotée depuis une autre page : commande refusée');
    }
    if (!lecture) this.#pilote = source;

    const programme = /^\$(SD|LocalFS)\/Run=(.*)$/i.exec(ligne);
    let local = null;
    if (programme) {
      local = () => { this.emit('programme', { fs: programme[1].toLowerCase() === 'sd' ? 'sd' : 'localfs', chemin: programme[2], source, fin }); return undefined; };
    } else if (/^\$RI(=\d+)?$/i.test(ligne)) {
      // les rapports d'état sont demandés par la passerelle : rien à régler dans FluidNC
      local = () => { this.#rendre({ collecte, source }, '[MSG:INFO: websocket auto reporting is off]'); return 'ok'; };
    } else if (this.simulation) {
      const lignes = reponseSimulateur(ligne, this.etatMachine);
      if (lignes) local = () => { for (const l of lignes) this.#rendre({ collecte, source }, l); return 'ok'; };
    }
    this.#file.push({ texte: ligne, source, fin, collecte, local });
    this.#suivante();
  }

  #suivante() {
    while (!this.#attente && !this.#accueil) {
      const l = this.#file.shift() ?? this.#demandeDesModes() ?? this.#ligneDuProgramme();
      if (!l) return;
      if (l.local) {
        const r = l.local();
        if (r !== undefined) l.fin(r); // undefined : la réponse viendra à la fin du programme
        continue;
      }
      if (!this.#lien) { l.fin('error:8'); continue; }
      this.#attente = l;
      this.#lien.ecrire(l.texte + '\n');
    }
  }

  // En Wi-Fi, FluidNC envoie de lui-même [GC:...] à chaque changement d'état modal, et FigUI s'en sert
  // pour afficher la broche. Ici on le demande à sa place, et la réponse va à toutes les pages.
  #demandeDesModes() {
    if (!this.#modesChanges || ['Hold', 'Door'].includes(this.etatMachine) || Date.now() - this.#modesLe < MODES_MIN_MS) return null;
    this.#modesChanges = false;
    this.#modesLe = Date.now();
    return { texte: '$G', source: null, fin: () => {} };
  }

  // Donne une ligne de réponse à qui de droit
  #rendre(l, ligne) {
    if (l?.collecte) l.collecte(ligne);
    else this.emit('ligne', ligne, l?.source ?? null);
  }

  tempsReel(code, source = null) {
    if (!this.#lien || !TEMPS_REEL.has(code)) return;
    if (code === 0x18) return this.#resetPropre(source);
    if (code === 0x85) this.#retirer((l) => /^\$J=/i.test(l.texte ?? ''), 'ok'); // jogs pas encore partis
    this.#lien.ecrire(String.fromCharCode(code));
  }

  // Un reset en plein mouvement fait perdre la position (ALARM:3). Si la machine bouge, on la met
  // d'abord en pause (elle freine tout de suite), et le reset part dès qu'elle est arrêtée.
  #resetPropre(source) {
    if (this.#arret) return;
    this.#abandonnerProgramme(null);
    this.#retirer(() => true, null, source);
    if (['Run', 'Jog'].includes(this.etatMachine)) {
      this.#lien.ecrire('!');
      this.#arret = setTimeout(() => this.#reset(source), ARRET_MAX_MS);
      this.#arret.source = source;
    } else this.#reset(source);
  }

  #reset(source) {
    clearTimeout(this.#arret);
    this.#arret = null;
    if (!this.#lien) return;
    clearTimeout(this.#accueil);
    this.#accueil = setTimeout(() => { this.#accueil = null; this.#suivante(); }, ATTENTE_ACCUEIL_MS);
    this.#vider(source);
    this.#lien.ecrire('\x18');
  }

  // FluidNC ne répond pas aux lignes perdues dans un reset, et FigUI le sait pour la page qui l'a
  // demandé. Les autres pages reçoivent une erreur, sinon elles attendraient pour toujours.
  #vider(source) {
    clearTimeout(this.#delaiAlarme);
    const attente = this.#attente;
    this.#attente = null;
    this.#abandonnerProgramme(source);
    if (attente && !attente.programme) attente.fin(attente.source && attente.source === source ? null : 'error:8');
    this.#retirer(() => true, null, source);
  }

  #retirer(test, reponse, source = null) {
    const retirees = this.#file.filter(test);
    this.#file = this.#file.filter((l) => !retirees.includes(l));
    for (const l of retirees) l.fin(reponse ?? (l.source && l.source === source ? null : 'error:8'));
  }

  // Une page se ferme ou ne répond plus : ce qu'elle pilotait à la main ne doit pas continuer seul
  quitter(source) {
    this.#file = this.#file.filter((l) => l.source !== source);
    if (this.#pilote !== source) return;
    if (this.etatMachine === 'Jog') this.tempsReel(0x85);
    else if (this.etatMachine === 'Run' && !this.travail) {
      this.tempsReel(0x21);
      this.emit('ligne', '[MSG:WARN: La page qui envoyait le programme est fermée : machine en pause]', null);
    }
    this.#pilote = null;
  }

  // ------------------------------------------------------------ programme lancé depuis « Fichiers »
  lancer({ nom, texte, source, fin }) {
    const refus = (message, code) => { this.emit('ligne', `[MSG:ERR: ${message}]`, source); fin(code); };
    if (this.travail) return refus('Un programme est déjà en cours', 'error:8');
    if (this.etatMachine === 'Alarm') return refus('Machine en alarme : « Origine » ($H) d\'abord', 'error:9');
    if (this.etatMachine !== 'Idle') return refus(`La machine doit être à l'arrêt (état : ${this.etatMachine})`, 'error:8');
    const lignes = [];
    let position = 0, numero = 0;
    for (const brute of texte.split('\n')) {
      numero++;
      position += brute.length + 1;
      // (MSG, texte) reste : FigUI affiche ce texte quand le programme se met en pause (M0)
      const t = /\((?:MSG|PRINT),/i.test(brute) ? brute.trim() : brute.replace(/\(.*?\)/g, '').replace(/;.*$/, '').trim();
      if (!t || t === '%') continue;
      lignes.push({ texte: t, numero, position });
      if (/^(?:N\d+\s*)?M0*(?:2|30)\b/i.test(t)) break; // fin de programme
    }
    if (!lignes.length) return refus('Ce fichier ne contient aucune ligne de G-code', 'error:8');
    this.travail = { nom, lignes, longueur: Math.max(1, texte.length), envoyees: 0, faites: 0, position: 0, source, fin, rapportsFin: 0 };
    this.emit('ligne', `[MSG:INFO: Programme ${nom} : ${lignes.length} lignes]`, null);
    this.#suivante();
  }

  #ligneDuProgramme() {
    const t = this.travail;
    if (!t || t.erreur || t.envoyees >= t.lignes.length) return null;
    const l = t.lignes[t.envoyees++];
    return { texte: l.texte, source: null, programme: true, fin: (reponse) => this.#ligneFaite(t, l, reponse) };
  }

  #ligneFaite(t, l, reponse) {
    if (this.travail !== t) return;
    if (reponse === 'ok') {
      t.faites++;
      t.position = l.position;
      return;
    }
    // Ligne refusée : on n'envoie plus rien, la machine freine, puis reset (broche arrêtée)
    t.erreur = true;
    this.emit('ligne', `[MSG:ERR: Programme arrêté, ligne ${l.numero} « ${l.texte} » : ${reponse}]`, null);
    if (this.etatMachine !== 'Alarm') this.#resetPropre(null);
    this.#abandonnerProgramme(null, reponse);
  }

  // Programme interrompu (arrêt, alarme, coupure) : la page qui l'a lancé reçoit l'erreur, sauf si
  // c'est elle qui a demandé l'arrêt
  #abandonnerProgramme(source, reponse = 'error:8') {
    const t = this.travail;
    if (!t) return;
    this.travail = null;
    t.fin(t.source && t.source === source ? null : reponse);
  }

  // Tout est envoyé : le programme est fini quand la machine s'arrête vraiment
  #verifierFin() {
    const t = this.travail;
    if (!t || t.faites < t.lignes.length) return;
    t.rapportsFin = ['Idle', 'Check'].includes(this.etatMachine) ? t.rapportsFin + 1 : 0;
    if (t.rapportsFin < 2) return;
    this.travail = null;
    this.emit('ligne', `[MSG:INFO: Programme ${t.nom} terminé]`, null);
    t.fin('ok');
  }

  // ------------------------------------------------------------ réception
  #recevoir(ligne) {
    if (ligne.startsWith('<') && ligne.endsWith('>')) return this.#rapport(ligne);
    if (ligne === 'ok' || ligne.startsWith('error')) {
      const l = this.#attente;
      this.#attente = null;
      if (l && MODAL.test(l.texte)) this.#modesChanges = true;
      if (l) l.fin(ligne);
      return this.#suivante();
    }
    if (!ligne.trim()) return;
    if (ligne.startsWith('Grbl ')) {
      // Accueil : FluidNC vient de (re)démarrer. Sans reset demandé ici (bouton Reset de la PiBot, AU…),
      // les lignes en attente sont perdues.
      if (this.#accueil) clearTimeout(this.#accueil);
      else this.#vider(null);
      this.#accueil = null;
      this.emit('ligne', ligne, null);
      return this.#suivante();
    }
    if (ligne.startsWith('ALARM')) {
      this.emit('ligne', ligne, null);
      this.etatMachine = 'Alarm';
      this.#abandonnerProgramme(null);
      this.#retirer((l) => !l.local, null);
      // selon l'alarme, la ligne en cours reçoit sa réponse… ou jamais
      const l = this.#attente;
      clearTimeout(this.#delaiAlarme);
      if (l) this.#delaiAlarme = setTimeout(() => { if (this.#attente === l) this.#recevoir('error:9'); }, REPONSE_APRES_ALARME_MS);
      return;
    }
    // Une réponse demandée va à son demandeur ; les messages généraux vont à toutes les pages
    const general = /^\[(MSG|PRB)/.test(ligne) && !this.#attente?.collecte;
    if (general || !this.#attente) this.emit('ligne', ligne, null);
    else this.#rendre(this.#attente, ligne);
  }

  #rapport(ligne) {
    const champs = ligne.slice(1, -1).split('|');
    this.etatMachine = champs[0].split(':')[0];
    this.entrees = champs.find((c) => c.startsWith('Pn:'))?.slice(3) ?? '';
    const broche = champs.find((c) => c.startsWith('A:')) ?? '';
    if (broche !== this.#broche) { this.#broche = broche; this.#modesChanges = true; }
    if (this.#arret && (champs[0] === 'Hold:0' || ['Idle', 'Alarm', 'Door'].includes(this.etatMachine))) this.#reset(this.#arret.source);
    this.#verifierFin();
    const t = this.travail;
    const avancement = t ? `|SD:${(100 * t.position / t.longueur).toFixed(2)},${t.nom}` : '';
    this.emit('rapport', `${ligne.slice(0, -1)}${avancement}>`);
    this.#suivante();
  }
}
