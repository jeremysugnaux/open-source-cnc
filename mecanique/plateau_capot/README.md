# Plateau de table et capot de protection

Rév. A, 8 déc. 2026. Plans : [`plan_plateau.png`](plan_plateau.png) / [`.svg`](plan_plateau.svg) et [`plan_capot.png`](plan_capot.png) / [`.svg`](plan_capot.svg). Générateur : [`sources/plateau_capot.py`](sources/plateau_capot.py) (changer `PX`, `PY`, `HC`, `MOT_Y`, `LOOP_Y`… puis `python3 plateau_capot.py`).

> **Rév. B du capot (9 déc.)** : variante en profilés **20×20 + plexi (PMMA)**, sans le plateau, chiffrée dans [`capot_20x20_pmma.md`](capot_20x20_pmma.md) (plan [`plan_capot_20.png`](plan_capot_20.png)). Résultat : ≈ 790–900 CHF livré, presque le même prix que le capot 30×30 ci-dessous (≈ 810 CHF sans le plateau).

> **Rév. C du capot (9 déc.)** : variante en **bois** (lattes épicéa rabotées 27/60 de la scierie Codourey à Romont) avec les vitres dans des **rainures fraisées par la CNC**, dans [`capot_bois.md`](capot_bois.md) (plan [`plan_capot_bois.png`](plan_capot_bois.png)). ≈ 620 CHF (≈ 510 en version budget, bois aux prix Fournier Bois), et la réponse à « faut-il un capot ? ».

Les pieds ne sont pas dessinés : jéjé a déjà des pieds en bois et les adapte au plateau. Le plan indique seulement où il faut des appuis.

![plateau](plan_plateau.png)

![capot](plan_capot.png)

## 1. Ce qui est proposé

- **Plateau 1200 (X) × 1350 (Y)**, en **2 × MDF 18 collés = 36 mm** (≈ 45 kg). Un seul panneau MDF 2800 × 2070 × 18 donne les 2 couches. Le MDF 25 est rare dans les magasins suisses (Hornbach CH s'arrête à 18 mm). Deux couches collées sont plus rigides et amortissent mieux.
- La CNC est posée directement sur le plateau et tenue par **6 équerres acier** sur la **face extérieure des profilés à plat 40×80**, rainure du haut, 30 mm au-dessus du plateau (vis M5 dans des écrous en T série 20, et M6 dans des inserts à visser du plateau). L'intérieur est couvert par le martyr ; à l'extérieur, la vis à billes Y et les flasques du portique passent au-dessus (voir `../bati_3d/`).
- **Capot** en profilés **30×30 rainure 8 type B** (Motedis), hauteur **650** au-dessus du plateau, posé sur tout le bord du plateau. Il se dépose en entier (8 cornières vissées dans des inserts M6).
  - Avant : **2 portes battantes** de 598 × 645, en applique, cadre 30×30, charnières alu, fermetures magnétiques et poignées. Toute la largeur s'ouvre pour poser un brut ou changer le martyr.
  - Panneaux de **4 mm vissés à l'extérieur** du cadre, avec une vis M6 tous les 200 à 250 mm, de grandes rondelles et des trous de Ø 8 pour la dilatation. C'est plus simple et plus tolérant que de glisser les panneaux dans les rainures, et un panneau se change sans démonter le cadre.
  - Toit en 2 panneaux sur une barre médiane, avec un trou de **Ø 110 pour le tuyau d'aspiration** (passe-câble à brosse ou membrane). Une **entrée d'air Ø 100** avec grille est prévue en bas du panneau arrière : sans entrée d'air, l'aspiration tire au travers des jeux des portes.
- **Passages de câbles** : 2 trous Ø 80 avec passe-câbles de bureau, à l'arrière gauche et à l'arrière droit, entre le capot et la machine. Les câbles descendent vers le coffret électrique sous la table ou à côté.

## 2. Matière des panneaux

| Où | Conseil | Pourquoi |
|---|---|---|
| Portes (V1) | **Polycarbonate massif clair 4 mm** | Il résiste au choc d'une fraise cassée. Le plexi (PMMA) casse net : à éviter devant l'opérateur. |
| Côtés (V2) | PC massif 4 mm (conseillé) ou PC alvéolaire | On regarde souvent par les côtés |
| Toit (V4) et arrière (V3) | PC alvéolaire 4,5 mm (Hornbach, 1500 × 700) | 10 fois moins cher. Il est translucide, pas transparent, et suffit pour l'arrière et le toit. Fermer les alvéoles avec du ruban alu. |

Tous les panneaux entrent dans une plaque alvéolaire de 1500 × 700. Commander ou couper les panneaux **après le montage du cadre**, d'après les cotes mesurées.

## 3. Hypothèses et cotes à mesurer

Cotes tirées du manuel (§ 1.4, fig. 2, mesurées à l'échelle) : emprise **942,5 (X) × 918 (Y)** sans moteurs, base **700 × 918**, hauteur ≈ 500.

1. **Côté de la chaîne principale Y** : d'après la fig. 2, elle est sur un **côté** de la machine (dans les 942,5), pas à l'arrière. Vue depuis l'avant (moteurs Y à l'arrière), elle serait **à gauche**. Si ta machine est montée en miroir, inverse le plan gauche/droite.
2. **Décalage de la base** dans l'emprise : ≈ 160 côté chaîne, ≈ 82,5 de l'autre côté (mesuré sur la figure). Les 6 inserts de la machine se percent **sur place**, la CNC posée.
3. **Dépassement des moteurs Y + connecteurs** à l'arrière : supposé 140. **Boucle de la chaîne Y** à l'avant, portique en fin de course : supposée 140. Il reste ≈ 46 de marge de chaque côté dans le capot. Si l'un de ces dépassements fait plus, augmente `PY` (le panneau MDF permet jusqu'à 1400).
4. **Hauteur** : CNC ≈ 500, capot 650, soit 620 libres sous le cadre haut. À contrôler avec Z en haut, la broche, la buse d'aspiration et la boucle de la chaîne du portique.
5. **Appuis du plateau** (tes pieds) : sous les deux profilés latéraux de la machine (X ≈ 329 et 949) et sur le tour, avec au plus ≈ 600 de portée libre. Le plateau de 36 mm tient seul entre ces appuis.
6. Différence avec la base alu de la PR #17 : elle supposait les moteurs **et** la chaîne à l'arrière, avec un plateau de 1100 × 1200. La fig. 2 montre la chaîne sur le côté et sa boucle qui dépasse à l'avant : d'où 1350 de profondeur ici.

## 4. Liste de coupe du capot (profilé 30×30 B rainure 8)

| Rep. | Longueur | Qté | Rôle |
|---|---|---|---|
| K1 | 1200 | 4 | longerons avant et arrière, cadres bas et haut |
| K2 | 1290 | 4 | côtés, cadres bas et haut (entre les K1) |
| K3 | 590 | 6 | montants (4 d'angle + 2 au milieu des côtés) |
| K4 | 1140 | 1 | barre de toit au milieu |
| P1 | 645 | 4 | portes : montants |
| P2 | 538 | 4 | portes : traverses (entre les P1) |

Total ≈ **19,4 m**, 23 pièces. Longueur maxi chez Motedis : 1980.

**Panneaux** : V1 598 × 645 × 2 ; V2 1350 × 650 × 2 ; V3 1200 × 650 × 1 (Ø 100 entrée d'air) ; V4 1200 × 675 × 2 (Ø 110 tuyau dans le toit arrière, centre X 600 / Y 805). Surface totale ≈ 4,9 m².

**Plateau** : 2 × MDF 18 de 1350 × 1200. Perçages : 6 inserts M6 pour la CNC (X 389 / 889 ; Y 387 / 677 / 964, positions définitives sur place), 8 inserts M6 pour le capot (voir le plan), 2 trous Ø 80.

## 5. Liste d'achat (prix relevés le 8 déc. 2026, à vérifier au panier)

| Article | Où | Prix unitaire | Qté | Total estimé (CHF) |
|---|---|---|---|---|
| MDF brut 2800 × 2070 × 18, coupe en 2 × 1350 × 1200 | [Hornbach.ch](https://www.hornbach.ch/shop/MDF-roh-2800x2070x18-mm/5962314/artikel.html) (retrait en magasin) | 112.00 | 1 | ≈ 115 (avec la coupe) |
| Colle à bois D3 1 kg, vernis ou peinture pour le MDF | Hornbach / Jumbo / Bauhaus | | | ≈ 40 |
| Profilé 30×30 type B rainure 8, coupé | [motedis.ch](https://www.motedis.ch/fr/Profile-aluminium-30x30-Type-B-rainure-8) | 7.74–8.46 /m | 19,4 m | ≈ 165 |
| Cornière d'angle 30 B rainure 8 avec cache | [motedis.ch](https://www.motedis.ch/fr/Corniere-dangles-30-B-Type-rainure-8) | dès 1.55 | 68 | ≈ 105 |
| Écrou marteau M6 rainure 8 B | [motedis.ch](https://www.motedis.ch/fr/Ecrous-a-tete-marteau-R8-B-Typ-M6) | dès 0.07 | 260 | ≈ 18 |
| Charnière légère alu pour profilé 30×30 + kits de fixation | [charnière](https://www.motedis.ch/fr/Charniere-legere-en-aluminium-pour-profile-30x30), [kit](https://www.motedis.ch/fr/Kit-de-fixation-moitie-de-charniere-legere-B-Type-I-Type/30-N8-B-Typ) | 2.27 + 2 × 1.13 | 4 | ≈ 18 |
| Fermeture magnétique | [motedis.ch](https://www.motedis.ch/fr/Fermeture-magnetique) | 0.55 | 4 | ≈ 2 |
| Port Motedis CH (palier 169–566 CHF : 34.02 + emballage 3.40 par colis + export 22.68) + TVA 8,1 % + dédouanement | [conditions](https://www.motedis.ch/fr/cout-de-livraison:_:1.html) | | | ≈ 90–100 |
| PC massif clair 4 mm, coupé sur mesure : portes + côtés (2,5 m²) | [faserplast.ch](https://faserplast.ch/platten/pc-platte) (port offert dès 50 CHF) | dès 119 /m² | 2,5 m² | ≈ 300 |
| PC alvéolaire clair 1500 × 700 × 4,5 : toit + arrière | [Hornbach.ch](https://www.hornbach.ch/de/p/precit-polycarbonat-hohlkammerplatte-stegplatte-klar-1500-x-700-x-4-5mm/7413747/) | 10.90 | 3 | ≈ 33 |
| Vis M6×12 ISO 7380 (≈ 110) et M6×12 DIN 912 (≈ 140), rondelles DIN 9021 M6 (≈ 110), M6×16 (14) | quincaillerie ou Motedis | | | ≈ 50 |
| Inserts à visser M6 pour bois (14), 6 équerres acier ≈ 40×40 + vis M5×10 + écrous en T M5 série 20 | quincaillerie | | | ≈ 30 |
| 2 passe-câbles de bureau Ø 80, passe-câble à brosse ou membrane Ø 110, grille Ø 100, 2 poignées | quincaillerie / Galaxus | | | ≈ 40 |
| **Total (portes et côtés en PC massif)** | | | | **≈ 1'000–1'050 CHF** |

**Pour économiser** :
- Côtés en PC alvéolaire aussi (2 plaques Hornbach de plus) : le PC massif ne reste que sur les portes (0,8 m² ≈ 92). Économie ≈ −190 CHF, total ≈ 820–860 CHF.
- Plateau seul, sans capot : ≈ 200 CHF (MDF, colle, vernis, inserts, équerres, passe-câbles).

## 6. Ordre de montage

1. Coller les 2 MDF, poncer les arêtes, vernir toutes les faces et les chants.
2. Poser le plateau sur les pieds, le mettre de niveau, percer les 2 trous Ø 80.
3. Poser la CNC (avant = côté de la boucle de la chaîne), la centrer, pointer les 6 équerres, percer, visser les inserts, fixer.
4. Monter le cadre du capot à plat (cadre bas, puis montants, puis cadre haut). Vérifier les diagonales, poser la barre de toit, visser le cadre bas au plateau (8 cornières + inserts).
5. Monter les portes et les régler, puis **mesurer les ouvertures réelles** et commander ou couper les panneaux.
6. Visser les panneaux. Ajouter l'arrêt d'urgence sur un montant avant (bien accessible), le tuyau d'aspiration et, en option, un contact de porte sur l'entrée « feed hold » de la PiBot et un ruban LED 24 V dans la rainure du cadre haut.

**Sécurité** : le capot ne remplace pas l'arrêt d'urgence. Ne pas ouvrir les portes broche en marche. Le PC massif retient les copeaux et une fraise cassée, pas une pièce mal bridée qui part à pleine vitesse.
