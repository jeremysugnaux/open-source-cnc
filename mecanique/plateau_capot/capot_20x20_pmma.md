# Capot rév. B : profilés 20×20 + plexi (PMMA)

9 déc. 2026. Variante du capot de la rév. A (30×30 + polycarbonate, voir [README](README.md)). **Le plateau n'est pas compris** : jéjé a déjà le sien. Le capot garde les mêmes cotes extérieures, **1200 (X) × 1350 (Y) × 650**, parce qu'elles viennent de l'emprise de la machine (portique, chaîne Y, moteurs). Si ton plateau a d'autres cotes, change `PX` / `PY` dans [`sources/plateau_capot.py`](sources/plateau_capot.py) et relance le script.

Plan : [`plan_capot_20.png`](plan_capot_20.png) / [`.svg`](plan_capot_20.svg).

![capot 20x20](plan_capot_20.png)

## 1. Résultat en bref

| Variante | Total capot livré CH (≈) |
|---|---|
| Rév. A actuelle : 30×30, PC massif portes + côtés, PC alvéolaire toit + arrière | **≈ 810 CHF** |
| Rév. A économique : PC massif seulement sur les portes | ≈ 620 CHF |
| **Rév. B, tout en PMMA 4 mm** | **≈ 900 CHF** |
| **Rév. B, tout en PMMA 3 mm** | **≈ 790 CHF** |
| **Rév. B conseillée : portes PC 4 mm, reste PMMA 3 mm** | **≈ 835 CHF** |
| Rév. B budget : cornières 2020 AliExpress, portes PC 4, côtés PMMA 3, toit + arrière PC alvéolaire | ≈ 550–600 CHF |

**Le 20×20 n'est presque pas moins cher que le 30×30.** Le profilé coûte bien moitié moins (≈ 87 au lieu de ≈ 165 CHF), mais la cornière 20 de Motedis coûte 2.94 contre 1.55 pour la cornière 30, et il en faut une cinquantaine. Le plexi n'est pas moins cher non plus que le mélange PC massif + PC alvéolaire de la rév. A. Les vraies économies viennent des **cornières AliExpress** (−≈ 140 CHF) et du **PC alvéolaire** sur le toit et l'arrière (−≈ 110 CHF).

## 2. Rigidité du 20×20

Le 20×20 suffit pour ce capot. Il ne porte que son poids et les panneaux, et il ne touche pas la machine.

- Moment d'inertie ≈ 0,7 cm⁴ (valeur typique d'un 20×20 type B ; Motedis ne l'affiche pas), contre ≈ 2,9 cm⁴ en 30×30 : environ **4 fois plus souple**.
- **Longeron avant haut** (1200 de portée libre au-dessus des portes) : il porte un quart du toit en PMMA 4 (≈ 1,9 kg) et son poids. Flèche calculée **≈ 1 mm** (≈ 0,3 mm en 30×30).
- **Barre de toit K4** (1160) : elle porte la moitié du toit. Flèche **≈ 1,7 mm**.
- Une charge de 5 kg posée au milieu du longeron avant fait ≈ 3,6 mm de flèche, sans déformation permanente (≈ 21 MPa dans l'alu). Le capot n'est pas fait pour qu'on s'appuie dessus.
- Le cadre seul en 20×20 se déforme facilement en losange. Les panneaux vissés tous les 200 mm le **contreventent** : une fois fermé, il devient rigide. Il faut donc visser tous les panneaux, y compris l'arrière et le toit.
- Portes : cadre 20×20 + PMMA 4 ≈ 2,8 kg chacune (≈ 3,3 kg en PC). Deux charnières alu par porte suffisent.

À éviter : poser des choses sur le toit, et **suspendre le tuyau d'aspiration au toit**. Accroche-le au mur, au plafond ou à une potence, et laisse-le seulement traverser le passe-câble à brosse Ø 110.

## 3. Le plexi (PMMA) : où oui, où non

- **Côtés, arrière, toit : oui.** C'est plus clair et plus rigide que le PC, et ça se raye moins.
- **Portes : PC massif 4 mm conseillé.** Le PMMA casse net si une fraise se brise ou si un copeau part fort, et les éclats partent vers l'opérateur. Le PC plie sans casser. Cela coûte ≈ 45 CHF de plus que le PMMA 3 sur les deux portes.
- **3 ou 4 mm ?** 3 mm suffit pour les côtés et l'arrière (panneaux tenus tous les 200 mm, avec un montant au milieu des côtés). Pour le toit (portée ≈ 650 sans appui), **4 mm** fléchit moins. Le prix ci-dessus « tout 3 mm » met aussi le toit en 3 mm.
- Perçage : foret pour plastique ou foret étagé, vitesse lente, sans appuyer fort, la plaque posée sur une planche. Trous **Ø 8 pour des vis M5** : le PMMA se dilate d'environ 2 mm sur 1350 mm pour 20 °C d'écart. Le trou est à 10 mm du bord (axe de la rainure du 20×20) : c'est juste, alors percer lentement. Ne pas serrer à bloc, et utiliser de grandes rondelles M5 (DIN 9021).

## 4. Liste de coupe (profilé 20×20 B rainure 6, Motedis)

| Rep. | Longueur | Qté | Rôle |
|---|---|---|---|
| K1 | 1200 | 4 | longerons avant et arrière, cadres bas et haut |
| K2 | 1310 | 4 | côtés, cadres bas et haut (entre les K1) |
| K3 | 610 | 6 | montants (4 d'angle + 2 au milieu des côtés) |
| K4 | 1160 | 1 | barre de toit au milieu |
| P1 | 645 | 4 | portes : montants |
| P2 | 558 | 4 | portes : traverses (entre les P1) |

Total **19,7 m**, 23 pièces, toutes plus courtes que 1980 (longueur maxi Motedis).

**Panneaux** (à faire couper **après** le montage du cadre, d'après les cotes mesurées) : V1 598 × 645 × 2 (portes) ; V2 1350 × 650 × 2 (côtés) ; V3 1200 × 650 × 1 (arrière, Ø 100 pour la grille d'air) ; V4 1200 × 675 × 2 (toit, Ø 110 pour le tuyau dans le toit arrière, centre X 600 / Y 805). Surface **4,93 m²**. Le plus grand panneau (1350 × 650) passe dans la coupe maxi de material-shop.ch (1500 × 1000).

## 5. Liste d'achat (prix relevés le 9 déc. 2026, à vérifier au panier)

### Motedis.ch (prix « 0 % TVA » : TVA CH et dédouanement à payer à la livraison)

| Article | Prix unitaire | Qté | Total (CHF) |
|---|---|---|---|
| [Profilé 20×20 B rainure 6](https://www.motedis.ch/fr/Profile-aluminium-20x20-Type-B-rainure-6), coupé sur mesure (relevé : 1310 mm = 5.77) | 4.40 /m | 19,7 m | 87 |
| [Cornière d'angle 20 B rainure 6](https://www.motedis.ch/fr/Corniere-dangles-20-B-Type-rainure-6) : 24 aux montants, 8 aux coins des cadres, 4 à la barre de toit, 8 aux portes, 8 pour fixer le capot au plateau | 2.94 | 52 | 153 |
| [Écrou marteau M5 rainure 6 B](https://www.motedis.ch/fr/Ecrou-a-tete-marteau-B-Type-rainure-6-M5) : ≈ 100 pour les cornières, ≈ 130 pour les panneaux, le reste pour charnières, aimants, poignées | 0.08 | 250 | 20 |
| [Charnière légère alu 20×20](https://www.motedis.ch/fr/Charniere-legere-en-aluminium-pour-profile-20x20) | 1.59 | 4 | 6 |
| [Kit de fixation de demi-charnière, rainure 6 B](https://www.motedis.ch/fr/Kit-fixation-moitie-de-charniere-rainure-5-I-Type-rainure-6-B-Type/Nut-6-B-Typ-leicht) | 1.09 | 8 | 9 |
| [Loquet magnétique 20](https://www.motedis.ch/fr/Loquet-magnetique-20) (haut + bas de chaque porte) | 0.86 | 4 | 3 |
| Port CH (palier 169–566 CHF : 34.02 + emballage 3.40 + export 22.68 + surlongueur 4.54 au-delà de 1150 mm) | | | 65 |
| TVA 8,1 % à l'import + frais de dédouanement du transporteur (estimés) | | | ≈ 45 |
| **Sous-total Motedis livré** | | | **≈ 390** |

### Visserie et accessoires (quincaillerie, Galaxus ou Motedis)

| Article | Qté | Total (CHF) |
|---|---|---|
| Vis M5×10 DIN 912 (cornières) | ≈ 100 | ≈ 10 |
| Vis M5×12 ISO 7380 tête bombée + rondelles larges DIN 9021 M5 (panneaux) | ≈ 130 + 130 | ≈ 25 |
| Vis à bois 5×30 (8 cornières dans le plateau) | 8 | ≈ 2 |
| 2 poignées, passe-câble à brosse Ø 110, grille d'aération Ø 100 | | ≈ 30 |
| **Sous-total** | | **≈ 70** |

### Panneaux

PMMA : [PLEXIGLAS XT clair, coupe sur mesure, material-shop.ch](https://material-shop.ch/plexiglas-acrylglas/platten-plexiglas/farblos-plexiglas/plexiglas-xt-allround-farblos-0a000/), TVA comprise : **3 mm 58.80 CHF/m²**, **4 mm 78.30 CHF/m²** (5 mm 97.90). Coupe maxi 1500 × 1000, commande coupée minimum 45 CHF, port en colis encombrant 39.50 jusqu'à 25 kg (69 jusqu'à 50 kg). Pour comparer, faserplast.ch vend le Plexiglas coupé 3 mm à 99 CHF/m² et le **PC massif 4 mm coupé à 119 CHF/m²** (port offert dès 50 CHF).

| Variante de panneaux | Détail | Total (CHF) |
|---|---|---|
| Tout PMMA 4 mm | 4,93 m² × 78.30 + port ≈ 23 kg | ≈ 440 |
| Tout PMMA 3 mm | 4,93 m² × 58.80 + port ≈ 18 kg | ≈ 330 |
| **Conseillée : portes PC 4 mm, reste PMMA 3 mm** | 0,77 m² × 119 (faserplast) + 4,16 m² × 58.80 + port | **≈ 375** |
| Budget : portes PC 4, côtés PMMA 3, toit + arrière PC alvéolaire | 92 + 1,76 m² × 58.80 + port + 3 plaques [Hornbach 1500 × 700 × 4,5](https://www.hornbach.ch/de/p/precit-polycarbonat-hohlkammerplatte-stegplatte-klar-1500-x-700-x-4-5mm/7413747/) à 10.90 | ≈ 265 |

### Totaux

| | Motedis | Visserie | Panneaux | **Total** |
|---|---|---|---|---|
| Tout PMMA 4 mm | 390 | 70 | 440 | **≈ 900** |
| Tout PMMA 3 mm | 390 | 70 | 330 | **≈ 790** |
| **Conseillée (portes PC)** | 390 | 70 | 375 | **≈ 835** |
| Budget (cornières AliExpress + PC alvéolaire) | ≈ 195 (sans cornières, palier de port ≤ 169 CHF) + ≈ 15 AliExpress | 70 | 265 | **≈ 550–600** |

Cornières AliExpress : les équerres « 2020 » vendues avec écrous en T vont dans la rainure de 6 du 20×20 type B. Compter 50–60 pièces pour ≈ 15 CHF, avec 2 à 4 semaines de délai.

## 6. Ce qui change par rapport à la rév. A

- Profilé 20×20 B rainure 6 au lieu de 30×30 B rainure 8, vis et écrous **M5** au lieu de M6.
- Montants 610 au lieu de 590, côtés 1310 au lieu de 1290, barre de toit 1160, traverses de porte 558. Les cotes extérieures et les panneaux ne changent pas.
- Le capot se fixe au plateau par 8 cornières 20 et des **vis à bois 5×30** (plus besoin d'inserts M6 dans ton plateau).
- Ordre de montage identique (README § 6, étapes 4 à 6).
