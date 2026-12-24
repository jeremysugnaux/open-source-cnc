// Ce que la passerelle répond aux pages, sans rien de propre à Node : sert au serveur (server.js) et à la
// page d'essai (../essai-en-ligne), qui tourne entièrement dans le navigateur.

import { listerPorts } from './liaison.js';

export const SANS_RAPPORT = '<Unknown|MPos:0.000,0.000,0.000|FS:0,0>';

// Réponse à [ESP800] : qui est la carte
export function identite(liaison, port) {
  return { cmd: '800', status: 'ok', data: {
    FWVersion: liaison.simulation ? 'FluidNC v3.9.0 (simulateur)' : 'FluidNC (USB)',
    HostName: liaison.simulation ? 'CNC : SIMULATEUR' : `CNC : ${liaison.port ?? 'pas de machine'}`,
    Authentication: 'Disabled', WebCommunication: 'Asynchronous', WebSocketPort: port, WebSocketIP: '', Axisletters: 'XYZ',
  } };
}

// Commande reçue par HTTP (/command) : terminer(texte) reçoit la réponse complète
export function commandeHttp(liaison, texte, source, terminer) {
  const lignes = [];
  liaison.envoyer(texte, { source, collecte: (l) => lignes.push(l), fin: (r) => {
    const donnees = r === 'ok' && lignes[0]?.startsWith('{'); // JSON : pas de « ok » à la fin
    terminer((donnees ? lignes : [...lignes, r ?? '']).join('\n') + '\n');
  } });
}

// Message texte reçu d'une page par WebSocket : une ou plusieurs lignes
export function texteRecu(liaison, texte, source, repondre, dernierRapport) {
  for (const brute of texte.split('\n')) {
    const ligne = brute.trim();
    if (!ligne) continue;
    if (ligne === '?') repondre(dernierRapport);
    else if (ligne === '!' || ligne === '~') liaison.tempsReel(ligne.charCodeAt(0), source);
    else liaison.envoyer(ligne, { source, fin: (r) => { if (r) repondre(r); } });
  }
}

// $SD/Run=... : lire(memoire, chemin) rend le texte du programme
export function brancherProgrammes(liaison, lire) {
  liaison.on('programme', async ({ fs: memoire, chemin, source, fin }) => {
    const nom = `/${memoire}/${chemin.replace(/^\/+/, '').replace(/^(sd|localfs)\//i, '')}`;
    let texte;
    try { texte = await lire(memoire, nom.slice(memoire.length + 1)); } catch {
      liaison.emit('ligne', `[MSG:ERR: Fichier introuvable : ${nom}]`, source);
      return fin('error:60');
    }
    liaison.lancer({ nom, texte, source, fin });
  });
}

// Commandes $CNC/... (plugin Armoire)
export function brancherCommandes(liaison) {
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
}
