# Option : graissage centralisé et micro-brouillard (14 déc. 2026, rév. B)

Amélioration **future**, rien n'est commandé. Tout est **hors total** de la liste d'achat v2.
Prix relevés le 14 déc. 2026, livrés en Suisse. Pour AliExpress, c'est le prix « dès » de l'annonce : la variante choisie (tension, nombre de voies, filetage) peut coûter plus cher.

| Fichier | Contenu |
|---|---|
| `plan_graissage.png` / `.svg` | Arborescence des tuyaux : pompe → D1 (portique) → D2 (chariot), 16 points |
| `schema_option_lubrification.png` / `.svg` | Pilotage depuis l'armoire, en pointillés : sorties PiBot M7/M8, électrovanne 24 V, relais, pompe 230 V après K1 |
| `buse_venturi/plan_buse_venturi.png` / `.svg` | Plan de la buse (coupe, perçages) et circuit d'air |
| `buse_venturi/*.step` / `*.stl` | Bloc venturi, bras de fixation et assemblage, pour la FAO |
| `sources/schemas.py`, `sources/plan_buse.py`, `sources/buse_venturi.py` | Générateurs (SVG, et STEP/STL avec CadQuery) |

## En bref

- **Graissage** : le plus rentable est un **graissage centralisé manuel à huile** (pompe à levier « one-shot » + 2 distributeurs + tubes Ø 4), **≈ 90–130 CHF**. Un coup de levier toutes les 8–10 h d'usinage graisse les 16 points d'un coup. La version **automatique** (pompe électrique à minuterie, alimentée après K1) coûte **≈ 120–190 CHF** et n'a pas besoin de sortie PiBot.
- Honnêtement, pour un usage amateur (quelques heures par semaine), le graissage à la pompe à graisse toutes les 50 h prévu par le manuel (annexe A.3) suffit. Le centralisé sert surtout à ne pas oublier et à atteindre les écrous Y sous le portique sans démonter.
- **Micro-brouillard pour l'alu** (rév. B, choix de jéjé) : **buse venturi maison en alu**, usinée sur la CNC (bloc 36 × 20 × 18 + bras), ≈ **35–50 CHF** de pièces. L'air passe dans un col Ø 0,8 et aspire l'huile d'un petit réservoir : pas de pompe à huile, pas de goutte quand l'air est coupé.
- **Air** : **un seul compresseur silencieux 24 L sous la base**, qui sert aussi à la **soufflette**. Reco **Hyundai SAC55752** (Galaxus 162.–, 59 dB, 58 × 29 × 55 cm). Total buse + compresseur + soufflette ≈ **240–280 CHF**.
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

## 2. Micro-brouillard (MQL) pour l'alu : buse venturi maison

Rév. B du 14 déc. : jéjé préfère une solution maison au kit CncFraises. Le kit reste une alternative toute faite (89,90 €, pompe à air 230 V, cncfraises.fr), il n'est plus recommandé ici.

### Principe

Comme un aérographe ou un pulvérisateur de parfum : l'air comprimé accélère dans un **col Ø 0,8**. La vitesse y crée une **dépression** qui **aspire l'huile** par un trou Ø 0,6 qui débouche au milieu du col. Le jet la casse en fines gouttes et la projette sur la fraise.

- Le **réservoir est plus bas que la buse** (sur la plaque Z, il monte et descend avec elle). Quand l'électrovanne coupe l'air (M9, pause, AU), l'aspiration s'arrête et **l'huile ne coule plus**. Il n'y a pas besoin d'une deuxième vanne ni d'une pompe à huile.
- La **dose d'huile** se règle avec un **régleur de débit Ø 4** sur le tube d'huile. La **quantité d'air** se règle avec le détendeur (1,5 à 2,5 bar).
- Consommation d'air : ≈ **10–18 L/min** (col Ø 0,8, estimé par calcul). Si l'aspiration est trop faible, monter la pression ou percer le col à Ø 1,0 (≈ 20–28 L/min).

### Pièces à usiner (alu 6082 ou 2017, voir `buse_venturi/`)

| Pièce | Brut | Usinage |
|---|---|---|
| **Bloc venturi** 36 × 20 × 18 | chute de plat 20 mm | contour à la CNC ; perçages Ø 4,2 / 2,5 / 0,8 / 0,6 / 5 / 3,3 et taraudages M5 × 2, M6, M4 × 2 à la perceuse sensitive ou à la CNC (détail sur `plan_buse_venturi.png`) |
| **Bras** 100 × 20 × 6 | plat 20 × 6 | trou de pivot Ø 6,5 + lumière 4,5 × 50. Le pivot se fixe dans un trou M6 libre de la plaque de broche (ou avec une petite équerre sur le collier) : on règle l'angle au pivot et la distance à la fraise dans la lumière. |
| **Support de réservoir** (option) | tôle alu 2 mm | équerre pour un flacon de 100 ml, vissée sur la plaque Z, **sous** la buse |

Le col Ø 0,8 est la seule opération délicate : foret HSS-Co court, broche rapide, débourrer tous les 0,5 mm, sans forcer. Prévoir 2 forets de rechange.

### Achats pour la buse

| Pièce | Où | Prix estimé |
|---|---|---|
| 2 raccords instantanés M5 → tube 4 mm (air, huile) | AliExpress ou Bauhaus/Jumbo | ≈ 3–6 |
| Raccord M6 → tube 4 mm (compression) + 0,5 m de tube cuivre ou inox Ø 4 | AliExpress [1005007084485979](https://de.aliexpress.com/item/1005007084485979.html) (dès 0.96) + quincaillerie | ≈ 5–8 |
| Régleur de débit 4 mm (huile) | AliExpress | ≈ 2–4 |
| Forets HSS-Co Ø 0,6 et 0,8 (lot), tarauds M4/M5/M6 si besoin | AliExpress / Jumbo | ≈ 8–20 |
| Flacon 100 ml (PEHD, avec trou d'aération dans le bouchon) | pharmacie / AliExpress | ≈ 2 |
| Tube PU 6 × 4 (10 m) + PU 4 × 2,5 (déjà prévu pour le graissage) | AliExpress [1005007992615899](https://de.aliexpress.com/item/1005007992615899.html) | ≈ 5–8 |
| Chute d'alu 20 mm + plat 20 × 6 | Motedis / chutes | ≈ 5–10 |
| **Électrovanne 2/2 NF 24 V DC 2V025-08 (1/4")** (Y1) | AliExpress [10000000693979](https://de.aliexpress.com/item/10000000693979.html) | dès 10.06 |
| **Filtre-détendeur AFR2000 G1/4** avec manomètre | AliExpress [1005007792263148](https://de.aliexpress.com/item/1005007792263148.html) (ou [1005005324116810](https://de.aliexpress.com/item/1005005324116810.html), dès 6.95) | ≈ 7–12 |
| **Total buse + commande, sans compresseur** | | **≈ 50–80 CHF** |

### Source d'air : un compresseur pour le brouillard et la soufflette

Un compresseur d'aérographe (Wiltec AS196, 138.–, 3 L, 6 bar, 35 × 13,5 × 32 cm) suffit pour la buse, mais **pas pour souffler** : une soufflette consomme 100 à 200 L/min. Mieux vaut **un seul compresseur silencieux** avec un détendeur pour le brouillard et un coupleur à pleine pression pour la soufflette.

| Compresseur | Prix Galaxus | Débit réel | Bruit | Taille / poids | Avis |
|---|---|---|---|---|---|
| **Hyundai SAC55752**, 24 L, 8 bar, sans huile | [162.–](https://www.galaxus.ch/fr/s4/product/hyundai-compresseur-silencieux-sac55752-24-l-8-bar-compresseur-14526189) | 86 L/min à 2 bar, 60 à 6 bar | 59 dB(A) | ≈ 58 × 29 × 55 cm, 22 kg | **Reco** : rentre sous la base (hauteur ≈ 636), silencieux, 24 L pour souffler par rafales |
| Einhell TE-AC 6 Silent, 6 L, 8 bar | [132.–](https://www.galaxus.ch/fr/s4/product/einhell-te-ac-6-silent-6-l-8-bar-compresseur-12973536) | 50 L/min à 4 bar | 57 dB(A) | 14,7 kg | Plus petit : brouillard OK, soufflette en coups courts seulement |
| Einhell TE-AC 24 Silent, 24 L | [237.–](https://www.galaxus.ch/fr/s4/product/einhell-te-ac-24-24-l-8-bar-compresseur-12959103) | 73 L/min à 4 bar | 57 dB(A) | 22 kg, vertical (≈ 70 cm d'emballage) | Plus cher, probablement trop haut pour la base |
| Einhell TE-AC 240/24 Silent | 192.– | 120 L/min à 4 bar | **70 dB(A)** | 26 kg | « Silent » de nom seulement : déconseillé |
| Wiltec AS196 (aérographe) | [138.–](https://www.galaxus.ch/en/s4/product/wiltec-as196-6-bar-3-l-air-compressors-34249910) | ≈ 20–25 L/min (non indiqué) | 45 dB | 35 × 13,5 × 32 cm | Brouillard seul, pas de soufflette |

**Comparaison** : un compresseur unique Hyundai (162) + détendeur + soufflette ≈ **190 CHF**. La solution séparée (Wiltec AS196 pour la buse + un autre compresseur pour souffler) revient à ≈ **270–300 CHF** et fait deux machines sous la table. **Un seul compresseur est conseillé.**

Avec la buse (≈ 15 L/min) et une cuve de 24 L, le Hyundai tourne ≈ 30–40 s toutes les 3–5 min pendant l'usinage (estimation).

### Implantation sous la base

- Place sous la base ≈ 800 × 1120 × 636 mm (voir `mecanique/base_alu/`). Makita VC2512L (390 × 390) + Hyundai (580 × 290) côte à côte : ça rentre, en laissant ≈ 10 cm autour du compresseur pour l'air de refroidissement.
- Poser le compresseur sur l'étagère **sur 4 patins anti-vibration** (≈ 10 CHF). Purger la cuve chaque semaine (robinet sous la cuve : le garder accessible).
- Brancher le compresseur sur une **prise murale séparée**, pas sur l'armoire (750 W + broche + aspirateur, c'est trop pour la ligne 10 A).
- Réseau d'air : sortie du compresseur → flexible court → **té** fixé sur un montant de la base :
  - côté 1 : **coupleur rapide + soufflette** à pleine pression (accrocher la soufflette sur le montant, avec un flexible spirale ≈ 3 m) ;
  - côté 2 : **AFR2000** (filtre + détendeur, 1,5–2,5 bar) → **Y1** électrovanne 24 V → tube PU 6 × 4 dans la chaîne Y puis la chaîne X → réduction 6 → 4 → buse.
- Kit soufflette + flexible spirale + coupleurs (type EURO, le même que celui du compresseur) : Jumbo/Hornbach/Galaxus ≈ 15–30 CHF.

### Lubrifiant pour l'alu

- Huile soluble à ≈ 5 % dans l'eau, ou huile MQL végétale (assez fluide pour être aspirée par le trou Ø 0,6 : tester).
- Éviter l'huile entière en brouillard : elle se dépose partout et se respire. **Capot fermé** pendant l'usinage.
- Avec l'aspiration en marche, le patin aspire aussi une partie du brouillard : garder l'aspirateur eau/poussière (pas de sac papier), et vider le cyclone plus souvent.
- **Soufflette** : ne pas souffler les copeaux dans les rails, les patins ou les vis (ça pousse les copeaux sous les racleurs). Aspirer d'abord, souffler la pièce et l'étau seulement. Lunettes.

## 3. Pilotage depuis l'armoire (voir `schema_option_lubrification.png`)

La PiBot V5.88 Ultra a **deux sorties MOSFET** prévues pour l'arrosage ([wiki PiBot, brochage](https://wiki.pibot.com/doku.php?id=pibot_cnc_laser_series:v588_ultra:pinout_reference:start)) : io.4 = GPIO.4 (`mist_pin`, M7) et io.5 = GPIO.5 (`flood_pin`, M8). Elles commutent le moins de **Vmot-Main** (le 24 V de la HDR-60-24), **0,5 A max** par sortie, diode de roue libre sur la carte. Elles pilotent directement une bobine 24 V, sans relais intermédiaire. M9 coupe les deux.

### Répartition proposée, sans conflit

| Fonction | G-code | FluidNC | Sortie PiBot | Organe |
|---|---|---|---|---|
| Aspiration (déjà proposé, PR #36) | M7 | `mist_pin: gpio.4` | io.4 | KA3 contacteur Finder 22.32 → prise T13 |
| **Micro-brouillard** | **M8** | `flood_pin: gpio.5` | io.5 | **Y1** électrovanne 24 V (bobine directe sur la sortie) → buse venturi |
| Pompe de la broche à eau (si retenue) | — | — | aucune | sur K1 avec F2 1 A (`mecanique/broche_ronde/`) |
| Graissage automatique | — | — | aucune | sur K1 avec F3 1 A, minuterie de la pompe |
| (option) graissage commandé par G-code | M64/M65 P0 | `user_outputs: digital0_pin: gpio.10` | GPIO.10 | relais → pompe, si on veut un graissage par macro |

```yaml
coolant:
  mist_pin: gpio.4     # M7 : aspiration (KA3)
  flood_pin: gpio.5    # M8 : micro-brouillard (électrovanne Y1)
  delay_ms: 0
```

### Ce qui change ailleurs

- `achats/aspiration.md` : la phrase « M8 reste libre pour la pompe de la broche à eau » est corrigée (la pompe est sur K1 dans `broche_ronde/`, M8 sert au brouillard). Rien d'autre ne change pour l'aspiration.
- Dans **Fusion 360** (post-processeur grbl) : « Mist » = M7 (aspiration seule, bois/MDF), « Flood » = M8 (brouillard seul), « Flood and mist » = M7 + M8 (alu). Vérifier que le post sort bien les deux codes ; sinon ajouter M7/M8 à la main en début de programme.
- Le brouillard s'arrête avec **M9**, en fin de programme (M2/M30), en pause porte (S3) et à l'AU ou sur alarme. **M5 seul ne l'arrête pas** : le post-processeur doit sortir M9.
- Schéma QET : à ajouter en folio d'options (pointillés) seulement si l'option est retenue : Y1 sur io.5 (2 fils vers la buse, par un bornier), F3 + M2 sur X1 après K1. Place dans l'armoire : 1 borne à fusible + 2 bornes, ça rentre dans les ≈ 20 % libres.

### Alternative si on veut garder M7 pour le brouillard

Le variateur a une sortie relais programmable « en marche ». On peut y brancher la bobine de KA3 : l'aspiration démarre alors avec la broche (M3) et M7 devient libre pour le brouillard. Plus logique pour les post-processeurs, mais l'aspiration ne tourne plus broche arrêtée (soufflage de fin de programme). À décider si l'option est retenue.

## Points à vérifier avant d'acheter

1. Filetage réel des graisseurs (M4 / M3 / M6) et présence d'un trou de graissage sur les écrous des vis JLCMC.
2. Tension de la pompe automatique choisie (230 V après K1 recommandé, ou 24 V : vérifier qu'elle tient sur la HDR-60-24, 2,5 A au total).
3. Puissance de la bobine de l'électrovanne 24 V (≤ 12 W pour rester sous 0,5 A).
4. Hauteur réelle du Hyundai SAC55752 (55 cm annoncés, des fiches disent 59) contre ≈ 636 mm sous la base.
5. Premier essai de la buse à l'eau : aspiration suffisante avec le réservoir ≈ 5–10 cm sous la buse ?
