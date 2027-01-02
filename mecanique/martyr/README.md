# Plateau martyr, rév. B (2 janvier 2027)

![Dans Fusion](images/dans_fusion.jpg)

Base MDF 18 mm vissée sur le bâti + martyr MDF 12 mm remplaçable. Remplace le plan du 5 décembre.

![Plan](plan_martyr.png)

## Panneaux à faire découper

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

Composant `Plateau_martyr` dans `1_bati` de « CNC machine complete » : deux panneaux et `visserie_plateau`. Les cotes des panneaux et de la grille sont des paramètres utilisateur `plateau_…` (Modifier > Modifier les paramètres). La visserie ne suit pas un changement de pas. Chaque vis est une copie d'un seul composant. Griffes et filetages ne sont pas dessinés.

`plateau_martyr.step` : export de ce composant. Plan : `python3 sources/plan_martyr.py .`
