// Plugin FigUI « Armoire » : ce que la PiBot voit de l'armoire électrique.
// FluidNC rapporte ses entrées dans le champ Pn: de l'état (pinState) :
//   R = reset_pin (IN8) : AU en série avec K1 · D = safety_door_pin (IN9) : sélecteur S3
//   P = palpeur B7 · X/Y/Z = fins de course · F = fault_pin (IN10) : alarmes moteurs en série
// Marche aussi si FigUI est installé sur la PiBot. Le choix machine / simulateur, lui, n'apparaît
// qu'avec notre passerelle (commandes $CNC/...).

const $ = (id) => document.getElementById(id);

// ---- échanges avec FigUI (voir plugins/PLUGIN_GUIDE.md dans FigUI)
let numero = 0;
const attentes = new Map();
function appeler(method, params = {}) {
  return new Promise((ok, ko) => {
    const id = String(++numero);
    attentes.set(id, { ok, ko });
    parent.postMessage({ type: 'fluid-request', id, method, params }, '*');
  });
}
window.addEventListener('message', (e) => {
  if (e.source !== parent) return;
  if (e.data?.type === 'fluid-response') {
    const a = attentes.get(e.data.id);
    attentes.delete(e.data.id);
    if (e.data.error) a?.ko(new Error(e.data.error)); else a?.ok(e.data.result);
  } else if (e.data?.type === 'fluid-event' && e.data.event === 'status') afficher(e.data.data);
});

// ---- état de l'armoire
function lignes(s) {
  const p = s.pinState ?? '';
  const fdc = [...'XYZ'].filter((a) => p.includes(a));
  return [
    p.includes('R')
      ? ['Puissance moteurs et broche', 'AU, K1 → IN8', 'Coupée', 'danger', 'Relâche l’arrêt d’urgence, appuie sur Marche (S1), puis fais « Origine ».']
      : ['Puissance moteurs et broche', 'AU, K1 → IN8', 'Sous tension', 'ok'],
    p.includes('D')
      ? ['Sélecteur broche', 'S3 → IN9', 'OUTIL', 'attention', 'Broche bloquée, programme en pause. Change la fraise, remets S3 sur USINAGE, puis « Reprendre ».']
      : ['Sélecteur broche', 'S3 → IN9', 'USINAGE', 'ok', s.state === 'Door' ? 'Clique « Reprendre » : la broche se rallume et le programme continue.' : ''],
    p.includes('F')
      ? ['Moteurs', 'ALM → IN10', 'Défaut', 'danger', 'Un moteur est en alarme. Coupe et remets le 36 V, puis refais « Origine ».']
      : ['Moteurs', 'ALM → IN10', 'Pas de défaut signalé', ''],
    s.spindle > 0
      ? ['Broche', 'consigne seulement', `${Math.round(s.spindle)} tr/min`, 'attention']
      : ['Broche', 'consigne seulement', 'Arrêtée', ''],
    p.includes('P')
      ? ['Palpeur', 'B7', 'Touché', 'attention', 'Si rien ne touche la bille : la pince est-elle restée sur la fraise ?']
      : ['Palpeur', 'B7', 'Libre', 'ok'],
    fdc.length
      ? ['Fins de course', 'B1 à B6', `Actif : ${fdc.join(' ')}`, 'danger', 'Déverrouille, puis éloigne l’axe à la main.']
      : ['Fins de course', 'B1 à B6', 'Aucun actif', 'ok'],
  ];
}

let dernier = '';
function afficher(s) {
  const connu = s.state !== 'Unknown';
  const contenu = lignes(s).map(([nom, repere, valeur, couleur, aide]) => (connu ? [nom, repere, valeur, couleur, aide] : [nom, repere, 'Inconnu', '', '']));
  const cle = JSON.stringify(contenu);
  if (cle === dernier) return;
  dernier = cle;
  $('lignes').replaceChildren(...contenu.map(([nom, repere, valeur, couleur, aide]) => {
    const li = document.createElement('li');
    li.innerHTML = '<div class="ligne"><span><span class="nom"></span> <span class="repere"></span></span><span class="valeur"></span></div>';
    li.querySelector('.nom').textContent = nom;
    li.querySelector('.repere').textContent = repere;
    li.querySelector('.valeur').textContent = valeur;
    if (couleur) li.querySelector('.valeur').classList.add(couleur);
    if (aide) li.append(Object.assign(document.createElement('p'), { className: 'aide', textContent: aide }));
    return li;
  }));
  $('simAu').checked = (s.pinState ?? '').includes('R');
  $('simPorte').checked = (s.pinState ?? '').includes('D');
}

// ---- liaison (passerelle seulement)
let portActuel = null;
async function lireLiaison() {
  let e;
  try { e = JSON.parse(await appeler('sendQuery', { command: '$CNC/Etat' })); } catch { return; } // FluidNC direct, ou page déconnectée
  $('liaison').hidden = false;
  $('simulation').hidden = !(e.simulation && e.connecte);
  $('titreLiaison').textContent = !e.connecte ? 'Pas de liaison' : e.simulation ? 'Simulateur : aucune machine ne bouge' : `Machine réelle sur ${e.port}`;
  $('titreLiaison').className = !e.connecte ? 'danger' : e.simulation ? '' : 'attention';
  if (!e.connecte) $('noteLiaison').textContent = `${e.erreur ?? ''} Vérifie le câble USB et que l’armoire est sous tension. Nouvel essai toutes les 2 secondes.`;
  else $('noteLiaison').textContent = '';
  const liste = $('ports');
  const avant = liste.value;
  if (e.port && !e.ports.some((p) => p.chemin === e.port)) e.ports.push({ chemin: e.port, nom: `${e.port} (débranché)` });
  if (JSON.stringify(e.ports) !== liste.dataset.ports) {
    liste.dataset.ports = JSON.stringify(e.ports);
    liste.replaceChildren(...e.ports.map((p) => new Option(p.nom, p.chemin)));
    if (e.ports.some((p) => p.chemin === avant)) liste.value = avant;
  }
  if (portActuel !== e.port) { portActuel = e.port; liste.value = e.port ?? ''; }
  $('changer').disabled = liste.value === e.port || !!e.programme;
  if (e.vitesse && document.activeElement !== $('simVitesse')) $('simVitesse').value = String(e.vitesse);
}
$('ports').onchange = () => { $('changer').disabled = $('ports').value === portActuel; };
$('changer').onclick = async () => {
  $('changer').disabled = true;
  const reponse = await appeler('sendQuery', { command: `$CNC/Port=${$('ports').value}` }).catch((e) => e.message);
  if (!/^ok/m.test(reponse)) $('noteLiaison').textContent = reponse.replace(/^\[MSG:ERR: |\]\s*error.*$/gs, '');
};
const simuler = (commande) => appeler('sendQuery', { command: `$CNC/${commande}` }).catch(() => {});
$('simAu').onchange = (e) => simuler(`Simuler=au,${Number(e.target.checked)}`);
$('simPorte').onchange = (e) => simuler(`Simuler=porte,${Number(e.target.checked)}`);
$('simVitesse').onchange = (e) => simuler(`Vitesse=${e.target.value}`);

appeler('subscribe', { event: 'status' });
appeler('getStatus').then(afficher);
lireLiaison();
setInterval(lireLiaison, 2000);
