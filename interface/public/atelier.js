// Bibliothèque d'outils, mesure de longueur, calculateur et opérations rapides (côté page).

import { MATIERES, calculer } from './calcul.js';
import { OPERATIONS, programme } from './operations.js';

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => [...document.querySelectorAll(sel)];
const echapper = (t) => String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

let envoyer = () => {};
let charger = () => {};
let outils = [];
let actif = null;
let operation = 'percage';

export function initAtelier(options) {
  envoyer = options.envoyer;
  charger = options.charger;     // (nom, texte) => charge un programme comme un fichier
  initBibliotheque();
  initCalculateur();
  initOperations();
}

const outilActif = () => outils.find((o) => o.id === actif) || null;
const nomOutil = (o) => (o ? `T${o.numero ?? '?'} ${o.nom}${o.diametre ? ` (Ø${o.diametre})` : ''}` : 'aucun');

// ---------------------------------------------------------------- messages du serveur
export function majOutils(m) {
  outils = m.liste;
  actif = m.actif;
  $('#erreurOutils').hidden = !m.erreur;
  $('#erreurOutils').textContent = m.erreur || '';
  $('#outilMonte').textContent = nomOutil(outilActif());
  $('#opOutil').textContent = nomOutil(outilActif());
  $('#bandeauOutil').textContent = nomOutil(outilActif());
  $('#positionCapteur').textContent = m.capteur
    ? `X ${m.capteur.capteurX.toFixed(3)} Y ${m.capteur.capteurY.toFixed(3)} (machine)`
    : 'non enregistré';

  $('#tableOutils tbody').innerHTML = outils.map((o) => `
    <tr class="${o.id === actif ? 'monte' : ''}">
      <td>${echapper(o.numero)}</td><td>${echapper(o.nom)}</td><td>${echapper(o.type)}</td>
      <td>${o.diametre ?? ''}</td><td>${o.dents ?? ''}</td><td>${o.longueur_sortie ?? ''}</td>
      <td>${o.vitesse_conseillee ? `${o.vitesse_conseillee} tr/min · ${o.avance_conseillee} mm/min${o.matiere_usinee ? ` (${echapper(MATIERES[o.matiere_usinee]?.nom.split(' (')[0] || o.matiere_usinee)})` : ''}` : ''}</td>
      <td>${(o.minutes_usage / 60).toFixed(1)} h</td>
      <td>${o.z_capteur != null ? o.z_capteur.toFixed(3) : ''}</td>
      <td>
        <button data-monter="${o.id}" ${o.id === actif ? 'disabled' : ''}>Monter</button>
        <button data-modifier="${o.id}">Modifier</button>
        <button data-supprimer="${o.id}" class="danger" ${o.id === actif ? 'disabled' : ''}>×</button>
      </td>
    </tr>`).join('');

  // liste du calculateur
  const choix = $('#calcOutil').value;
  $('#calcOutil').innerHTML = outils.filter((o) => o.type !== 'palpeur').map((o) => `<option value="${o.id}">${echapper(nomOutil(o))}</option>`).join('')
    + '<option value="libre">Saisie libre (Ø et dents)</option>';
  $('#calcOutil').value = choix === 'libre' || outils.some((o) => String(o.id) === choix) ? choix : String(actif ?? outils[0]?.id ?? 'libre');
  majCalcul();
  remplirOperation(false);
}

export function majEtatAtelier(e) {
  const r = e.referenceLongueur;
  const o = r && outils.find((x) => x.id === r.outil);
  $('#referenceLongueur').textContent = r
    ? `Référence : ${nomOutil(o)}, Z capteur ${r.z.toFixed(3)}. Le zéro Z sera corrigé à la prochaine mesure.`
    : 'Pas encore de référence depuis la connexion : la prochaine mesure sera la référence.';
  const libre = e.connecte && !e.travail.enCours && !e.routine && e.machine.etat === 'Idle';
  $('#mesurerOutil').disabled = !libre || !e.capteur;
  $('#capteurIci').disabled = !libre;
}

// ---------------------------------------------------------------- bibliothèque
function initBibliotheque() {
  const form = $('#formOutil');
  $('#nouvelOutil').onclick = () => ouvrirFormulaire({ type: 'plate', matiere: 'carbure', dents: 2 });
  $('#annulerOutil').onclick = () => { form.hidden = true; };
  $('#tableOutils').onclick = (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    if (b.dataset.monter) envoyer({ type: 'outilActif', id: Number(b.dataset.monter) });
    if (b.dataset.modifier) ouvrirFormulaire(outils.find((o) => o.id === Number(b.dataset.modifier)));
    if (b.dataset.supprimer && confirm('Supprimer cet outil de la bibliothèque ?')) envoyer({ type: 'outilSupprimer', id: Number(b.dataset.supprimer) });
  };
  form.onsubmit = (e) => {
    e.preventDefault();
    const outil = Object.fromEntries(new FormData(form));
    if (!outil.id) delete outil.id;
    envoyer({ type: 'outilEnregistrer', outil });
    form.hidden = true;
  };
  $('#capteurIci').onclick = () => envoyer({ type: 'capteurIci' });
  $('#mesurerOutil').onclick = () => envoyer({ type: 'mesurerOutil' });
}

function ouvrirFormulaire(o = {}) {
  const form = $('#formOutil');
  for (const champ of form.elements) if (champ.name) champ.value = o[champ.name] ?? '';
  form.hidden = false;
  form.querySelector('[name=nom]').focus();
}

// ---------------------------------------------------------------- calculateur
let dernierCalcul = null;

function initCalculateur() {
  $('#calcMatiere').innerHTML = Object.entries(MATIERES).map(([k, m]) => `<option value="${k}">${m.nom}</option>`).join('');
  $('#calcMatiere').value = localStorage.getItem('cnc.matiere') || 'alu';
  for (const id of ['#calcOutil', '#calcMatiere', '#calcPasse']) $(id).onchange = () => { localStorage.setItem('cnc.matiere', $('#calcMatiere').value); majCalcul(); };
  for (const id of ['#calcDiametre', '#calcDents', '#calcVitesse']) $(id).oninput = majCalcul;
  $('#calcEnregistrer').onclick = () => {
    const o = outils.find((x) => x.id === Number($('#calcOutil').value));
    if (!o || !dernierCalcul) return; // pas d'enregistrement en saisie libre
    envoyer({ type: 'outilEnregistrer', outil: { id: o.id, vitesse_conseillee: dernierCalcul.rpm, avance_conseillee: dernierCalcul.avance, matiere_usinee: $('#calcMatiere').value } });
  };
  $('#calcBroche').onclick = () => { if (dernierCalcul) $('#consigneBroche').value = dernierCalcul.rpm; };
}

function majCalcul() {
  const libre = $('#calcOutil').value === 'libre';
  $('#calcLibre').hidden = !libre;
  $('#calcEnregistrer').disabled = libre;
  const o = libre
    ? { diametre: Number($('#calcDiametre').value), dents: Number($('#calcDents').value) }
    : outils.find((x) => x.id === Number($('#calcOutil').value));
  const r = o && calculer({ diametre: o.diametre, dents: o.dents, matiere: $('#calcMatiere').value, passe: $('#calcPasse').value, vitesse: Number($('#calcVitesse').value) || null });
  dernierCalcul = r;
  if (!r) { $('#calcResultat').innerHTML = '<tr><td>Choisis un outil avec Ø et nombre de dents.</td></tr>'; $('#calcNotes').textContent = ''; return; }
  const lignes = [
    ['Vitesse broche', `${r.rpm} tr/min`],
    ['Vitesse de coupe', `${r.vc} m/min`],
    ['Avance par dent', `${r.fz} mm`],
    ['Avance', `${r.avance} mm/min`],
    ['Plongée', `${r.plongee} mm/min`],
    ['Profondeur de passe (ap)', `${r.ap} mm`],
    ['Largeur de passe (ae)', `${r.ae} mm`],
    ['Puissance estimée', `${r.puissance} kW sur ${r.puissanceDispo} kW dispo`],
    ['Couple de la broche', `${r.couple} N·m`],
    ['Copeaux', `${r.debitCopeaux} cm³/min`],
  ];
  $('#calcResultat').innerHTML = lignes.map(([a, b]) => `<tr><td>${a}</td><td>${b}</td></tr>`).join('');
  $('#calcNotes').textContent = [r.conseil, ...r.notes].join(' ');
}

// ---------------------------------------------------------------- opérations rapides
function initOperations() {
  $('#ongletsOperations').innerHTML = Object.entries(OPERATIONS).map(([k, op]) => `<button type="button" data-op="${k}">${op.nom}</button>`).join('');
  $('#ongletsOperations').onclick = (e) => {
    const b = e.target.closest('[data-op]');
    if (b) { operation = b.dataset.op; remplirOperation(true); }
  };
  $('#formOperation').onchange = (e) => {
    sauverOperation();
    if (e.target.name === 'motif') afficherChampsConditionnels();
  };
  $('#genererOperation').onclick = () => generer(true);
  $('#telechargerOperation').onclick = () => {
    const r = generer(false);
    if (!r) return;
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([r.texte], { type: 'text/plain' }));
    a.download = r.nom;
    a.click();
  };
  remplirOperation(true);
}

const cleSauvegarde = () => `cnc.op.${operation}`;

// (Re)construit le formulaire de l'opération choisie. Valeurs : sauvegarde > outil monté > défaut
function remplirOperation(reconstruire) {
  const op = OPERATIONS[operation];
  for (const b of $$('[data-op]')) b.classList.toggle('actif', b.dataset.op === operation);
  $('#aideOperation').textContent = op.aide;
  const sauve = JSON.parse(localStorage.getItem(cleSauvegarde()) || '{}');
  const outil = outilActif();
  if (reconstruire) {
    $('#formOperation').innerHTML = op.champs.map((c) => {
      const attr = `name="${c.cle}" data-si="${c.si || ''}"`;
      let champ;
      if (c.choix) champ = `<select ${attr}>${Object.entries(c.choix).map(([k, v]) => `<option value="${k}">${v}</option>`).join('')}</select>`;
      else if (c.texte) champ = `<input ${attr} size="30">`;
      else champ = `<input ${attr} type="number" step="any">`;
      return `<label data-si="${c.si || ''}">${c.label} ${champ} ${c.unite || ''}</label>`;
    }).join('');
  }
  for (const c of op.champs) {
    const champ = $(`#formOperation [name="${c.cle}"]`);
    // les avances viennent de l'outil monté s'il en a (sauf si l'utilisateur a modifié le champ)
    const deOutil = c.outil && outil?.[c.outil];
    if (reconstruire || (deOutil && !(c.cle in sauve))) champ.value = sauve[c.cle] ?? deOutil ?? c.defaut;
  }
  afficherChampsConditionnels();
}

function afficherChampsConditionnels() {
  const motif = $('#formOperation [name="motif"]')?.value;
  for (const l of $$('#formOperation label')) l.hidden = Boolean(l.dataset.si) && !l.dataset.si.split(' ').includes(motif);
}

function sauverOperation() {
  localStorage.setItem(cleSauvegarde(), JSON.stringify(lireParametres()));
}

function lireParametres() {
  const p = {};
  for (const c of OPERATIONS[operation].champs) {
    const v = $(`#formOperation [name="${c.cle}"]`).value;
    p[c.cle] = c.choix || c.texte ? v : Number(v);
  }
  return p;
}

function generer(chargerProgramme) {
  const r = $('#resultatOperation');
  try {
    const outil = outilActif();
    if (outil?.type === 'palpeur') throw new Error('Le palpeur est monté : choisis une fraise dans « Outils »');
    const texte = programme(operation, lireParametres(), outil);
    const nom = `${operation}.nc`;
    $('#codeOperation').textContent = texte;
    if (chargerProgramme) charger(nom, texte);
    r.textContent = `G-code prêt (${texte.split('\n').length} lignes)${chargerProgramme ? ' et chargé : vérifie la vue 3D puis « Démarrer ».' : '.'}`;
    r.className = 'resultat ok';
    return { nom, texte };
  } catch (e) {
    r.textContent = e.message;
    r.className = 'resultat ko';
    return null;
  }
}
