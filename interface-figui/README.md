# Interface FigUI pour la CNC

[FigUI](https://github.com/figamore/FigUI) est une interface web pour FluidNC (licence GPL-3.0). On la garde telle quelle, dans son propre dépôt, et nos ajouts vivent ici, à part. Ainsi les nouveautés de FigUI se récupèrent sans tout refaire. L'interface actuelle ([`../interface/`](../interface/)) n'est pas modifiée.

![Programme en cours sur le simulateur](images/figui_programme.png)

| Dossier | Rôle | Licence |
|---|---|---|
| `plugins/armoire/` | Plugin FigUI : arrêt d'urgence, puissance, sélecteur broche, alarmes moteurs, palpeur, fins de course | MIT |
| `plugins/operations/` | Plugin FigUI : programmes simples sans FAO (surfaçage, poches, rainure, contour, perçages, filetage, chanfrein, texte) | MIT |
| `essai-en-ligne/` | Construit une page d'essai unique, avec simulateur | MIT (la page construite : GPL-3.0) |
| `plugins-src/` | Sources des plugins à construire, dont la machine 3D mise de côté | MIT |
| `serveur/` | Passerelle pour le PC : relie FigUI au simulateur ou à la PiBot en USB | MIT |
| `figui/` | FigUI, téléchargé par `demarrer.bat`, absent de ce dépôt | GPL-3.0 |

## Essayer sans rien installer

`essai-en-ligne/` construit une page unique qui contient FigUI, le simulateur et nos deux plugins : elle s'ouvre dans n'importe quel navigateur, sans serveur. Le bandeau du bas remplace les boutons Pause et bleu du pupitre. Pas de Boutique ni de téléchargement dedans, et les fichiers ajoutés disparaissent à la fermeture. Elle ne peut pas piloter la vraie machine.

Pour la refaire : FigUI construit dans `figui/` (`demarrer.bat` le fait), `npm install` dans `plugins-src/`, puis `node essai-en-ligne/construire.js`. Résultat : `essai-en-ligne/dist/index.html`. Cette page contient FigUI, elle est donc sous GPL-3.0 : garder les mentions si tu la partages.

## Essayer sur le PC (simulateur)

1. Installer [Git](https://git-scm.com/download/win) et [Node.js](https://nodejs.org) 22.13 ou plus récent.
2. Double-cliquer sur `demarrer.bat`. La première fois, il télécharge et construit FigUI.
3. La page <http://localhost:8010> s'ouvre. Le titre de l'onglet indique « CNC : SIMULATEUR ».
4. Cliquer « Origine (tous) », envoyer un fichier dans « Fichiers » (par exemple [`../gcode_tests/`](../gcode_tests/)), puis « Démarrer ».

Dans Plugins > Armoire, on choisit simulateur ou port USB, on règle la vitesse du simulateur et on simule l'arrêt d'urgence.

Pour l'avoir comme une application de bureau : dans Chrome ou Edge, menu > « Installer la page en tant qu'application ». `demarrer.bat` doit rester lancé.

## Faire un programme simple (plugin Opérations)

![Gravure de texte](images/figui_operations.png)

1. Plugins > Opérations. Le formulaire prend la colonne de gauche ; fermer le plugin remet les positions et les déplacements manuels.
2. Choisir l'opération, la fraise et la matière. « Proposer vitesse et avances » donne un point de départ prudent.
3. « Voir le programme » l'enregistre sur la carte SD (`op_….nc`, remplacé à chaque fois) et l'ouvre dans la vue 2D/3D de FigUI.
4. Vérifier, puis « Démarrer ». Le plugin ne lance jamais rien lui-même.

Le programme monte d'abord l'outil à Z-5 machine, donc **« Origine » doit être faite**. Le plugin signale une sortie de course, mais **pas les chocs avec les brides**. L'aperçu montre le centre de la fraise.

## Départ au bouton bleu (M0)

Deux lignes en tête du programme, avant l'allumage de la broche :

```gcode
(MSG, Verifie la piece et la fraise, puis appuie sur le bouton bleu)
M0
```

Après « Démarrer », la machine passe en pause sans bouger et FigUI affiche ce texte dans une fenêtre. Le bouton bleu (`cycle_start_pin`) ou le bouton de la fenêtre lance la suite. Le plugin Opérations ajoute ces lignes tout seul. Sans la ligne `MSG`, la pause marche aussi, mais sans fenêtre.

Essai sans fraise : [`../gcode_tests/test_bouton_depart.nc`](../gcode_tests/test_bouton_depart.nc). Vérifié sur le simulateur et dans le code de FluidNC, pas encore sur la carte ni avec le vrai bouton.

## Installer sur la PiBot (Wi-Fi)

C'est l'usage prévu par FigUI : la PiBot sert la page et lit le G-code sur sa carte SD. L'usinage continue donc si la page se ferme. **Pas encore essayé sur notre carte.** Ce qui suit vient du code source de FluidNC et de la documentation de FigUI.

1. Mettre FluidNC à jour. Version conseillée : v4.1.1, car le « bloc à bloc » de FigUI demande une version 4.1. Garder d'abord une copie du `config.yaml`.
2. Se connecter au Wi-Fi de la carte. Réglages d'usine de FluidNC : réseau `FluidNC`, mot de passe `12345678`, adresse <http://192.168.0.1>. PiBot a pu les changer. **Changer ce mot de passe.**
3. Construire la version pour la carte, dans `figui/` : `set VITE_FIGUI_LOCALE=fr` puis `npm run build:esp32`.
4. Dans l'interface d'origine, envoyer `dist/index.html.gz` dans la mémoire interne, puis recharger la page.
5. Copier `plugins/armoire/` et `plugins/operations/` sur la carte SD, dans `/plugins/`.

**Pendant un mouvement, FluidNC ne sert aucun fichier** (réglage `HTTP/BlockDuringMotion`, actif d'origine). Il faut donc ouvrir la page et les plugins *avant* de lancer un programme, et ne pas recharger la page pendant l'usinage.

## Récupérer les nouveautés de FigUI

Double-cliquer sur `mettre_a_jour.bat`. En cas de conflit avec nos changements, rien n'est modifié. Essayer ensuite sur le simulateur avant la machine.

Version essayée : `96861b1`. Quand notre fork existera, mettre son adresse dans `DEPOT_FIGUI` (`demarrer.bat`).

## Personnaliser

- **Couleurs** : variables CSS dans `figui/src/index.css` (quatre thèmes fournis).
- **Nouveau panneau** : un dossier dans `plugins/` avec `plugin.json`, une page et ses scripts. Modèle : `plugins/armoire/`. Guide : `plugins/PLUGIN_GUIDE.md` dans FigUI.
- **Boutons** : l'onglet Macros, sans code.

Notre machine 3D (chocs, matière enlevée) marche en plugin sur le simulateur, mais elle est **mise de côté** : pas installée. Pour la construire : `npm install` puis `npm run build:machine3d` dans `plugins-src/`, et copier `machine3d/dist/` dans `/plugins/machine3d/` (1,4 Mo). Temps de chargement depuis la vraie carte SD pas mesuré.

## À savoir avant la vraie machine

- **La passerelle n'a jamais été essayée en USB sur la PiBot**, seulement sur le simulateur. Premier essai : broche coupée, main sur l'arrêt d'urgence.
- Le bouton « Arrêt d'urgence » de FigUI est logiciel. Le vrai est le bouton rouge du pupitre.
- Par la passerelle, le G-code est envoyé ligne par ligne depuis le PC : si le PC s'éteint, l'usinage s'arrête. Avec la carte SD de la PiBot, il continue.
- La passerelle n'écoute que sur ce PC. `HOST=0.0.0.0` l'ouvre à tout le réseau, sans mot de passe.
- Restent seulement dans l'interface actuelle : simulation 3D avec collisions, bibliothèque d'outils et palpage guidé maison (FigUI a son propre panneau Palpage).

## Tests

`npm test` dans `serveur/` (14 essais sur le simulateur) et dans `plugins-src/` (11 essais des programmes écrits par le plugin Opérations).

Réglages par variables d'environnement : `PORT` (8010), `HOST` (127.0.0.1), `PORT_CNC` (`simulateur` ou `COM3`), `DONNEES`, `FIGUI`.
