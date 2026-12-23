// Bibliothèque d'outils, enregistrée dans une petite base SQLite (fichier donnees/outils.sqlite).
// SQLite est inclus dans Node.js (module node:sqlite, Node 22.13 ou plus) : rien à installer.

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ICI = path.dirname(fileURLToPath(import.meta.url));

// Champs modifiables depuis la page (et leur type)
export const CHAMPS = {
  numero: 'entier',            // n° T
  nom: 'texte',
  type: 'texte',               // plate, hemispherique, chanfrein, foret, gravure, palpeur
  diametre: 'reel',            // mm
  dents: 'entier',
  angle: 'reel',               // degrés, angle total de la pointe (chanfrein, gravure) ; vide = 90
  longueur_coupe: 'reel',      // mm, longueur utile
  longueur_sortie: 'reel',     // mm, longueur qui dépasse de la pince
  matiere: 'texte',            // carbure, HSS…
  revetement: 'texte',         // aucun, ZrN, TiAlN, DLC…
  notes: 'texte',
  vitesse_conseillee: 'entier',// tr/min (calculateur)
  avance_conseillee: 'entier', // mm/min (calculateur)
  matiere_usinee: 'texte',     // matière pour laquelle les valeurs conseillées sont calculées
};

const EXEMPLES = [
  { numero: 1, nom: 'Fraise 1 dent alu Ø6', type: 'plate', diametre: 6, dents: 1, longueur_coupe: 22, longueur_sortie: 30, matiere: 'carbure', revetement: 'aucun', notes: 'Exemple : à remplacer par tes vrais outils' },
  { numero: 2, nom: 'Fraise 2 dents Ø3,175', type: 'plate', diametre: 3.175, dents: 2, longueur_coupe: 12, longueur_sortie: 22, matiere: 'carbure', revetement: 'aucun', notes: 'Exemple' },
  { numero: 3, nom: 'Fraise à chanfrein 90°', type: 'chanfrein', diametre: 6, dents: 2, angle: 90, longueur_coupe: 3, longueur_sortie: 25, matiere: 'carbure', revetement: 'aucun', notes: 'Exemple' },
  { numero: 4, nom: 'Fraise en V 60° Ø12,7', type: 'gravure', diametre: 12.7, dents: 2, angle: 60, longueur_coupe: 11, longueur_sortie: 35, matiere: 'carbure', revetement: 'aucun', notes: 'Exemple : gravure en V dans le bois' },
  { numero: 99, nom: 'Palpeur 3D bille Ø2', type: 'palpeur', diametre: 2, dents: 0, longueur_coupe: 0, longueur_sortie: 40, matiere: '', revetement: '', notes: 'Ne jamais allumer la broche avec le palpeur' },
];

export class Outils {
  constructor(fichier = process.env.CNC_BASE || path.join(ICI, 'donnees', 'outils.sqlite')) {
    this.fichier = fichier;
    this.db = null;
    this.erreur = null;
  }

  async ouvrir() {
    try {
      const { DatabaseSync } = await import('node:sqlite');
      if (this.fichier !== ':memory:') fs.mkdirSync(path.dirname(this.fichier), { recursive: true });
      this.db = new DatabaseSync(this.fichier);
      this.db.exec(`
        CREATE TABLE IF NOT EXISTS outils (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          numero INTEGER, nom TEXT NOT NULL DEFAULT '', type TEXT DEFAULT 'plate',
          diametre REAL, dents INTEGER, angle REAL, longueur_coupe REAL, longueur_sortie REAL,
          matiere TEXT, revetement TEXT, notes TEXT,
          vitesse_conseillee INTEGER, avance_conseillee INTEGER, matiere_usinee TEXT,
          minutes_usage REAL NOT NULL DEFAULT 0,
          z_capteur REAL,            -- Z machine au contact du capteur (dernière mesure)
          mesure_le TEXT,
          cree_le TEXT DEFAULT (datetime('now','localtime'))
        );
        CREATE TABLE IF NOT EXISTS reglages (cle TEXT PRIMARY KEY, valeur TEXT);
      `);
      // base créée avant l'ajout de l'angle de pointe
      if (!this.db.prepare('PRAGMA table_info(outils)').all().some((c) => c.name === 'angle')) this.db.exec('ALTER TABLE outils ADD COLUMN angle REAL');
      if (!this.db.prepare('SELECT COUNT(*) AS n FROM outils').get().n) for (const o of EXEMPLES) this.enregistrer(o);
    } catch (e) {
      this.erreur = `Bibliothèque d'outils indisponible (${e.message}). Il faut Node.js 22.13 ou plus récent.`;
      this.db = null;
    }
    return this;
  }

  liste() {
    if (!this.db) return [];
    return this.db.prepare('SELECT * FROM outils ORDER BY numero, nom').all().map((o) => ({ ...o }));
  }

  lire(id) {
    if (!this.db) return null;
    const o = this.db.prepare('SELECT * FROM outils WHERE id = ?').get(Number(id));
    return o ? { ...o } : null;
  }

  // Ajoute (sans id) ou modifie (avec id) un outil. Renvoie l'outil enregistré.
  enregistrer(o) {
    if (!this.db) throw new Error(this.erreur);
    const valeurs = {};
    for (const [cle, type] of Object.entries(CHAMPS)) {
      if (!(cle in o)) continue;
      const v = o[cle];
      if (v === '' || v === null || v === undefined) valeurs[cle] = null;
      else if (type === 'texte') valeurs[cle] = String(v).slice(0, 500);
      else if (Number.isFinite(Number(v))) valeurs[cle] = type === 'entier' ? Math.round(Number(v)) : Number(v);
    }
    const cles = Object.keys(valeurs);
    if (o.id) {
      if (cles.length) this.db.prepare(`UPDATE outils SET ${cles.map((c) => `${c} = ?`).join(', ')} WHERE id = ?`).run(...cles.map((c) => valeurs[c]), Number(o.id));
      return this.lire(o.id);
    }
    const r = this.db.prepare(`INSERT INTO outils (${cles.join(', ')}) VALUES (${cles.map(() => '?').join(', ')})`).run(...cles.map((c) => valeurs[c]));
    return this.lire(r.lastInsertRowid);
  }

  supprimer(id) {
    if (this.db) this.db.prepare('DELETE FROM outils WHERE id = ?').run(Number(id));
  }

  ajouterUsage(id, minutes) {
    if (this.db && id && minutes > 0) this.db.prepare('UPDATE outils SET minutes_usage = minutes_usage + ? WHERE id = ?').run(minutes, Number(id));
  }

  noterMesure(id, z) {
    if (this.db && id) this.db.prepare("UPDATE outils SET z_capteur = ?, mesure_le = datetime('now','localtime') WHERE id = ?").run(z, Number(id));
  }

  // Petits réglages persistants (position du capteur, outil actif…)
  reglage(cle, defaut = null) {
    if (!this.db) return defaut;
    const r = this.db.prepare('SELECT valeur FROM reglages WHERE cle = ?').get(cle);
    return r ? JSON.parse(r.valeur) : defaut;
  }

  ecrireReglage(cle, valeur) {
    if (this.db) this.db.prepare('INSERT INTO reglages (cle, valeur) VALUES (?, ?) ON CONFLICT(cle) DO UPDATE SET valeur = excluded.valeur').run(cle, JSON.stringify(valeur));
  }
}
