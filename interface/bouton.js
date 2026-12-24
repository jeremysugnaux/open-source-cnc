// Bouton physique « Pause / Reprise » (S5 au pupitre) branché sur le Raspberry Pi.
// Contact NO entre GPIO27 (broche 13) et GND : tirage vers le haut, bouton appuyé = niveau bas.
//
// Logique (dans server.js) : appui court pendant l'usinage = pause ; en pause, il faut tenir
// le bouton 1 s pour reprendre (un double appui par erreur ne relance pas la machine).
//
// Lecture du GPIO : on lance l'outil « gpiomon » (paquet gpiod : sudo apt install gpiod),
// qui écrit une ligne à chaque front. Aucun module natif à compiler. Sur Windows ou sans gpiod,
// le bouton est simplement absent et l'interface marche comme avant.
//
// Réglages (variables d'environnement) :
//   BOUTON_GPIO=27        numéro du GPIO (BCM) ; BOUTON_GPIO=non pour désactiver
//   BOUTON_GPIOCHIP=gpiochip0

import { EventEmitter } from 'node:events';
import { spawn } from 'node:child_process';

const ANTI_REBOND_MS = 30; // le fil fait quelques mètres dans le câble du pupitre

export class Bouton extends EventEmitter {
  constructor() {
    super();
    this.appuye = false;
    this.etat = 'absent';   // absent | pret | erreur
    this.detail = '';
    this.niveauBrut = false; // true = appuyé (avant anti-rebond)
    this.minuterie = null;
    this.processus = null;
  }

  // Front reçu (appuyé = true). L'état n'est pris en compte qu'après 30 ms sans changement.
  front(appuye) {
    this.niveauBrut = appuye;
    clearTimeout(this.minuterie);
    this.minuterie = setTimeout(() => {
      if (this.niveauBrut === this.appuye) return;
      this.appuye = this.niveauBrut;
      this.emit(this.appuye ? 'appui' : 'relache');
      this.emit('change');
    }, ANTI_REBOND_MS);
  }

  demarrer() {
    const gpio = process.env.BOUTON_GPIO ?? '27';
    const puce = process.env.BOUTON_GPIOCHIP || 'gpiochip0';
    if (process.platform !== 'linux' || /^(non|no|0|off)$/i.test(gpio)) {
      this.#statut('absent', process.platform !== 'linux' ? 'pas de GPIO sur ce PC' : 'désactivé (BOUTON_GPIO=non)');
      return;
    }
    // libgpiod 2 (« -c puce ») d'abord, puis libgpiod 1 (puce en premier argument) si refusé
    this.#lancer(['--bias=pull-up', '-c', puce, gpio], () =>
      this.#lancer(['--bias=pull-up', puce, gpio], null, gpio), gpio);
  }

  arreter() {
    this.processus?.kill();
    this.processus = null;
  }

  #lancer(args, siRefuse, gpio) {
    let p;
    try { p = spawn('gpiomon', args, { stdio: ['ignore', 'pipe', 'pipe'] }); } catch (e) { return this.#statut('erreur', e.message); }
    this.processus = p;
    const debut = Date.now();
    let reste = '', erreurs = '';
    p.stdout.on('data', (d) => {
      reste += d;
      const lignes = reste.split('\n');
      reste = lignes.pop();
      for (const l of lignes) {
        if (/falling/i.test(l)) this.front(true);
        else if (/rising/i.test(l)) this.front(false);
      }
    });
    p.stderr.on('data', (d) => { erreurs += d; });
    p.on('spawn', () => this.#statut('pret', `GPIO${gpio}`));
    p.on('error', (e) => {
      this.#statut('erreur', e.code === 'ENOENT' ? 'gpiomon absent : sudo apt install gpiod' : e.message);
    });
    p.on('exit', (code) => {
      if (this.processus !== p) return;
      this.processus = null;
      // sortie tout de suite avec une erreur de syntaxe : on essaie l'autre version de gpiomon
      if (siRefuse && Date.now() - debut < 2000 && code) return siRefuse();
      if (this.etat !== 'erreur') this.#statut('erreur', `gpiomon s'est arrêté${erreurs ? ` : ${erreurs.trim().split('\n')[0]}` : ''}`);
    });
  }

  #statut(etat, detail) {
    this.etat = etat;
    this.detail = detail;
    this.emit('change');
  }
}
