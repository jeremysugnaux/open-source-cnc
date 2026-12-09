# Option : pendant sans écran — volant 60 mm + 2 sélecteurs rotatifs + ESP32 (rév. B, 9 déc. 2026, idée de jéjé)

Le plus simple : un **volant MPG 60 mm** (« MPG handwheel ») sur la face, un **sélecteur rotatif d'axe**
(ARRÊT, X, Y, Z, A), un **sélecteur rotatif de pas** (0,01 / 0,1 / 1 mm), un bouton **ZÉRO**, un bouton **PAUSE**
(facultatif), une **LED d'état**, et un **ESP32 DevKit** sur un **PCB sur mesure** (`pcb/`) qui envoie les ordres de
jog à la PiBot par son port RJ12. Positions, zéros fins, fichiers : interface web FluidNC (téléphone / PC).
La rév. A (2 poussoirs AXE / PAS + 6 LED, plaque à pastilles) est dans l'historique git.

![boîtier](assemblage/vue_imprime.png)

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

## Boîtier : impression 3D d'abord, puis usiné en alu ou en bois

| Imprimé (assemblé) | Imprimé, intérieur | Usiné bois | Usiné alu, éclaté |
|---|---|---|---|
| ![](assemblage/vue_imprime.png) | ![](assemblage/vue_interieur_imprime.png) | ![](assemblage/vue_bois.png) | ![](assemblage/vue_eclatee_alu.png) |

Toutes les versions ont la même face (95 × 180, coins R8) et les mêmes perçages : volant 60 mm en haut,
sélecteur d'AXE à gauche (repères gravés 0 X Y Z A), sélecteur de PAS à droite (.01 .1 1), boutons ZERO et PAUSE
en bas avec la LED d'état entre eux. Le PCB 70 × 50 est au fond, câble J1 côté bas.
`assemblage_sans_ecran.py` monte tout (PCB, ESP32, borniers, régulateur, volant, sélecteurs, boutons à index,
poussoirs, LED, presse-étoupe) et **contrôle les collisions : aucune dans les 4 versions**
(`assemblage/collisions.txt`, composants achetés simplifiés à des cotes typiques).
STEP d'assemblage en couleurs dans `assemblage/` (s'ouvrent dans Fusion, FreeCAD, EasyEDA 3D…).

### 1. Impression 3D (`boitier/`, `boitier_sans_ecran.py`)

**95 × 180 × 55 mm**, 2 pièces PETG (face ≈ 66 cm³, coque ≈ 115 cm³). Face : découpe Ø 62 + 3 trous M4 pour le
volant (?), 2 sélecteurs (Ø 9,6 + trou borgne d'ergot à 7 mm (?) côté intérieur), 2 boutons Ø 12,2, LED Ø 5,1,
gravures 0,6 mm. Coque : 4 plots pour le PCB, 4 aimants Ø 10 × 3 facultatifs, trou de suspension, presse-étoupe
M16 en bas. Assemblage : 4 vis M3 × 40 dans des inserts à chaud. Imprimer la face à plat, côté gravures sur le
plateau (lisse) ; la coque fond sur le plateau ; 4 périmètres, 25 % de remplissage.
Variante : **face alu 4 mm plate** sur la coque imprimée (`boitier/face_alu_sur_coque_imprimee/`, une seule
plaque à usiner, coque pleine hauteur).

### 2. Usiné sur la CNC (`usine/`, `usinable_sans_ecran.py`) : alu ou bois massif huilé

Empilage de plaques **usinées à plat, en 3 axes, sans aucun perçage sur les côtés** (le presse-étoupe passe par le
dos, entre le PCB et le volant) : **face + 2 cadres identiques + dos**, serrés par 4 vis M3 tête fraisée depuis le dos.

| | Alu (6061 / 5083) | Bois (chêne, noyer, frêne…) |
|---|---|---|
| Face | 5 mm, lamée à 3 mm au dos autour des sélecteurs et boutons, 4 taraudages M3 | 8 mm, lamée à 3,5 mm, 4 inserts à visser M3 |
| Cadres (×2) | 20 mm, paroi 5 mm | 22 mm, paroi 7 mm (fil du bois dans la longueur) |
| Dos | 4 mm (ou polycarbonate / bois si on veut le Wi-Fi) | 6 mm |
| Épaisseur totale | 49 mm | 58 mm |
| Fichiers | `usine_alu_face`, `usine_alu_cadre_x2`, `usine_alu_dos` (.step/.stl) | `usine_bois_face`, `usine_bois_cadre_x2`, `usine_bois_dos` |

Contraintes de la machine respectées : pièces de 95 × 180 mm et 22 mm d'épaisseur au plus (course 700 × 520 × 100) ;
**tous les angles intérieurs R ≥ 4 mm** (fraise Ø 6, ou Ø 4 pour la poche d'ergot Ø 3,2 au foret) ; profondeur
d'un cadre traversée par une fraise Ø 6 à 25 mm de coupe utile.

Gamme conseillée :
1. **Cadres** : brut 100 × 185 × 20/22 vissé sur martyr ; poche intérieure traversante, contour extérieur avec
   attaches, 4 trous Ø 3,4. Bois : coller les 2 cadres entre eux si on veut (colle à bois), ou les laisser vissés.
2. **Face, côté dos** (1er serrage) : lamages, poches d'ergot, avant-trous M3 (2,5 alu / 4,0 bois), et 2 trous de
   pions dans les chutes pour retourner la pièce juste.
3. **Face, côté avant** (retournée sur les pions) : découpe Ø 62, trous M4, Ø 9,6, Ø 12,2, Ø 5,1, gravures à la
   fraise à graver 60 ou 90° (0,3 mm alu, 0,8 mm bois), contour.
4. **Dos** : trous de vis + fraisures, presse-étoupe Ø 16,3, 4 trous M2,5 pour les entretoises du PCB (6 mm),
   4 logements d'aimants, boutonnière de suspension, contour.
5. Finition : alu brossé ou microbillé (anodisation possible) ; bois poncé 240, **huile dure** (type Osmo ou huile
   danoise) 2–3 couches, à faire avant de monter les composants.

**Wi-Fi / antenne** : le pendant parle à la PiBot **par le câble (UART)**, le Wi-Fi n'est pas nécessaire. Dans le
boîtier alu, l'antenne de l'ESP32 est enfermée : si on veut le Wi-Fi (mise à jour sans câble), prendre le dos en
polycarbonate ou en bois, ou l'ESP32 **32U** avec une antenne externe. Le bois laisse passer le Wi-Fi.

### 3. Alu en 2 pièces, plus fin (`usine_alu_2pieces/`, `alu_2pieces_sans_ecran.py`) : la plus belle

| Vue | Poche vue de l'arrière | Dessous (couvercle transparent) |
|---|---|---|
| ![](assemblage/vue_alu_2pieces.png) | ![](assemblage/vue_poche_alu_2pieces.png) | ![](assemblage/vue_dessous_alu_2pieces.png) |

**95 × 180 × 43 mm** (contre 49 en empilage et 55 imprimé). **Coque** creusée dans un bloc : face + parois d'un seul
tenant, aucun joint visible sur le dessus (≈ 470 g). **Couvercle** plat de 3 mm encastré à fleur dans une feuillure
de 2,5 mm, 4 vis M3 tête fraisée dans des bossages taraudés (≈ 120 g). Face 5 mm, lamée à 3 mm au dos autour des
sélecteurs et boutons ; parois 5 mm ; chanfrein 1 mm sur l'arête du dessus.

Pour descendre à 43 mm (contrôlé par `assemblage_sans_ecran.py` : aucune collision avec 1 mm de marge ; 42 touche) :
- **ESP32 soudé directement** sur le PCB par ses broches (sans barrettes femelles, −6 mm). Couper les broches à ras
  sous le PCB. On ne peut plus l'enlever sans dessouder.
- **PCB monté tourné de 180°** : régulateur et borniers du bas passent sous ZÉRO/PAUSE (moins profonds que les
  sélecteurs), et le bornier du câble se retrouve à côté du presse-étoupe. Aucune modification du PCB.
- Entretoises M2,5 × 5, presse-étoupe M16 dans le couvercle.
Avec les vraies cotes des sélecteurs (?) on gagnera peut-être encore 1 à 3 mm : relancer les scripts.

Compromis : poche de **36 à 38 mm** de profondeur, angles intérieurs **R 6** → fraise Ø 10 carbure alu 3 dents à
coupe longue (≥ 40 mm utiles, ≈ 25–40 CHF), ≈ 520 cm³ de copeaux (compter 3 à 5 h d'ébauche en adaptatif sur une
machine de ce type, passes de 8–12 mm, engagement 0,5–1 mm). L'empilage enlève la même matière mais en contour
traversant (le centre tombe d'un bloc) : plus rapide, mais joints visibles et plus épais. **Vérifier la hauteur
libre sous la broche** : bloc 45 mm dans l'étau + fraise sortie de 45 mm.

Gamme :
1. **Brut** : bloc 6082 (ou 5083) 100 × 190 × 45 mm (ou plat 100 × 50 resurfacé).
2. **1er serrage, dos vers le haut**, pris sur 6 mm dans l'étau : surfaçage, feuillure (3 mm), ébauche puis finition
   de la poche (Ø 10, R 6), lamages sous la face, trous d'ergot Ø 3,2 au foret long, avant-trous M3 Ø 2,5 × 10 et
   taraudage, contour extérieur jusqu'à ~ 37 mm de profondeur.
3. **2e serrage, face vers le haut** : la coque posée sur un tasseau martyr qui remplit la feuillure, tenue par
   4 vis M3 dans les bossages (par-dessous). Surfaçage à 43, perçages traversants (Ø 62, M4, Ø 9,6, Ø 12,2, Ø 5,1),
   gravures (fraise à graver 60–90°, 0,3 mm), fin du contour, chanfrein 1 mm.
4. **Couvercle** : tôle 3 mm sur martyr (vis ou scotch double face) : trous fraisés M3 et M2,5, presse-étoupe Ø 16,3,
   4 logements d'aimants Ø 10,2 × 2,2 (aimants Ø 10 × 2), boutonnière de suspension, contour (jeu 0,1 mm).
5. **Finition** : microbillage ou brossage, puis anodisation (naturelle ou noire, ≈ 30–60 CHF la pièce chez un
   anodiseur, prix non vérifié) ; ou simple vernis/cire.

Cotes marquées (?) à mesurer sur les pièces reçues (volant, sélecteurs, boutons), puis relancer les scripts :
`python3 boitier_sans_ecran.py boitier/`, `python3 usinable_sans_ecran.py usine/`,
`python3 alu_2pieces_sans_ecran.py usine_alu_2pieces/`, `xvfb-run -a python3 assemblage_sans_ecran.py assemblage/` (pip install cadquery pyvista).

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
