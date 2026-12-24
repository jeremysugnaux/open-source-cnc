# Interface FigUI pour la CNC

[FigUI](https://github.com/figamore/FigUI) est une interface web pour FluidNC (licence GPL-3.0). On la garde telle quelle, dans son propre dépôt, et nos ajouts vivent ici, à part. Ainsi les nouveautés de FigUI se récupèrent sans tout refaire. L'interface actuelle ([`../interface/`](../interface/)) n'est pas modifiée.

![Programme en cours sur le simulateur](images/figui_programme.png)

| Dossier | Rôle | Licence |
|---|---|---|
| `plugins/armoire/` | Plugin FigUI : arrêt d'urgence, puissance, sélecteur broche, alarmes moteurs, palpeur, fins de course | MIT |
| `serveur/` | Passerelle pour le PC : relie FigUI au simulateur ou à la PiBot en USB | MIT |
| `figui/` | FigUI, téléchargé par `demarrer.bat`, absent de ce dépôt | GPL-3.0 |

## Essayer sur le PC (simulateur)

1. Installer [Git](https://git-scm.com/download/win) et [Node.js](https://nodejs.org) 22.13 ou plus récent.
2. Double-cliquer sur `demarrer.bat`. La première fois, il télécharge et construit FigUI.
3. La page <http://localhost:8010> s'ouvre. Le titre de l'onglet indique « CNC : SIMULATEUR ».
4. Cliquer « Origine (tous) », envoyer un fichier dans « Fichiers » (par exemple [`../gcode_tests/`](../gcode_tests/)), puis « Démarrer ».

Dans Plugins > Armoire, on choisit simulateur ou port USB, on règle la vitesse du simulateur et on simule l'arrêt d'urgence.

Pour l'avoir comme une application de bureau : dans Chrome ou Edge, menu > « Installer la page en tant qu'application ». `demarrer.bat` doit rester lancé.

## Installer sur la PiBot (Wi-Fi)

C'est l'usage prévu par FigUI : la PiBot sert la page et lit le G-code sur sa carte SD. L'usinage continue donc si la page se ferme. **Pas encore essayé sur notre carte.** Ce qui suit vient du code source de FluidNC et de la documentation de FigUI.

1. Mettre FluidNC à jour. Version conseillée : v4.1.1, car le « bloc à bloc » de FigUI demande une version 4.1. Garder d'abord une copie du `config.yaml`.
2. Se connecter au Wi-Fi de la carte. Réglages d'usine de FluidNC : réseau `FluidNC`, mot de passe `12345678`, adresse <http://192.168.0.1>. PiBot a pu les changer. **Changer ce mot de passe.**
3. Construire la version pour la carte, dans `figui/` : `set VITE_FIGUI_LOCALE=fr` puis `npm run build:esp32`.
4. Dans l'interface d'origine, envoyer `dist/index.html.gz` dans la mémoire interne, puis recharger la page.
5. Copier `plugins/armoire/` sur la carte SD, dans `/plugins/armoire/`.

**Pendant un mouvement, FluidNC ne sert aucun fichier** (réglage `HTTP/BlockDuringMotion`, actif d'origine). Il faut donc ouvrir la page et les plugins *avant* de lancer un programme, et ne pas recharger la page pendant l'usinage.

## Récupérer les nouveautés de FigUI

Double-cliquer sur `mettre_a_jour.bat`. En cas de conflit avec nos changements, rien n'est modifié. Essayer ensuite sur le simulateur avant la machine.

Version essayée : `96861b1`. Quand notre fork existera, mettre son adresse dans `DEPOT_FIGUI` (`demarrer.bat`).

## Personnaliser

- **Couleurs** : variables CSS dans `figui/src/index.css` (quatre thèmes fournis).
- **Nouveau panneau** : un dossier dans `plugins/` avec `plugin.json`, une page et ses scripts. Modèle : `plugins/armoire/`. Guide : `plugins/PLUGIN_GUIDE.md` dans FigUI.
- **Boutons** : l'onglet Macros, sans code.

Notre machine 3D (collisions, matière enlevée) paraît faisable en plugin, mais n'est pas faite. Tout doit tenir dans des scripts classiques, modèle compris (environ 2,7 Mo), chargés avant l'usinage. Le temps de chargement depuis la carte SD n'est pas mesuré.

## À savoir avant la vraie machine

- **La passerelle n'a jamais été essayée en USB sur la PiBot**, seulement sur le simulateur. Premier essai : broche coupée, main sur l'arrêt d'urgence.
- Le bouton « Arrêt d'urgence » de FigUI est logiciel. Le vrai est le bouton rouge du pupitre.
- Par la passerelle, le G-code est envoyé ligne par ligne depuis le PC : si le PC s'éteint, l'usinage s'arrête. Avec la carte SD de la PiBot, il continue.
- La passerelle n'écoute que sur ce PC. `HOST=0.0.0.0` l'ouvre à tout le réseau, sans mot de passe.
- Le bouton physique Pause S5 relié au Pi n'est pas géré ici.
- Restent seulement dans l'interface actuelle : simulation 3D avec collisions, bibliothèque d'outils, opérations sans FAO et palpage guidé maison (FigUI a son propre panneau Palpage).

## Tests

`npm test` dans `serveur/` : 13 essais sur le simulateur.

Réglages par variables d'environnement : `PORT` (8010), `HOST` (127.0.0.1), `PORT_CNC` (`simulateur` ou `COM3`), `DONNEES`, `FIGUI`.
