// Passerelle FigUI ↔ CNC.
// FigUI est fait pour être servi par la carte FluidNC elle-même, par le réseau. Ce petit serveur se fait
// passer pour cette carte : mêmes adresses, mêmes réponses, et derrière, le câble USB ou le simulateur.
// FigUI n'est donc pas modifié.
//
// Lancement : npm start, puis http://localhost:8010
//   PORT=8010  HOST=127.0.0.1 (0.0.0.0 pour y accéder depuis une tablette)
//   PORT_CNC=simulateur (ou COM3, /dev/ttyUSB0…)   DONNEES=dossier des fichiers   FIGUI=dossier dist de FigUI

import http from 'node:http';
import fs from 'node:fs/promises';
import net from 'node:net';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { WebSocketServer } from 'ws';
import { Liaison, SIMULATEUR, listerPorts } from './liaison.js';
import { Fichiers } from './fichiers.js';

const ICI = path.dirname(fileURLToPath(import.meta.url));
const TAILLE_MAX = 200 * 1024 ** 2; // fichier envoyé
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8', '.svg': 'image/svg+xml', '.png': 'image/png', '.ico': 'image/x-icon' };

export async function creerServeur({
  dist = path.join(ICI, '..', 'figui', 'dist'),
  donnees = path.join(ICI, '..', 'donnees'),
  plugins = path.join(ICI, '..', 'plugins'),
  port = SIMULATEUR,
} = {}) {
  const fichiers = new Fichiers(donnees);
  await fichiers.preparer();
  // Nos plugins sont recopiés à chaque démarrage (leurs réglages enregistrés sont gardés)
  await fs.cp(plugins, fichiers.reel('sd', '/plugins'), { recursive: true }).catch((e) => console.log(`Plugins : ${e.message}`));

  const liaison = new Liaison();
  const wss = new WebSocketServer({ noServer: true, handleProtocols: (p) => (p.has('arduino') ? 'arduino' : false) });
  const page = (ws, texte) => { if (ws.readyState === 1) ws.send(`${texte}\n`); };
  const partout = (texte) => { for (const ws of wss.clients) page(ws, texte); };

  // ------------------------------------------------------------ messages de la machine vers les pages
  let dernierRapport = '<Unknown|MPos:0.000,0.000,0.000|FS:0,0>';
  liaison.on('ligne', (texte, source) => (source ? page(source, texte) : partout(texte)));
  liaison.on('rapport', (texte) => { dernierRapport = texte; partout(texte); });
  liaison.on('coupure', () => {
    // On ferme les pages : FigUI arrête alors un programme en cours d'envoi, puis se reconnecte
    dernierRapport = '<Unknown|MPos:0.000,0.000,0.000|FS:0,0>';
    for (const ws of wss.clients) ws.close(1012, 'liaison machine coupee');
  });
  // Sans machine, on dit « Unknown » plutôt que rien : la page reste ouverte et le plugin peut choisir le port
  const sansMachine = setInterval(() => { if (!liaison.connecte) partout(dernierRapport); }, 1000);

  liaison.on('programme', async ({ fs: memoire, chemin, source, fin }) => {
    const nom = `/${memoire}/${chemin.replace(/^\/+/, '').replace(/^(sd|localfs)\//i, '')}`;
    let texte;
    try { texte = (await fichiers.lire(memoire, nom.slice(memoire.length + 1))).toString('utf8'); } catch {
      liaison.emit('ligne', `[MSG:ERR: Fichier introuvable : ${nom}]`, source);
      return fin('error:60');
    }
    liaison.lancer({ nom, texte, source, fin });
  });

  // ------------------------------------------------------------ commandes $CNC/... (plugin Armoire)
  liaison.on('passerelle', async ({ ligne, repondre, fin }) => {
    const [, nom, valeur = ''] = /^\$CNC\/(\w+)(?:=(.*))?$/i.exec(ligne) ?? [];
    switch (nom?.toLowerCase()) {
      case 'etat':
        repondre(JSON.stringify({
          port: liaison.port, simulation: liaison.simulation, connecte: liaison.connecte, erreur: liaison.erreur,
          programme: liaison.travail?.nom ?? null, vitesse: liaison.simulateur?.acceleration ?? null,
          ports: await listerPorts(),
        }));
        return fin('ok');
      case 'port':
        if (liaison.travail || ['Run', 'Hold', 'Jog', 'Home', 'Door'].includes(liaison.etatMachine)) {
          repondre('[MSG:ERR: Machine en mouvement : arrête-la avant de changer de liaison]');
          return fin('error:8');
        }
        if (!(await listerPorts()).some((p) => p.chemin === valeur)) {
          repondre(`[MSG:ERR: Port inconnu : ${valeur}]`);
          return fin('error:3');
        }
        fin('ok');
        // la réponse part d'abord : changer de port ferme les pages
        setTimeout(() => liaison.connecter(valeur).catch(() => { /* affiché par $CNC/Etat */ }), 100);
        return;
      case 'simuler': {
        const [entree, actif] = valeur.split(',');
        if (!liaison.simulateur || !['au', 'porte'].includes(entree)) return fin('error:3');
        liaison.simulateur.entree(entree, actif === '1');
        return fin('ok');
      }
      case 'vitesse': {
        const v = Number(valeur);
        if (!liaison.simulateur || !(v >= 1 && v <= 20)) return fin('error:3');
        liaison.simulateur.acceleration = v;
        return fin('ok');
      }
      default: return fin('error:3');
    }
  });

  // ------------------------------------------------------------ sécurité
  // Un site web ouvert dans un autre onglet ne doit pas pouvoir envoyer du G-code à la machine :
  // - l'adresse demandée doit être une adresse locale (contre le « DNS rebinding ») ;
  // - la demande doit venir de notre page.
  const nomsPermis = new Set(['localhost', os.hostname().toLowerCase(), `${os.hostname().toLowerCase()}.local`]);
  const hotePermis = (hote) => {
    let nom;
    try { nom = new URL(`http://${hote}`).hostname.toLowerCase(); } catch { return false; }
    return nomsPermis.has(nom) || net.isIP(nom.replace(/^\[|\]$/g, '')) !== 0;
  };
  const memeOrigine = (req) => {
    const site = req.headers['sec-fetch-site'];
    if (site && !['same-origin', 'none'].includes(site)) return false;
    for (const adresse of [req.headers.origin, req.headers.referer]) {
      if (!adresse) continue;
      try { if (new URL(adresse).host !== req.headers.host) return false; } catch { return false; }
    }
    return true;
  };

  // ------------------------------------------------------------ HTTP
  const repondre = (res, code, type, corps) => { res.writeHead(code, { 'Content-Type': type, 'Cache-Control': 'no-store' }); res.end(corps); };
  const json = (res, objet) => repondre(res, 200, TYPES['.json'], JSON.stringify(objet));

  function commande(req, res, params) {
    const texte = (params.get('plain') ?? params.get('cmd') ?? '').trim();
    if (texte.startsWith('[ESP800]')) {
      const port = String(req.socket.localPort);
      return json(res, { cmd: '800', status: 'ok', data: {
        FWVersion: liaison.simulation ? 'FluidNC v3.9.0 (simulateur)' : 'FluidNC (USB)',
        HostName: liaison.simulation ? 'CNC : SIMULATEUR' : `CNC : ${liaison.port ?? 'pas de machine'}`,
        Authentication: 'Disabled', WebCommunication: 'Asynchronous', WebSocketPort: port, WebSocketIP: '', Axisletters: 'XYZ',
      } });
    }
    const lignes = [];
    const source = { http: true };
    res.on('close', () => { if (!res.writableEnded) liaison.quitter(source); });
    liaison.envoyer(texte, { source, collecte: (l) => lignes.push(l), fin: (r) => {
      if (res.writableEnded) return;
      const donnees = r === 'ok' && lignes[0]?.startsWith('{'); // JSON : pas de « ok » à la fin
      repondre(res, 200, 'text/plain; charset=utf-8', (donnees ? lignes : [...lignes, r ?? '']).join('\n') + '\n');
    } });
  }

  async function recevoirFichiers(req, memoire) {
    if (Number(req.headers['content-length']) > TAILLE_MAX) throw new Error('fichier trop gros');
    const morceaux = [];
    let taille = 0;
    for await (const m of req) {
      taille += m.length;
      if (taille > TAILLE_MAX) throw new Error('fichier trop gros');
      morceaux.push(m);
    }
    const formulaire = await new Response(Buffer.concat(morceaux), { headers: { 'Content-Type': req.headers['content-type'] ?? '' } }).formData();
    const dossier = String(formulaire.get('path') ?? '/');
    for (const f of formulaire.getAll('myfile[]')) {
      if (typeof f !== 'string') await fichiers.ecrire(memoire, dossier, f.name, Buffer.from(await f.arrayBuffer()));
    }
    return fichiers.lister(memoire, dossier);
  }

  async function servir(res, demande) {
    const chemin = demande === '/' ? '/index.html' : demande;
    const type = TYPES[path.extname(chemin).toLowerCase()] ?? 'text/plain; charset=utf-8';
    // 1. la page FigUI  2. la « carte SD »  3. la « mémoire interne »
    const base = path.resolve(dist);
    const page_ = path.resolve(base, `.${path.posix.normalize(chemin)}`);
    const essais = [];
    if (page_.startsWith(base + path.sep)) essais.push(() => fs.readFile(page_));
    const m = /^\/(sd|localfs)(\/.*)$/.exec(chemin);
    essais.push(() => (m ? fichiers.lire(m[1], m[2]) : fichiers.lire('localfs', chemin)));
    for (const essai of essais) {
      try { return repondre(res, 200, type, await essai()); } catch { /* suivant */ }
    }
    if (chemin === '/index.html') return repondre(res, 503, TYPES['.html'], '<meta charset="utf-8"><h1>FigUI n’est pas encore construit</h1><p>Lance <code>demarrer.bat</code>, ou suis le README du dossier interface-figui.</p>');
    repondre(res, 404, 'text/plain; charset=utf-8', 'Introuvable');
  }

  const serveur = http.createServer(async (req, res) => {
    try {
      if (!hotePermis(req.headers.host)) return repondre(res, 403, 'text/plain; charset=utf-8', 'Adresse refusée');
      const url = new URL(req.url, 'http://x');
      const chemin = decodeURIComponent(url.pathname);
      const api = ['/command', '/command_silent', '/upload', '/files'].includes(chemin);
      if ((api || req.method !== 'GET') && !memeOrigine(req)) return repondre(res, 403, 'text/plain; charset=utf-8', 'Demande refusée : elle vient d’un autre site');
      if (chemin === '/command' || chemin === '/command_silent') return commande(req, res, url.searchParams);
      if (chemin === '/upload' || chemin === '/files') {
        const memoire = chemin === '/upload' ? 'sd' : 'localfs';
        if (req.method === 'POST') {
          try { return json(res, await recevoirFichiers(req, memoire)); } catch (e) {
            res.setHeader('Connection', 'close');
            return json(res, { files: [], path: '/', status: `Error: ${e.message}` });
          }
        }
        const p = Object.fromEntries(url.searchParams);
        return json(res, p.action ? await fichiers.action(memoire, p) : await fichiers.lister(memoire, p.path));
      }
      if (req.method !== 'GET') return repondre(res, 501, 'text/plain; charset=utf-8', 'Pas disponible par la passerelle USB');
      await servir(res, chemin);
    } catch (e) {
      if (!res.headersSent) repondre(res, 400, 'text/plain; charset=utf-8', e.message);
    }
  });

  // ------------------------------------------------------------ WebSocket
  serveur.on('upgrade', (req, socket, tete) => {
    if (!hotePermis(req.headers.host) || !memeOrigine(req)) return socket.destroy();
    wss.handleUpgrade(req, socket, tete, (ws) => wss.emit('connection', ws, req));
  });

  let numero = 1000;
  wss.on('connection', (ws) => {
    ws.vivant = true;
    ws.on('pong', () => { ws.vivant = true; });
    ws.on('error', () => { /* 'close' suit */ });
    ws.on('close', () => liaison.quitter(ws));
    ws.on('message', (donnees, binaire) => {
      if (binaire && donnees.length === 1) {
        if (donnees[0] === 0x3f) return page(ws, dernierRapport); // « ? » : le dernier rapport suffit
        return liaison.tempsReel(donnees[0], ws);
      }
      for (const brute of donnees.toString('utf8').split('\n')) {
        const ligne = brute.trim();
        if (!ligne) continue;
        if (ligne === '?') page(ws, dernierRapport);
        else if (ligne === '!' || ligne === '~') liaison.tempsReel(ligne.charCodeAt(0), ws);
        else liaison.envoyer(ligne, { source: ws, fin: (r) => { if (r) page(ws, r); } });
      }
    });
    page(ws, `currentID:${numero++}`);
    page(ws, dernierRapport);
  });

  // Tablette hors de portée, PC en veille : sans réponse, la page est considérée fermée
  const battement = setInterval(() => {
    for (const ws of wss.clients) {
      if (!ws.vivant) { ws.terminate(); continue; }
      ws.vivant = false;
      ws.ping();
    }
  }, 3000);

  await liaison.connecter(port).catch((e) => console.log(`Port ${port} : ${e.message}`));

  return { serveur, liaison, async fermer() {
    clearInterval(battement);
    clearInterval(sansMachine);
    liaison.deconnecter();
    for (const ws of wss.clients) ws.terminate();
    await new Promise((ok) => { serveur.close(ok); serveur.closeAllConnections(); });
  } };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const PORT = Number(process.env.PORT) || 8010;
  const HOTE = process.env.HOST || '127.0.0.1';
  const options = { port: process.env.PORT_CNC || SIMULATEUR };
  if (process.env.DONNEES) options.donnees = process.env.DONNEES;
  if (process.env.FIGUI) options.dist = process.env.FIGUI;
  const { serveur } = await creerServeur(options);
  serveur.on('error', (e) => {
    console.log(e.code === 'EADDRINUSE' ? `Le port ${PORT} est déjà pris : la passerelle tourne sans doute déjà.` : e.message);
    process.exit(1);
  });
  serveur.listen(PORT, HOTE, () => {
    console.log(`FigUI prêt : http://${HOTE === '0.0.0.0' ? 'localhost' : HOTE}:${PORT}  (${options.port})`);
    console.log('Ctrl+C pour arrêter.');
  });
}
