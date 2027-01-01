# Porte-stylo léger, une seule pièce (v3, 1er janvier 2027)

Version simple et rapide du porte-feutre, pour dessiner avant d'avoir la broche. Pas de ressort à acheter : deux lames fines, imprimées dans la pièce, plient et laissent le stylo monter de quelques millimètres. **Pas encore imprimé ni essayé.**

![vue](vue.png)

| MK3S, PLA, couche 0,3 | v2 | **v3** |
|---|---|---|
| Sans support | ≈ 1 h 08, 23 g | **≈ 44 min, 13,5 g** |
| Avec supports automatiques | ≈ 1 h 17, 24 g | inutiles |

Durées estimées par PrusaSlicer 2.7.2. La version 2.9.3 annonçait 1 h 25 pour la v2 avec supports : compter quelques minutes de plus.

Changements de la v3 : épaisseur 11 mm partout au lieu de 16, montant étroit, aucun trou borgne ni plafond plat. Les têtes cylindriques des vis M3 de MP-014 passent dans deux encoches ouvertes, à côté de la pièce.

## Impression (Prusa MK3S, buse 0,4, PLA)

- Imprimante « Original Prusa i3 MK3S & MK3S+ », profil **0.30mm DRAFT**, filament Prusament PLA
- remplissage 10 %, **supports : aucun**, bordure : aucune
- poser le STL tel qu'il s'ouvre, **le V vers le haut**

## Fichiers

- `porte_stylo_leger_v3.stl` (sens d'impression) et `.step`
- `porte_stylo_leger_v3_MK3S_PLA_44min.gcode` : déjà tranché
- `fusion_porte_stylo_leger/` : script Fusion avec esquisses, historique et paramètres (testé sur un simulateur, pas encore dans Fusion)
- `prusa_mk3s_0.4_pla_draft.ini` : profil PrusaSlicer utilisé

```
prusa-slicer -g --load prusa_mk3s_0.4_pla_draft.ini --binary-gcode=0 --fill-density 10% --support-material=0 porte_stylo_leger_v3.stl -o porte_stylo_leger_v3.gcode
```

## Montage

1. Visser sur les deux trous du bas, à gauche, de MP-014 : 2 × M6×20 + rondelles, sans écraser le plastique. **Pas plus long que 20 mm** (patins Z juste derrière). La face plate va contre la plaque, le V vers l'avant.
2. Poser le stylo dans le V, pointe ≈ 64 mm sous le chariot, et le serrer avec 2 colliers de 4,8 mm maximum passés dans les encoches à l'arrière.

Le V accepte un corps de **5 à 15 mm**. Pour un corps conique, serrer sur la partie droite.

## Utilisation

Zéro Z quand la pointe touche le papier, dessiner à **Z = −2 à −3**, remonter à **Z = +5** entre deux traits. **Ne pas descendre à plus de 5 mm sous le contact** : le PLA casse plus facilement que le PETG.

Appui calculé : ≈ 0,5 N par mm (≈ 1,5 N à −3 mm), à un tiers près. Trop mou ou trop dur : changer `lame_ep`. La pointe peut dévier d'environ 0,2 à 0,3 mm d'avant en arrière sous le frottement (calculé).

Hauteur : la pointe est à 122 mm sous MP-014, comme sur la version à ressort : planche d'au moins ≈ 15 mm. À vérifier sur la machine.
