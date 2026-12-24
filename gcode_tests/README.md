# G-codes de test (gSender, CNCjs, interface maison)

Deux programmes courts pour vérifier la chaîne logicielle et la machine sans risque.

| Fichier | Usage |
|---|---|
| `test_gsender_essai_a_vide.nc` | **À lancer en premier.** Même trajectoire, toutes les cotes Z relevées de 20 mm : la fraise ne descend jamais sous Z19, aucun contact avec la pièce. |
| `test_gsender_usinage.nc` | Usinage léger dans un brut MDF ou bois tendre, profondeur maxi 1,0 mm. |
| `apercu_usinage.png` | Vue de dessus de ce que fait le programme. |

![Aperçu](apercu_usinage.png)

## Ce que contient le programme

1. **Carré 40 × 40 à coins chanfreinés 5 mm** (X10–50, Y10–50), 2 passes de 0,5 mm, interpolation linéaire G1.
2. **Cercle Ø30** centré X85 Y30 : un tour en **G2** à −0,5 puis un tour en **G3** à −1,0.
3. **Hélice Ø16** centrée X128 Y30 : 2 tours G3 hélicoïdaux de Z0 à −1,0 puis un tour de finition à plat.
4. **Rampe** linéaire 3 axes : descente de Z0 à −0,8 sur 50 mm, puis remontée en diagonale.
5. **Texte « CNC »** gravé à 0,3 mm, hauteur 20 mm (arcs G3 + lignes).

Encombrement avec la fraise : X −3 à 140, Y −3 à 93 mm. Brut conseillé ≥ 160 × 110 mm, épaisseur ≥ 10 mm, bien bridé hors de cette zone.

## Réglages

- Fraise plate **Ø6 mm**, broche **M3 S10000** (tempo 3 s), arrêt **M5** à la fin, puis **M30**.
- Avances prudentes : **600 mm/min** en coupe, **150 mm/min** en plongée.
- Zéro pièce **G54** : X0 Y0 coin avant-gauche, **Z0 dessus de la pièce**.
- Hauteur de sécurité Z10 (Z30 en essai à vide). Départ et fin à Z25 (Z45 en essai à vide) : il faut donc au moins **45 mm de course libre au-dessus du Z0** pour l'essai à vide. Avec 100 mm de course Z et une pièce peu épaisse, c'est large.
- Code compatible GRBL / FluidNC : ASCII seul, commentaires entre parenthèses non imbriquées, G21 G90 G17 G94.

## Procédure conseillée

1. **Sans machine** : ouvrir le fichier dans gSender (ou CNCjs / l'interface maison avec son simulateur) et regarder la visualisation 3D.
2. **Machine, sans fraise ou essai à vide** : homing, zéro XY sur le coin du brut, zéro Z sur le dessus (palpeur ou feuille de papier), lancer `test_gsender_essai_a_vide.nc`. Garder la main sur l'arrêt d'urgence / Pause.
3. **Usinage** : si l'essai à vide est propre, lancer `test_gsender_usinage.nc` avec aspiration.

> Avec la broche à eau : démarrer la pompe avant M3 (le programme ne la pilote pas).

## Régénérer

```
python3 sources/generer_gcode_test.py          # réécrit les deux .nc
python3 sources/verifier_et_apercu.py test_gsender_usinage.nc apercu_usinage.svg
```

`generer_gcode_test.py` contient en tête les paramètres (avances, vitesse, hauteur de sécurité). Le vérificateur contrôle les commentaires, les arcs (rayon cohérent) et l'encombrement.

## Gravure en V : rose des vents

![Rose des vents dans le simulateur](apercu_vcarve.png)

`vcarve_rose_des_vents.nc` : V-carving dans un bloc de bois **220 × 220 × 20 mm**, fraise en V **60° Ø12,7 mm** (T4 de la bibliothèque d'exemple). La profondeur suit la largeur du motif, jusqu'à −8,4 mm, en 3 passes de 3 mm. M3 S16000, 1500 mm/min, plongée 500 mm/min, environ 5 minutes. Zéro : coin avant gauche, dessus.

Fait par `sources/vcarve_rose_des_vents.py` (taille, angle de la fraise, passes et avances réglables en tête du fichier). Essayé **seulement dans le simulateur** : avant le vrai bois, contrôler l'angle et le diamètre de la fraise, et le dessus du bloc bien plat (0,2 mm d'écart se voit).
