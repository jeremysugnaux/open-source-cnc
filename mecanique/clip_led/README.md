# Clips pour la bande LED 24 V

![Dans la machine](images/machine_fusion.png)

Une seule pièce, `clip_led.stl`, pour une bande de **10 mm de large et 5 mm d'épaisseur** avec sa gaine. La bande est inclinée de **20° vers le bas**.

![Coupe](images/coupe.png)

## Imprimer

- MK3S, PLA, 0,20 mm, sans support, posé comme dans le fichier (coupe à plat sur le plateau : les languettes plient dans le sens des couches).
- 12 clips : ≈ 1 h 10, 9 g (PrusaSlicer 2.7.2). Essayer **un** clip avant d'imprimer les autres.

## Poser

1. Rainure du **haut** de la face intérieure du profilé debout (celle des écrous roses), la bande à 30 mm sous le dessus du rail environ.
2. Présenter le clip tourné de 90°, pied dans la rainure, puis un quart de tour **dans le sens horaire** jusqu'à la butée. Le biseau long est en haut, la bande regarde vers le bas.
3. 6 clips par côté, à environ 25, 183, 341, 499, 657 et 815 mm du bout avant.
4. Pousser la bande dans les clips : les deux languettes s'écartent et se referment dessus. Une fois la bande en place, les clips ne peuvent plus tourner.

Même pièce à droite et à gauche.

## Avant et arrière de la machine

Il n'y a pas de rainure à cette hauteur : seulement les traverses 40×40, 70 mm plus bas et cachées sous le martyr. La bande se pose donc en **2 longueurs d'environ 85 cm**, reliées par un fil 2 conducteurs le long de la traverse arrière. Couper seulement sur un repère de coupe et refermer la gaine au silicone.

## Électricité (à mesurer)

Puissance de la bande inconnue. Mesurer son courant avant de la brancher sur l'alimentation 24 V de l'armoire (HDR-60-24, 2,5 A en tout, déjà utilisée par la PiBot).

## Contrôles

- Rotation du pied simulée de 90° à 0° dans les deux variantes de rainure du plan JLCMC : aucun contact dans le sens horaire, butée à 0°. Cotes du pied reprises du clip de câble qui fonctionne déjà (`../clip_cable`).
- Languettes : flèche ≈ 0,45 mm, déformation calculée ≈ 1,7 % pour une bande de 10,0 mm (2,2 % pour 10,3). Calcul de poutre, pas un essai.
- Le clip dépasse de 12,6 mm de la face et monte à 75,6 mm au-dessus des traverses. Le bas du portique de ce côté-là (MP-004/005) est à 104 : 28 mm libres sur toute la course Y.
- À surveiller : en bout de course X (± 260), le **sabot d'aspiration provisoire** arrive au ras des clips (≈ 0 mm).
- Pas encore imprimé ni essayé.

## Modifier

`sources/clip_led.py` : `ANGLE`, `BANDE`, `EPAISSEUR`, `CRAN` en haut du fichier. `sources/eclairage_machine.py` refait `eclairage_machine.step` (12 clips + fausse bande, à insérer dans le groupe `1_bati` du modèle complet).

```bash
pip install cadquery
python3 sources/clip_led.py .
python3 sources/eclairage_machine.py .
```
