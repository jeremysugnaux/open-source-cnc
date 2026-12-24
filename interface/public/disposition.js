// Disposition en panneaux déplaçables (Dockview, sans React).
// Chaque <section class="carte"> de index.html devient un panneau. On peut glisser les onglets
// pour réorganiser l'écran ; la disposition est retenue par le navigateur.

const { createDockview, themeDark } = window['dockview-core'];
const CLE = 'cnc.disposition.v1';

// id de la section → titre de l'onglet
export const PANNEAUX = {
  dro: 'Position',
  jog: 'Déplacement',
  overrides: 'Réglages en direct',
  broche: 'Broche',
  carte3d: 'Vue 3D',
  zoneConsole: 'Console',
  travail: 'Programme',
  palpage: 'Palpage',
  carteOutils: 'Outils',
  carteOperations: 'Opérations',
  carteCalcul: 'Calcul',
  carteArmoire: 'Armoire',
  carteGcode: 'G-code',
  carteSimulation: 'Simulation',
};

const api = createDockview(document.getElementById('dock'), {
  theme: { ...themeDark, className: 'dockview-theme-dark' },
  defaultRenderer: 'always', // les panneaux cachés restent dans la page (le script les met à jour)
  createComponent: ({ id }) => {
    const element = document.getElementById(id);
    return { element, init() {} };
  },
});

function dispositionParDefaut() {
  api.clear();
  const ajouter = (id, position, extra = {}) => api.addPanel({ id, component: id, title: PANNEAUX[id], position, ...extra });
  ajouter('dro', undefined, { initialWidth: 360 });
  ajouter('carte3d', { referencePanel: 'dro', direction: 'right' });
  ajouter('travail', { referencePanel: 'carte3d', direction: 'right' }, { initialWidth: 420 });
  for (const id of ['carteSimulation', 'palpage', 'carteOutils', 'carteOperations', 'carteCalcul', 'carteArmoire']) ajouter(id, { referencePanel: 'travail', direction: 'within' });
  ajouter('jog', { referencePanel: 'dro', direction: 'below' });
  for (const id of ['overrides', 'broche']) ajouter(id, { referencePanel: 'jog', direction: 'within' });
  ajouter('zoneConsole', { referencePanel: 'carte3d', direction: 'below' }, { initialHeight: 220 });
  ajouter('carteGcode', { referencePanel: 'travail', direction: 'below' });
  // tailles de départ (en pixels) : colonne gauche étroite, vue 3D large
  const taille = (id, t) => api.getPanel(id)?.group.api.setSize(t);
  taille('dro', { width: 380 });
  taille('travail', { width: 440 });
  taille('dro', { height: Math.round(api.height * 0.5) });
  taille('zoneConsole', { height: 200 });
  taille('travail', { height: Math.round(api.height * 0.55) });
  api.getPanel('jog').api.setActive();
  api.getPanel('travail').api.setActive();
  api.getPanel('carte3d').api.setActive();
}

try {
  const sauve = JSON.parse(localStorage.getItem(CLE) || 'null');
  // on ne reprend une disposition sauvée que si elle contient tous les panneaux actuels
  if (sauve && Object.keys(PANNEAUX).every((id) => sauve.panels?.[id])) api.fromJSON(sauve);
  else dispositionParDefaut();
} catch {
  dispositionParDefaut();
}
api.onDidLayoutChange(() => localStorage.setItem(CLE, JSON.stringify(api.toJSON())));

document.getElementById('dispositionDefaut').onclick = () => {
  localStorage.removeItem(CLE);
  dispositionParDefaut();
};

// Affiche un panneau (par ex. après « Générer », on montre la vue 3D)
export function montrer(id) {
  api.getPanel(id)?.api.setActive();
}
