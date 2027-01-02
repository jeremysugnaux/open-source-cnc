# Bride latérale à imprimer (2 janvier 2027)

Came à levier + 3 cales, en PLA. Elle pousse la pièce contre les pions Ø8 du [plateau martyr](https://github.com/jeremysugnaux/open-source-cnc/pull/84). Remplace les brides alu AliExpress (17.59 CHF + port). **Pas encore imprimée ni essayée.**

![Mode d'emploi](images/mode_emploi.png)

## Imprimer

`bride_jeu_complet.stl` = 1 came + cales de 13, 26 et 52 mm, à plat, sans support (175 × 109 mm). **Il faut 2 jeux** : un à droite, un derrière.

Réglages : 4 périmètres, remplissage 30 %, couches de 0,2 mm. Les pièces séparées sont aussi là (`came.stl`, `cale_….stl`).

## Visserie, par bride

- 1 vis CHC M6 × 50 (lot de 10 dans la commande AliExpress, PR #78)
- 1 rondelle M6 Ø12 (pas dans cette commande)

## Serrer

1. Poser la pièce contre les 3 pions.
2. Visser la came dans un insert, sans bloquer. Combler l'espace avec les cales.
3. Tourner le levier dans le **sens horaire** (flèche), d'abord la bride de droite, doucement, puis celle de derrière.
4. Bloquer chaque vis M6.

Écart entre l'axe de la vis et la pièce :

| Écart (mm) | Cales |
|---|---|
| 31 à 45 | aucune |
| 44 à 58 | 13 |
| 57 à 71 | 26 |
| 70 à 84 | 13 + 26 |
| 83 à 97 | 52 |
| 96 à 110 | 52 + 13 |
| 109 à 123 | 52 + 26 |
| 122 à 136 | 52 + 26 + 13 |

Cela couvre tout l'espace entre deux inserts (90 × 100).

## Limites

- Came et cales : 8 mm de haut, sous les pions (10 mm). Tête de vis : ≈ 11,6 mm, à 31 mm au moins de la pièce.
- La fraise coupe le PLA sans casser, mais pas la vis ni les pions.
- Elle pousse de côté, elle **n'appuie pas vers le bas**. Pour un contour traversant, garder des attaches ou ajouter une bride par le dessus.
- Le PLA se tasse : resserrer avant chaque usinage.

## Calculé

Course 14 mm, recouvrement de 1,4 mm entre deux combinaisons de cales. Poussée ≈ 150 à 250 N pour 60 N au bout du levier (frottement supposé 0,15 à 0,35). Le levier va à 70 mm de la vis ; les profilés debout sont à 82 mm de la dernière rangée d'inserts. Aucune collision dans l'exemple dessiné.

Régénérer : `python3 sources/bride_came.py .` puis `python3 sources/apercu.py sources .`
