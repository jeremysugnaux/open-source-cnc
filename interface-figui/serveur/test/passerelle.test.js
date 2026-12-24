// Essais de la passerelle avec le simulateur : npm test
import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import WebSocket from 'ws';

process.env.SIM_ACCELERATION = '10';
const { creerServeur } = await import('../server.js');

let s, base, dossier;
const attendre = async (test_, quoi, ms = 8000) => {
  const fin = Date.now() + ms;
  while (Date.now() < fin) { if (test_()) return; await new Promise((r) => setTimeout(r, 10)); }
  assert.fail(`Pas arrivé à temps : ${quoi}`);
};
const cmd = async (c) => (await fetch(`${base}/command?${new URLSearchParams({ plain: c })}`)).text();
const depose = async (nom, texte) => {
  const f = new FormData();
  f.append('path', '/');
  f.append('myfile[]', new File([texte], nom), `/${nom}`);
  return (await fetch(`${base}/upload`, { method: 'POST', body: f })).json();
};
function page() {
  const ws = new WebSocket(`${base.replace('http', 'ws')}/ws`, 'arduino');
  const p = { ws, lignes: [], rapports: [], envoyer: (t) => ws.send(`${t}\n`), octet: (o) => ws.send(Uint8Array.of(o)),
    reponses: () => p.lignes.filter((l) => l === 'ok' || l.startsWith('error')),
    ouverte: new Promise((ok, ko) => { ws.on('open', () => ok()); ws.on('error', ko); }) };
  ws.on('message', (d) => { for (const l of String(d).split('\n')) if (l) (l.startsWith('<') ? p.rapports : p.lignes).push(l); });
  return p;
}
const etat = () => s.liaison.etatMachine;
const repos = () => attendre(() => etat() === 'Idle', 'machine au repos');

before(async () => {
  dossier = await fs.mkdtemp(path.join(os.tmpdir(), 'passerelle-'));
  s = await creerServeur({ donnees: dossier, dist: path.join(dossier, 'dist') });
  await new Promise((ok) => s.serveur.listen(0, '127.0.0.1', ok));
  base = `http://127.0.0.1:${s.serveur.address().port}`;
  await attendre(() => etat() === 'Alarm', 'simulateur démarré');
  assert.match(await cmd('$H'), /ok/);
  await repos();
});
after(async () => { await s.fermer(); await fs.rm(dossier, { recursive: true }); });

test('questions de démarrage de FigUI', async () => {
  const infos = await (await fetch(`${base}/command?cmd=${encodeURIComponent('[ESP800]json=yes')}`)).json();
  assert.match(infos.data.HostName, /SIMULATEUR/);
  assert.match(await cmd('$SS'), /Probe Pin/);
  assert.match(await cmd('$$'), /\$131=700\.000[\s\S]*ok/);
  const reglages = JSON.parse(await cmd('[ESP400]')).EEPROM;
  assert.equal(reglages.find((r) => r.P === '/axes/y/max_travel_mm').V, '700');
});

test('fichiers : envoyer, lister, relire, renommer, supprimer, rester dans le dossier', async () => {
  const liste = await depose('été 1.nc', 'G0 X1\n');
  assert.ok(liste.files.some((f) => f.name === 'été 1.nc'));
  assert.equal(await (await fetch(`${base}/sd/${encodeURIComponent('été 1.nc')}`)).text(), 'G0 X1\n');
  const act = async (p) => (await (await fetch(`${base}/upload?${new URLSearchParams({ path: '/', ...p })}`)).json()).status;
  assert.equal(await act({ action: 'rename', filename: 'été 1.nc', newname: 'b.nc' }), 'été 1.nc renamed to b.nc');
  assert.equal(await act({ action: 'delete', filename: 'b.nc' }), 'b.nc deleted');
  assert.match(await act({ action: 'delete', filename: 'b.nc' }), /^Cannot/);
  assert.match(await act({ action: 'deletedir', filename: '..' }), /^Cannot/);
  assert.equal((await fetch(`${base}/sd/..%2f..%2f..%2fetc%2fpasswd`)).status, 404);
  assert.equal((await fetch(`${base}/sd/plugins/armoire/plugin.json`)).status, 200);
});

test('un autre site web ne peut pas piloter la machine', async () => {
  const demande = (headers) => new Promise((ok) => http.get(`${base}/command?plain=$H`, { headers }, (r) => { r.resume(); ok(r.statusCode); }));
  assert.equal(await demande({ 'Sec-Fetch-Site': 'cross-site' }), 403);
  assert.equal(await demande({ Origin: 'https://exemple.com' }), 403);
  assert.equal(await demande({ Host: 'exemple.com' }), 403);
  const ws = new WebSocket(`${base.replace('http', 'ws')}/ws`, 'arduino', { origin: 'https://exemple.com' });
  await new Promise((ok, ko) => { ws.on('error', ok); ws.on('open', () => ko(new Error('acceptée'))); });
});

test('chaque page reçoit ses propres réponses, dans l’ordre', async () => {
  const a = page(), b = page();
  await Promise.all([a.ouverte, b.ouverte]);
  a.envoyer('$G'); a.envoyer('G99999 (rien)'); a.envoyer('$I');
  b.envoyer('$I');
  await attendre(() => a.reponses().length === 3 && b.reponses().length === 1, 'réponses');
  assert.ok(a.lignes.some((l) => l.startsWith('[GC:')) && !b.lignes.some((l) => l.startsWith('[GC:')));
  a.ws.close(); b.ws.close();
});

test('programme lancé depuis « Fichiers » : avancement, refus des autres commandes, fin', async () => {
  await depose('p.nc', '%\n(essai)\nG21 G90\nG1 X-100 Y-100 F3000\nG1 X-200\nM30\nG1 X0\n');
  const a = page();
  await a.ouverte;
  a.envoyer('$SD/Run=/p.nc');
  await attendre(() => etat() === 'Run', 'départ');
  assert.match(await cmd('G0 X0'), /error:8/);
  assert.match(await cmd('$G'), /ok/);
  assert.equal(a.reponses().length, 0, 'la réponse ne vient qu’à la fin');
  await attendre(() => a.reponses().length === 1, 'fin', 20000);
  assert.deepEqual(a.reponses(), ['ok']);
  const m = s.liaison.simulateur.mpos;
  assert.deepEqual([m.x, m.y], [-200, -100], 'rien après M30');
  assert.ok(a.rapports.some((r) => /\|SD:[\d.]+,\/sd\/p\.nc>$/.test(r)));
  assert.ok(!/SD:/.test(a.rapports.at(-1)) || (await new Promise((r) => setTimeout(r, 300)), !/SD:/.test(a.rapports.at(-1))));
  a.ws.close();
});

test('le programme continue si la page se ferme', async () => {
  await depose('long.nc', 'G21 G90\nG1 X-300 F3000\nG1 X-50\n');
  const a = page();
  await a.ouverte;
  a.envoyer('$SD/Run=/long.nc');
  await attendre(() => etat() === 'Run', 'départ');
  a.ws.terminate();
  await attendre(() => !s.liaison.travail, 'fin', 20000);
  assert.equal(s.liaison.simulateur.mpos.x, -50);
});

test('arrêt pendant un programme : la machine s’arrête sans perdre sa position', async () => {
  await depose('long.nc', 'G21 G90\nM3 S10000\nG1 X-400 F3000\nG1 X-50\n');
  const a = page();
  await a.ouverte;
  a.envoyer('$SD/Run=/long.nc');
  await attendre(() => etat() === 'Run', 'départ');
  a.octet(0x18);
  await attendre(() => a.lignes.some((l) => l.startsWith('Grbl ')), 'reset');
  await repos();
  assert.equal(s.liaison.travail, null);
  assert.equal(s.liaison.simulateur.broche.on, false);
  assert.match(await cmd('$G'), /ok/);
  a.ws.close();
});

test('ligne refusée dans un programme : arrêt et message', async () => {
  await depose('faux.nc', 'G21 G90\nG1 X-60 F3000\nG38.4 X-10 F100\nG1 X-300\n');
  const a = page();
  await a.ouverte;
  a.envoyer('$SD/Run=/faux.nc');
  await attendre(() => a.reponses().length === 1, 'erreur');
  assert.match(a.reponses()[0], /error/);
  assert.ok(a.lignes.some((l) => /ligne 3/.test(l)));
  await repos();
  a.ws.close();
});

test('page fermée pendant un déplacement manuel : le déplacement s’arrête', async () => {
  await cmd('G53 G0 X0 Y0');
  await cmd('G4 P0'); // répond quand le mouvement est fini
  await repos();
  const a = page();
  await a.ouverte;
  a.envoyer('$J=G91 G21 X-500 F1000');
  await attendre(() => etat() === 'Jog', 'jog');
  a.ws.terminate();
  await repos();
  assert.ok(s.liaison.simulateur.mpos.x > -400);
});

test('page fermée pendant qu’elle envoie un programme : pause', async () => {
  const a = page();
  await a.ouverte;
  a.envoyer('G1 X-500 F1000');
  await attendre(() => etat() === 'Run', 'départ');
  const b = page();
  await b.ouverte;
  b.envoyer('G0 X0');
  await attendre(() => b.reponses().length === 1, 'refus');
  assert.equal(b.reponses()[0], 'error:8');
  a.ws.terminate();
  await attendre(() => etat() === 'Hold', 'pause');
  b.octet(0x18);
  await repos();
  b.ws.close();
});

test('arrêt d’urgence simulé : programme abandonné, puis remise en route', async () => {
  await depose('long.nc', 'G21 G90\nG1 X-400 F3000\nG1 X-50\n');
  const a = page();
  await a.ouverte;
  a.envoyer('$SD/Run=/long.nc');
  await attendre(() => etat() === 'Run', 'départ');
  await cmd('$CNC/Simuler=au,1');
  await attendre(() => a.reponses().length === 1, 'abandon');
  await attendre(() => s.liaison.entrees.includes('R'), 'entrée R');
  assert.equal(s.liaison.travail, null);
  assert.match(await cmd('$H'), /error:9/);
  await cmd('$CNC/Simuler=au,0');
  assert.match(await cmd('$H'), /ok/);
  await repos();
  a.ws.close();
});

test('changer de port : refus d’un port inconnu, page prévenue de la coupure', async () => {
  assert.match(await cmd('$CNC/Port=COM99'), /Port inconnu[\s\S]*error/);
  const a = page();
  await a.ouverte;
  const fermee = new Promise((ok) => a.ws.on('close', ok));
  assert.match(await cmd('$CNC/Port=simulateur'), /ok/);
  await fermee;
  await attendre(() => etat() === 'Alarm', 'reconnexion');
});

test('état modal envoyé aux pages quand la broche démarre et s\'arrête', async () => {
  assert.match(await cmd('$H'), /ok/); // le changement de port a relancé le simulateur, en alarme
  await repos();
  const p = page();
  await p.ouverte;
  const modes = () => p.lignes.filter((l) => l.startsWith('[GC:')).at(-1) ?? '';
  await depose('broche.nc', 'M3 S10000\nG4 P20\nM5\nM30\n');
  p.envoyer('$SD/Run=/broche.nc');
  await attendre(() => / M3 /.test(modes()), 'broche en marche affichée');
  await attendre(() => / M5 /.test(modes()), 'broche arrêtée affichée');
  await repos();
  p.ws.close();
});

test('M0 en tête : la machine attend le bouton, avec le message, broche arrêtée', async () => {
  await repos();
  const p = page();
  await p.ouverte;
  await depose('m0.nc', 'G21 G90\n(MSG, Pret : bouton bleu)\nM0\nM3 S10000\nG4 P5\nM30\n');
  p.envoyer('$SD/Run=/m0.nc');
  await attendre(() => etat() === 'Hold', 'pause sur M0');
  assert.ok(p.lignes.includes('[MSG:INFO: MSG, Pret : bouton bleu]'));
  await new Promise((r) => setTimeout(r, 300));
  assert.equal(etat(), 'Hold');
  assert.ok(!p.rapports.at(-1).includes('|A:'), 'broche encore arrêtée');
  assert.match(await cmd('$J=G91 G21 X-5 F1000'), /error:8/);
  p.octet(0x7e);
  await attendre(() => p.rapports.at(-1).includes('|A:S'), 'broche en marche après le bouton');
  await attendre(() => p.reponses().includes('ok'), 'programme terminé');
  await repos();

  // arrêter pendant l'attente ne met pas la machine en alarme
  p.envoyer('$SD/Run=/m0.nc');
  await attendre(() => etat() === 'Hold', 'deuxième pause');
  p.octet(0x18);
  await repos();
  assert.equal(s.liaison.travail, null);
  p.ws.close();
});
