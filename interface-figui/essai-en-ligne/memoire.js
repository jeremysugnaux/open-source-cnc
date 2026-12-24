// Les fichiers de la « carte SD » et de la « mémoire interne », gardés en mémoire dans la page.
// Même contenu de réponse que ../serveur/fichiers.js. Tout disparaît quand la page est fermée.

const CAPACITE = 32 * 1024 ** 3; // affichée seulement

const propre = (chemin) => {
  const parties = [];
  for (const p of String(chemin || '/').replace(/\\/g, '/').split('/')) {
    if (p === '..') parties.pop();
    else if (p && p !== '.') parties.push(p);
  }
  return `/${parties.join('/')}`;
};

export class Memoire {
  #entrees = new Map(); // « /sd/dossier/fichier » → Uint8Array, ou null pour un dossier

  constructor(fichiers) {
    for (const m of ['/sd', '/sd/plugins', '/localfs']) this.#entrees.set(m, null);
    for (const [chemin, contenu] of Object.entries(fichiers)) this.#poser(propre(chemin), contenu);
  }

  #poser(chemin, contenu) {
    const parties = chemin.split('/').slice(1, -1);
    parties.forEach((_, i) => this.#entrees.set(`/${parties.slice(0, i + 1).join('/')}`, null));
    this.#entrees.set(chemin, contenu);
  }

  #sous(chemin) { return [...this.#entrees.keys()].filter((c) => c.startsWith(`${chemin}/`)); }

  lire(memoire, chemin) {
    const contenu = this.#entrees.get(propre(`/${memoire}/${propre(chemin)}`));
    if (!contenu) throw new Error('introuvable');
    return contenu;
  }

  ecrire(memoire, dossier, nom, contenu) {
    this.#poser(propre(`/${memoire}/${propre(dossier)}/${String(nom).replace(/\\/g, '/').split('/').pop()}`), contenu);
  }

  lister(memoire, chemin, status = 'Ok') {
    const dossier = propre(`/${memoire}/${propre(chemin)}`);
    const files = this.#sous(dossier).filter((c) => !c.slice(dossier.length + 1).includes('/')).map((c) => {
      const nom = c.slice(dossier.length + 1);
      return { name: nom, shortname: nom, size: String(this.#entrees.get(c)?.length ?? -1), datetime: '' };
    }).sort((a, b) => a.name.localeCompare(b.name));
    return { files, path: chemin || '/', total: String(CAPACITE), used: '0', occupation: '0', status };
  }

  action(memoire, { action, path: chemin = '/', filename, newname }) {
    const cible = (nom) => {
      const c = propre(`/${memoire}/${propre(`${chemin}/${nom ?? ''}`)}`);
      if (!nom || c === `/${memoire}`) throw new Error('nom invalide');
      return c;
    };
    let status = 'Ok';
    try {
      const c = cible(filename);
      if (action === 'createdir') { this.#poser(c, null); status = `${filename} created`; }
      else {
        if (!this.#entrees.has(c)) throw new Error('introuvable');
        const tout = [c, ...this.#sous(c)];
        if (action === 'delete' || action === 'deletedir') {
          for (const x of tout) this.#entrees.delete(x);
          status = `${filename} deleted`;
        } else if (action === 'rename') {
          const vers = cible(newname);
          if (this.#entrees.has(vers)) throw new Error('le nom existe déjà');
          for (const x of tout) { this.#entrees.set(vers + x.slice(c.length), this.#entrees.get(x)); this.#entrees.delete(x); }
          status = `${filename} renamed to ${newname}`;
        }
      }
    } catch (e) { status = `Cannot ${action} ${filename ?? ''} : ${e.message}`; }
    return this.lister(memoire, chemin, status);
  }
}
