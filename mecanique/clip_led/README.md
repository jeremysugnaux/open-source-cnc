# Clips pour la bande LED 24 V

![Dans la machine](images/machine_fusion.png)

Une seule pièce, `clip_led.stl`, pour une bande **bombée, en caoutchouc : base plate de 10 mm, presque un demi-rond de 5 mm de haut**. Le clip tient la bande par le bas du rond et laisse le sommet libre. Inclinaison : **15° vers le bas**. C'est la bande qui dépasse le plus : **7,1 mm** de la face du profilé.

![Zoom](images/zoom_fusion.png)

![Coupe](images/coupe.png)

## Imprimer

- MK3S, PLA, 0,20 mm, sans support, posé comme dans le fichier (coupe à plat sur le plateau : la languette plie dans le sens des couches).
- 12 clips : ≈ 55 min, 7 g (PrusaSlicer 2.7.2). Si un clip se décolle du plateau, ajouter une bordure de 2 mm.

## Poser

1. Rainure du **haut** de la face intérieure du profilé debout (celle des écrous roses), la bande à 30 mm sous le dessus du rail environ.
2. Présenter le clip tourné de 90°, pied dans la rainure, puis un quart de tour **dans le sens horaire** jusqu'à la butée. La languette fine (avec une fente derrière) est en haut.
3. Un clip tous les 16 cm environ, soit 6 par côté, à environ 25, 183, 341, 499, 657 et 815 mm du bout avant.
4. Glisser le bord bas de la bande sous la lèvre du bas, puis pousser le bord haut : la languette s'écarte et se referme dessus. Une fois la bande en place, les clips ne peuvent plus tourner.

Même pièce à droite et à gauche.

## Avant et arrière de la machine

Il n'y a pas de rainure à cette hauteur : seulement les traverses 40×40, 70 mm plus bas et cachées sous le martyr. La bande se pose donc en **2 longueurs d'environ 85 cm**, reliées par un fil 2 conducteurs le long de la traverse arrière. Couper seulement sur un repère de coupe et refermer la gaine au silicone.

## Électricité (à mesurer)

Puissance de la bande inconnue. Mesurer son courant avant de la brancher sur l'alimentation 24 V de l'armoire (HDR-60-24, 2,5 A en tout, déjà utilisée par la PiBot).

## Contrôles

- Rotation du pied simulée de 90° à 0° dans les deux variantes de rainure du plan JLCMC : aucun contact dans le sens horaire, butée à 0°. Cotes du pied reprises du clip de câble qui fonctionne déjà (`../clip_cable`).
- Languette du haut : flèche ≈ 0,4 mm, déformation calculée ≈ 2 % si le caoutchouc ne s'écrase pas du tout. Calcul de poutre, pas un essai. Prise sur le rond : 0,55 mm en haut, 0,74 mm en bas.
- L'ensemble dépasse de 7,1 mm de la face et monte à 76,5 mm au-dessus des traverses. Le bas du portique de ce côté-là (MP-004/005) est à 104 : 27 mm libres sur toute la course Y.
- À surveiller : en bout de course X (± 260), le **sabot d'aspiration provisoire** passe à ≈ 5 mm de la bande.
- **Imprimé et essayé par jéjé le 2 janvier 2027 : il fonctionne très bien.**

## Modifier

`sources/clip_led.py` : `ANGLE`, `BANDE`, `EPAISSEUR`, `V_HAUT` et `V_BAS` (hauteur de prise) en haut du fichier. `sources/eclairage_machine.py` refait `eclairage_machine.step` (12 clips + fausse bande, à insérer dans le groupe `1_bati` du modèle complet).

```bash
pip install cadquery
python3 sources/clip_led.py .
python3 sources/eclairage_machine.py .
```
