# Prises entre l'armoire et la machine

But : séparer la machine de l'armoire pour la déplacer, avec le moins de prises possible. Version du 22 déc. 2026, d'accord avec le schéma **rév. J** (folio 13), l'implantation **rév. F** et le plan de perçage `plan_percage_coffret`.

## Principe

- Un **boîtier de jonction XJ** (200 × 120 × 90 mm) est fixé sur la machine. Les 4 moteurs, les capteurs et le palpeur s'y arrêtent.
- Du boîtier partent **3 câbles**, avec une prise chacun vers l'armoire. La broche a son propre câble.
- Fiches mâles côté machine, embases femelles côté armoire : aucune broche sous tension accessible.
- 9, 12 et 2 pôles : impossible de croiser deux prises et d'envoyer du 24 V dans les entrées 5 V des moteurs.

| Prise | Câble | Pôles | Brochage |
|---|---|---|---|
| **J1** capteurs + palpeur | W6, 18G0,5 (Ø 10,5) | 9 | 1 = +24 · 2 = 0 V · 3 à 8 = IN1 à IN6 · 9 = IN7 (palpeur) |
| **J2** signaux des 4 moteurs | W7, LiYCY 14 × 0,34 blindé (Ø 8,9) | 12 | 1-2 = X PUL, DIR · 3-4 = Y1 · 5-6 = Y2 · 7-8 = Z · 9-10 = GND · 11 = ALM · 12 = blindage |
| **J3** 36 V des 4 moteurs | FD 810 2 × 1 (Ø 6,6) | 2 | 1 = +36 · 2 = 0V36 |
| **J4** broche | 4G1 blindé | – | **choix en attente**, voir plus bas |
| Boulon PE | terre de la machine (X1:PE7) | M6 | cosse à œillet + rondelle éventail, métal gratté |

**ENA n'est plus câblé** : 12 pôles ne suffisent pas pour tout, et le moteur est normalement actif sans ce fil. À tester sur un moteur découplé avant l'usinage.

**J3 : 6,7 A au plus**, avec une XDR-240E-36. Si l'alimentation est une **XDR-480E-36**, ajouter une 2e prise identique (J3b) et mettre 2 moteurs sur chacune.

## Le boîtier XJ

- **Place** : à plat contre la traverse arrière, côté chaîne Y, sur 2 équerres vissées dans les rainures. Sur le flanc, le modèle 3D ne laisse que ≈ 8 cm libres sous le portique et l'écrou de la vis Y. La chaîne n'est pas dans le modèle : **présenter le boîtier sur la machine montée** avant de percer.
- **Entrées** par l'arrière et les côtés : 15 × M16 (4 × 36 V, 4 × signaux, 4 capteurs, palpeur, sortie J3, sortie W7) et 1 × M20 (W6). Les 15 M16 sont déjà achetés. B5 et B6 demanderont 2 M16 de plus.
- **Bornes** Wago 221 : dix 5 fils (+24 × 2, 0 V × 2, GND × 2, +36, 0V36, ALM, blindages) et quinze 2 fils (IN1 à IN7, PUL et DIR). Deux 5 fils de plus dans l'armoire pour réunir les GND de la PiBot.
- Le 36 V d'un côté, les capteurs et signaux de l'autre. Les blindages vont à la terre par J2:12, **côté armoire seulement**.
- Câble de capteur plus fin que 5 mm : une épaisseur de gaine thermo dans le presse-étoupe.

## À acheter

Tout est dans la liste unique : [commande_conrad_21dec.md](../achats/commande_conrad_21dec.md). Prises, boîtier, bornes et câbles : **≈ 83.65 CHF**, sans la broche. Il faut un fer à souder.

## Broche : choix en attente

| Solution | Coût | Avantage | Limite |
|---|---|---|---|
| Prise Harting Han 6B sur l'armoire **(conseillé)** | 39.05 CHF | Se débranche en 2 secondes, terre en avance, blindage tenu dans le capot métal | Découpe rectangulaire |
| Câble continu, presse-étoupe M20 | 0 | Déjà acheté | Débrancher à la broche et sortir le câble des chaînes, ou dévisser dans l'armoire |

Harting : 1 = U, 2 = V, 3 = W, 5 = blindage, PE = vert-jaune. Le trou M20 est au centre de la découpe Harting : on peut commencer par le M20 et agrandir plus tard.

## Ce qui n'a pas besoin de prise

- **230 V** : le cordon C13 se retire de l'embase C14.
- **Pupitre** : câble fixe, enroulé autour de l'armoire. Une prise ajouterait 24 soudures dans la chaîne d'arrêt d'urgence.
- **Réseau et antenne** : le câble RJ45 se retire. Dévisser l'antenne avant le transport.

## Règles d'utilisation

1. **Ne jamais débrancher sous tension.** Q0 sur OFF, cordon 230 V retiré, attendre 5 min (ou le temps indiqué dans la notice du variateur).
2. **Terre de la machine** : débranchée en dernier, rebranchée en premier.
3. Étiqueter la fiche **et** l'embase.
4. Après rebranchement, avant le homing : approcher une pièce métallique de chaque capteur et vérifier qu'il réagit. Les capteurs sont NO : un capteur débranché ne se signale pas, et l'axe irait en butée. Même test pour le palpeur.
5. Avant la première mise sous tension : contrôle à l'ohmmètre, aucun pont entre les pôles, sauf J2:9 et J2:10 (GND).
