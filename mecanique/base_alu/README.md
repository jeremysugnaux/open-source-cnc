# Base (établi) en profilés alu pour la CNC

Rév. A, 8 déc. 2026. Plan : [`plan_base_alu.png`](plan_base_alu.png) / [`plan_base_alu.svg`](plan_base_alu.svg). Générateur : [`sources/base_alu.py`](sources/base_alu.py) (changer `H`, `L`, `W`… puis relancer `python3 base_alu.py`).

![plan](plan_base_alu.png)

## 1. Alu extrudé ou bois ?

| Critère | Cadre alu 40×80 rainure 8 | Établi bois massif (KVH / multiplex) |
|---|---|---|
| Rigidité | Très bonne si assemblé avec des longerons de 80 en haut et en bas | Très bonne si sections généreuses (80×80, plateau ≥ 40 mm) |
| Masse / amortissement | Cadre léger (≈ 45 kg) : **il faut un plateau lourd et du lest** | Lourd d'origine, amortit bien |
| Stabilité dans le temps | Ne bouge pas avec l'humidité, reste d'équerre | Le bois travaille un peu (atelier, garage) |
| Modularité | Rainures partout : capot, aspiration, support écran, chaîne, coffret, accessoires | Il faut visser / percer |
| Montage | Coupes faites par le fournisseur, assemblage à la clé, démontable | Sciage + équerrage soi-même |
| Prix (estimé) | **≈ 900–1000 CHF** livré, plateaux compris | ≈ 200–300 CHF |

**Avis** : c'est une bonne option si tu veux une base propre, démontable et évolutive (caisson, aspiration, écran sur bras), dans le même esprit que la machine. Pour la seule rigidité, un établi bois bien fait fait aussi bien pour environ un tiers du prix. Le point faible de l'alu est la légèreté : le plan ci-dessous le compense avec un **plateau MDF 25 mm** (≈ 24 kg, il amortit) et une **étagère basse prévue pour 50–100 kg de lest** (dalles béton ou sacs de sable).

## 2. Hypothèses (à vérifier)

- **Hauteur** : dessus du plateau à **900 mm** → martyr à ≈ 970 mm (travail debout, taille moyenne). Pour changer : `H` dans le script (les pieds A = H − 85).
- **Emprise machine** : base 700 × 918 (profilés 40×80 à plat à ±270…350 du centre, plaques d'extrémité comprises), portique 942,5, hauteur ≈ 500 (manuel § 1.4). La CNC est posée à 60 mm du bord avant.
- **Moteurs Y et chaîne** : supposés à l'arrière (≈ 180 mm derrière la base). Le plateau de 1200 laisse 222 mm. À confirmer sur la machine montée.
- **Coffret** : Schneider Spacial S3D 500 × 500 × 250 (décidé le 6 déc.), sous le plateau, porte vers le côté droit, il dépasse de 30 mm du cadre. Ventilo (bas) et Q0/grille (haut) sur les flancs : 270 mm libres de chaque côté.
- **Masse totale** estimée : cadre ≈ 45 kg + plateaux ≈ 40 kg + CNC ≈ 55 kg + coffret ≈ 20 kg ≈ 160 kg, plus le lest. Pieds M8 ≈ 40–60 kg chacun : OK.
- **Flèche d'un sommier D** (40×80L, portée 1120, 300 N au milieu, I ≈ 70 cm⁴ supposé) ≈ 0,2 mm, et le sommier droit est en plus soutenu par les montants H.

## 3. Principe

- 4 pieds **A** 40×80, cadre haut **B/C** et cadre bas **E/F** en 40×80 posés de chant (80 de haut) : c'est ce qui donne la rigidité contre le balancement.
- 2 **sommiers D** sous les deux profilés à plat de la machine : la CNC repose sur l'alu à travers le plateau, pas sur le MDF seul.
- Plateau MDF 25 (ou multiplex 27) 1100 × 1200 vissé sur B, C et D. Les deux panneaux (dessus + étagère) servent aussi de contreventement horizontal.
- Étagère MDF 19 sur F, E (gauche) et les supports **G** ; elle s'arrête à X = 860 pour laisser passer les câbles sous le coffret.
- 2 **montants H** sous le sommier droit portent le coffret (4 vis M6 dans le fond, ou pattes murales Schneider).
- La CNC est tenue par 6 équerres acier : M5 dans des écrous en T série 20 de la machine, M6 dans des écrous à frapper du plateau. **Glisser 6 écrous M5 dans la rainure extérieure basse des 40×80 à plat avant de fermer le cadre machine (MP-001/002).**

## 4. Liste de coupe

| Rep. | Profilé | Longueur | Qté | Rôle |
|---|---|---|---|---|
| A | 40×80L type I rainure 8 | 815 | 4 | pieds (taraudage M8 en bout, côté sol, 1 noyau) |
| B | 40×80L type I rainure 8 | 1040 | 2 | longerons hauts |
| C | 40×80L type I rainure 8 | 1020 | 2 | traverses hautes |
| D | 40×80L type I rainure 8 | 1120 | 2 | sommiers sous la CNC (axes à X 240 et 860) |
| E | 40×80L type I rainure 8 | 1040 | 2 | longerons bas |
| F | 40×80L type I rainure 8 | 1020 | 2 | traverses basses |
| G | 40×40L type I rainure 8 | 1120 | 2 | supports d'étagère (axes X 240 et 860) |
| H | 40×40L type I rainure 8 | 655 | 2 | montants du coffret (axes Y 450 et 750) |

Total : 40×80L = 13,74 m ; 40×40L = 3,55 m. Panneaux : MDF 25 1100 × 1200 ; MDF 19 860 × 1200 avec encoches 40 × 80 (2 pieds de gauche) et 20 × 40 (montants H).

## 5. Visserie et assemblage

| Article | Qté | Usage |
|---|---|---|
| Cornière d'angle 40 rainure 8 type I (avec cache) | 50 (48 + 2) | 2 par extrémité de 40×80 (B, C, D, E, F), 1 par extrémité de G et H |
| Vis M8×16 (ISO 4762 ou 7380) + rondelle | 100 | cornières |
| Écrou à guidage rainure 8 type I M8 | 100 | cornières |
| Écrou à guidage rainure 8 type I M6 | 40 | plateau, étagère, coffret |
| Vis fraisée M6×40 (plateau) / M6×30 (étagère) | 16 / 10 | panneaux |
| Vis M6×16 + rondelles d'étanchéité | 4 | fond du coffret → montants H |
| Pied rotule : base Ø90 série 15 + tige M8 + patin 90 | 4 | réglage ±15 |
| Équerre acier zinguée ≈ 40×40×40 + M5×10 + écrou en T M5 série 20 + M6×20 + écrou à frapper M6 | 6 | CNC → plateau |

Ordre conseillé : 2 cadres latéraux (A + B + E) → traverses C, F → sommiers D et supports G → mesurer les diagonales (écart < 1 mm) → serrer → montants H → plateau → mise à niveau au niveau à bulle sur le plateau → étagère + lest → CNC → coffret. Frein-filet moyen (Loctite 243) sur les cornières une fois tout d'équerre.

## 6. Liste d'achat (prix relevés le 8 déc. 2026, à vérifier au panier)

Fournisseur proposé : **Motedis.ch** (prix en CHF, coupe à la longueur, livraison en Suisse ; prix affichés « incl. 0 % TVA » : la TVA suisse 8,1 % et les frais de dédouanement du transporteur s'ajoutent).

| Article | Lien | Prix unitaire | Qté | Total estimé |
|---|---|---|---|---|
| Profilé 40×80L type I rainure 8, coupé | [motedis.ch](https://www.motedis.ch/fr/Profile-aluminium-40x80L-Type-I-rainure-8) | ≈ 27.7 CHF/m (1040 mm = 28.85) | 13,74 m (16 pièces) | ≈ 381 |
| Taraudage M8 en bout (pieds) | option « usinage » sur la page du profilé | à voir | 4 | ≈ 8 (estimé) |
| Profilé 40×40L type I rainure 8, coupé | [motedis.ch](https://www.motedis.ch/fr/Profile-aluminium-40x40L-Type-I-rainure-8) | dès 14.73 CHF/m | 3,55 m (4 pièces) | ≈ 55 |
| Cornière d'angle 40 rainure 8 I avec cache | [motedis.ch](https://www.motedis.ch/fr/Corniere-dangles-40-Rainure-8-I-Typ-avec-cache-ronde) | dès 3.00 | 50 | ≈ 150 |
| Écrou à guidage rainure 8 I M8 | [motedis.ch](https://www.motedis.ch/fr/Ecrou-avec-guidage-rainure-8-I-Type-M8) | dès 0.12 | 100 | ≈ 12 |
| Écrou à guidage rainure 8 I M6 | [motedis.ch](https://www.motedis.ch/fr/Ecrou-avec-guidage-rainure-8-I-Type-M6) | dès 0.12 | 40 | ≈ 5 |
| Base Ø90 série 15 + tige M8×80 série 15 + patin 90 | [base](https://www.motedis.ch/fr/Base-90-pour-pied-reglable-PA-Series-15), [tige](https://www.motedis.ch/fr/Tige-filetee-M8x80-pour-pieds-a-rotule-acier-serie-15), [patin](https://www.motedis.ch/fr/Plaque-antiderapante-90-pour-pieds-reglable-Serie-15) | 1.06 + 1.54 + 1.42 | 4 | ≈ 16 |
| Vis M8×16, rondelles, vis M6, équerres CNC, écrous à frapper | quincaillerie (Jumbo, Hornbach, Bauhaus) ou Motedis | | | ≈ 50 |
| MDF 25 1100×1200 + MDF 19 860×1200, coupe en magasin | Jumbo / Hornbach / Bauhaus | | 2 | ≈ 80–110 |
| Port Motedis CH (palier 565–1133 CHF : 56.69 + emballage 3.40 par colis de 25 kg + export 22.68) | [conditions](https://www.motedis.ch/fr/cout-de-livraison:_:1.html) | | | ≈ 86 |
| TVA 8,1 % à l'import + frais de dédouanement du transporteur (livraison DAP) | | | | ≈ 75–85 (estimé) |
| **Total** | | | | **≈ 900–1000 CHF** |

Lest (non compté) : 4 à 6 dalles béton 40×40 (≈ 4 CHF pièce en magasin de bricolage).

**Pour économiser** : traverses et longerons bas E/F en 40×40L (≈ −50 CHF, un peu moins rigide), équerres cubiques 40-2D à 2.55 au lieu des cornières (≈ −20 CHF). Le gros du prix reste le profilé.

## 7. Plaques alu pour les premières pièces (même commande)

Motedis ne vend pas de 6061 en plaque, mais de la **fonte laminée EN AW-5083 « feinstgefräst »** (surfacée fine, filmée, épaisseur −0,1/+0,18) : stable, plane, très bien pour débuter. Seulement en longueurs standard (40, 80, 120, 200, **245**, 490… mm), pas de coupe libre. Prix au mètre hors TVA relevés le 8 déc. :

| Plaque | Prix/m | 200 × 245 (estimé) |
|---|---|---|
| [6 × 200](https://www.motedis.ch/fr/6x200mm-fraisage-fin-et-lamine) | 89.90 | ≈ 22 CHF |
| [10 × 200](https://www.motedis.ch/fr/10x200-mm-fraisage-fin-et-lamine) | 117.99 | ≈ 29 CHF |
| 6 × 120 / 10 × 120 (chutes pour essais) | 54.21 / 70.75 | ≈ 13 / 17 CHF |

Ajoutées à la commande des profilés, elles ne changent pas le palier de port.

## 8. À vérifier avant de commander

1. Hauteur de travail voulue (900 par défaut).
2. Côté des moteurs Y et sortie des chaînes sur la machine montée.
3. Compatibilité tige M8 / base série 15 sur la page Motedis (les pieds sont vendus en pièces séparées).
4. Fixation du coffret : vis à travers le fond ou pattes murales Schneider (vérifier que les goujons de la plaque de montage ne gênent pas).
5. Frais de port et TVA réels au panier Motedis.
