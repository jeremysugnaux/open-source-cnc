# Capot des fiches moteur (iCL57-23)

30 déc. 2026. Petit capot imprimé qui cache la fiche à 10 contacts, les fils et la tresse, et qui bloque les deux câbles. Il en faut **4**, un par moteur.
**Pas encore imprimé ni essayé : en imprimer un seul d'abord.**

| Monté | Sans couvercle |
|---|---|
| ![](images/capot_monte.png) | ![](images/capot_ouvert.png) |

## Fichiers

| Fichier | Contenu |
|---|---|
| `fusion_capot.py` | **modèle à modifier** : script qui construit le capot dans un nouveau document Fusion (paramètres, esquisses, historique) |
| `capot_coque.stl`, `capot_couvercle.stl` | à imprimer, déjà posés dans le bon sens |
| `capot_coque.step`, `capot_couvercle.step` | les deux pièces dans le repère du STEP du moteur |
| `coude_90/` | la variante coudée : script Fusion, STL, STEP |
| `sources/controle_cadquery.py`, `controle_coude.py` | contrôle des collisions avec le STEP iCL57-23 |

Pour changer une cote : Fusion → **Solide > Modifier > Modifier les paramètres**. Essayé avec un capot de 62 mm et des câbles de 7,6 mm : tout suit sans erreur.

## Impression (Prusa MK3S)

Couche 0,2 mm, 3 périmètres, 20 %, supports **sur le plateau seulement** (sous les 2 petites oreilles de la coque).

Temps calculés par PrusaSlicer 2.7.2, profils MK3S, PLA générique (en PETG, les temps sont presque les mêmes) :

| | QUALITY | SPEED | Filament |
|---|---|---|---|
| 1 capot droit | 2 h 04 | 1 h 48 | 22 g |
| 4 capots droits | 8 h 13 | 7 h 09 | 88 g |
| 1 capot coudé | 3 h 03 | 2 h 36 | 31 g |
| 4 capots coudés | 12 h 11 | 10 h 26 | 123 g |

**PLA ou PETG :** le PLA ramollit vers 55-60 °C et se tasse sous une vis serrée, même plus froid. En PLA, serrer les 2 vis du moteur sans forcer, puis contrôler leur serrage et la température du moteur après 30 min de marche. Au-dessus d'environ 45 °C aux oreilles, passer au PETG.

![](images/impression.png)

## Visserie, par capot

- 2 vis arrière du moteur : on **réutilise celles du moteur**.
- 4 vis M3 × 10 ou M3 × 12, vissées directement dans le plastique.
- 2 colliers de serrage de 3,6 mm de large au maximum.

## Montage (moteur hors tension)

1. Débrancher la fiche du moteur. Les fils restent dedans.
2. Enlever les 2 vis arrière du moteur, côté fiche. Poser la coque et remettre les mêmes vis par-dessus les oreilles, sans forcer.
3. Rebrancher la fiche à travers la coque.
4. Coucher les câbles dans les berceaux et serrer un collier sur chacun, **sur la gaine grise**. Laisser un peu de mou aux fils.
5. Fermer le couvercle avec les 4 vis M3.

La gaine grise doit commencer à moins de 34 mm du flanc du moteur. Si elle est plus loin, pousser le câble vers la fiche : les fils se plient dans le capot.

## Contrôles

- Contrôle d'interférence dans Fusion avec le STEP du moteur : aucune collision, sauf les 2 vis réutilisées, qui remontent de 2,4 mm (l'épaisseur des oreilles). D'après le STEP, leur tige traverse encore les 11 mm de filetage.
- Le capot dépasse de 50 mm du flanc du moteur et arrive au ras de l'arrière. Le dos et les trois autres flancs restent à l'air ; le voyant reste visible.
- Place autour, avec les boîtes englobantes du modèle `bati_3d` : rien ne gêne sur les 4 moteurs, quel que soit le côté de la fiche. Le modèle ne contient ni la table, ni le capot de la machine, ni les câbles.
- Moteurs Y, fiche vers le bas : il reste ≈ 31 mm entre le capot et le dessous du bâti. Si la table passe dessous, tourner la fiche sur le côté ou vers le haut.

## Variante coudée à 90° (`coude_90/`)

Les câbles sortent **le long du moteur, vers l'accouplement**. Ce sont les petits fils qui se plient dans le capot ; les gros câbles sont déjà droits dans leurs berceaux.

| Monté | Sans couvercle |
|---|---|
| ![](images/coude_monte.png) | ![](images/coude_ouvert.png) |

- Dépasse de 30 mm au lieu de 50, et descend de 41 mm le long du moteur. Couvercle en L : en l'enlevant, on voit tout.
- Même fixation, même visserie, même montage. Les 2 vis de face du couvercle se vissent dans les plots.
- La gaine grise doit arriver au moins jusqu'au collier. Sur le câble de signaux du moteur 1, pousser la gaine d'environ 1 cm vers la fiche.
- Interférences dans Fusion : les 2 vis réutilisées seulement.

Place pour les câbles, d'après `bati_3d` (boîtes englobantes, sans chaînes ni table) :

| Moteur | Câbles vers l'accouplement |
|---|---|
| Y gauche et Y droit | **passage libre si la fiche est tournée vers l'extérieur** de la machine ; fiche vers le bas ou le haut, MP-001 / MP-002 est à 55 mm |
| X | la flasque MP-006 est à 47-55 mm : les câbles doivent tourner avant |
| Z | la plaque MP-017 est à 55 mm, sauf fiche vers l'avant (le ventilateur de la broche est alors à 69 mm) |

## Cote supposée

Le STEP contient l'embase, pas la partie qui se débranche. Sa hauteur est supposée à 11,1 mm (type courant au pas de 3,5 mm). Le capot laisse 14,5 mm à l'intérieur.
