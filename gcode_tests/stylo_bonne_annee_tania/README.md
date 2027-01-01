# « Bonne année Tania » au stylo (1er janvier 2027)

Texte d'un seul trait sur une feuille **A4 en paysage**, sans broche, avec le [porte-stylo léger](../../mecanique/porte_feutre/leger/) (PR #58). **Pas encore essayé sur la machine.**

![Aperçu](apercu.png)

Bleu : stylo posé. Orange : stylo levé.

| | |
|---|---|
| Fichier | `bonne_annee_tania_A4.nc` |
| Texte | X 31 à 266 mm, Y 56 à 154 mm |
| Hauteurs | tracé Z −2, levée Z +5, fin Z +20 |
| Vitesses | tracé 800 mm/min, descente 300 mm/min |
| Durée calculée | ≈ 3 min avec `essai_xyz.yaml` |

## Avant de lancer

1. **Vérifier les sens à la main** : X+ va à droite, Y+ vers l'arrière, Z+ **monte**. Un X ou Y inversé écrit en miroir ; un Z inversé écrase le stylo.
2. Scotcher la feuille, grand côté le long de X. Il faut 300 mm libres à droite, 210 mm vers l'arrière et 20 mm vers le haut : `essai_xyz.yaml` n'a aucune limite de course.
3. Amener la pointe sur le coin **avant gauche** de la feuille, mettre X et Y à zéro.
4. **Essai en l'air** : Z à zéro avec la pointe 10 mm au-dessus du papier, puis lancer le fichier. Rien ne touche.
5. Descendre la pointe jusqu'au contact, remettre **Z** à zéro, relancer.

Main sur l'arrêt d'urgence. Trait trop pâle : baisser `Z_TRACE` à −3 dans le générateur.

## Contrôles faits

- `sources/verifier_et_apercu.py` relit le fichier : tout reste dans la feuille, aucun déplacement stylo levé sous Z +5, vitesses sous les limites de `essai_xyz.yaml`. L'aperçu est dessiné à partir du G-code.
- Les 1467 lignes sont acceptées par FluidNC 4.0.3 compilé sur PC, en mode contrôle (`$C`) : syntaxe seulement, moteurs non simulés.

## Changer le texte

Modifier `LIGNES`, `LARGEUR` et `SORTIE` dans `sources/generer_texte_stylo.py`, puis lancer les deux scripts (Pillow nécessaire pour l'aperçu).

Polices dans `sources/polices/` : HersheyScript1 (Hershey) et EMSFelix pour le T (licence OFL, voir `OFL.txt`), reprises d'Inkscape.
