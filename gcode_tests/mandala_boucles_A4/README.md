# Mandala en boucles d'un seul trait, feuille A4 (2 janvier 2027)

![Aperçu](mandala_boucles_A4.png)

`mandala_boucles_A4.nc` : une seule courbe fermée de 5,7 m et 188 mm de diamètre. Le stylo descend une fois, fait toutes les boucles et revient à son point de départ avant de se lever. **Pas encore tracé sur la machine**, ni passé dans FluidNC simulé.

| Vitesse | Durée calculée (accélération 200 mm/s²) | Accélération 100 mm/s² |
|---|---|---|
| F2500 | 2 min 36 | 3 min 01 |
| **F3500 (fichier fourni)** | **2 min 09** | 2 min 52 |
| F5000 | 2 min 02 | 2 min 51 |

Au-delà de 3500, on ne gagne presque rien : dans les boucles, c'est l'accélération qui limite. La carte plafonne d'elle-même à la vitesse maximale de sa configuration.

## Avant de lancer

Mêmes conventions que les autres dessins au stylo : A4 en paysage, zéro XY au coin avant gauche, Z0 pointe au contact, tracé à Z −2,5, fin à Z +20. Sans broche.

1. Feuille bien plate, scotchée dans les coins. Le dessin passe à 11 mm des bords haut et bas.
2. Stylo d'environ 0,4 mm, amorcé par un gribouillis.
3. Lancer de préférence depuis la carte SD : environ 50 lignes par seconde, un envoi ligne par ligne en Wi-Fi pourrait saccader.
4. Pointe au contact, X, Y et Z à zéro, lancer. Main sur l'arrêt d'urgence : aucune limite de course dans la configuration d'essai.

Trait coupé ou boucles déformées : mettre F2000 à la place de F3500 (une seule ligne, sous « VITESSE DU TRACE »).

## Modifier

    pip install numpy pillow
    python3 sources/generer_boucles.py

En haut du script : `VITESSE`, `DIAMETRE`, `PETALES`, `TOURS`, taille et nombre de boucles. `PETALES = 16` donne un dessin plus fin, environ 30 s de plus. Le script refuse un tracé qui lèverait le stylo ou passerait trop près du bord.

La relecture du G-code et le calcul de durée viennent de `mandala_fleur_A4` (PR #77).
