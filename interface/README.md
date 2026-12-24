# Interface web CNC (maison)

Petite interface de contrôle pour la CNC sous **FluidNC** (PiBot V5.88 Ultra), écrite en **JavaScript** :

- `public/` : la page (HTML + CSS + JavaScript), ouverte dans un navigateur ; `public/disposition.js` range les panneaux avec **Dockview** (onglets déplaçables, disposition retenue, bouton ⊞ pour revenir à la disposition d'origine) ;
- `server.js` : un petit serveur **Node.js** qui parle à FluidNC par le port USB et relaie vers la page (WebSocket) ;
- `simulateur.js` : un **simulateur FluidNC intégré** avec une pièce virtuelle, pour tout essayer sur le PC sans machine ;
- `palpage.js` : les routines de palpage guidé (c'est le fichier le plus facile à modifier) ;
- `public/vue3d.js` et `public/gcode.js` : la vue 3D (Three.js, installé par npm, marche sans Internet) et la lecture du G-code ;
- `outils.js` : la bibliothèque d'outils, dans une base SQLite (`donnees/outils.sqlite`, créée au premier lancement, pas dans Git) ;
- `public/calcul.js` : le calculateur d'avances et de vitesses (tableau des matières facile à modifier) ;
- `public/operations.js` : les opérations rapides sans FAO (perçage, surfaçage, poches, filetage).

Tant que tu choisis « Simulateur » dans la liste, **rien ne part vers une machine réelle**. Pour la machine, il faut choisir son port USB et confirmer.

![Interface style atelier sombre](apercu_interface.png)

## Lancer sur Windows

1. Installer **Node.js LTS** (version 22.13 ou plus, pour SQLite intégré) depuis <https://nodejs.org> (bouton « LTS », installation par défaut).
2. Récupérer le dépôt (bouton vert *Code → Download ZIP* sur GitHub, ou `git clone`).
3. Ouvrir le dossier `interface` et **double-cliquer sur `demarrer.bat`**.
   La première fois, il installe les modules (une minute), puis ouvre <http://localhost:8000>. Si la page est vide, recharge-la (F5).
4. Dans la page : laisser « Simulateur (sans machine) », cliquer **Connecter**, puis **Origine** (la machine démarre en alarme, comme la vraie).

Pour arrêter : fermer la fenêtre noire (ou Ctrl+C dedans).

En ligne de commande, c'est la même chose :

```bat
cd interface
npm install
npm start
```

## Ce qui marche (v0.7)

| Fonction | Détail |
|---|---|
| Écran | Style « atelier sombre » : bandeau d'état (état, programme, ligne, outil, broche, Pause, ARRÊT logiciel), gros affichage de position vert, panneaux en onglets déplaçables, barre du bas (connexion, palpeur, fins de course, overrides) |
| Connexion | Simulateur ou port USB (115 200 bauds), liste des ports, avertissement « machine réelle » |
| Position | Coordonnées pièce et machine, état (Idle, Run, Hold, Alarm…), avance et vitesse broche |
| Zéro pièce | X, Y, Z, XY ou tout (`G10 L20 P1`) |
| Déplacements | Boutons X/Y/Z ± avec pas 0,01 à 50 mm, flèches du clavier et Page↑/↓, arrêt du jog. **Jog continu** (choix « Continu » dans « Pas ») : l'axe bouge tant que le bouton ou la touche reste enfoncé |
| Broche | Marche M3 avec vitesse, arrêt M5 |
| Programme | Chargement d'un fichier G-code, démarrer, pause, reprendre, arrêter (pause puis reset, sans perdre la position) |
| Listing G-code | Le programme ligne par ligne (commentaires compris, numéros de ligne du fichier), ligne en cours surlignée, défilement automatique pendant l'usinage ; on peut faire défiler à la main (la liste reprend la ligne en cours après 5 s, ou bouton « Ligne en cours »). **Modifier** : éditeur de texte, « Appliquer » recharge le programme et la vue 3D, « Télécharger » enregistre le .nc (bloqué pendant l'usinage). **Démarrer à la ligne** : clic sur une ligne, puis remise en place sûre (voir plus bas) |
| Vue 3D | **Ta vraie machine** (modèle 3D du dossier `mecanique/bati_3d/`) qui bouge avec les axes, plateau et martyr, parcours du programme avec les arcs, outil en direct, trace de l'outil, brut à dimensions réglables **qui se creuse là où passe la fraise**, case **Fraise seule** (machine cachée, comme dans une CAO), vis à billes et fraise qui tournent, pièce virtuelle du simulateur, vues iso / dessus / face |
| Simulation | Vérification automatique du programme avant de lancer (courses, chocs, rapides dans la matière), brides, aperçu de la machine à n'importe quelle ligne, vitesse du simulateur × 1 à × 20 (voir plus bas) |
| Réglages en direct | Avance 10–200 %, broche 10–200 %, rapides 25/50/100 %, utilisables pendant l'usinage (commandes temps réel FluidNC) |
| Palpage guidé | Zéro Z avec plaque, coin (4 coins, X+Y+Z), centre de trou, centre de bossage, voyant du palpeur |
| Bibliothèque d'outils | Liste, ajout, modification, suppression, outil monté, temps de broche cumulé par outil, Z capteur de la dernière mesure |
| Longueur d'outil | Capteur fixe : la 1re mesure après le zéro Z sert de référence, les suivantes corrigent le zéro Z après un changement d'outil |
| Calculateur | Vitesse, vitesse de coupe, avance, plongée, ap/ae, puissance et couple estimés selon l'outil et la matière (alu, laiton, bois, MDF, plexi, plastiques). Broche 2,2 kW 24 000 tr/min, variateur Vevor (6 000 tr/min minimum, la puissance baisse avec la vitesse), avance machine 3 000 mm/min max, copeau aminci en passe latérale. Outil de la bibliothèque ou saisie libre, vitesse imposée possible ; enregistrable dans l'outil |
| Armoire | État de ce que la PiBot voit de l'armoire (schéma rév. G) : liaison, puissance (AU + K1 sur IN8), sélecteur broche S3 (IN9), consigne broche, palpeur, fins de course, état et alarme FluidNC avec explication. Liste de ce qui n'est pas surveillé. Résumé dans la barre du bas (clic = ouvre le panneau) |
| Opérations rapides | Perçage (points, grille, cercle, débourrage), surfaçage, poche rectangulaire, poche ronde, filetage à la fraise intérieur/extérieur, **rainure** (droite ou en arc, descente en rampe), **contour** (rectangle à coins arrondis ou cercle, extérieur ou intérieur, rayon d’outil compté, passe de finition), **chanfrein** (fraise en V, rectangle / cercle / trou), **gravure de texte** (police à un trait `public/police.js`, en ligne ou en arc) : formulaire → G-code chargé et visible en 3D, ou téléchargé en .nc |
| Console | Toutes les lignes échangées, champ pour taper du G-code ou des commandes `$` |

### Simuler la machine en 3D

![Machine en 3D](apercu_simulation.png)

1. **Connecter** le simulateur, puis **Origine**. La machine va à droite, à l'arrière, en haut.
2. Charger le programme (panneau « Programme »), choisir l'outil monté (« Outils »).
3. Dans « Vue 3D », **+ Ajouter un bloc** : il se pose sur le martyr, aux cotes du programme. Changer les trois cotes si besoin, le glisser à la souris, puis **OK**. Le zéro pièce est mis tout seul au coin avant gauche, sur le dessus (simulateur seulement : sur la vraie machine, on palpe). Ajouter les brides dans « Simulation ».
4. La vérification se fait toute seule. Un clic sur une alerte montre la machine à cet endroit. Le curseur « Parcourir » fait défiler tout le programme sans rien lancer.
5. **Démarrer** : la machine bouge à l'écran et la fraise creuse le bloc. **Fraise seule** cache la machine. Relancer le même programme repart d'un bloc neuf. S'il reste une alerte rouge, une confirmation est demandée.

| Ce qui est contrôlé | Alerte |
|---|---|
| Courses | un déplacement sort de X 520 × Y 700 × Z 120 |
| Brides, bâti | l'outil, la pince, le nez, la broche, le chariot ou le portique les touche (orange : l'outil ou la broche passe à moins de 2 mm d'une bride) |
| Brut | la pince ou la broche le touche (outil trop court), G0 dans de la matière pas encore enlevée, usinage broche arrêtée, passe plus profonde que la longueur utile |
| Martyr | l'outil y entre (orange) ou le traverse (rouge) |

**Limites** : pas de vibrations, de fraise qui casse, ni de pièce mal serrée. Les pièces de la machine sont prises comme des boîtes droites, donc une alerte peut être un peu trop prudente. La broche et sa hauteur de montage sont celles du modèle (approchées), les câbles et chaînes ne sont pas contrôlés. Un seul outil est vérifié (celui qui est monté), et rien après un `G92`, `G10` ou `G38`. Sur la vraie machine, le bandeau rouge « CHOC » est seulement un affichage : **il n'arrête rien**.

**Modèle détaillé (PC)** : la version légère (2 Mo, sans visserie) est dans le dépôt. La version détaillée (toute la visserie, modèles JLCMC) n'y est pas, car ces modèles ne doivent pas être republiés : poser `machine_detaillee.glb` et `machine_detaillee.json` dans `public/modele/`, l'interface les prend toute seule. Quand le STEP change, relancer `modele3d/convertir_machine.py` (mode d'emploi en tête du script).

**À la mise en service** : mesurer les vraies courses et les reporter dans `COURSE` (`public/machine.js`). Ce fichier sert aussi au jog continu de la vraie machine.

## Panneau « Armoire »

Il n'affiche que ce que FluidNC peut vraiment voir (champ `Pn:` de l'état), d'après le schéma de l'armoire :

| Ligne | Entrée | Ce que ça veut dire |
|---|---|---|
| Puissance moteurs + broche | IN8 = `reset_pin` (S0 21-22 en série avec K1 23-24) | Ouvert = AU enfoncé **ou** K1 retombé (Arrêt S2, Marche pas appuyé). On ne peut pas savoir lequel des deux. |
| Sélecteur broche | IN9 = `safety_door_pin` (S3-2) | OUTIL = broche bloquée en dur, FluidNC en « Door ». Retour sur USINAGE puis « Reprendre ». |
| Broche | sortie relais FOR + 0-10 V | Consigne seulement : le variateur ne renvoie ni vitesse réelle ni défaut. |
| Drivers moteurs | IN10 = `fault_pin` (alarmes des 4 iCL57 en série) | Ouvert = 36 V coupé (normal avant Marche) ou driver en défaut. FluidNC refuse alors $X et $H : Marche, Reset, puis Origine. Après un vrai défaut : Arrêt, Marche, Reset, Origine. |
| Palpeur, fins de course | B7, B1…B6 | Contact actif. |

Pas surveillé (aucun fil vers la PiBot) : le thermostat B8 et le ventilateur E1, les défauts du variateur. ENA des moteurs n'est pas câblé : pas de bouton « relâcher les moteurs » ($MD), il faut couper le 36 V (Arrêt).
Au premier essai sur la vraie armoire, si un état est inversé, corriger la polarité dans la config FluidNC (`:low`), pas dans l'interface.

Avec le simulateur, trois cases permettent de simuler l'AU, le 36 V coupé / défaut driver et le sélecteur S3.

### Bouton « Pause / Reprise » du pupitre (S5)

Bouton physique branché sur le Raspberry Pi : contact NO entre **GPIO27 (broche 13)** et GND, tirage vers le haut interne, anti-rebond de 30 ms.

- Pendant l'usinage : **appui court = pause**.
- En pause (ou après « porte » refermée) : **tenir 1 s = reprise**. Un appui court ne relance rien, pour qu'un double appui par erreur ne redémarre pas la machine.
- Dans les autres états (Idle, Jog, Alarme…) : rien.

Sur le Pi, il faut l'outil `gpiomon` : `sudo apt install gpiod`. Autre GPIO : `BOUTON_GPIO=22 npm start` ; pour le couper : `BOUTON_GPIO=non`. Sur un PC Windows, il n'y a pas de GPIO : le bouton est marqué « Non branché » et tout le reste marche. Avec le simulateur, le panneau « Armoire » a un bouton « Bouton Pause / Reprise » qui se comporte pareil (appui court / maintien 1 s).
Si le Pi plante, ce bouton ne marche plus : l'arrêt d'urgence, lui, reste câblé en dur.

### Démarrer au milieu d'un programme

Clique une ligne dans le panneau « G-code », puis « Démarrer à la ligne N » (confirmation demandée). Le serveur relit les blocs d'avant pour retrouver unités, mode de mouvement, avance, broche et position, puis envoie : `G53 G0 Z-5` (Z en haut), `G0` en X/Y au-dessus du point de reprise, broche relancée avec 4 s d'attente si elle tournait, `G0` à 2 mm au-dessus du Z de reprise, descente en `G1` à 300 mm/min au plus, et continue.

C'est refusé (message dans la console) si le début du programme contient du `G91`, `G92`, `G10`, un palpage `G38` ou un changement d'outil `M6` : dans ces cas, on ne peut pas garantir la bonne position.

### Jog continu

Choisir « Continu » dans la liste « Pas », puis maintenir un bouton (souris ou doigt) ou une flèche du clavier. Le serveur envoie un seul jog jusqu'au bout de la course (`$J=G53 …`, 0,5 mm avant la butée logicielle) et l'annule (0x85) au relâchement.
Sécurité : la page envoie un signal toutes les 150 ms tant que le bouton est tenu ; sans signal pendant 0,5 s (onglet fermé, Wi-Fi coupé, page figée), le serveur arrête le jog tout seul. Échap ou ■ arrête aussi.
La course utilisée est celle du simulateur (X 520 × Y 700 × Z 120, `COURSE` dans `public/machine.js`) : à mettre à jour si la vraie course est différente.

### Palpage guidé

Chaque routine touche deux fois (approche rapide, recul, touche lente) et écrit le zéro pièce G54 avec `G10 L2 P1`.
Les déplacements à vide autour de la pièce sont faits en `G38.3` : si le palpeur touche quelque chose en chemin, la routine s'arrête.

| Routine | Position de départ | Résultat |
|---|---|---|
| Z (plaque) | Fraise 3 à 10 mm au-dessus de la plaque | Z0 = dessus de la pièce (épaisseur de plaque déduite) |
| Coin | Bille au-dessus de la pièce, ~10 mm à l'intérieur des deux bords | X0, Y0 sur les bords, Z0 sur le dessus |
| Centre de trou | Bille dans le trou, sous le bord | X0 Y0 au centre, diamètre mesuré |
| Centre de bossage | Bille au-dessus du centre | X0 Y0 au centre, diamètre mesuré |

Les réglages (Ø de bille, épaisseur de plaque, avances, distances) sont retenus par le navigateur.

### Pièce virtuelle du simulateur

En coordonnées **machine** (après « Origine », la machine est en 0, 0, 0 et la course va vers les négatifs : X −700, Y −520, Z −100) :

- bloc 200 × 150 × 30 mm : X −450 à −250, Y −350 à −200, dessus à Z −70 ;
- trou débouchant Ø 30 au centre du bloc : X −350, Y −275 ;
- bossage Ø 40 : X −150, Y −100, dessus à Z −80 ;
- capteur d'outil Ø 20 : X −650, Y −480, dessus à Z −60 ; l'outil « monté » a la longueur « sortie de pince » de la bibliothèque (30 mm = référence), donc un outil plus long touche plus haut ;
- bille simulée Ø 2 mm, **pas de plaque** : pour tester le zéro Z, mettre l'épaisseur à 0.

Pour essayer le centre de trou, par exemple, taper dans la console `G53 G0 X-347 Y-272` puis `G53 G0 Z-80`, et lancer la routine.

## Test automatique

```bat
npm test
```

Il lance le serveur avec le simulateur (10 fois plus vite) et une bibliothèque d'outils en mémoire, puis vérifie : overrides, jog, zéro, les 4 palpages, un palpage dans le vide (alarme attendue), la mesure de longueur avec changement d'outil, le calculateur, les 5 opérations rapides et un petit programme (≈ 2 min).

## Plus tard, sur le Raspberry Pi de l'armoire

Même code. Lancer avec `HOST=0.0.0.0 npm start` pour que la page soit accessible depuis le réseau (par défaut elle n'est visible que sur le PC qui la lance), puis ouvrir `http://<adresse-du-pi>:8000` depuis le PC ou une tablette.

## Limites connues

- Les arcs G2/G3 sont dessinés correctement dans la vue 3D, mais le simulateur les parcourt en ligne droite (la vraie machine les fait bien, c'est FluidNC qui les calcule).
- Envoi du G-code ligne par ligne (on attend le « ok ») : simple et sûr, un peu moins fluide que le remplissage du tampon pour les programmes à très petits segments.
- Pas encore testé sur la vraie PiBot : à valider au premier branchement, broche débranchée.
- L'arrêt d'urgence reste le bouton câblé dans l'armoire : cette interface ne le remplace pas.

## Idées pour la suite

- Panneau d'état de l'armoire (entrées, fins de course, VFD, alarmes FluidNC expliquées en français).
- Jog continu au maintien du bouton.
- Estimation du temps d'usinage, enlèvement de matière simulé dans la vue 3D.
