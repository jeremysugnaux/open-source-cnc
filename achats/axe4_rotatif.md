# 4e axe rotatif (axe A) — recommandation du 6 déc 2026

Rien commandé. Prix affichés sur de.aliexpress.com (CHF, livraison CH) ; port et TVA à confirmer dans le panier.

| | Reco | Alternative |
|---|---|---|
| Annonce | [1005010344818575](https://de.aliexpress.com/item/1005010344818575.html) | [1005010245393346](https://de.aliexpress.com/item/1005010245393346.html) |
| Prix affiché | dès 334.00 CHF (5★, 4 ventes) | dès 376.99 CHF (5★, 6 ventes, vendeur HLTNC) |
| Réduction | harmonic drive 50:1 | courroie/engrenage 6:1 |
| Jeu | « sans jeu » (typ. < 1 arcmin) | quelques arcmin, à reprendre à la tension de courroie |
| Mandrin | K11 (3 mors) ou K12 (4 mors) 100 mm | K12-100, 4 mors indépendants |
| Contre-pointe | MT2, hauteur de centre 65 mm | MT2, hauteur de centre 65 mm |
| Moteur | NEMA 23, variante avec/sans moteur à vérifier | NEMA 23 1,8 N·m + driver DM542 + alim inclus |

Autres harmonic 100 mm + contre-pointe 65 mm vus : 1005013737844481 (310.03), 1005013547323010 (305.20), 1005009531724556 (319.99, 2 ventes).

## Hauteur (course Z 100 mm)

Hauteur de centre 65 mm. Diamètre maxi usinable ≈ 2 × (H − 65 − 5 mm de marge),
avec H = distance martyr → pointe d'outil, Z en haut. Si la pointe touche le martyr en bas
de course, H ≈ 100 mm → Ø ≈ 60 mm seulement. À mesurer machine montée.
Pour gagner : poser l'axe sur la base MDF 18 mm (découpe du martyr, +12 mm), outils courts.
Le mandrin Ø100 lui-même ne passe pas sous l'outil : ne pas survoler le mandrin.

## Électronique

- Axe A = 5e sortie de la PiBot V5.88 (X, Y1, Y2, Z, A ; 6 sorties).
- Le plus simple : version sans moteur + 5e Leadshine iCL57-23 (même que les autres axes,
  entrées 5 V OK) ; vérifier l'alésage d'entrée (8 mm pour l'iCL57).
- Ou garder le moteur + DM542 du kit (alternative), alimenté sur le 36 V.
- Alim 36 V : XDR-240E-36 (240 W) devient juste avec 5 moteurs ; passer à XDR-480E-36 si on garde l'axe A.
- FluidNC : axe `a` en degrés, steps/° = 200 × microsteps × 50 / 360 (harmonic) ou × 6 / 360.
