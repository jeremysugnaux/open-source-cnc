# Contrôle d'équerrage au stylo, feuille A4 (1er janvier 2027)

Vérifie que le portique est d'équerre (X perpendiculaire à Y) et que les cotes sont justes. Premier tracé fait le 1er janvier 2027, voir « Résultats ».

![Aperçu](apercu.png)

Bleu : tracé par la machine. Les cotes et les diagonales en tirets sont seulement des repères de mesure, elles ne sont pas tracées.

Mêmes conventions que `stylo_bonne_annee_tania` (PR #70) : A4 en paysage, zéro XY au coin avant gauche, Z0 pointe au contact, tracé Z −2, levée Z +5, fin Z +20. Avant = la face du portique qui porte la broche.

**Deux fichiers, même dessin :**

| Fichier | Stylo levé | Durée |
|---|---|---|
| `controle_equerrage_A4.nc` | `G1` à 1500 (300 en hauteur), tout est dans le fichier | ≈ 4,5 min |
| `controle_equerrage_A4_G0.nc` | `G0`, à la vitesse maxi du yaml | ≈ 3,5 min avec 3500 en X/Y et 1500 en Z |

Dans les deux, la descente reste à 300 et le tracé à 800.

## Avant de lancer

1. X+ va à droite, Y+ vers le fond, Z+ monte. Sinon le tracé part hors de la feuille.
2. Feuille scotchée, grand côté le long de X. 300 mm libres à droite, 210 mm vers le fond, 20 mm en haut : la machine n'a aucune limite de course. Le programme ne va jamais à gauche ni devant le zéro.
3. Essai en l'air : Z à zéro avec la pointe 10 mm au-dessus du papier.
4. Pointe au contact, Z à zéro, lancer. Main sur l'arrêt d'urgence.

## Mesurer, avec une règle de 30 cm

Mesurer de croisement à croisement, au même bord du trait. Ne pas se servir du bord de la feuille : elle peut être de travers sans conséquence.

| Mesure | Attendu | Sinon |
|---|---|---|
| Diagonales 1-3 et 2-4 | 250 et 250, écart ≤ 0,5 mm | portique pas d'équerre, voir dessous |
| Côtés | 200 et 150 | le double ou la moitié : DIP du moteur. Écart < 0,5 mm : précision de la règle, ne rien changer |
| Traits X et Y au centre | chacun d'un seul tenant | une marche au milieu = jeu de cet axe (accouplement, palier, écrou) |
| Croix du coin 1, repassée à la fin | trait simple | trait double = pas perdus ou feuille qui a bougé |
| Cercle | 100 dans tous les sens | contrôle visuel : méplat ou bosse en haut, en bas, à gauche, à droite = jeu |

Chiffres 2, 3 et 4 en miroir : un axe est à l'envers. Corriger cela avant de mesurer.

## Diagonales inégales

- **1-3 plus longue** : côté droit du portique trop au fond.
- **2-4 plus longue** : côté gauche trop au fond.
- Décalage entre les deux vis Y ≈ **3,3 × l'écart des diagonales** (vis distantes de 793 mm dans le modèle 3D). Écart de 1 mm : environ 3,3 mm.

Refaire d'abord un second tracé : un écart qui change vient du stylo ou de la feuille. S'il se répète, 36 V coupé, reprendre l'équerrage du guide de montage (§ 12.4) : accouplements Y desserrés côté moteur, portique au contact des deux plaques arrière, resserrer. **Ne pas forcer une seule vis Y.** Si l'écart reste, il vient du serrage du portique sur ses chariots (§ 2.8 du guide).

## Résultats

| Date | Écart des diagonales | Conclusion |
|---|---|---|
| 1er janv. 2027, 1er tracé (feuille scotchée aux 4 coins) | 0,6 mm, mesuré par jéjé ; quelle diagonale est la plus longue : pas encore dit | ≈ 0,14°, soit ≈ 2 mm entre les deux vis Y si l'écart est réel. Proche de la précision de la mesure : **ne rien corriger**, retracer sur une nouvelle feuille et voir si la même diagonale reste la plus longue |

## Limites

- Un écart de 0,5 mm vaut environ 2 mm par mètre : bon premier contrôle, pas un réglage fin.
- Le porte-stylo imprimé est souple. Les quatre côtés sont tous tracés vers la droite ou vers le fond, et abordés du même côté : son jeu les décale donc pareil et ne fausse ni les cotes ni les diagonales. Il peut en revanche déformer un peu le cercle.
- L'équerrage n'est tenu que par les deux vis. Le réglage durable se fera avec les deux capteurs Y à la prise d'origine.

## Contrôles faits

`sources/verifier_et_apercu.py` relit le fichier : tracé entre X 35 et 265, Y 15 et 195, aucun X ou Y négatif, vitesses annoncées respectées, aucun `G0` stylo posé, arcs fermés. L'aperçu vient du G-code. Pas passé dans FluidNC simulé.
