// Chaque opération, avec ses réglages d'origine, donne un programme sûr : npm test
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { OPERATIONS } from '../../../interface/public/operations.js';
import { analyserComplet } from '../../../interface/public/gcode.js';
import { ecrire, mesurer } from './programme.js';

const defauts = (cle) => Object.fromEntries(OPERATIONS[cle].champs.map((c) => [c.cle, c.defaut]));

for (const cle of Object.keys(OPERATIONS)) {
  test(cle, () => {
    const outil = { diametre: 6 }, p = defauts(cle);
    const { texte } = ecrire(cle, p, outil);
    const l = texte.split('\n');
    assert.match(texte, /^[\n -~]*$/, 'ASCII seulement');
    assert.ok(l.every((x) => x.length < 200));
    const i = (m) => l.findIndex((x) => x === m || x.startsWith(`${m} `));
    assert.ok(l[i('M0') - 1].startsWith('(MSG, '), 'message juste avant la pause');
    assert.ok(i('M0') < l.findIndex((x) => /[XYZ]-?\d/.test(x) && !x.startsWith('(')), 'pause avant tout mouvement');
    assert.ok(i('M0') < i('M3') && i('M3') < i('M5'));
    assert.equal(l.at(-2), 'M30');
    assert.ok(!ecrire(cle, p, outil, { attendre: false }).texte.includes('M0'));

    // depuis l'origine : le premier trajet en XY se fait en haut, jamais au ras des brides
    const wco = { x: -400, y: -400, z: -90 };
    const { segs } = analyserComplet(texte, { wco, mpos: { x: 0, y: 0, z: 0 } });
    const premierXY = segs.find((s) => s.de.x !== s.a.x || s.de.y !== s.a.y);
    assert.equal(premierXY.de.z + wco.z, -5);
    assert.ok(segs.filter((s) => !s.rapide).every((s) => s.broche), 'ne coupe que broche en marche');
    assert.equal(segs.at(-1).a.z + wco.z, -5);
  });
}

test('sortie de course signalée', () => {
  const { texte } = ecrire('surfacage', defauts('surfacage'), { diametre: 6 });
  assert.deepEqual(mesurer(texte, { x: -300, y: -300, z: -90 }).dehors, []);
  const [d] = mesurer(texte, { x: -50, y: -300, z: -90 }).dehors;
  assert.equal(d.axe + d.sens, 'X+');
});

test('réglages dangereux refusés', () => {
  const p = defauts('rainure');
  assert.throws(() => ecrire('rainure', { ...p, vitesse: 0 }, { diametre: 6 }), /Vitesse/);
  assert.throws(() => ecrire('rainure', { ...p, securite: 0 }, { diametre: 6 }), /sécurité/);
  assert.throws(() => ecrire('rainure', { ...p, avance: 0 }, { diametre: 6 }), /Avances/);
});
