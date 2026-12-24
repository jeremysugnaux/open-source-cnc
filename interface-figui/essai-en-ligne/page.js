// Page d'essai : FigUI croit parler à une carte FluidNC par le réseau. Ici, tout se passe dans la page :
// WebSocket, fetch et XMLHttpRequest vont à la même « liaison » que la passerelle, branchée sur le simulateur.
// Ce script est chargé AVANT FigUI, qui n'est pas modifié.

import { Liaison, SIMULATEUR } from '../serveur/liaison.js';
import { SANS_RAPPORT, brancherCommandes, brancherProgrammes, commandeHttp, identite, texteRecu } from '../serveur/protocole.js';
import { Memoire } from './memoire.js';
import fichiersDeDepart from 'fichiers-de-depart';

const TYPES = { html: 'text/html; charset=utf-8', json: 'application/json', png: 'image/png' };
const octets = (base64) => Uint8Array.from(atob(base64), (c) => c.charCodeAt(0));
const memoire = new Memoire(Object.fromEntries(Object.entries(fichiersDeDepart).map(([c, b]) => [c, octets(b)])));
const liaison = new Liaison();
const pages = new Set();
let dernierRapport = SANS_RAPPORT;

const partout = (texte) => { for (const p of pages) p.recevoir(texte); };
liaison.on('ligne', (texte, source) => (source?.recevoir ? source.recevoir(texte) : partout(texte)));
liaison.on('rapport', (texte) => { dernierRapport = texte; partout(texte); });
brancherProgrammes(liaison, async (m, chemin) => new TextDecoder().decode(memoire.lire(m, chemin)));
brancherCommandes(liaison);

// ------------------------------------------------------------ stockage du navigateur, s'il est refusé
for (const nom of ['localStorage', 'sessionStorage']) {
  try { window[nom].getItem('x'); } catch {
    const m = new Map();
    Object.defineProperty(window, nom, { configurable: true, value: {
      getItem: (c) => m.get(String(c)) ?? null, setItem: (c, v) => { m.set(String(c), String(v)); },
      removeItem: (c) => { m.delete(String(c)); }, clear: () => m.clear(), key: (i) => [...m.keys()][i] ?? null, get length() { return m.size; },
    } });
  }
}

// ------------------------------------------------------------ WebSocket
class FausseSocket extends EventTarget {
  static CONNECTING = 0; static OPEN = 1; static CLOSING = 2; static CLOSED = 3;
  CONNECTING = 0; OPEN = 1; CLOSING = 2; CLOSED = 3;
  readyState = 0; binaryType = 'blob'; bufferedAmount = 0; extensions = ''; protocol = 'arduino';
  onopen = null; onclose = null; onerror = null; onmessage = null;

  constructor(url) {
    super();
    this.url = String(url);
    setTimeout(() => {
      if (this.readyState !== 0) return;
      this.readyState = 1;
      pages.add(this);
      this.#dire(new Event('open'));
      this.recevoir('currentID:1000');
      this.recevoir(dernierRapport);
    }, 20);
  }

  #dire(evenement) { this[`on${evenement.type}`]?.(evenement); this.dispatchEvent(evenement); }
  recevoir(texte) { if (this.readyState === 1) this.#dire(new MessageEvent('message', { data: `${texte}\n` })); }

  send(donnees) {
    if (this.readyState !== 1) return;
    if (typeof donnees === 'string') { this.#texte(donnees); return; }
    const o = donnees instanceof ArrayBuffer ? new Uint8Array(donnees) : new Uint8Array(donnees.buffer, donnees.byteOffset, donnees.byteLength);
    if (o.length !== 1) this.#texte(new TextDecoder().decode(o));
    else if (o[0] === 0x3f) this.recevoir(dernierRapport);
    else liaison.tempsReel(o[0], this);
  }

  // Comme par le réseau : la réponse n'arrive jamais pendant l'envoi
  #texte(t) { setTimeout(() => texteRecu(liaison, t, this, (r) => this.recevoir(r), dernierRapport)); }

  close(code = 1000, reason = '') {
    if (this.readyState >= 2) return;
    this.readyState = 3;
    pages.delete(this);
    liaison.quitter(this);
    setTimeout(() => this.#dire(new CloseEvent('close', { code, reason, wasClean: true })));
  }
}
window.WebSocket = FausseSocket;

// ------------------------------------------------------------ HTTP
const reponse = (corps, type = 'text/plain; charset=utf-8', status = 200) => new Response(corps, { status, headers: { 'Content-Type': type } });
const json = (objet) => reponse(JSON.stringify(objet), TYPES.json);

// Rend null pour une adresse qui n'est pas celle de la « carte »
async function repondre(adresse, methode = 'GET', corps = null) {
  const texte = String(adresse);
  // Dans une page publiée ou ouverte depuis le disque, l'origine peut être « null »
  const chemin = texte.replace(/^null(?=\/)/, '').replace(/^file:\/\/(?=\/)/, '');
  if (/^(blob|data):/.test(chemin)) return null;
  const url = new URL(chemin, 'http://carte');
  if (url.host !== 'carte' && url.host !== window.location.host) return null;
  const nom = decodeURIComponent(url.pathname);
  const p = Object.fromEntries(url.searchParams);

  if (nom === '/command' || nom === '/command_silent') {
    const commande = (p.plain ?? p.cmd ?? '').trim();
    if (commande.startsWith('[ESP800]')) return json(identite(liaison, '80'));
    return new Promise((ok) => { commandeHttp(liaison, commande, { http: true }, (r) => ok(reponse(r))); });
  }
  if (nom === '/upload' || nom === '/files') {
    const m = nom === '/upload' ? 'sd' : 'localfs';
    if (methode === 'POST' && corps instanceof FormData) {
      const dossier = String(corps.get('path') ?? '/');
      for (const f of corps.getAll('myfile[]')) {
        if (typeof f !== 'string') memoire.ecrire(m, dossier, f.name, new Uint8Array(await f.arrayBuffer()));
      }
      return json(memoire.lister(m, dossier));
    }
    return json(p.action ? memoire.action(m, p) : memoire.lister(m, p.path));
  }
  if (!['GET', 'HEAD'].includes(methode)) return reponse('Pas disponible dans la page d’essai', undefined, 501);
  const [, m, reste] = /^\/(sd|localfs)(\/.*)$/.exec(nom) ?? [null, 'localfs', nom];
  try { return reponse(memoire.lire(m, reste), TYPES[nom.split('.').pop().toLowerCase()]); } catch { return reponse('Introuvable', undefined, 404); }
}

const vraiFetch = window.fetch.bind(window);
window.fetch = async (entree, options = {}) => {
  const signal = options.signal ?? entree?.signal;
  signal?.throwIfAborted();
  const r = await repondre(entree?.url ?? entree, (options.method ?? entree?.method ?? 'GET').toUpperCase(), options.body);
  signal?.throwIfAborted();
  return r ?? vraiFetch(entree, options);
};

// FigUI envoie les fichiers par XMLHttpRequest, pour l'avancement
window.XMLHttpRequest = class extends EventTarget {
  readyState = 0; status = 0; statusText = ''; responseText = ''; response = ''; responseType = ''; timeout = 0;
  onload = null; onerror = null; onabort = null; ontimeout = null; onloadend = null; onreadystatechange = null;
  upload = Object.assign(new EventTarget(), { onloadstart: null, onprogress: null, onload: null });
  #demande = null; #abandon = false;
  open(methode, url) { this.#demande = [methode.toUpperCase(), url]; this.readyState = 1; }
  setRequestHeader() {}
  getResponseHeader() { return null; }
  getAllResponseHeaders() { return ''; }
  abort() { if (this.#abandon || this.readyState === 4) return; this.#abandon = true; this.#dire(this, 'abort'); }
  #dire(cible, type, details = {}) {
    const e = new ProgressEvent(type, details);
    cible[`on${type}`]?.(e);
    cible.dispatchEvent(e);
  }
  async send(corps = null) {
    await null;
    const [methode, url] = this.#demande;
    this.#dire(this.upload, 'loadstart');
    const r = (await repondre(url, methode, corps).catch(() => null)) ?? null;
    if (this.#abandon) return;
    if (!r) { this.readyState = 4; this.#dire(this, 'error'); this.#dire(this, 'loadend'); return; }
    this.#dire(this.upload, 'progress', { lengthComputable: true, loaded: 1, total: 1 });
    this.#dire(this.upload, 'load');
    this.response = this.responseText = await r.text();
    this.status = r.status;
    this.readyState = 4;
    this.onreadystatechange?.(new Event('readystatechange'));
    this.#dire(this, 'load');
    this.#dire(this, 'loadend');
  }
};

// ------------------------------------------------------------ « Es-tu sûr ? »
// Une page publiée n'a pas droit aux fenêtres confirm() du navigateur : elles répondraient toujours non.
// On demande donc un deuxième appui sur le même bouton.
let question = null;
window.confirm = (texte) => {
  if (question?.texte === texte && Date.now() < question.fin) { avis(''); question = null; return true; }
  question = { texte, fin: Date.now() + 5000 };
  avis(`${texte} Appuie encore une fois pour confirmer.`);
  return false;
};
window.alert = (texte) => avis(String(texte));

let effacer;
function avis(texte) {
  const zone = document.getElementById('essai-avis');
  zone.textContent = texte;
  zone.hidden = !texte;
  clearTimeout(effacer);
  effacer = setTimeout(() => { zone.hidden = true; }, 5000);
}

// ------------------------------------------------------------ bandeau : les deux boutons du pupitre
document.addEventListener('DOMContentLoaded', () => {
  const $ = (id) => document.getElementById(id);
  $('essai-pause').onclick = () => liaison.tempsReel(0x21);
  $('essai-depart').onclick = () => liaison.tempsReel(0x7e);
  $('essai-apropos').onclick = () => $('essai-infos').showModal();
  $('essai-fermer').onclick = () => $('essai-infos').close();
  // Un vrai bouton de pupitre marche aussi quand FigUI affiche une fenêtre (pause M0). Le navigateur, lui, bloque
  // tout ce qui est hors de la fenêtre : on remet le bandeau au-dessus et on reconnaît le clic à sa position.
  const bandeau = $('essai');
  const audessus = () => { if (bandeau.matches(':popover-open')) bandeau.hidePopover(); bandeau.showPopover?.(); };
  if (bandeau.showPopover) audessus();
  const ouvrir = HTMLDialogElement.prototype.showModal;
  HTMLDialogElement.prototype.showModal = function () { ouvrir.call(this); if (bandeau.showPopover && this.id !== 'essai-infos') audessus(); };
  window.addEventListener('click', (e) => {
    if (bandeau.contains(e.target) || !document.querySelector('dialog:modal:not(#essai-infos)')) return;
    for (const id of ['essai-pause', 'essai-depart']) {
      const r = $(id).getBoundingClientRect();
      if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) continue;
      e.stopPropagation();
      $(id).onclick();
    }
  }, true);
  liaison.on('rapport', () => $('essai-depart').classList.toggle('allume', liaison.etatMachine === 'Hold'));
});

liaison.connecter(SIMULATEUR);
// Zéro pièce déjà placé au milieu de la table : une opération peut être lancée juste après « Origine »
liaison.simulateur.wco = { x: -400, y: -500, z: -90 };
