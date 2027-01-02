# Clip de câble quart de tour (rainure 6, JLCMC série 20)

Il se pose machine montée, par l'avant de la rainure, puis un collier de serrage attache les câbles. Fait pour remplacer le clip Printables 6593, qui ne tourne pas dans ces profilés.

![Montage](montage.png)

## Cotes de la rainure

Relevées sur le plan JLCMC des profilés TXCJ : ouverture **6,2**, chambre **11**, lèvre **2,0** (fond à 6,1 de la face) ou **1,8** (fond à 6,3) selon la variante. Sous les parois droites (≈ 1,6 mm), la chambre se rétrécit à 45° : un pied à angles vifs ou trop épais s'y bloque. La variante des 4080S n'a pas été identifiée, d'où les tailles d'essai.

## Essai

1. Imprimer `essai_6_tailles.stl` (PLA, 0,2 mm, 100 %, **sans support**, pièces couchées comme dans le fichier) : ≈ 35 min, 5 g.
2. Enfoncer le clip, tête dans la longueur de la rainure, puis tourner de 90° dans le sens horaire.
3. Garder celui qui demande un léger effort et ne bouge plus. Essayer A2 d'abord. Trop dur : A3, puis A4. Trop lâche : A1.
4. Si les A touchent les parois et ne tournent pas du tout : B2 ou B3 (pied plus court). Les B n'ont pas de butée, s'arrêter à 90°.

| Repère | Longueur du pied | Espace tête-pied |
|---|---|---|
| A1 / A2 / A3 / A4 | 10,5 | 1,8 / 2,0 / 2,2 / 2,4 |
| B2 / B3 | 9,6 | 2,0 / 2,2 |

Ensuite, imprimer en série le fichier correspondant de `tailles/` (≈ 8 min pièce seule). Passage du collier : 5 × 1,8 mm, donc colliers jusqu'à 4,8 mm de large.

## Contrôle

`controle.txt` : entrée, rotation et butée simulées dans les deux rainures du plan, pièces rigides à la cote nominale. Seuls les jeux de 1,8 (A1, et B1 qui n'est pas livré) serrent en lèvre 2,0 (c'est voulu). Pas encore essayé en vrai.

Sources (CadQuery) : `sources/clip_cable.py`, cotes en tête de fichier.
