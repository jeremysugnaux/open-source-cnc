# Mandala fleur au stylo noir, feuille A4 (1er janvier 2027)

![Aperçu](mandala_fleur_A4.png)

`mandala_fleur_A4.nc` : dessin original, une fleur de 188 mm de diamètre et un éventail de pétales dans chaque coin. Un seul stylo noir, 932 traits, environ 31 minutes calculées, 277 ko. Le dessin part du cœur, va vers l'extérieur, puis finit par les coins. **Pas encore tracé sur la machine**, ni passé dans FluidNC simulé.

## Avant de lancer

Mêmes conventions que les autres dessins au stylo : A4 en paysage, zéro XY au coin avant gauche, Z0 pointe au contact, fin Z +20. Sans broche.

1. Feuille bien plate, scotchée aux 4 coins, grand côté le long de X. Scotch seulement dans les coins, à moins de 15 mm des bords : la fleur passe à 12 mm du bord haut et du bord bas.
2. Stylo noir d'environ 0,4 mm. Faire un gribouillis avant, pour amorcer l'encre.
3. Pointe au contact, X, Y et Z à zéro, lancer. Main sur l'arrêt d'urgence.

Tracé à Z −2,5, levée à Z +3, F1500. Trait pâle ou coupé : refaire le zéro Z 0,5 mm plus bas, pas davantage (limite du porte-stylo : 5 mm sous le contact).

## Modifier

    pip install numpy pillow shapely
    python3 sources/generer_mandala.py

En haut du script : `DIAMETRE` de la fleur (190 mm au plus), `NERVURES` (0 = pétales vides, à colorier), `COINS` (False = la fleur seule). Les couronnes de pétales sont listées dans `COURONNES`. Le script refuse un tracé trop près du bord et dessine l'aperçu à partir du G-code relu.

La relecture du G-code et le calcul de durée viennent de `logo_tania_massage_A4` (PR #76).
