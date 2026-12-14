# Option : graissage centralisé et micro-brouillard (14 déc. 2026)

Amélioration **future**, rien n'est commandé. Tout est **hors total** de la liste d'achat v2.
Prix relevés le 14 déc. 2026, livrés en Suisse. Pour AliExpress, c'est le prix « dès » de l'annonce : la variante choisie (tension, nombre de voies, filetage) peut coûter plus cher.

| Fichier | Contenu |
|---|---|
| `plan_graissage.png` / `.svg` | Arborescence des tuyaux : pompe → D1 (portique) → D2 (chariot), 16 points |
| `schema_option_lubrification.png` / `.svg` | Pilotage depuis l'armoire, en pointillés : sorties PiBot M7/M8, électrovanne 24 V, relais, pompe 230 V après K1 |
| `sources/schemas.py` | Générateur des deux SVG (`python3 sources/schemas.py .`) |

## En bref

- **Graissage** : le plus rentable est un **graissage centralisé manuel à huile** (pompe à levier « one-shot » + 2 distributeurs + tubes Ø 4), **≈ 90–130 CHF**. Un coup de levier toutes les 8–10 h d'usinage graisse les 16 points d'un coup. La version **automatique** (pompe électrique à minuterie, alimentée après K1) coûte **≈ 120–190 CHF** et n'a pas besoin de sortie PiBot.
- Honnêtement, pour un usage amateur (quelques heures par semaine), le graissage à la pompe à graisse toutes les 50 h prévu par le manuel (annexe A.3) suffit. Le centralisé sert surtout à ne pas oublier et à atteindre les écrous Y sous le portique sans démonter.
- **Micro-brouillard pour l'alu** : reco **kit Microlubrification CncFraises V2.1** (89,90 € TTC, pompe à air 230 V incluse, **pas de compresseur**, silencieux) ≈ **100–115 CHF** avec relais. Alternative « atelier » avec **compresseur** (utile aussi pour la soufflette) : **≈ 260–300 CHF**.
- **Pilotage sans conflit** : M7 = aspiration (déjà proposé, `achats/aspiration.md`), **M8 = micro-brouillard**, pompe de la broche à eau sur K1 (pas de sortie), graissage automatique sur K1 avec sa propre minuterie. Les deux sorties MOSFET de la PiBot suffisent.

## 1. Graissage centralisé

### Points à graisser (BOM JLCMC)

| Axe | Pièces | Points | Filetage du graisseur (habituel, **à vérifier à réception**) |
|---|---|---|---|
| Y | 2 rails E-BHW15C (2 patins chacun) + 2 vis 1605 (×900) | 4 patins + 2 écrous | patins M4 × 0,7 ; écrous M6 |
| X | 2 rails E-BHW15C + vis 1605 (×731) | 4 patins + 1 écrou | M4 ; M6 |
| Z | 2 rails E-BMN15C (miniature) + vis 1605 (×290) | 4 patins + 1 écrou | M3 (miniature 15) ; M6 |
| **Total** | | **16 points** | 8 × M4, 4 × M3, 4 × M6 |

Les écrous de vis à billes économiques n'ont pas toujours de trou de graissage taraudé. Si l'écrou n'en a pas, le laisser au graissage manuel (pinceau sur la vis) plutôt que de le percer.

### Huile ou graisse ?

- Les petites pompes centralisées avec **distributeurs à résistance** marchent à l'**huile** (ISO VG 32 à 68, huile pour glissières type Mobil Vactra 2) ou au plus à la **graisse fluide NLGI 00/000**. La graisse NLGI 2 du manuel **ne passe pas** dans des tubes Ø 4 de 1 à 2 m.
- On peut passer à l'huile sur des patins déjà graissés au lithium : l'huile minérale est compatible. Faire d'abord quelques coups de pompe à vide pour remplir les tubes.
- Dose : peu et souvent. Si de l'huile coule sur les rails, fermer un peu la vis de réglage du distributeur.

### Variante manuelle (recommandée)

| Pièce | Réf. / lien | Qté | Prix livré CH |
|---|---|---|---|
| Pompe à levier 500 cm³, sortie 4 ou 6 mm (type Y-8) | [AliExpress 1005003624837788](https://de.aliexpress.com/item/1005003624837788.html) | 1 | dès 19.59 |
| Distributeur alu réglable, entrée 6 mm, sorties 4 mm : **7 voies (D1)** et **10 voies (D2)** | [AliExpress 32902634922](https://de.aliexpress.com/item/32902634922.html) | 2 | dès 4.81 pièce, ≈ 15–25 |
| Tube PA12 Ø 4 haute pression, 10 m (parties fixes) | [AliExpress 1005010169497553](https://de.aliexpress.com/item/1005010169497553.html) | 1 | 8.66 |
| Tube PU 4 × 2,5 souple, 10 m (chaînes, boucles Z) | [AliExpress 1005007992615899](https://de.aliexpress.com/item/1005007992615899.html) | 1 | dès 0.96, ≈ 3–6 |
| Raccords droits M3/M4/M6 → tube 4 mm (laiton) | [AliExpress 1005009674418743](https://de.aliexpress.com/item/1005009674418743.html) | 8 × M4, 4 × M3, 4 × M6 | dès 0.22 pièce, ≈ 8–15 |
| Raccords coudés à compression 4 mm (là où la place manque) | [AliExpress 1005007084485979](https://de.aliexpress.com/item/1005007084485979.html) | 1 lot de 5 par filetage | dès 0.96, ≈ 5–10 |
| Huile pour glissières ISO VG 68, 1 L | quincaillerie / Landi / Hornbach | 1 | ≈ 15–25 |
| Colliers, embases adhésives, serre-câbles | déjà dans le lot armoire | | ≈ 0–5 |
| **Total variante manuelle** | | | **≈ 90–130 CHF** |

### Variante automatique

On remplace seulement la pompe :

| Pièce | Réf. / lien | Prix livré CH |
|---|---|---|
| Pompe électrique 2 L, 230 V (ou 24 V), minuterie intégrée (pause et durée réglables), sortie 4/6 mm | [AliExpress 1005008388251767](https://de.aliexpress.com/item/1005008388251767.html) (dès 44.79) ou JIANHOR [32860255448](https://de.aliexpress.com/item/32860255448.html) (dès 90.03, 24/110/230 V) | 45–90 |
| Borne à fusible 1 A sur rail DIN (F3) | même modèle que pour la pompe de la broche à eau | ≈ 5–8 |
| **Total variante automatique** | | **≈ 120–190 CHF** |

Réglage de départ : 5–10 s de pompage toutes les 60 min de marche, puis ajuster selon ce qui sort des patins.

### Intégration mécanique (voir `plan_graissage.png`)

1. **Pompe** sur la base (ou sur un montant de la base alu, à hauteur de main), côté de la chaîne Y.
2. **Tube vers le portique** dans la chaîne Y (20 × 50, il reste de la place). PU souple dans la chaîne.
3. **D1 (7 voies)** vissé sur le profilé du portique : 4 patins Y, 2 écrous Y, et une sortie **sans restriction** vers D2.
4. **Tube vers le chariot** dans la chaîne X (18 × 37, remplie à ≈ 30 % : un tube Ø 4 passe).
5. **D2 (10 voies)** sur le chariot X : 4 patins X, écrou X, 4 patins Z, écrou Z. Sur Z (100 mm de course), faire des **boucles de PU souple** pour que le tube suive la plaque.
6. Remplacer les graisseurs des patins et des écrous par les raccords droits ou coudés. Garder les graisseurs d'origine dans un sachet (retour en arrière possible).
7. Tester tube par tube : chaque sortie doit suinter après quelques coups de pompe.

## 2. Micro-brouillard (MQL) pour l'alu

### Variante A, recommandée : kit CncFraises, sans compresseur

| Pièce | Réf. / lien | Prix |
|---|---|---|
| Microlubrification CncFraises V2.1 : buse sur « Loc-Line », bride, **pompe à air 230 V**, régulateur de débit, réservoir, 200 ml d'huile soluble Igol | [cncfraises.fr](https://www.cncfraises.fr/microlubrification/249-microlubrification-cncfraises.html), réf. CNC_MICROLUB_V2 | 89,90 € TTC (« derniers articles en stock » le 14 déc.) |
| Relais 24 V rail DIN Finder 38.51 (KA4) + borne à fusible 1 A (F4) | Conrad | ≈ 15–20 CHF |
| **Total** | | **≈ 100–115 CHF**, plus TVA CH à l'import |

Sur cncfraises.fr les prix CH s'affichent HT et le port vers la Suisse est gratuit dès 130 € : à commander avec les fraises. Le kit fait de fines gouttelettes, pas un vrai brouillard : moins de brouillard d'huile dans l'atelier.

### Variante B : compresseur + buse à brouillard + électrovanne

| Pièce | Réf. / lien | Prix livré CH |
|---|---|---|
| Compresseur silencieux 24 L sans huile, **Einhell TE-AC 240/24 Silent** (10 bar) | [Galaxus](https://www.galaxus.ch/fr/s4/product/einhell-te-ac-24024-silent-24-l-10-bar-compresseur-56453222) | 192.– |
| ou Hyundai SAC55752 (24 L, 8 bar) | [Galaxus](https://www.galaxus.ch/fr/s4/product/hyundai-compresseur-silencieux-sac55752-24-l-8-bar-compresseur-14526189) | 162.– |
| Filtre-régulateur AFR2000 G1/4 avec manomètre | [AliExpress 1005007792263148](https://de.aliexpress.com/item/1005007792263148.html) | dès 11.35 |
| **Électrovanne 2/2 NF 24 V DC 2V025-08 (1/4")** (Y1) | [AliExpress 10000000693979](https://de.aliexpress.com/item/10000000693979.html) | dès 10.06 |
| Buse de brouillard anti-fuite « CoolRun » avec réservoir | [AliExpress 1005002865964657](https://de.aliexpress.com/item/1005002865964657.html) | dès 20.09 |
| Tube PU 6 × 4 10 m + raccords instantanés 1/4" → 6 mm | AliExpress | ≈ 10–15 |
| **Total** | | **≈ 260–300 CHF** |

Réglage : 1,5 à 3 bar, débit d'huile au minimum, buse à 20–30 mm de l'outil, orientée dans le sens de la coupe.

### Lubrifiant pour l'alu

- Huile soluble à ≈ 5 % dans l'eau (Igol Usinov fournie avec le kit A), ou huile MQL végétale.
- Éviter l'huile entière en brouillard : elle se dépose partout et se respire. **Capot fermé** pendant l'usinage.
- Avec l'aspiration en marche, le patin aspire aussi une partie du brouillard : garder l'aspirateur eau/poussière (pas de sac papier), et vider le cyclone plus souvent.

### Intégration mécanique

- Buse fixée sur la **plaque de broche** (bride du kit A ou base magnétique de la variante B), à côté du patin d'aspiration. Elle monte et descend avec Z.
- Tube d'air (et d'huile pour le kit A) dans la **chaîne X** puis la **chaîne Y**, comme le tube de graissage.
- Réservoir et pompe à air (kit A) ou électrovanne (B) : sur le portique ou sur la base, **pas dans l'armoire** (huile).

## 3. Pilotage depuis l'armoire (voir `schema_option_lubrification.png`)

La PiBot V5.88 Ultra a **deux sorties MOSFET** prévues pour l'arrosage ([wiki PiBot, brochage](https://wiki.pibot.com/doku.php?id=pibot_cnc_laser_series:v588_ultra:pinout_reference:start)) : io.4 = GPIO.4 (`mist_pin`, M7) et io.5 = GPIO.5 (`flood_pin`, M8). Elles commutent le moins de **Vmot-Main** (le 24 V de la HDR-60-24), **0,5 A max** par sortie, diode de roue libre sur la carte. Elles pilotent directement une bobine 24 V, sans relais intermédiaire. M9 coupe les deux.

### Répartition proposée, sans conflit

| Fonction | G-code | FluidNC | Sortie PiBot | Organe |
|---|---|---|---|---|
| Aspiration (déjà proposé, PR #36) | M7 | `mist_pin: gpio.4` | io.4 | KA3 contacteur Finder 22.32 → prise T13 |
| **Micro-brouillard** | **M8** | `flood_pin: gpio.5` | io.5 | **Y1** électrovanne 24 V (B) ou **KA4** relais → pompe à air 230 V (A) |
| Pompe de la broche à eau (si retenue) | — | — | aucune | sur K1 avec F2 1 A (`mecanique/broche_ronde/`) |
| Graissage automatique | — | — | aucune | sur K1 avec F3 1 A, minuterie de la pompe |
| (option) graissage commandé par G-code | M64/M65 P0 | `user_outputs: digital0_pin: gpio.10` | GPIO.10 | relais → pompe, si on veut un graissage par macro |

```yaml
coolant:
  mist_pin: gpio.4     # M7 : aspiration (KA3)
  flood_pin: gpio.5    # M8 : micro-brouillard (Y1 ou KA4)
  delay_ms: 0
```

### Ce qui change ailleurs

- `achats/aspiration.md` : la phrase « M8 reste libre pour la pompe de la broche à eau » est corrigée (la pompe est sur K1 dans `broche_ronde/`, M8 sert au brouillard). Rien d'autre ne change pour l'aspiration.
- Dans **Fusion 360** (post-processeur grbl) : « Mist » = M7 (aspiration seule, bois/MDF), « Flood » = M8 (brouillard seul), « Flood and mist » = M7 + M8 (alu). Vérifier que le post sort bien les deux codes ; sinon ajouter M7/M8 à la main en début de programme.
- Le brouillard s'arrête avec **M9**, en fin de programme (M2/M30), en pause porte (S3) et à l'AU ou sur alarme. **M5 seul ne l'arrête pas** : le post-processeur doit sortir M9. Avec la variante A, la pompe à air est alimentée **après K1** : l'AU la coupe aussi en direct.
- Schéma QET : à ajouter en folio d'options (pointillés) seulement si l'option est retenue : Y1 ou KA4 sur io.5, F3 + M2 sur X1 après K1, F4 pour la pompe à air. Place dans l'armoire : 1 relais 38.51 (6,2 mm) + 2 bornes à fusible, ça rentre dans les ≈ 20 % libres.

### Alternative si on veut garder M7 pour le brouillard

Le variateur a une sortie relais programmable « en marche ». On peut y brancher la bobine de KA3 : l'aspiration démarre alors avec la broche (M3) et M7 devient libre pour le brouillard. Plus logique pour les post-processeurs, mais l'aspiration ne tourne plus broche arrêtée (soufflage de fin de programme). À décider si l'option est retenue.

## Points à vérifier avant d'acheter

1. Filetage réel des graisseurs (M4 / M3 / M6) et présence d'un trou de graissage sur les écrous des vis JLCMC.
2. Tension de la pompe automatique choisie (230 V après K1 recommandé, ou 24 V : vérifier qu'elle tient sur la HDR-60-24, 2,5 A au total).
3. Puissance de la bobine de l'électrovanne 24 V (≤ 12 W pour rester sous 0,5 A).
4. Disponibilité du kit CncFraises (« derniers articles en stock » le 14 déc.).
