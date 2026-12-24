// Les deux « mémoires » que FigUI attend d'une carte FluidNC, sous forme de dossiers sur le PC ou le Pi :
//   donnees/sd       = la carte SD (programmes G-code, plugins)
//   donnees/localfs  = la mémoire interne (macros, réglages de l'interface)

import fs from 'node:fs/promises';
import path from 'node:path';

const CAPACITE = 32 * 1024 ** 3; // affichée seulement

export class Fichiers {
  constructor(dossier) { this.dossier = path.resolve(dossier); }

  async preparer() {
    for (const d of ['sd/plugins', 'localfs']) await fs.mkdir(path.join(this.dossier, d), { recursive: true });
  }

  // Chemin réel d'un fichier, ou erreur si on essaie de sortir du dossier
  reel(memoire, chemin) {
    const base = path.join(this.dossier, memoire);
    const propre = String(chemin || '/').replace(/\\/g, '/');
    if (propre.includes('\0')) throw new Error('chemin invalide');
    const complet = path.resolve(base, `.${path.posix.normalize(`/${propre}`)}`);
    if (complet !== base && !complet.startsWith(base + path.sep)) throw new Error('chemin invalide');
    return complet;
  }

  async lister(memoire, chemin, status = 'Ok') {
    const dossier = this.reel(memoire, chemin);
    const entrees = await fs.readdir(dossier, { withFileTypes: true }).catch(() => null);
    const files = [];
    for (const e of entrees ?? []) {
      if (!e.isDirectory() && !e.isFile()) continue;
      const taille = e.isDirectory() ? -1 : (await fs.stat(path.join(dossier, e.name)).catch(() => ({ size: 0 }))).size;
      files.push({ name: e.name, shortname: e.name, size: String(taille), datetime: '' });
    }
    files.sort((a, b) => a.name.localeCompare(b.name));
    return { files, path: chemin || '/', total: String(CAPACITE), used: '0', occupation: '0', status };
  }

  // Mêmes textes de réponse que FluidNC : FigUI les compare
  async action(memoire, { action, path: chemin = '/', filename, newname }) {
    const cible = (nom) => {
      if (!nom) throw new Error('nom manquant');
      const c = this.reel(memoire, `${chemin}/${nom}`);
      if (c === this.reel(memoire, '/')) throw new Error('chemin invalide');
      return c;
    };
    let status = 'Ok';
    try {
      if (action === 'delete') { await fs.unlink(cible(filename)); status = `${filename} deleted`; }
      else if (action === 'deletedir') { await fs.access(cible(filename)); await fs.rm(cible(filename), { recursive: true }); status = `${filename} deleted`; }
      else if (action === 'createdir') { await fs.mkdir(cible(filename)); status = `${filename} created`; }
      else if (action === 'rename') {
        const existe = await fs.access(cible(newname)).then(() => true, () => false);
        if (existe) throw new Error('le nom existe déjà');
        await fs.rename(cible(filename), cible(newname));
        status = `${filename} renamed to ${newname}`;
      }
    } catch (e) {
      status = `Cannot ${action} ${filename ?? ''} : ${e.message}`;
    }
    return this.lister(memoire, chemin, status);
  }

  // Écrit à côté puis renomme : un envoi coupé ne laisse pas un programme à moitié écrit
  async ecrire(memoire, dossier, nom, contenu) {
    const cible = this.reel(memoire, `${dossier}/${path.posix.basename(String(nom).replace(/\\/g, '/'))}`);
    await fs.mkdir(path.dirname(cible), { recursive: true });
    const temporaire = `${cible}.envoi`;
    await fs.writeFile(temporaire, contenu);
    await fs.rename(temporaire, cible);
  }

  lire(memoire, chemin) { return fs.readFile(this.reel(memoire, chemin)); }
}
