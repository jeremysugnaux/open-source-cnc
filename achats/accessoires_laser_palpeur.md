# Laser de positionnement, palpeur 3D, touchplate (AliExpress)

Recherche du 6 déc 2026 sur de.aliexpress.com, livraison Suisse, prix TTC affichés en CHF (TVA 8,1 % incluse, prix « nouvel acheteur » possibles). Rien n'est commandé. Les fiches produit étaient bloquées par un captcha : vendeur, variantes et options exactes à vérifier en ouvrant le lien.

## 1. Laser croix (repère de l'axe de la broche)

| | Produit | Prix | Avis | Lien |
|---|---|---|---|---|
| Reco | Module laser rouge 660 nm, croix + ligne, 3–5 V, câble DC5521 | 13.99 | 5★, 22 vendus | https://de.aliexpress.com/item/1005008734336273.html |
| Alt. | Module laser croix rouge 650 nm, tête métal, 3–5 V | 24.79 | pas d'avis | https://de.aliexpress.com/item/1005012099377847.html |

- Alimentation 5 V : ajouter un petit convertisseur 24 → 5 V (buck) sur le 24 V de l'armoire, ou la commander par une sortie libre de la PiBot via un relais.
- Fixation : la broche est carrée, pas de collier Ø 80 dessus. Faire une petite équerre vissée sur la plaque broche (MP-014) ou le support broche, laser décalé, puis mesurer l'offset X/Y laser ↔ axe broche une fois (FluidNC : macro G10 / G92 avec l'offset).
- Puissance : prendre la variante la plus faible (≤ 5 mW, classe 2/3R). Un 100–200 mW est dangereux pour les yeux.

## 2. Palpeur 3D X/Y/Z (type « V6 anti-roll »)

| | Produit | Prix | Avis | Lien |
|---|---|---|---|---|
| Reco | V6 Anti-Roll 3D Touch Probe | 48.89 | 5★, 218 vendus | https://de.aliexpress.com/item/1005003793369081.html |
| Alt. | MHTNC V6 Anti-Roll, palpeur 4/6 mm | 62.39 | 5★, 35 vendus | https://de.aliexpress.com/item/1005006416709096.html |

- Montage : tige Ø 6 mm serrée dans la broche à la place de la fraise → **pince ER20 Ø 6 mm** (vérifier Ø tige sur la fiche avant achat ; certains vendeurs proposent 4/6/10 mm).
- Électrique (V6 typique) : 3 fils, alim 5–24 V (brun +, bleu 0 V), sortie NPN, choisir **NO** (normalement ouvert). Alimenter en 24 V, signal sur l'entrée palpeur de la PiBot.
- Logique : NPN NO = sortie ouverte au repos, tirée à 0 V au contact. Dans FluidNC `probe: pin: gpio.xx:low` (ou `:high` si l'entrée PiBot est optocouplée et inverse) : vérifier avec `?` que l'état « P » passe à 1 quand on touche la bille.
- NO plutôt que NC : permet de câbler la touchplate en parallèle sur la même entrée (NC détecterait un fil coupé, mais pas de mise en parallèle possible).
- À vérifier : type de l'entrée palpeur de la PiBot V5.88 Ultra (NPN 24 V ou contact sec 3,3/5 V). Pas confirmé.

## 3. Touchplate Z

| | Produit | Prix | Avis | Lien |
|---|---|---|---|---|
| Reco | Plaque de touche Z 40 mm + pince croco | 6.49 | 4.8★, 52 vendus | https://de.aliexpress.com/item/1005005652384635.html |
| Alt. | Bloc XYZ en coin (zéro X, Y, Z avec la fraise) | 15.75 | 4.9★, 122 vendus | https://de.aliexpress.com/item/1005003541331401.html |

- Câblage : plaque → signal palpeur, pince → 0 V (sur la fraise). En parallèle du palpeur NPN NO, même entrée.
- Épaisseur de la plaque à mesurer au pied à coulisse et saisir dans la macro.

## Risques

- **Jamais de M3 avec le palpeur dans la pince** : prévoir une macro qui bloque la broche (ou au minimum une étiquette sur le palpeur).
- Si le 0 V 24 V est relié à la terre et la broche aussi, la pince croco reste nécessaire tant que les roulements isolent mal/variablement : toujours la mettre.
- Vendeurs AliExpress : faux « V6 » à quelques CHF (prix d'une variante accessoire), vérifier le prix de la variante choisie au panier.
