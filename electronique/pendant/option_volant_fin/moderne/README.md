# Pendant « volant fin » – version moderne (rév. B) avec les vrais composants

> **Dépassé (26 déc. soir) :** la carte est passée en rév. C (sélecteur d'axe soudé, ESP32-S3-Zero enfichée, ≈ 42 mm).
> L'assemblage 37 mm ci-dessous montre encore l'ancienne carte. Pour la rév. C : `sortie/carte_pendant_revC.step`
> (carte complète, faite par `carte_complete.py` après `export_pcb_step.sh`) et `cotes_boitier_revC.md`.
> Les modèles de `pieces_reelles.py` (volant, poussoirs, capuchons, sélecteur, ESP32-S3-Zero) restent valables.

26 déc. 2026. Même carte (`../pcb/`), mêmes perçages et même épaisseur (95 × 180 × 37 mm) que la rév. A
(`../boitier_volant_fin.py`). Seul le **style** change, et la maquette 3D utilise les **vrais modèles** des composants.

![Vue face](sortie/vue_moderne_face.png)

| Vue 3/4 | Éclatée (bois transparent) | Dessous, couvercle transparent |
|---|---|---|
| ![](sortie/vue_moderne.png) | ![](sortie/vue_moderne_eclatee.png) | ![](sortie/vue_moderne_dessous.png) |

## Ouvrir dans Fusion 360

1. Fusion 360 → **Fichier > Ouvrir > Ouvrir depuis mon ordinateur** → `sortie/assemblage_pendant_moderne.step`
   (18 Mo, l'import dans le cloud prend 1–2 min). Chaque pièce arrive comme un composant, avec ses couleurs.
2. Pour modifier le bois : clic droit sur le composant `coque` → **Ouvrir** ou travailler en direct avec
   **Appuyer/Tirer**, **Déplacer une face**, **Congé** (Fusion n'a pas d'historique sur un STEP, mais ces outils suffisent).
3. Pour usiner : onglet **Fabrication** sur `coque` (2 faces : poche par l'arrière, puis face avant) et `couvercle`.

## Ce qui change par rapport à la rév. A

| | rév. A | rév. B moderne |
|---|---|---|
| Arête du dessus | chanfrein 1 mm | **quart-de-rond R 5** (fraise quart-de-rond Ø 10 ou fraise boule) |
| Angles verticaux | R 8 | **R 12** |
| Volant | posé sur la face | posé dans un **lamage Ø 82 × 1 mm** : la collerette noire paraît encastrée |
| Boutons et voyants | sur la face | groupés dans un **panneau creusé de 1 mm** (rectangle arrondi R 7) |
| Textes | gravés 0,4 mm | gravés **0,6 mm**, remplis de **cire ou peinture noire** puis poncés |
| Capuchons | Ø 12 gris | Ø 12 plats qui dépassent de **1,5 mm** : AXE/PAS noirs, **ZÉRO orange**, **PAUSE rouge** |
| Bois conseillé | chêne | **noyer** huilé (rendu), chêne ou frêne foncé aussi |

## Les « vrais » composants

| Pièce | Modèle 3D |
|---|---|
| Module ESP32-S3-WROOM-1, prises JST XH S4B-XH-A, LED 0805, résistances/condensateurs, SOT-23-6, SOT-223, SOD-123, poussoirs BOOT/RESET TL3342 | **officiels** (bibliothèque 3D KiCad 7), placés par KiCad exactement comme sur la carte |
| Prise USB-C HRO TYPE-C-31-M-12 | pas de STEP dans KiCad 7 → USB-C GCT USB4105 (même taille) |
| Self 22 µH NR-30xx | pas de STEP dans KiCad 7 → self 3 × 3 Cenker CKCS3012 (même taille) |
| Poussoirs 12 × 12 × 12 KH-12X12X12H-TJ (LCSC C18186459) | `pieces_reelles.py`, d'après les cotes du vendeur (tige carrée 3,8 (?)) |
| Capuchons ronds Ø 12 | `pieces_reelles.py` (type A24, trou carré 3,9) |
| Volant MPG 60 mm 100 crans | `pieces_reelles.py` : collerette Ø 80 graduée 0–100, bouton moleté Ø 60 avec manivelle, 3 vis M4 sur Ø 72, corps Ø 58 × 21 + bornier 6 vis (profondeur ≈ 30 (?)) |
| Presse-étoupe M12 × 1,5 | `pieces_reelles.py` |

Les cotes marquées (?) sont celles des annonces : **mesurer à réception** (surtout la profondeur du volant), changer
les valeurs en tête de `pieces_reelles.py` et relancer. Contrôle actuel : `sortie/collisions.txt` = **aucune collision**
(volant à 2 mm du couvercle, capuchons sur les tiges, guides de lumière à 0,3 mm des LED).

## Fichiers

| Fichier | Contenu |
|---|---|
| `sortie/assemblage_pendant_moderne.step` | **tout le pendant** (bois + carte complète + volant + capuchons + presse-étoupe), en couleurs |
| `sortie/moderne_coque.step` / `.stl` | coque bois seule (pour la FAO) |
| `sortie/moderne_couvercle.step` / `.stl` | couvercle 4 mm |
| `sortie/pcb_complet_3d.step` | la carte seule avec tous ses composants |
| `sortie/pieces/*.step` | volant, poussoir, capuchon, presse-étoupe seuls |
| `boitier_moderne.py` | génère le boîtier, l'assemblage, le contrôle de collisions et les vues |
| `pieces_reelles.py` | modèles du volant, des poussoirs, des capuchons et du presse-étoupe |
| `export_pcb_step.sh` | exporte la carte KiCad en STEP avec les modèles 3D réels |
| `step_xcaf.py` | outils : assemblage STEP qui garde les couleurs, rendus |

Régénérer (Linux, KiCad 7, `pip install cadquery pyvista`) :

```sh
sh export_pcb_step.sh sortie/pcb_complet_3d.step
xvfb-run -a python3 boitier_moderne.py sortie/pcb_complet_3d.step sortie
```

## Usinage (3 axes)

Comme la rév. A (`../README.md` § bois), avec en plus :
- **arrondi du dessus R 5** : fraise quart-de-rond R 5 à la défonceuse, ou fraise boule Ø 6 en parallèle (pas 0,3) sur la CNC ;
- **lamage du volant et panneau** : fraise droite Ø 6, 1 mm de profondeur, avant les perçages ;
- **gravures** : fraise à graver 30° ou 60°, 0,6 mm ; remplir de cire noire (ou peinture acrylique), laisser sécher,
  poncer au grain 240, puis huiler.
