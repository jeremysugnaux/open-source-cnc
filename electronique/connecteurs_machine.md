# Prises entre l'armoire et la machine

But : pouvoir séparer la machine de l'armoire pour la déplacer. Proposition du 22 déc. 2026, basée sur le schéma rév. I. Le schéma et le plan d'implantation ne sont pas encore modifiés.

## Principe

- Les **embases** sont sur la plaque passe-câbles, sous l'armoire. Les **fiches** sont au bout des câbles de la machine.
- Une prise par câble : chaque câble garde son serre-câble, et une panne se trouve vite. Un seul gros connecteur demanderait de faire entrer une quinzaine de câbles dans un même capot.
- Le nombre de pôles change selon la fonction (2, 3, 5, 6) : pas de confusion entre 36 V, capteurs, palpeur et signaux.
- Côté armoire, contacts **femelles** : aucune broche sous tension accessible.

## Repérage et brochage

| Prise | Câble | Pôles | Brochage |
|---|---|---|---|
| XP-X, XP-Y1, XP-Y2, XP-Z | 36 V moteurs, 2 × 1 mm², Ø 6,6 | 2 | 1 = +36 · 2 = 0V36 |
| XS-X, XS-Y1, XS-Y2, XS-Z | Signaux moteurs, 5 × 0,34 blindé, Ø 6,8 | 6 | 1 = PUL · 2 = DIR · 3 = ENA · 4 = GND · 5 = ALM · 6 = blindage |
| XB1 … XB6 | Capteurs IWF12 | 3 | 1 = +24 (brun) · 2 = 0 V (bleu) · 3 = signal (noir) |
| XB7 | Palpeur | 5 | 1 = IN7 · 2 = GND IN · 3 à 5 libres |
| XM1 | Broche, 4G1 blindé, Ø 7,5 | 6 + PE | 1 = U · 2 = V · 3 = W · 4 libre · 5 = blindage · 6 libre · PE = vert-jaune |
| Goujon PE | Terre de la machine (X1:PE7) | boulon M6 | cosse à œillet + rondelle éventail, métal gratté |

Blindages : reliés à la terre côté armoire seulement pour les signaux moteurs. Pour la broche, garder la reprise prévue au variateur. Raccords de blindage de 3 cm au plus.

## Liste d'achat (Conrad, prix et stock lus le 22 déc., livraison annoncée le 30 déc.)

| ☐ | Article | N° Conrad | Qté | Prix | Total |
|---|---|---|---|---|---|
| ☐ | Fiche mâle 2 pôles Weipu SP1310/P2I (13 A, câble 4–6,5 mm) | [734415](https://www.conrad.ch/fr/p/734415.html) | 4 | 3.35 | 13.40 |
| ☐ | Embase femelle 2 pôles SP1312/S2 | [736273](https://www.conrad.ch/fr/p/736273.html) | 4 | 3.35 | 13.40 |
| ☐ | Fiche mâle 6 pôles SP1310/P6II (5 A, câble 5–8 mm) | [734661](https://www.conrad.ch/fr/p/734661.html) | 4 | 3.80 | 15.20 |
| ☐ | Embase femelle 6 pôles SP1312/S6 | [736381](https://www.conrad.ch/fr/p/736381.html) | 4 | 3.80 | 15.20 |
| ☐ | Fiche mâle 3 pôles SP1310/P3I (câble 4–6,5 mm) | [734468](https://www.conrad.ch/fr/p/734468.html) | 6 | 3.35 | 20.10 |
| ☐ | Embase femelle 3 pôles SP1312/S3 | [736300](https://www.conrad.ch/fr/p/736300.html) | 6 | 3.35 | 20.10 |
| ☐ | Fiche mâle 5 pôles SP1310/P5I (palpeur) | [734570](https://www.conrad.ch/fr/p/734570.html) | 1 | 3.80 | 3.80 |
| ☐ | Embase femelle 5 pôles SP1312/S5 | [736355](https://www.conrad.ch/fr/p/736355.html) | 1 | 3.80 | 3.80 |
| ☐ | Capuchon d'embase SP1311/12 | [736518](https://www.conrad.ch/fr/p/736518.html) | 15 | 0.45 | 6.75 |
| ☐ | Capuchon de fiche SP1310 type I (2, 3 et 5 pôles) | [736459](https://www.conrad.ch/fr/p/736459.html) | 11 | 0.35 | 3.85 |
| ☐ | Capuchon de fiche SP1310 type II (6 pôles), minimum 5 | [736485](https://www.conrad.ch/fr/p/736485.html) | 5 | 0.35 | 1.75 |
| ☐ | Broche : embase métal Harting Han 6B, 1 levier | [741480](https://www.conrad.ch/fr/p/741480.html) | 1 | 12.95 | 12.95 |
| ☐ | Broche : capot métal Han 6B, sortie droite M20 | [743000](https://www.conrad.ch/fr/p/743000.html) | 1 | 12.95 | 12.95 |
| ☐ | Broche : insert **femelle** Han E 6 + PE, à vis (côté armoire) | [741466](https://www.conrad.ch/fr/p/741466.html) | 1 | 6.70 | 6.70 |
| ☐ | Broche : insert **mâle** Han E 6 + PE, à vis, 16 A 500 V (côté machine) | [741454](https://www.conrad.ch/fr/p/741454.html) | 1 | 6.45 | 6.45 |

**Total ≈ 156.40 CHF** : petites prises et capuchons 117.35, prise de broche 39.05.

Déjà là : presse-étoupe CEM M20 (il va sur le capot de la broche), cosses M6 et rondelles éventail. Il faut un fer à souder pour les petites prises ; celle de la broche est à vis.

## Ce qui n'a pas besoin de prise

- **230 V** : le cordon C13 se retire déjà de l'embase C14.
- **Pupitre** : câble fixe, enroulé autour de l'armoire. Option : 12 pôles Weipu SP21, fiche [736847](https://www.conrad.ch/fr/p/736847.html) + embase [739088](https://www.conrad.ch/fr/p/739088.html), 2 × 5.30. Pas conseillé : 24 soudures de plus dans la chaîne d'arrêt d'urgence, et les 12 contacts sont tous pris.
- **Réseau et antenne** : le câble RJ45 se retire. Dévisser l'antenne avant le transport.

## Perçage de la plaque passe-câbles

- Petites prises : Ø **13** (et non 16,2 comme pour les presse-étoupes M16). Entraxe 30 mm inchangé.
- Trous déjà percés à 16,2 : visser par-dessus une plaque de 2 mm percée à Ø 13.
- Broche : découpe rectangulaire selon le plan de l'embase Han 6B. À tracer avec la pièce en main.
- Presse-étoupe M20 du pupitre : inchangé. Les 15 M16 ne servent plus pour ces câbles.

## Points à vérifier

- Le câble 36 V fait 6,6 mm selon Conrad, la fiche serre jusqu'à 6,5 mm. La gaine souple devrait passer : **mesurer au pied à coulisse avant de commander**.
- Diamètre du câble des capteurs : au moins 4 mm, sinon une épaisseur de gaine thermo.
- Longueurs : le câble intérieur se coupe dans la même longueur. Compter 20 cm de plus par câble.

## Règles d'utilisation

1. **Ne jamais débrancher sous tension.** Q0 sur OFF, cordon 230 V retiré, attendre que l'écran du variateur soit éteint, puis le temps de décharge indiqué dans sa notice.
2. **Terre de la machine** : débranchée en dernier, rebranchée en premier.
3. Étiqueter la fiche **et** l'embase. Deux moteurs croisés = l'axe part au mauvais endroit.
4. Après rebranchement, avant le homing : approcher une pièce métallique de chaque capteur et vérifier qu'il réagit. Les capteurs sont NO : un capteur débranché ne se signale pas, et l'axe irait en butée. Même test pour le palpeur.
