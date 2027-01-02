# Plateau martyr, rév. C (2 janvier 2027)

![Dans Fusion](images/dans_fusion.jpg)

*Vue de la rév. B : les trous de pions n'y sont pas encore.*

Base MDF 18 mm vissée sur le bâti + martyr MDF 12 mm remplaçable. Remplace le plan du 5 décembre.

![Plan](plan_martyr.png)

## Panneaux à faire découper

Les 20 trous de pions ne se percent **pas** à l'avance : c'est la CNC qui les fait, plateau posé.

| Pièce | Cotes | Trous |
|---|---|---|
| Base, MDF brut 18 mm | **615 × 895** | 42 × Ø8, 18 × Ø5,5 avec lamage Ø11 prof. 10 (dessus) |
| Martyr, MDF brut 12 mm | **550 × 650** | 42 × Ø7, dont 8 avec fraisure Ø18 à 90° |

## Visserie

| Pièce | Qté | Commande AliExpress (PR #78) |
|---|---|---|
| Écrou à griffes M6, fût 9 mm | 42 | lot de 100 |
| Vis nylon fraisée M6 × 30 | 8 | lot de 10 |
| Vis CHC M5 × 14 | 18 | 2 lots de 10 |
| Rondelle M5 | 18 | **pas dans la commande** : compter le surplus JLCMC |
| Écrou en T M5 série 20 | 18 (12 traverses + 6 rebords) | lot de 50 |

## Ce qui change par rapport au 5 décembre

- **Courses** : l'ancien plan comptait 520 en Y. C'est X 520 et Y 700 (valeurs prévues, à mesurer à la mise en service).
- **Martyr 550 × 650**, décalé vers l'avant (Y de -420 à +230), au lieu de 600 × 545 centré. La fraise travaille ≈ 156 mm devant le milieu du portique : elle n'atteint pas l'arrière au-delà de Y ≈ +220.
- **Largeur 550** : une fraise à surfacer Ø32 doit couvrir X ± 259. C'est 4 mm de plus à gauche que la course prévue de 520 ; le modèle laisse 30 mm de marge de ce côté.
- **Vis des traverses de bout** : à Y ± 420 et non ± 430. À 430, la vis tombe entre les deux rainures.
- **Traverses centrales** : axes à Y ± 140, rainures à ± 130 et ± 150. Les vis restent à ± 150.
- **Inserts** : 6 × 7 au pas de **90 (X) × 100 (Y)**, 1re rangée à Y = -395. Aucun ne tombe sur une traverse ni au-dessus d'une équerre, donc une vis qui dépasse dessous ne bute nulle part.
- **Écrou à griffes de 9 mm** (et non 15) : vis nylon M6 × 30.

## Pions de référence

20 trous **Ø8, profondeur 20** (12 dans le martyr, 8 dans la base), en X à -180, -90, 0, 90, 180 et en Y à -345, -245, -45, 55. Un pion de **8 × 30** dépasse de 10 mm. Au moins 53 mm entre le bord d'un trou et la collerette d'un insert, et aucun trou sur une traverse, une vis M5 ou une équerre.

**Caler une pièce** : 2 pions devant + 1 à gauche, la pièce poussée contre les trois. Son coin est alors toujours au même endroit, sur les axes de la machine. Il y a 4 stations ; leur propre trou reste vide, pour dégager le coin.

| Station | Pions devant (X ; Y) | Pion à gauche | Coin enregistré |
|---|---|---|---|
| A, avant gauche | -90 et 90 (ou 0) ; -345 | -180 ; -245 | G55 |
| B, avant milieu | 90 et 180 ; -345 | 0 ; -245 | G56 |
| C, arrière gauche | -90 et 90 (ou 0) ; -45 | -180 ; 55 | G57 |
| D, arrière milieu | 90 et 180 ; -45 | 0 ; 55 | G58 |

Cotes depuis le milieu du bâti, comme dans Fusion. Deux pièces côte à côte (A et B) : 172 mm de large au plus pour celle de gauche.

### G-code : **non essayé sur la machine**

À faire quand les fins de course et l'origine machine marchent, et le premier passage à vide (broche coupée, Z0 réglé 20 mm trop haut). Fraise plate Ø6, 2 dents, 20 mm de longueur utile, sortie de 32 mm.

1. Poser et surfacer le martyr.
2. `gcode/1_essai_diametre.nc` dans une chute : 4 trous de 7,9 à 8,2. Garder le diamètre où le pion entre à la main sans jeu.
3. Origine machine. Amener la fraise au centre du trou M6 **avant gauche** du martyr : `G10 L20 P6 X0 Y0`. Toucher le dessus du martyr : `G10 L20 P6 Z0`. C'est G59, l'origine du plateau.
4. Enlever tout ce qui dépasse, puis lancer `gcode/2_trous_pions_D….nc` du diamètre choisi (≈ 10 min). Il perce les 20 trous et enregistre les stations.
5. Ensuite, pour chaque pièce : origine machine, puis `gcode/3_origine_A.nc` (ou B, C, D). Il place la fraise au-dessus du coin et y met X0 Y0 de G54. Régler Z comme d'habitude.

- Ne pas lancer un programme directement en G55 à G58 : leur Z n'est pas réglé.
- La répétition dépend des fins de course. À mesurer : refaire 5 fois l'origine machine et pointer le même trou.
- Nouveau martyr : refaire seulement Z de G59, puis relancer l'étape 4. Les trous retombent au même endroit, à la précision de l'origine machine près.
- Un pion en acier casse la fraise : programmer les contours au-dessus des pions, ou les enlever une fois la pièce bridée.

Contrôlé par calcul : 20 trous, position, diamètre, profondeur, déplacements rapides à Z15, coins enregistrés. Régénérer : `python3 sources/trous_pions.py gcode`.

## Montage

1. Vérifier que les écrous en T sont dans les rainures : 3 par traverse (rainure avant de la traverse de bout arrière et de la centrale avant, rainure arrière des deux autres) et 3 dans chaque rebord. Ils n'entrent plus par le bout une fois le bâti fermé.
2. Percer la base, frapper les 42 écrous à griffes par dessous.
3. Poser la base **avant les clips LED** : ils laissent ≈ 606 mm entre eux, la base fait 615.
4. Visser la base (18 × M5 × 14), sans écraser le MDF.
5. Poser le martyr, 8 vis nylon. Surfacer seulement ensuite : 3 mm de matière au-dessus des têtes.

Brides : vis M6 × 50, par le dessus. L'outil ne doit jamais descendre de plus de 3 mm au droit d'une vis nylon, et jamais jusqu'aux vis M5 de la base.

## Contrôles

- Fusion : 0 collision entre le plateau et le bâti (profilés, équerres, plaques, écrous).
- Modèle 3D (PR #47), fraise Ø32 sortie de 30 mm posée sur le martyr, 4 coins : aucun contact de la broche, du portique ou du chariot. Broche aux cotes de l'annonce.
- Le **sabot d'aspiration provisoire** (PR #81) touche la bande LED (PR #82) à X ± 259, sur les deux côtés : l'enlever pour surfacer, ou en tenir compte dans le sabot définitif.
- Rien n'est encore découpé ni mesuré sur la vraie machine.

## Dans Fusion

Composant `Plateau_martyr` dans `1_bati` de « CNC machine complete » : deux panneaux, `visserie_plateau` et `pions_reference` (3 goupilles d'exemple à la station A, dessinées en 8 × 28). Les cotes des panneaux et de la grille sont des paramètres utilisateur `plateau_…` (Modifier > Modifier les paramètres). La visserie ne suit pas un changement de pas. Chaque vis est une copie d'un seul composant. Griffes et filetages ne sont pas dessinés.

`plateau_martyr.step` : export de ce composant. Plan : `python3 sources/plan_martyr.py .`
