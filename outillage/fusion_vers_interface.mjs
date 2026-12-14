#!/usr/bin/env node
// Convertit une bibliothèque d'outils Fusion 360 (.json, par ex. l'export « Fusion 360 » de paramCoupe
// cncfraises.fr, ou celle d'un autre fabricant) vers la bibliothèque d'outils de l'interface (interface/outils.js).
//
//   node outillage/fusion_vers_interface.mjs biblio.json                 → affiche les outils convertis (JSON)
//   node outillage/fusion_vers_interface.mjs biblio.json --base interface/donnees/outils.sqlite [--depart 10]
//                                                                         → les ajoute dans la base SQLite
//   Accepte aussi un fichier déjà au format de l'interface (tableau d'objets numero/nom/diametre…),
//   par ex. outillage/outils_depart_cncfraises.json.
//
// Broche 2,2 kW à air : la vitesse conseillée est ramenée entre 8 000 et 24 000 tr/min, avance recalculée à fz constant.
// --base demande Node.js 22.13 ou plus (module node:sqlite, comme l'interface). Arrête l'interface avant d'écrire.

import fs from 'node:fs';

const NMIN = 8000, NMAX = 24000;
const TYPES = {
  'flat end mill': 'plate', 'bull nose end mill': 'plate', 'face mill': 'plate', 'slot mill': 'plate',
  'ball end mill': 'hemispherique', 'lollipop mill': 'hemispherique',
  'chamfer mill': 'chanfrein', 'spot drill': 'chanfrein', 'counter sink': 'chanfrein',
  'drill': 'foret', 'center drill': 'foret',
  'tapered mill': 'gravure', 'dovetail mill': 'plate', 'thread mill': 'filetage', 'radius mill': 'plate',
  'probe': 'palpeur',
};

export function convertirFusion(biblio, depart = 1) {
  const liste = Array.isArray(biblio) ? biblio : biblio.data;
  if (!Array.isArray(liste)) throw new Error('Fichier non reconnu : ni tableau, ni bibliothèque Fusion (clé "data").');
  // Déjà au format de l'interface ?
  if (liste.length && 'diametre' in liste[0]) return depart > 1 ? liste.map((o, i) => ({ ...o, numero: depart + i })) : liste;
  return liste.filter((t) => t.type !== 'holder' && t.geometry).map((t, i) => {
    const g = t.geometry, p = t['start-values']?.presets?.[0] || {};
    const d = Number(g.DC), z = Number(g.NOF) || 1;
    let n = Number(p.n) || null, vf = Number(p.v_f) || null;
    const notes = [];
    if (n && vf) {
      const fz = vf / (n * z);
      const n2 = Math.min(NMAX, Math.max(NMIN, n));
      if (n2 !== n) { notes.push(`vitesse fournisseur ${n} tr/min ramenée à ${n2}`); vf = Math.round(n2 * z * fz); n = n2; }
    }
    // Description paramCoupe : « REF Matière »
    const desc = String(t.description || '');
    const ref = t['product-id'] || desc.split(' ')[0];
    const matiere = desc.startsWith(ref) ? desc.slice(ref.length).trim() : '';
    if (t['product-link']) notes.push(t['product-link']);
    if (g.SFDM) notes.push(`queue Ø${g.SFDM}`);
    if (g.OAL) notes.push(`LT ${g.OAL} mm`);
    if (p.v_f_plunge && p.v_f_plunge === p.v_f) notes.push('plongée = avance dans le fichier : plonger à ~30 %');
    return {
      numero: depart + i,
      nom: `${t.vendor ? t.vendor + ' ' : ''}${desc || ref}`.slice(0, 120),
      type: TYPES[t.type] || 'plate',
      diametre: d, dents: z,
      longueur_coupe: Number(g.LCF) || null,
      longueur_sortie: null, // à mesurer au montage (capteur d'outil)
      matiere: t.BMC === 'hss' ? 'HSS' : 'carbure',
      revetement: '',
      notes: notes.join(' · '),
      vitesse_conseillee: n, avance_conseillee: vf, matiere_usinee: matiere,
    };
  });
}

async function ecrireBase(fichier, outils) {
  const { DatabaseSync } = await import('node:sqlite');
  const db = new DatabaseSync(fichier);
  const existe = db.prepare("SELECT name FROM sqlite_master WHERE type='table' AND name='outils'").get();
  if (!existe) throw new Error(`${fichier} : pas de table « outils ». Lance l'interface une fois pour créer la base.`);
  const champs = ['numero', 'nom', 'type', 'diametre', 'dents', 'longueur_coupe', 'longueur_sortie', 'matiere',
    'revetement', 'notes', 'vitesse_conseillee', 'avance_conseillee', 'matiere_usinee'];
  const ins = db.prepare(`INSERT INTO outils (${champs.join(', ')}) VALUES (${champs.map(() => '?').join(', ')})`);
  for (const o of outils) ins.run(...champs.map((c) => (o[c] === undefined ? null : o[c])));
  db.close();
}

if (import.meta.url === `file://${process.argv[1]}` || process.argv[1]?.endsWith('fusion_vers_interface.mjs')) {
  const args = process.argv.slice(2);
  const fichier = args.find((a) => !a.startsWith('--') && !/^\d+$/.test(a));
  if (!fichier) { console.error('Usage : node fusion_vers_interface.mjs biblio.json [--base outils.sqlite] [--depart N]'); process.exit(1); }
  const opt = (nom) => { const i = args.indexOf(nom); return i >= 0 ? args[i + 1] : undefined; };
  const outils = convertirFusion(JSON.parse(fs.readFileSync(fichier, 'utf8')), Number(opt('--depart')) || 1);
  const base = opt('--base');
  if (base) { await ecrireBase(base, outils); console.log(`${outils.length} outil(s) ajouté(s) dans ${base}`); }
  else console.log(JSON.stringify(outils, null, 2));
}
