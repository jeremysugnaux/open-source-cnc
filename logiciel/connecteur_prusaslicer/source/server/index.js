// Connecteur MCP local (stdio, sans dépendance) : pose des pièces sur le plateau de PrusaSlicer.
// PrusaSlicer 2.9.3 : « --single-instance fichier » passe le fichier à la fenêtre déjà ouverte.
// Il reconnaît cette fenêtre au chemin de l'exe TEL QU'IL A ÉTÉ LANCÉ (argv[0]) : on reprend donc
// exactement celui du programme en cours.
'use strict';
const { spawn, execFile } = require('child_process');
const fs = require('fs');
const path = require('path');

const EXTENSIONS = ['.stl', '.step', '.stp', '.3mf', '.obj'];
const MAX_PIECES = 100;

const SCRIPT_ETAT = `
$ErrorActionPreference = 'SilentlyContinue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$p = @(Get-CimInstance Win32_Process -Filter "Name='prusa-slicer.exe'" | ForEach-Object {
  @{ pid = $_.ProcessId; exe = $_.ExecutablePath; commande = $_.CommandLine; titre = (Get-Process -Id $_.ProcessId).MainWindowTitle }
})
$exes = @()
$shell = New-Object -ComObject WScript.Shell
foreach ($d in @("$env:ProgramData\\Microsoft\\Windows\\Start Menu\\Programs", "$env:APPDATA\\Microsoft\\Windows\\Start Menu\\Programs")) {
  Get-ChildItem $d -Recurse -Filter '*prusa*.lnk' | ForEach-Object { $exes += $shell.CreateShortcut($_.FullName).TargetPath }
}
$exes += "$env:ProgramFiles\\Prusa3D\\PrusaSlicer\\prusa-slicer.exe"
$exes = @($exes | Where-Object { $_ -like '*\\prusa-slicer.exe' -and (Test-Path -LiteralPath $_) })
@{ processus = $p; exes = $exes } | ConvertTo-Json -Depth 4 -Compress
`;

function lireEtat() {
  return new Promise((ok, ko) => {
    const code = Buffer.from(SCRIPT_ETAT, 'utf16le').toString('base64');
    execFile('powershell.exe', ['-NoProfile', '-NonInteractive', '-EncodedCommand', code],
      { windowsHide: true, timeout: 30000 }, (err, out) => {
        if (err) return ko(new Error('Lecture de l\'état de PrusaSlicer impossible : ' + err.message));
        try { ok(JSON.parse(out)); } catch { ko(new Error('Réponse illisible de PowerShell : ' + out.slice(0, 300))); }
      });
  });
}

// Premier mot d'une ligne de commande Windows, avec ou sans guillemets.
function argv0(commande) {
  const m = /^\s*(?:"([^"]+)"|(\S+))/.exec(commande || '');
  return m ? m[1] || m[2] : null;
}

function verifierFichiers(fichiers, existe = (f) => fs.statSync(f).isFile()) {
  if (!Array.isArray(fichiers) || !fichiers.length) throw new Error('Donner au moins un fichier.');
  return fichiers.map((f) => {
    if (typeof f !== 'string' || !/^[a-zA-Z]:[\\/]/.test(f)) throw new Error(`Chemin complet sur ce PC attendu (C:\\...) : ${f}`);
    const ext = path.win32.extname(f).toLowerCase();
    if (!EXTENSIONS.includes(ext)) throw new Error(`Type de fichier refusé (${ext || 'aucun'}) : ${EXTENSIONS.join(', ')} seulement.`);
    if (/[;"]/.test(f)) throw new Error(`PrusaSlicer ne sait pas recevoir un chemin avec ; ou " : ${f}`);
    let la = false;
    try { la = existe(f); } catch { /* absent */ }
    if (!la) throw new Error(`Fichier introuvable : ${f}`);
    return path.win32.normalize(f).replace(/\\/g, '/'); // les \ sont abîmés dans le message entre fenêtres
  });
}

const attendre = (ms) => new Promise((r) => setTimeout(r, ms));

// Rend 'transmis' si le programme lancé s'est refermé (il a passé la main), 'ouvert' s'il est resté.
function lancer(exe, nom, args, delai) {
  return new Promise((ok, ko) => {
    const enfant = spawn(exe, args, { argv0: nom, detached: true, stdio: 'ignore' });
    const t = setTimeout(() => { enfant.unref(); ok('ouvert'); }, delai);
    enfant.once('error', (e) => { clearTimeout(t); ko(e); });
    enfant.once('exit', () => { clearTimeout(t); ok('transmis'); });
  });
}

async function envoyer({ fichiers, copies = 1 }) {
  const liste = verifierFichiers(fichiers);
  if (!Number.isInteger(copies) || copies < 1 || copies * liste.length > MAX_PIECES) {
    throw new Error(`Nombre de copies entre 1 et ${MAX_PIECES} pièces au total.`);
  }
  const etat = await lireEtat();
  const enCours = etat.processus.find((p) => p.titre) || etat.processus[0];
  const exe = enCours ? enCours.exe || etat.exes[0] : etat.exes[0];
  if (!exe) throw new Error('PrusaSlicer introuvable sur ce PC. L\'ouvrir une fois, puis recommencer.');
  const nom = (enCours && argv0(enCours.commande)) || exe;
  const pieces = liste.flatMap((f) => Array(copies).fill(f));
  const fin = await lancer(exe, nom, ['--single-instance', ...pieces], enCours ? 20000 : 8000);

  let message;
  if (enCours && fin === 'transmis') message = 'Transmis à la fenêtre PrusaSlicer déjà ouverte.';
  else if (enCours) message = 'PrusaSlicer n\'a pas rendu la main : soit une boîte de dialogue y attend une réponse, soit une deuxième fenêtre s\'est ouverte. Regarder l\'écran avant de renvoyer.';
  else if (fin === 'ouvert') message = 'PrusaSlicer était fermé : il s\'ouvre avec la pièce.';
  else throw new Error('PrusaSlicer s\'est refermé tout de suite.');
  if (pieces.length > 1) message += ' Les pièces arrivent toutes au centre, l\'une sur l\'autre : touche A dans PrusaSlicer pour les répartir.';
  else message += ' La pièce arrive au centre du plateau : touche A si une autre y était déjà.';
  await attendre(2000);
  const apres = await lireEtat().catch(() => null);
  return { message, pieces: pieces.length, fenetres: apres ? apres.processus.map((p) => p.titre) : undefined };
}

async function etat() {
  const e = await lireEtat();
  return { ouvert: e.processus.length > 0, fenetres: e.processus.map((p) => p.titre), programme: e.processus[0]?.exe || e.exes[0] || null };
}

const OUTILS = [
  {
    name: 'envoyer_au_plateau',
    title: 'Envoyer au plateau',
    description: 'Ajoute des pièces au plateau de PrusaSlicer sur ce PC, dans la fenêtre ouverte (ou l\'ouvre). Les fichiers doivent déjà être sur le PC (les y copier d\'abord, par exemple dans Téléchargements). Ne tranche pas et n\'imprime pas. Un .3mf est un projet : PrusaSlicer peut demander comment l\'ouvrir. Ne pas rappeler sans vérifier : chaque appel ajoute les pièces une fois de plus.',
    inputSchema: {
      type: 'object',
      properties: {
        fichiers: { type: 'array', items: { type: 'string' }, minItems: 1, description: 'Chemins Windows complets (.stl, .step, .stp, .3mf, .obj).' },
        copies: { type: 'integer', minimum: 1, maximum: MAX_PIECES, default: 1, description: 'Nombre d\'exemplaires de chaque fichier.' },
      },
      required: ['fichiers'],
    },
    annotations: { readOnlyHint: false, destructiveHint: false, idempotentHint: false, openWorldHint: false },
    appel: envoyer,
  },
  {
    name: 'etat_prusaslicer',
    title: 'État de PrusaSlicer',
    description: 'Dit si PrusaSlicer est ouvert, le titre de ses fenêtres et où il est installé.',
    inputSchema: { type: 'object', properties: {} },
    annotations: { readOnlyHint: true, openWorldHint: false },
    appel: etat,
  },
];

async function repondre({ method, params }) {
  switch (method) {
    case 'initialize':
      return { protocolVersion: params?.protocolVersion || '2025-06-18', capabilities: { tools: {} }, serverInfo: { name: 'prusaslicer', version: '1.0.0' } };
    case 'ping': return {};
    case 'tools/list': return { tools: OUTILS.map(({ appel, ...o }) => o) };
    case 'tools/call': {
      const outil = OUTILS.find((o) => o.name === params?.name);
      if (!outil) throw Object.assign(new Error(`Outil inconnu : ${params?.name}`), { code: -32602 });
      try {
        return { content: [{ type: 'text', text: JSON.stringify(await outil.appel(params.arguments || {}), null, 2) }] };
      } catch (e) {
        return { content: [{ type: 'text', text: e.message }], isError: true };
      }
    }
    default: throw Object.assign(new Error(`Méthode inconnue : ${method}`), { code: -32601 });
  }
}

function demarrer() {
  const ecrire = (m) => process.stdout.write(JSON.stringify({ jsonrpc: '2.0', ...m }) + '\n');
  require('readline').createInterface({ input: process.stdin }).on('line', async (ligne) => {
    if (!ligne.trim()) return;
    let m;
    try { m = JSON.parse(ligne); } catch { return ecrire({ id: null, error: { code: -32700, message: 'JSON illisible' } }); }
    if (m.id === undefined || !m.method) return; // notification
    try { ecrire({ id: m.id, result: await repondre(m) }); } catch (e) { ecrire({ id: m.id, error: { code: e.code || -32603, message: e.message } }); }
  });
}

demarrer();
module.exports = { argv0, verifierFichiers };
