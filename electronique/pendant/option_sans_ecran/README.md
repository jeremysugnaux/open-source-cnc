# Option : pendant sans écran — volant 60 mm + 2 sélecteurs rotatifs + ESP32 (rév. B, 9 déc. 2026, idée de jéjé)

Le plus simple : un **volant MPG 60 mm** (« MPG handwheel ») sur la face, un **sélecteur rotatif d'axe**
(ARRÊT, X, Y, Z, A), un **sélecteur rotatif de pas** (0,01 / 0,1 / 1 mm), un bouton **ZÉRO**, un bouton **PAUSE**
(facultatif), une **LED d'état**, et un **ESP32 DevKit** sur un **PCB sur mesure** (`pcb/`) qui envoie les ordres de
jog à la PiBot par son port RJ12. Positions, zéros fins, fichiers : interface web FluidNC (téléphone / PC).
La rév. A (2 poussoirs AXE / PAS + 6 LED, plaque à pastilles) est dans l'historique git.

![boîtier](boitier/vue_iso.png)

## Article proposé

[AliExpress 1005006353440150](https://de.aliexpress.com/item/1005006353440150.html) : volant **GTRIC 60 mm**
à encastrer (photo de la fiche), ≈ **10.29 CHF** (prix affiché le 9 déc.). La page a demandé une vérification
anti-robot : variantes, port et nombre d'impulsions non lus. **À choisir : 5 V, 100 PPR, 4 bornes
(+5V, 0V, A, B)** ; une version 6 bornes (A, B, /A, /B) marche aussi en ignorant /A et /B.
Sélecteurs, boutons et liens : `pcb/README.md`.

## Fonctionnement (programme `pendant_sans_ecran.ino`, compile pour ESP32, pas testé sur la machine)

| Commande | Effet |
|---|---|
| sélecteur AXE | ARRÊT (volant inactif, sécurité quand on pose le pendant) / X / Y / Z / A |
| sélecteur PAS | 0,01 / 0,1 / 1 mm par cran |
| ZÉRO maintenu 1 s | zéro de travail de l'axe choisi (`G10 L20 P0 X0`) ; appui long pour éviter les erreurs |
| PAUSE (court) | pause / reprise (`!` / `~`) |
| volant | jog `$J=G91 …` ; arrêt net quand on le lâche (Jog Cancel) ou qu'on change d'axe |
| LED | fixe = FluidNC répond ; clignote lent = pause ; clignote vite = alarme ; éteinte = pas de liaison |

## Câblage (bornes du PCB)

```
J1 câble 4 fils (reste du LiYCY 4×0,25 ou câble spiralé) : +24 V · 0 V · TX · RX
J2 volant : +5V · 0V · A · B
J3 sélecteur AXE : X · Y · Z · A · commun      (1re position du sélecteur non câblée = ARRÊT)
J4 sélecteur PAS : 0,01 · 0,1 · 1 · commun
J6 : ZÉRO · PAUSE · LED+ · 0V                   (autres pattes des boutons et cathode LED -> 0V)
```

Dans l'armoire : TX/RX/0V vers le RJ12 de la PiBot (fiche RJ12 à bornes à vis, voir `pcb/README.md`),
+24 V / 0 V sur X3. FluidNC : `../firmware/config_fluidnc_pendant.yaml` (broches du RJ12 à reprendre de la doc PiBot).

**PCB sur mesure : `pcb/`.** Carte 70 × 50 aux trous des plots du boîtier :
borniers à vis pour le câble, le volant, les 2 sélecteurs et les boutons, ESP32 sur barrettes, régulateur 24→5 V, entrées
du volant protégées, barrette de réserve. Gerber prêts pour JLCPCB (≈ 11 CHF les 5, port compris) et projet KiCad
à importer dans EasyEDA Pro. Liste d'achat détaillée avec liens dans `pcb/README.md`.

## Boîtier imprimé (`boitier/`, généré par `boitier_sans_ecran.py`)

**95 × 180 × 55 mm** (rév. B : +15 mm de long, +5 mm d'épaisseur pour les sélecteurs), PETG ≈ 180 cm³.
Face avant : découpe Ø 62 + 3 trous M4 pour le volant (?), 2 sélecteurs (trou Ø 9,6 + trou borgne d'ergot à 7 mm,
repères gravés 0 X Y Z A et .01 .1 1), 2 boutons Ø 12 (ZERO, PAUSE gravés), 1 LED Ø 5. Coque arrière : 4 plots
pour le PCB 70 × 50, 4 aimants Ø 10 facultatifs, trou de suspension, presse-étoupe M16 en bas. 4 vis M3 × 40 dans
inserts à chaud. Vue de la face : `boitier/face_avant_dessus.png`. Cotes (?) à mesurer sur les pièces reçues
(en tête de `boitier_sans_ecran.py`).

## Prix

Liste détaillée avec liens dans `pcb/README.md` : **≈ 50–60 CHF livré** avec le PCB et les sélecteurs.

## Comparaison des options

| Option | Prix livré | Volant | Écran |
|---|---|---|---|
| **Sans écran, volant 60 mm + 2 sélecteurs + PCB (ici)** | **≈ 50–60** | 100 crans, axe/pas par sélecteurs rotatifs | non (web FluidNC) |
| Volant à main AliExpress + ESP32 (`../option_mpg_aliexpress/`) | ≈ 45–50 | 100 crans, sélecteurs rotatifs, câble spiralé | non |
| Écran 4,3" version éco (rév. B) | ≈ 50–65 | encodeur EC11 20 crans | oui, 4,3" tactile |
| Écran 4,3" rév. B complète | ≈ 115–160 | 100 crans | oui |

On peut ajouter l'écran plus tard : le même volant et la même liaison servent.
