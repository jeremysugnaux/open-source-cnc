# Logo « Tania Massage » au stylo noir, feuille A4 (1er janvier 2027)

![Aperçu](logo_tania_massage_A4.png)

`logo_tania_massage_A4.nc` : l'arc-en-ciel du logo, sans le rectangle, et « Tania Massage » centré dessous. Un seul stylo noir : des hachures à 45° de plus en plus espacées remplacent le rouge, l'ocre, le vert et le crème. Dessin de 220 × 159 mm, environ 12 minutes calculées, 60 ko. **Pas encore tracé sur la machine**, ni passé dans FluidNC simulé.

## Avant de lancer

Mêmes conventions que les autres dessins au stylo : A4 en paysage, zéro XY au coin avant gauche, Z0 pointe au contact, fin Z +20. Sans broche.

1. Feuille bien plate, scotchée aux 4 coins, grand côté le long de X. La machine n'a aucune limite de course.
2. Stylo noir d'environ 0,4 mm. Faire un gribouillis avant, pour amorcer l'encre.
3. Pointe au contact, X, Y et Z à zéro, lancer. Main sur l'arrêt d'urgence.

Tracé à Z −2,5, levée à Z +3, F1500 pour les arcs et F800 pour le texte. Trait pâle ou coupé : refaire le zéro Z 0,5 mm plus bas, pas davantage (limite du porte-stylo : 5 mm sous le contact).

## Modifier

    pip install numpy pillow
    python3 sources/generer_logo.py

En haut du script : `LARGEUR` du dessin, et `ARCS` avec l'écart entre les hachures de chaque arc (troisième nombre, plus petit = plus foncé). Le script refuse un tracé trop près du bord et dessine l'aperçu à partir du G-code relu.

Les arcs et l'axe de chaque lettre ont été relevés sur l'image du logo, puis superposés à elle pour contrôle. Le calcul de durée vient de `photo_stylo_A4` (PR #73).
