# Photo dessinée au stylo, feuille A4 : le Cervin (1er janvier 2027)

![Aperçu](cervin_A4.png)

`cervin_A4.nc` : 53 lignes dont les vagues sont plus hautes et plus serrées là où la photo est sombre, puis « CERVIN 4478 m » et les coordonnées du sommet. Environ 20 minutes calculées, 348 ko. **Pas encore tracé sur la machine.**

## Avant de lancer

Mêmes conventions que `controle_equerrage_A4` (PR #71) : A4 en paysage, zéro XY au coin avant gauche, Z0 pointe au contact, fin Z +20.

1. Feuille scotchée aux 4 coins, grand côté le long de X, 20 mm libres en haut. La machine n'a aucune limite de course.
2. Stylo à bille sans clic, environ 0,4 mm. Faire un gribouillis avant, pour amorcer l'encre.
3. Pointe au contact, Z à zéro, lancer. Main sur l'arrêt d'urgence.

Deux différences avec la feuille de contrôle : tracé à **Z −2,5** (−2 avant), car un stylo à bille doit appuyer un peu plus, et levée à **Z +2** entre les traits (+5 avant), pour gagner du temps. Une feuille qui gondole de plus de 2 mm serait donc touchée.

- Trait pâle ou coupé : refaire le zéro Z 0,5 mm plus bas, pas davantage (limite du porte-stylo : 5 mm sous le contact).
- Vagues déformées : le porte-stylo souple suit mal. Baisser F n'y change presque rien, c'est l'accélération qui compte : mettre 100 au lieu de 200 mm/s² en X et Y.

## Refaire avec une autre photo

    pip install numpy pillow
    python3 sources/photo_vers_gcode.py photo.jpg sortie --minutes 20 --hauteur 145 --texte "LIGNE 1" "LIGNE 2"

Le script choisit l'écart entre les lignes pour tenir la durée demandée, refuse un fichier qui sort de la feuille, descend sous Z −5 ou dépasse 1,5 Mo, et dessine l'aperçu à partir du G-code relu. `--help` donne les réglages. Commande exacte du Cervin :

    python3 sources/photo_vers_gcode.py sources/cervin_recadre.png cervin_A4 --onde 1.1 --gamma 0.85 --blanc 0.69 --nettete 150 --canal bleu --hauteur 145 --texte "CERVIN  4478 m" "45°58'35\" N   7°39'31\" E"

La durée tient compte de l'accélération (X/Y 3500 mm/min et 200 mm/s², Z 1500 et 100) et de la règle de passage des angles de FluidNC. C'est un calcul, pas une mesure. Le fichier n'est pas passé dans FluidNC simulé.

**Dépôt public :** ne pas y mettre la photo ni le dessin d'une personne reconnaissable.

## Sources

- Photo : [Riffelsee a Matterhorn](https://commons.wikimedia.org/wiki/File:Riffelsee_a_Matterhorn_-_panoramio.jpg), Pavel Špindler, 6 juillet 2010, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0). Recadrée, réduite, puis transformée en lignes.
- Coordonnées : swisstopo, recherche de lieux, 45,97641 N 7,65861 E (WGS84). Altitude : [Dictionnaire historique de la Suisse](https://hls-dhs-dss.ch/fr/articles/008780/).
- Police à un trait : EMS Felix, licence OFL (`sources/polices/OFL.txt`).
