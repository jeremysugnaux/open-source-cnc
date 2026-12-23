# Longueurs des câbles armoire → machine (23 déc. 2026)

Armoire sous la table, sur le côté. Calcul : [`sources/longueurs_cables.py`](sources/longueurs_cables.py), à partir des positions du modèle 3D de la machine (`mecanique/bati_3d`, PR #47), du plan de perçage rév. B et de l'implantation rév. G.

Chaque valeur comprend le trajet dans l'armoire, la longueur développée des chaînes, 30 cm de mou dans l'armoire, 20 cm côté machine et 5 %. Un câble passé dans une chaîne a la même longueur dans toutes les positions des axes.

| Câble (m) | droite, avant | droite, milieu | droite, arrière | gauche, avant | gauche, milieu | gauche, arrière |
|---|---|---|---|---|---|---|
| Signaux moteur Y gauche | 4.1 | 4.4 | 4.7 | 3.1 | 3.3 | 3.6 |
| Signaux moteur Y droite | 3.3 | 3.5 | 3.8 | 3.9 | 4.2 | 4.5 |
| Signaux moteur X | 4.4 | 4.4 | 4.8 | 5.2 | 5.5 | 5.9 |
| Signaux moteur Z | 5.9 | 5.9 | 6.3 | 6.5 | 6.9 | 7.2 |
| 36 V moteur Y gauche | 3.7 | 4.0 | 4.3 | 3.0 | 3.2 | 3.6 |
| 36 V moteur Y droite | 2.8 | 3.0 | 3.4 | 3.8 | 4.1 | 4.4 |
| 36 V moteur X | 4.1 | 4.1 | 4.5 | 5.2 | 5.5 | 5.9 |
| 36 V moteur Z | 5.4 | 5.4 | 5.8 | 6.4 | 6.7 | 7.0 |
| Capteur Y gauche | 4.6 | 4.2 | 3.9 | 3.8 | 3.4 | 3.4 |
| Capteur Y droite | 3.6 | 3.3 | 3.2 | 4.8 | 4.5 | 4.1 |
| Capteur X | 4.5 | 4.5 | 4.9 | 5.3 | 5.6 | 6.0 |
| Capteur Z | 6.0 | 6.0 | 6.4 | 6.6 | 6.9 | 7.3 |
| Broche | 5.7 | 5.8 | 6.1 | 7.0 | 7.4 | 7.7 |
| Terre jusqu'au chariot Z | 5.1 | 5.2 | 5.5 | 6.4 | 6.7 | 7.1 |
| Pupitre (coin avant de la table) | 3.1 | 3.5 | 3.8 | 3.3 | 3.6 | 3.9 |
| TOTAL 609288 | 33.8 | 33.8 | 35.6 | 36.8 | 37.9 | 39.6 |
| TOTAL 600775 | 16.0 | 16.6 | 17.9 | 18.4 | 19.5 | 20.9 |

« droite / gauche » = côté de l'armoire, vu de l'avant (moteurs Y devant). La chaîne Y est à droite : l'armoire y demande moins de câble. « avant / milieu / arrière » = place de l'armoire le long de ce côté.

## Quantités retenues

| Câble | Conrad | En stock | Commandé |
|---|---|---|---|
| UNITRONIC FD CY 5 × 0,34 | 609288 | 0 | 40 m |
| ÖLFLEX FD 810 2 × 1 | 600775 | 15 m | 7 m |
| ÖLFLEX CHAIN 809 CY 4G1 (broche) | 609489 | 5 m (trop court) | 8 m |
| ÖLFLEX FD 810 3G1,5 (terre) | 602051 | 0 | 7 m |
| ÖLFLEX CLASSIC 110 18G0,5 (pupitre) | 600185 | 0 | 5 m |

Avant de couper : poser chaque câble à blanc. Couper d'abord les plus longs (Z, puis X). Pour le 36 V, ne pas entamer les 15 m avant d'avoir réparti les 4 longueurs entre les deux rouleaux.

## Capteurs

Câble d'origine : 2 m au maximum.

- **Y gauche et droite** (fixes) : câble d'origine rallongé en 609288.
- **X et Z** (mobiles) : câble d'origine coupé à ≈ 30 cm du capteur, puis 609288 d'une traite. Le raccord reste hors des chaînes.
- Raccords : 3 bornes WAGO 221-412 par capteur, soit 12.
- Le câble du capteur Z a 2 fils libres : un palpeur 3 fils monté sur la broche peut y passer (même + et 0 V, un fil de signal en plus).

## Hypothèses, non mesurées

- Table ≈ 1200 mm de large, armoire au bord, câbles par-dessus le bord.
- ≈ 85 cm libres sous le plateau : armoire de 700, 60 au-dessus, 70 à 90 dessous pour courber les câbles.
- Chaîne Y ≈ 1100 mm développés, chaîne X ≈ 1000 mm : les chaînes ne sont pas dans le modèle.
- Pupitre au coin avant de la table, du côté de l'armoire.

## Points relevés en comparant au schéma rév. K

- **Borniers gris** : 22 au schéma (X1 2, X2 5, X3 11, X7 4), 20 achetés. Ne pas monter X3:8 et X3:9, réservés aux capteurs B5 et B6 qui ne sont pas posés.
- **Blindages** : 4 moteurs + 4 capteurs = 8. Les 6 bornes Degson plus X1:PE2 et PE9, libres, suffisent.
- **M20 CEM de la broche** : serre dès 7,5 mm, et le câble fait 7,5 mm. Replier la tresse sur la gaine et contrôler que le câble tient.
