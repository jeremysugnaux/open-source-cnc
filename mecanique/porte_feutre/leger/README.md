# Porte-stylo léger, une seule pièce (31 déc. 2026)

Version simple et rapide du porte-feutre, pour dessiner avant d'avoir la broche. Pas de ressort à acheter : deux lames fines, imprimées dans la pièce, plient et laissent le stylo monter de quelques millimètres. **Pas encore imprimé ni essayé.**

![vue](vue.png)

**Version 2 (1er janvier 2027) : ne pas imprimer la première version.** Deux creux à l'arrière (Ø 9, profondeur 4,5 mm) laissent la place aux têtes cylindriques des vis M3 de MP-014, avec ou sans rondelle M3 (dépassement ≈ 3 à 3,5 mm). Positions relevées sur `MP014_Spindle_Mounting_Plate.step`. La prise des vis M6 ne change pas.

![arrière](vue_arriere.png)

| | Porte-feutre à ressort | Le même, réglages rapides | **Version légère** |
|---|---|---|---|
| Durée (MK4, PETG, buse 0,4) | ≈ 7 h 21 | ≈ 3 h 26 | **≈ 49 min** |
| Filament | ≈ 155 g | ≈ 94 g | **≈ 23 g** |
| Pièces imprimées | 3 | 3 | **1** |

Durées estimées par PrusaSlicer. Réglages rapides : profil SPEED, 2 parois, 10 % de remplissage, couche 0,28.

## Fichiers

- `porte_stylo_leger_v2_MK4_PETG_49min.gcode` : prêt pour la MK4, buse 0,4, PETG
- `porte_stylo_leger_v2.stl` (sens d'impression) et `.step`
- `fusion_porte_stylo_leger/` : script Fusion avec esquisses, historique et paramètres (testé sur un simulateur, pas encore dans Fusion)
- `prusa_mk4_0.4_petg_rapide.ini` : profil PrusaSlicer utilisé

```
prusa-slicer -g --load prusa_mk4_0.4_petg_rapide.ini --binary-gcode=0 --perimeters 2 --fill-density 10% --layer-height 0.28 --brim-type outer_only --brim-width 3 porte_stylo_leger_v2.stl -o porte_stylo_leger.gcode
```

## Montage

1. Enlever la bordure de 3 mm, surtout le long des lames : elle les raidirait.
2. Percer avec la vis la fine peau laissée au fond des deux trous (elle évite un support).
3. Visser sur les deux trous du bas, à gauche, de MP-014 : 2 × M6×20 + rondelles, serrées sans écraser le plastique. **Pas plus long que 20 mm** (patins Z juste derrière).
4. Poser le stylo dans le V, pointe ≈ 60 mm sous le chariot, et le serrer avec 2 colliers de 4,8 mm maximum passés dans les deux encoches à l'arrière.

Le V accepte un corps de **7 à 18 mm**, sans réimprimer. Pour un corps conique, serrer sur la partie droite.

## Utilisation

Zéro Z quand la pointe touche le papier, dessiner à **Z = −2 à −3**, remonter à **Z = +5** entre deux traits. Appui calculé : ≈ 0,7 N par mm (≈ 2 N à −3 mm), avec une incertitude d'environ un tiers selon le filament. Trop dur : baisser `lame_ep` à 1 mm.

Hauteur : avec la pointe 60 mm sous le chariot, elle est à 122 mm sous MP-014, comme sur l'autre version : planche d'au moins ≈ 15 mm. À vérifier sur la machine.

Calculé seulement : la pointe peut dévier d'environ 0,1 à 0,2 mm d'avant en arrière sous le frottement. Suffisant pour un essai de dessin.
