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
- Électrique (V6 typique) : 3 fils, alim 5–24 V (brun +, bleu 0 V, noir signal), sortie NPN. Au panier, choisir la variante **NPN NO** (normalement ouvert), pas PNP.
- NO plutôt que NC : permet de câbler la touchplate en parallèle sur la même entrée (NC détecterait un fil coupé, mais pas de mise en parallèle possible).

### Entrée palpeur de la PiBot V5.88 Ultra (vérifié le 10 déc 2026, wiki PiBot)

- 10 entrées optocouplées (TLP521), « pull-low », 2,2 kΩ en série sur la carte : acceptent un **contact sec** ou un capteur **NPN 5 V ou 12–24 V**. **PNP incompatible.**
- Chaque connecteur d'entrée a 3 broches : **Signal, GND, SW-VCC**.
- Cavalier **SW-VCC** (global pour les 10 entrées) : 5 V (gauche, défaut) ou **Vmot-Main** (droite). La PiBot est alimentée par la HDR-60-24, donc Vmot-Main = 24 V : mettre le cavalier **à droite** (déjà nécessaire pour les capteurs inductifs NPN 24 V). Jamais plus de 24 V.
- Palpeur = **GPIO.47** (YAML de test PiBot : `probe: pin: gpio.47:low`). Le toolsetter optionnel est sur GPIO.3 (cavalier de fonction GPIO.3 en mode entrée).
- **Le palpeur V6 NPN NO est compatible.** Câblage sur le connecteur Probe :
  - brun (+) → **SW-VCC**
  - bleu (0 V) → **GND**
  - noir (signal) → **Signal**
- Test : `$limits` ou `?` dans FluidNC, la colonne/état « P » et la LED d'entrée doivent changer quand on touche la bille. Si c'est inversé, retirer `:low`.
- Sources : [Pinout Reference](https://wiki.pibot.com/doku.php?id=pibot_cnc_laser_series:v588_ultra:pinout_reference:start), [Connect Limit Switches](https://wiki.pibot.com/doku.php?id=pibot_cnc_laser_series:v588_ultra:connect_limit_switches:start), [fiche PiBot](https://www.pibot.com/pibot-brand/pibot-fluidnc-grblhal-esp32-s3-6-1-axis-cnc-controller-v5-88-ultra).

## 3. Touchplate

| | Produit | Prix | Avis | Lien |
|---|---|---|---|---|
| Reco | **Bloc XYZ en coin** (zéro X, Y, Z avec la fraise) | dès 8.83 (10 déc) | 4.9★, 119 vendus | https://de.aliexpress.com/item/1005003541331401.html |
| Alt. XYZ | Kit touch probe XYZ + pince à ressort | dès 14.33 | 4.9★, 110 vendus | https://de.aliexpress.com/item/1005002702516478.html |
| Z seul | Plaque de touche Z 40 mm + pince croco | 6.49 (6 déc) | 4.8★, 52 vendus | https://de.aliexpress.com/item/1005005652384635.html |

- Prix « dès » = variante la moins chère : vérifier au panier que la variante choisie est bien le bloc complet avec câble et pince.
- Câblage (contact sec) sur le **même connecteur Probe (GPIO.47)**, en parallèle du palpeur V6 : bloc/plaque → **Signal**, pince sur la fraise → **GND**. Rien sur SW-VCC. Couper la fiche d'origine si besoin et passer par 2 bornes.
- Épaisseur de la plaque à mesurer au pied à coulisse et saisir dans la macro.

## Risques

- **Jamais de M3 avec le palpeur dans la pince** : prévoir une macro qui bloque la broche (ou au minimum une étiquette sur le palpeur).
- Touchplate : toujours mettre la pince sur la fraise. Ne pas compter sur la masse de la broche, le contact par les roulements n'est pas fiable.
- Vendeurs AliExpress : faux « V6 » à quelques CHF (prix d'une variante accessoire), vérifier le prix de la variante choisie au panier.
