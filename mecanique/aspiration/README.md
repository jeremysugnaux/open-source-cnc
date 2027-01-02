# Aspiration : support de tuyau et sabot à brosse

![En place](images/en_place.png)

*Broche, tuyau Ø 36 et sabot dessinés d'après les annonces. Orange : support. Vert : sabot.*

## 1. Support de tuyau : prêt à imprimer

`support_tuyau.stl`, une pièce. Le V accepte un tuyau de **30 à 50 mm** de diamètre extérieur, sans rien changer.

- **Impression** (MK3S, PLA) : debout, tel que le fichier s'ouvre, sans support, 0,30 mm DRAFT, 3 périmètres, 15 %. ≈ 1 h 15, 25 g (PrusaSlicer 2.7.2).
- **Place** : sur le chariot X, flanc gauche (vu de l'avant), dans la rainure **arrière** du profilé 20×40, tout en haut contre la plaque MP-017. Il suit l'axe X mais pas le Z.
- **Visserie** : 2 × **M5×10** cylindriques + rondelles + 2 écrous en T M5 « roll-in » (TPAA-N-6-M5), qui entrent par le dessus de la rainure. Pas plus long que M5×10 : la vis entre de 5 mm dans une rainure de 6,1. Serrer sans écraser le plastique.
- **Colliers** : 2, largeur maximum 4,8 mm, 250 mm de long ou plus. Les passer dans les fentes **avant** de poser le tuyau.
- **Longueur libre** : laisser environ 40 cm de tuyau entre le support et la broche, pour la course Z. Après le support, suspendre le tuyau au-dessus de la machine.

## 2. Sabot à brosse : provisoire, ne pas imprimer

Dans `sabot_provisoire/`. La broche n'est pas encore là. À mesurer, puis à reporter en haut de `sources/sabot_brosse.py` :

| Cote | Valeur supposée |
|---|---|
| Corps de la broche | 80 × 75 (annonce) |
| Corps libre sous la semelle, pour le collier | au moins 22 mm |
| Passage du nez et de l'écrou ER20 | trou Ø 60 |
| Bas du corps → bas de l'écrou ER20 | ≈ 50 mm |
| Bout du tuyau | Ø 36 |

- Un collier se serre sur le bas du corps (M5×25 + écrou freiné). Pour changer de fraise : le desserrer et descendre le sabot.
- La jupe se visse dessous (4 × M4×20 + écrous freinés M4). 22 mm restent ouverts entre les deux pour l'air du ventilateur de la broche.
- La brosse (ou une bande de caoutchouc) s'attache autour de la jupe avec des colliers, entre les deux bourrelets.
- Le tuyau entre dans le manchon, avec un collier juste au-dessus et un juste au-dessous.
- Impression sans support : ≈ 2 h 45 + 3 h 35, 142 g.

### Pour que les poils ne forcent pas (à faire sur le sabot définitif)

Le sabot est fixé à la broche : il descend avec elle. Les poils doivent plier, et la partie rigide ne doit jamais toucher la pièce.

- **Poils souples de 30 à 40 mm**, pas une brosse dure.
- **Réglage** : fraise posée sur le dessus de la pièce, les poils touchent à peine (0 à 5 mm de pli). Ils plient ensuite de la profondeur de coupe.
- **Règle** : bas de la jupe plus haut que la pointe de la fraise, d'au moins la profondeur totale de coupe + 5 mm. Exemple : coupe de 15 mm, donc 20 mm au moins.
- **Défaut de la version provisoire** : avec une fraise sortie de 30 mm sous l'écrou, la jupe n'est qu'à ≈ 15 mm au-dessus de la pointe (cotes supposées). La raccourcir (`JUPE_H` de 40 à environ 25) : ≈ 30 mm, soit 25 mm de coupe.
- **Hauteur réglable sans outil** : molette à la place de la vis du collier, et repères tous les 5 mm. La course dépend de la longueur de corps libre sous la semelle, à mesurer.
- Coupe plus profonde, palpage ou dessin au stylo : remonter le sabot ou l'enlever.

### Finition du sabot définitif

- D'après le modèle du plateau martyr (PR #84 ; martyr 550 × 650, décalé vers l'avant), le sabot provisoire **touche la bande LED quand on surface les bords du martyr**. Le rétrécir, ou l'enlever pour cette opération.
- Les coins des pieds du collier dépassent l'arrondi de la jupe d'environ 3 mm : les arrondir comme elle.
- Les ouvertures sur les côtés des pieds reçoivent les écrous M4. À garder seulement si la chambre reste vissée au collier.

### Porte-brosse aimanté (demandé par jéjé le 2 janvier, à dessiner)

- Jupe en deux parties : la chambre reste sur la broche, le cadre qui porte la brosse s'enlève vers le bas.
- **12 aimants néodyme ronds Ø 10 × 3 mm, sans trou** : 6 paires, collées dans des logements, un aimant de chaque côté du joint. En prendre 20 pour la réserve.
- Un rebord emboîté de ≈ 3 mm reprend les efforts de côté ; les aimants ne font que tenir le cadre. Quand le Z descend, les poils poussent le cadre contre la chambre.
- Marquer la polarité avant de coller. Force de maintien à vérifier sur un essai imprimé.

![Sens d'impression](images/impression.png)

## Contrôles

- Collisions calculées sur le modèle 3D de la machine (PR #47), à 4 hauteurs Z et 4 positions X : aucun contact du support, du sabot ou du tuyau Ø 36 avec le portique et les chariots. La broche n'est pas comprise dans ce calcul.
- Rayon de courbure du tuyau Ø 36 : ≈ 71 mm au plus serré, Z tout en haut. Un tuyau raide peut demander plus de longueur.
- Sabot très bas et chariot tout à gauche : il touche le profilé du bâti, environ 1 cm de course X perdu, plus l'épaisseur de la brosse.
- Bande LED : ses clips dépassent de 7,1 mm de la face intérieure des profilés debout. Il reste environ 5 mm avec le sabot actuel à X ± 260, sans compter l'épaisseur de la brosse. Ne pas élargir le sabot.
- Rien n'est encore imprimé ni essayé.

Régénérer : `python3 sources/support_tuyau.py .` et `python3 sources/sabot_brosse.py sabot_provisoire` (CadQuery).

## Dans Fusion

`fusion/` contient les mêmes pièces en STEP, dans le repère des groupes de `CNC_machine_complete` : `aspiration_chariot_X` et `aspiration_tuyau` vont dans `3_chariot_X`, `aspiration_chariot_Z` dans `4_chariot_Z`. Le tuyau est un exemple Ø 36, dessiné pour une seule hauteur Z : il ne se plie pas quand on bouge l'axe.

![Dans Fusion](images/dans_fusion.png)
