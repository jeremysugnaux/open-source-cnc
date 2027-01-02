# Interface FigUI pour la CNC

[FigUI](https://github.com/figamore/FigUI) est une interface web pour FluidNC (licence GPL-3.0). On la garde telle quelle, dans son propre dépôt, et nos ajouts vivent ici, à part. Ainsi les nouveautés de FigUI se récupèrent sans tout refaire. L'interface actuelle ([`../interface/`](../interface/)) n'est pas modifiée.

![Programme en cours sur le simulateur](images/figui_programme.png)

| Dossier | Rôle | Licence |
|---|---|---|
| `plugins/armoire/` | Plugin FigUI : arrêt d'urgence, puissance, sélecteur broche, alarmes moteurs, palpeur, fins de course | MIT |
| `plugins/operations/` | Plugin FigUI : programmes simples sans FAO (surfaçage, poches, rainure, contour, perçages, filetage, chanfrein, texte) | MIT |
| `essai-en-ligne/` | Construit une page d'essai unique, avec simulateur | MIT (la page construite : GPL-3.0) |
| `plugins-src/` | Sources des plugins à construire, dont la machine 3D mise de côté | MIT |
| `corrections-figui/` | Nos corrections des textes français de FigUI, remises à chaque mise à jour | MIT |
| `serveur/` | Passerelle pour le PC : relie FigUI au simulateur ou à la PiBot en USB | MIT |
| `app-android/` | [App Android](app-android/README.md) : FigUI sans les gestes du navigateur, macros à portée de doigt | GPL-3.0 |
| `modifs-figui/` | Nos changements à FigUI, utilisés par l'app, et leurs essais | GPL-3.0 |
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

C'est l'usage prévu par FigUI : la PiBot sert la page et lit le G-code sur sa carte SD. L'usinage continue donc si la page se ferme. **Pas encore essayé sur notre carte.** Les étapes ont été jouées avec la vraie page d'usine de FluidNC 4.0.3 et une carte imitée d'après son code source.

FluidNC 4.0.3 (version d'usine) suffit. Seul le « bloc à bloc » de FigUI reste grisé : il demande la 4.1.1. Le fichier fait 154 Ko, pour environ 1,9 Mo de mémoire interne (ESP32-S3, 8 Mo). La carte SD n'est pas nécessaire pour commencer.

Construire le fichier : `node corrections-figui/appliquer.mjs`, puis dans `figui/` : `set VITE_FIGUI_LOCALE=fr` et `npm run build:esp32`. Résultat : `dist/index.html.gz`, à **ne pas décompresser**.

![Où cliquer dans la page d'usine](images/installation_pibot.png)

1. Télécharger le fichier **avant** de passer sur le Wi-Fi de la carte : il n'y a plus Internet ensuite. Couper le 36 V.
2. Se connecter au Wi-Fi `FluidNC` (mot de passe d'usine `12345678`, à changer plus tard) et ouvrir <http://192.168.0.1>.
3. Onglet **FluidNC** (1), bouton vert au dossier (2).
4. Garder une copie de la page d'usine : flèche vers le bas (3) sur la ligne `index.html.gz`. Le PC l'enregistre sous `_index.html.gz`.
5. **Upload files** (4), choisir le fichier de FigUI, nommé exactement `index.html.gz`. Attendre « Upload done ».
6. Recharger avec Ctrl + F5.

**Retour à la page d'usine** : renommer la copie `index.html.gz` et l'envoyer par FigUI (Fichiers > Internal). Si la page ne s'ouvre plus, <http://192.168.0.1/?forcefallback=yes> ouvre une page de secours contenue dans FluidNC, qui sait aussi envoyer un fichier.

Plus tard, avec une carte SD : copier `plugins/armoire/` et `plugins/operations/` dans `/plugins/`. Le plugin Armoire n'a de sens qu'avec le vrai `config.yaml` de la machine, pas avec le fichier d'essai des moteurs.

## Mettre FluidNC à jour par Wi-Fi (4.0.3 vers 4.1.1)

Possible d'après le code source et les fichiers officiels, **pas encore essayé sur notre carte**.

- Fichier : `esp32s3/wifi/firmware.bin` de la v4.1.1 dans [fluidnc-releases](https://github.com/bdring/fluidnc-releases/tree/main/releases/v4.1.1). Surtout pas la version `esp32`. La 4.0.4 est retirée par ses auteurs (« BAD - DO NOT USE »).
- Le découpage de la mémoire est identique dans les deux versions : 2,15 Mo pour une place de 3 Mo. Les fichiers internes et le réglage Wi-Fi ne sont pas touchés.
- GPIO 36 et 37 (arrêt d'urgence, alarmes) : ce sont aussi des broches de la mémoire PSRAM de notre module N8R8. La 4.1.1 officielle est compilée pour ne pas utiliser ce type de PSRAM, donc les broches restent libres. À revérifier à chaque nouvelle version.
- Marche à suivre : 36 V coupé, copie de tous les fichiers internes sur le PC, puis FigUI > Paramètres > « Mise à jour du micrologiciel », choisir le `.bin`, « Flasher ». Ne pas couper le 24 V. La carte redémarre seule.
- Retour en arrière : même chemin avec le fichier de la 4.0.3, tant que la page répond.
- Si la carte ne répond plus : installateur web officiel (lien dans le [wiki FluidNC](https://github.com/bdring/FluidNC/wiki)) par USB, 24 V coupé et cavalier USB posé, avec **« fresh-install »**. Il efface tout, il faut donc avoir les copies. « firmware-update » ne suffit pas : il écrit le premier emplacement, alors que la mise à jour Wi-Fi démarre sur le second.

## Pendant un usinage

**Pendant un mouvement, FluidNC ne sert aucun fichier** (réglage `HTTP/BlockDuringMotion`, actif d'origine). Il faut donc ouvrir la page et les plugins *avant* de lancer un programme, et ne pas recharger la page pendant l'usinage.

## Récupérer les nouveautés de FigUI

Double-cliquer sur `mettre_a_jour.bat`. En cas de conflit avec nos changements, rien n'est modifié. Essayer ensuite sur le simulateur avant la machine.

Version essayée : `96861b1`. Quand notre fork existera, mettre son adresse dans `DEPOT_FIGUI` (`demarrer.bat`).

## Personnaliser

- **Textes français** : ajouter la ligne dans `corrections-figui/fr.json` (texte d'origine et le nôtre). Exemple : sous l'aperçu, « Vitesse » réglait la rotation de la broche, il s'appelle maintenant « Broche ».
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
